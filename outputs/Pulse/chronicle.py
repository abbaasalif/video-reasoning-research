"""Streaming camera compensation and a longer-lived visual index, before questions."""
from pathlib import Path
import json
import cv2 as cv
import numpy as np
from tracker import Affinity,register,follow,priority
from harness import inspect,loadnet,compress,distances,digest
from vision import fit,grid,jpeg,sha
def decode_video(path):
    c=cv.VideoCapture(str(path));n=int(c.get(7));fps=float(c.get(5))
    assert fps>0 and n>=14
    base=np.linspace(0,n-1,min(120,n)).round().astype(int)
    uniform=np.linspace(0,n-1,12).round().astype(int)
    slots=np.linspace(0,n-1,min(n,420,max(120,int(10*n/fps)))).round().astype(int)
    ids=np.union1d(base,slots);want=set(ids);ts=[];frames=[];sheets={}
    for j in range(n):
        assert c.grab(),(path,j)
        if j in want:
            ok,f=c.retrieve();assert ok
            frames.append(cv.resize(f,(192,128),interpolation=cv.INTER_AREA))
            ts.append(c.get(cv.CAP_PROP_POS_MSEC)/1000)
    c.release()
    t=np.array(ts)
    valid=np.isfinite(t).all()and np.all(np.diff(t)>0)and abs((t[-1]-t[0])*fps/(n-1)-1)<.15
    t=t-t[0]if valid else ids/fps
    return np.stack(frames),ids,t,base,n,fps,('pts'if valid else 'fps')
def index(path,prior,matcher):
    x,ids,t,base,n,fps,source=decode_video(path)
    ix=np.searchsorted(ids,base);z=x[ix]
    picks,old,_=inspect(z,base,n,{'previous':prior})
    dist=distances(z)
    stream=register(x)
    data=dict(source_hash=digest(path),frame=ids.tolist(),seconds=t.round(6).tolist(),timing=source,points=base.tolist(),
        camera=np.array([a[2]for a in stream]).round(5).tolist(),modes={})
    for mode in ('reset','persistent'):
        journal,s=follow(stream,ids,t,matcher,mode)
        score=priority(s,ids,t,journal,mode)
        # Pool real time samples into each candidate's Voronoi cell.
        owner=np.argmin(np.abs(t[:,None]-t[ix][None,:]),1)
        w=np.array([np.max(score[owner==j])for j in range(len(ix))])
        cost=np.exp(3*(w-.5))
        picks[mode]=base[compress(dist,12,cost)].tolist()
        data['modes'][mode]=dict(tracks=journal.tracks,events=journal.events,
                weights=w.round(5).tolist(),signals=s.round(5).tolist())
    rec=dict(file=Path(path).as_posix(),n=n,fps=fps,duration=float(t[-1]+1/fps),picks=picks,sha=digest(path),timing=source)
    assert all(len(set(v))==12 and v==sorted(v)for v in picks.values())
    return rec,data
def panels(path,rec,folder):
    dest=Path(folder);dest.mkdir(exist_ok=True,parents=True)
    cap=cv.VideoCapture(str(path));wanted=set(sum(rec['picks'].values(),[]))
    buf={}
    for j in range(rec['n']):
        assert cap.grab()
        if j in wanted:
            ok,f=cap.retrieve();assert ok
            sec=cap.get(cv.CAP_PROP_POS_MSEC)/1000 if rec['timing']=='pts' else j/rec['fps']
            buf[j]=('F%d  %.2fs'%(j,sec),fit(f,384,384))
    cap.release()
    rec['panels']={}
    for k,v in rec['picks'].items():
        b=jpeg(grid([buf[j]for j in v],4,222,156));h=sha(b);(dest/(h+'.jpg')).write_bytes(b)
        rec['panels'][k]=h
def build(path,folder,net,matcher):
    rec,data=index(path,net,matcher)
    out=Path(folder);p=out/'records'/(Path(path).stem+'.json');p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,separators=(',',':')));rec['record']=digest(p)
    panels(path,rec,out/'cache');return rec
if __name__=='__main__':
    import argparse
    opts=argparse.ArgumentParser();opts.add_argument('video');opts.add_argument('--out',default='inspection')
    args=opts.parse_args();rec=build(args.video,args.out,loadnet('learned.pt'),Affinity())
    Path(args.out,'index.json').write_text(json.dumps(rec,indent=1))
    print(rec['picks'])


