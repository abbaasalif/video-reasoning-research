"""Persistent point identities and robust local group positions. No human annotations."""
from pathlib import Path
import numpy as np,json,zipfile,cv2 as cv,hashlib
cv.setNumThreads(1)
base=Path('../../work/tracks')
learn=Path('../../work/joint/learn.zip')
def load(p):return json.loads(Path(p).read_bytes())
def H(b):return hashlib.sha256(b).hexdigest()
def dump(p,d):Path(p).write_text(json.dumps(d,indent=1),encoding='utf8')
def gray(b):
    a=cv.imdecode(np.frombuffer(b,np.uint8),0)
    return a.reshape(-1,128,4,192).transpose(0,2,1,3).reshape(-1,128,192).copy()
def follow(ims,ref):
    # Detect once, then keep immutable ids, last visible locations and per-point image patches.
    xy=cv.goodFeaturesToTrack(ims[7],300,.006,3.8,blockSize=5)
    if xy is None:return np.zeros((len(ref),15,3),'f')
    xy=xy[:,0].copy();n=len(xy)
    pts=np.zeros((n,15,2),np.float32);valid=np.zeros((n,15),bool)
    pts[:,7]=xy;valid[:,7]=True
    lk=dict(winSize=(19,19),maxLevel=3,criteria=(cv.TERM_CRITERIA_COUNT|cv.TERM_CRITERIA_EPS,15,.02))
    for direction in (1,-1):
        last=np.full(n,7)
        for t in range(7+direction,15 if direction==1 else -1,direction):
            # Bridge short dropouts directly from the most recent reliable frame.
            for gap in [1,2,3]:
                src=t-direction*gap
                ids=np.flatnonzero(last==src)
                if not len(ids):continue
                p=pts[ids,src];q,st,e=cv.calcOpticalFlowPyrLK(ims[src],ims[t],p,None,**lk)
                back,st2,_=cv.calcOpticalFlowPyrLK(ims[t],ims[src],q,None,**lk)
                ok=(st[:,0]>0)&(st2[:,0]>0)&(e[:,0]<26)&(np.linalg.norm(p-back,axis=1)<1.5)&(q[:,0]>=1)&(q[:,0]<191)&(q[:,1]>=1)&(q[:,1]<127)
                good=ids[ok];pts[good,t]=q[ok];valid[good,t]=True;last[good]=t
    out=np.zeros((len(ref),15,3),np.float32)
    for a,center in enumerate(ref):
        dist=np.linalg.norm(xy-center,axis=1)
        ix=np.argsort(dist)[:10];ix=ix[dist[ix]<22]
        if len(ix)<2:continue
        shifts=pts[ix]-xy[ix,None];vis=valid[ix]
        for t in range(15):
            d=shifts[vis[:,t],t]
            if len(d)<2:continue
            m=np.median(d,axis=0);good=np.linalg.norm(d-m,axis=1)<6
            if good.sum()<2 or good.mean()<.55:continue
            out[a,t,:2]=np.median(d[good],axis=0);out[a,t,2]=1
    return out
grid=np.float32([[x*32+16,y*32+16]for y in range(4)for x in range(6)])
if __name__=='__main__':
    tracks=[];index=[]
    with zipfile.ZipFile(learn)as z:
        records=json.loads(z.read('learn.json'))
        for i,r in enumerate(records):
            ims=gray(z.read(r['h']+'.jpg'))
            for start,step in [(0,1),(8,1),(17,1),(25,1),(1,2),(10,2)]:
                pick=list(range(start,start+15*step,step))
                motion=follow(ims[pick],grid)
                index.append([i]+pick);tracks.append(motion)
            if i%20==0:print(i,flush=True)
    tracks=np.stack(tracks);index=np.asarray(index)
    np.savez_compressed('paths.npz',paths=tracks,index=index)
    for split in ['train','validation']:
        d=tracks[[records[j[0]]['split']==split for j in index]]
        print(split,d.shape,'visible',d[...,2].mean(),'both ends',np.mean(d[:,:,0,2]*d[:,:,-1,2]),'moving',np.sum(np.linalg.norm(d[:,:,-1,:2]-d[:,:,0,:2],axis=-1)*d[:,:,0,2]*d[:,:,-1,2]>3))
