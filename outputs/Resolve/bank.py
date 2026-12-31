"""Render the menu independently of questions. Each route consumes 8 + 4 + 4 distinct frames."""
from retrieval import distance,rank,readnet,np
from uncertainty import resolve
from vision import cv,grid,jpeg
import hashlib,json,time,sys
from pathlib import Path
root=Path('../../work/resolve/encoded')
anchors=list(range(0,148,21))
gaps='ABCDEFGH'
zooms='IJKL'
def box(u,v):
    l=max(0,min(.4,u-.3));t=max(0,min(.4,v-.3))
    return [l,t,l+.6,t+.6]
def crop(im,b):
    if not b:return im
    h,w=im.shape[:2];l,t,r,d=b
    return im[round(t*h):round(d*h),round(l*w):round(r*w)]
def build(p):
    clip=p.stem
    with np.load(p)as z:
        s=json.loads(z['meta'].item());tok=z['tokens'].astype('f')
    frames=s['frame'];ts=np.array(s['seconds']);net=readnet();info=dict(np.load('gain.npz'))
    c=cv.VideoCapture('videos/'+clip+'.mp4');images=[]
    for i in range(s['n']):
        assert c.grab()
        if i in frames:
            ok,im=c.retrieve();assert ok
            h,w=im.shape[:2];k=min(1,640/max(h,w))
            images.append(cv.resize(im,None,fx=k,fy=k,interpolation=cv.INTER_AREA))
    c.release();assert len(images)==148
    tables={};taken={}
    def sheet(code,idx,trace=None,region='',ref=None):
        rects=[None]*len(idx);track=None;hits=0
        if region:
            u,v=locations[region]
            # Track only if a proposal is close at the moment selected by the reader.
            cand=[((x/192-u)**2+(y/128-v)**2,j)for j,tr in enumerate(s['tracks'])for f,_,x,y,w,h in tr if f==frames[ref]]
            pos={}
            if cand and min(cand)[0]<.22**2:
                track=min(cand)[1]
                pos={f:(x/192,y/128) for f,_,x,y,w,h in s['tracks'][track]}
            hits=sum(frames[i] in pos for i in idx)
            rects=[box(*pos.get(frames[i],(u,v)))for i in idx]
        labels=[('F%d  %.2fs'%(frames[i],ts[i]))+(' '+region if region else '')for i in idx]
        data=jpeg(grid([(label,crop(images[i],r))for label,i,r in zip(labels,idx,rects)],4 if len(idx)==8 else 2,208,126))
        sha=hashlib.sha256(data).hexdigest()
        file=Path('cache',sha+'.jpg')
        if not file.exists():file.write_bytes(data)
        tables[code]=dict(hash=sha,frames=[frames[i]for i in idx],times=ts[idx].tolist(),rects=rects,trace=trace,track=track,hits=hits,ref=frames[ref]if region else None)
        taken[code]=idx
    sheet('base',anchors)
    locations={k:(.25+.5*(j%2),.25+.5*(j//2))for j,k in enumerate(zooms)}
    distances={'':distance(tok)}
    for k,pt in locations.items():distances[k]=distance(tok,box(*pt))
    def choose(mode,stage,action,first=''):
        region=action if action in zooms else ''
        ref=taken[mode+'1'+first][1]if region else None
        g=ref//21 if region else gaps.index(action)
        lo,hi=(0,147)if g==7 else (21*g,21*g+21)
        ids=[i for i in range(lo+1,hi)if i%21 and (i%21)%2==stage%2]
        if mode in 'SU':
            mem=anchors+(taken[mode+'1'+first]if first else [])
            idx,trace=(rank if mode=='S'else resolve)(distances[region],ts,ids,mem,lo,hi,net if mode=='S'else info)
        else:
            if g==7:
                target=[10,52,94,136]if stage==1 else [6,31,73,115]
            else:target=np.linspace(lo+2.625,hi-2.625,4)
            idx=[min(ids,key=lambda i:abs(i-t))for t in target];trace=None
        sheet(mode+str(stage)+first+action,idx,trace,region,ref)
    choose('E',1,'H');choose('E',2,'H')
    for m in 'SU':
        for a in gaps:
            choose(m,1,a)
            for b in gaps+zooms:
                choose(m,2,b,a)
                idx=anchors+taken[m+'1'+a]+taken[m+'2'+a+b]
                assert len(set(idx))==16
    s['sheets']=tables
    Path('records',clip+'.json').write_text(json.dumps(s))
    print(clip,len(tables),flush=True)
if __name__=='__main__':
    for d in ['cache','records']:Path(d).mkdir(exist_ok=True)
    cv.setNumThreads(1)
    for v in sorted(Path('videos').glob('*.mp4')):
        if Path('records',v.stem+'.json').exists():continue
        p=root/(v.stem+'.npz')
        while not p.exists():time.sleep(4)
        time.sleep(1)
        build(p)


