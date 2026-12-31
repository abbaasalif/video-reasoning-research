"""Generic pixel correspondences. This module takes arrays, never scenario metadata."""
from pathlib import Path
import cv2 as cv,numpy as np,hashlib,json
cv.setNumThreads(1)
W,H=192,128
DIM=27
K=16
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def decode(path,limit=120):
    c=cv.VideoCapture(str(path));fps=c.get(5);n=int(c.get(7))
    assert fps>0 and n>=14
    ids=np.linspace(0,n-1,min(limit,n)).round().astype(int)
    keep=set(ids);x=[]
    for j in range(n):
        assert c.grab(),j
        if j in keep:
            ok,im=c.retrieve();assert ok
            x.append(cv.resize(im,(W,H),interpolation=cv.INTER_AREA))
    c.release()
    return np.stack(x),ids,n,fps
def describe(img,pos):
    # Sample nine 5-pixel pooled regions per candidate.
    shape=pos.shape[:-1];p=pos.reshape(-1,2)
    u=np.array([[i,j] for j in (-5,0,5)for i in (-5,0,5)],'f')
    remap=(p[:,None]+u).astype('f')
    return (cv.remap(cv.blur(img,(5,5)),remap,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT101).astype('f')/127.5-1).reshape(*shape,DIM)
def anchors(gray):
    out=[]
    for i,g in enumerate(gray):
        delta=cv.absdiff(g,gray[max(0,i-2)]).astype('f')+cv.absdiff(g,gray[min(len(gray)-1,i+2)]).astype('f')
        change=cv.blur(delta,(9,9))
        corner=np.maximum(0,cv.cornerMinEigenVal(g,5))
        energy=change*(.35+np.sqrt(corner/(corner.max()+1e-6)))+160*corner
        energy[:7]=energy[-7:]=energy[:,:7]=energy[:,-7:]=-1
        pts=[]
        for _ in range(K):
            _,_,_,(u,v)=cv.minMaxLoc(energy)
            pts.append([u,v]);cv.circle(energy,(u,v),12,-2,-1)
        out.append(pts)
    return np.float32(out)
def trace(x):
    gray=[cv.cvtColor(f,cv.COLOR_BGR2GRAY)for f in x]
    n=len(x);start=anchors(gray)
    p=np.repeat(start[:,:,None],13,axis=2)
    good=np.zeros((n,K,13),bool);good[:,:,6]=True
    opt=dict(winSize=(15,15),maxLevel=2,criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,12,.03))
    for s in (1,-1):
        for j in (range(n-1)if s==1 else range(n-1,0,-1)):
            lag=np.arange(min(6,(j if s==1 else n-1-j)+1))
            ix=j-lag*s;h=6+lag*s
            a=p[ix,:,h].reshape(-1,1,2)
            b,ok,_=cv.calcOpticalFlowPyrLK(gray[j],gray[j+s],a,None,**opt)
            back,live,_=cv.calcOpticalFlowPyrLK(gray[j+s],gray[j],b,None,**opt)
            v=(ok&live).ravel().astype(bool)&(np.linalg.norm((a-back)[:,0],axis=1)<1.6)
            v&=(b[:,0,0]>=3)&(b[:,0,0]<W-3)&(b[:,0,1]>=3)&(b[:,0,1]<H-3)
            b[~v]=a[~v]
            p[ix,:,h+s]=b.reshape(-1,K,2);good[ix,:,h+s]=good[ix,:,h]&v.reshape(-1,K)
    d=np.empty((n,K,13,DIM),'f')
    for j,f in enumerate(x):
        ids=np.arange(max(0,j-6),min(n,j+7))
        d[ids,:,6+j-ids]=describe(f,p[ids,:,6+j-ids])
    core=slice(6,n-6)
    return p[core].copy(),d[core].copy(),good[core].copy()
def examples(p,d,g):
    # Model inputs are split from targets. Indices 0,6,12 denote t-6,t,t+6.
    def delta(i,j):return ((p[:,:,i]-p[:,:,j])/16).clip(-4,4)
    def cat(*args):return np.concatenate(args,axis=-1)
    def contrast(q):return q-q.reshape(*q.shape[:-1],9,3).mean(-2)[...,None,:].repeat(9,-2).reshape(q.shape)
    def shape(q):return q.reshape(*q.shape[:-1],9,3).mean(-2)
    # Same-time distractors are shuffled implicitly by matching all K candidates.
    inputs=dict(history=cat(d[:,:,6],delta(6,5),delta(5,4),delta(4,3),shape(d[:,:,4])),
        future=d[:,:,12],before=d[:,:,0],
        ends=cat(d[:,:,1],d[:,:,11],delta(11,1),delta(1,0),delta(12,11)),
        cue=cat(shape(d[:,:,6]),shape(d[:,:,5]),delta(6,5),delta(5,4)))
    target=dict(permanence=delta(12,6),physics=delta(9,6),
        temporal=cat((delta(6,1)+delta(6,11))*.5,d[:,:,6]-.5*(d[:,:,1]+d[:,:,11])))
    # How much does a stored visual patch help recover future texture from a blurred cue?
    q=contrast(d[:,:,9]);mem=contrast(d[:,:,0])
    base=(q*q).mean(-1)
    err=((q[:,:,None,:]-mem[:,None,:,:])**2).mean(-1)
    target['memory']=((base[:,:,None]-err)/(.005+base[:,:,None]+err)).clip(-1,1)
    # Re-identification uses a tracked future patch as the positive. No true IDs.
    target['identity']=np.tile(np.arange(K),(len(d),1))
    valid=dict(physics=g[:,:,3]&g[:,:,9],identity=g[:,:,3]&g[:,:,12],permanence=g[:,:,3]&g[:,:,12],temporal=g[:,:,0]&g[:,:,12],memory=(g[:,:,3]&g[:,:,9])[:,:,None]&g[:,:,0][:,None,:])
    return {**inputs,**target,**{'ok_'+k:v for k,v in valid.items()}}
def dataset(path):
    x,*_=decode(path)
    return examples(*trace(x))
if __name__=='__main__':
    import concurrent.futures as cf
    folder=Path('scratch');folder.mkdir(exist_ok=True)
    def process(f):
        data=dataset(f)
        np.savez(folder/(f.stem+'.npz'),**data,sha=digest(f))
        return f.name,round(data['ok_temporal'].mean(),3)
    with cf.ThreadPoolExecutor(3)as pool:
        for row in pool.map(process,sorted(Path('train').glob('*.mp4'))):print(*row,flush=True)


