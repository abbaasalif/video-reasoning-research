"""Question-independent video memory. Only pixel arrays and budgets enter the selector."""
from pathlib import Path
import json,hashlib
import numpy as np,cv2 as cv
cv.setNumThreads(1)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def decode(path):
    c=cv.VideoCapture(str(path));fps=c.get(cv.CAP_PROP_FPS);x=[]
    while True:
        ok,f=c.read()
        if not ok:break
        x.append(cv.resize(f,(192,128),interpolation=cv.INTER_AREA))
    c.release()
    if len(x)<2 or fps<=0:raise ValueError(path)
    return np.stack(x),fps
def thumb(x):
    return np.stack([cv.resize(f,(36,24),interpolation=cv.INTER_AREA)for f in x]).astype(np.float32)
def features(t,i,j):
    rows=[]
    for a in range(0,len(i),192):
        b=slice(a,a+192);left=t[i[b]];right=t[j[b]]
        d=np.abs(left-right)
        def stats(x):
            z=x.reshape(len(x),-1)
            return [z.mean(1),z.std(1),z.max(1),np.partition(z,-4,axis=1)[:,-4:].mean(1)]
        def pool(x):return x.reshape(len(x),6,4,9,4).mean((2,4))
        avg=d.mean(-1)
        g=np.abs(np.diff((left-right).mean(-1),axis=2))
        cols=stats(avg)+stats(pool(avg))+stats(d.max(-1))+stats(g)
        rows.append(np.stack(cols,axis=1))
    return np.log1p(np.vstack(rows))
def loss_target(x,i,j):
    # Higher-resolution self-supervision. No annotations, optical flow, objects or questions.
    gray=np.stack([cv.cvtColor(f,cv.COLOR_BGR2GRAY)for f in x])
    edge=np.stack([cv.convertScaleAbs(cv.Laplacian(cv.GaussianBlur(f,(3,3),0),cv.CV_16S,ksize=3))for f in gray])
    out=[]
    for a in range(0,len(i),48):
        b=slice(a,a+48)
        v=np.abs(x[i[b]].astype('f')-x[j[b]]).mean(-1)
        e=np.abs(edge[i[b]].astype('f')-edge[j[b]])
        patches=(.65*v+.35*e).reshape(len(v),8,16,12,16).mean((2,4)).reshape(len(v),-1)
        out.append(.4*patches.mean(1)+.6*np.partition(patches,-3,axis=1)[:,-3:].mean(1))
    return np.concatenate(out)
def measure(t,i,j,weights):
    f=features(t,i,j)
    raw=np.expm1(f[:,0])
    h=f
    for a in range(3):
        h=h@weights['w'+str(a)]+weights['b'+str(a)]
        if a<2:h=np.maximum(0,h)
    return raw,np.maximum(0,np.expm1(h[:,0].clip(0,5.6)))
def compress(d,k):
    # Choose k chronological observations including the endpoints. Every omitted
    # candidate is reconstructed by the closer-in-time of its two neighbors.
    n=len(d)
    if k>=n:return list(range(n))
    if k<2:raise ValueError(k)
    z=np.arange(n)
    scale=max(.01,float(np.percentile(d,75)))
    cost=d/scale+.25*np.abs(z[:,None]-z[None,:])*(k-1)/(n-1)
    pref=np.c_[np.zeros(n),np.cumsum(cost,axis=1)]
    i,j=np.indices(d.shape);mid=(i+j)//2+1
    gap=pref[i,mid]-pref[i,i]+pref[j,j+1]-pref[j,mid]
    gap[i>=j]=np.inf
    v=np.full(n,np.inf);v[0]=0;prev=[]
    for _ in range(k-1):
        a=v[:,None]+gap;prev.append(a.argmin(0));v=a.min(0)
    ids=[n-1]
    for back in reversed(prev):ids.append(int(back[ids[-1]]))
    return ids[::-1]
def choose(x,weights,k=12):
    k=min(k,len(x));cand=np.linspace(0,len(x)-1,min(len(x),max(120,k))).round().astype(int)
    t=thumb(x[cand]);i,j=np.triu_indices(len(t),1)
    picks={'uniform':np.linspace(0,len(x)-1,k).round().astype(int).tolist()}
    for name,dist in zip(['raw','learned'],measure(t,i,j,weights)):
        d=np.zeros((len(t),len(t)));d[i,j]=d[j,i]=dist
        picks[name]=cand[compress(d,k)].tolist()
    assert all(len(set(ids))==k and ids==sorted(ids) and ids[0]==0 and ids[-1]==len(x)-1 for ids in picks.values())
    return picks
def retrieve(query,bank,weights):
    # query and bank contain 192 by 128 BGR frames, with no timestamp supplied.
    t=thumb(np.concatenate([query,bank]))
    a,b=np.indices((len(query),len(bank)))
    return [v.reshape(a.shape).argmin(1)for v in measure(t,a.ravel(),len(query)+b.ravel(),weights)]
def build(path,weights='encoder.npz',k=12):
    x,fps=decode(path)
    with np.load(weights)as w:picks=choose(x,dict(w),k)
    return dict(sha=digest(path),weights=digest(weights),fps=fps,n=len(x),picks=picks)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('video');p.add_argument('--k',type=int,default=12);p.add_argument('--out',default='memory.json')
    a=p.parse_args();Path(a.out).write_text(json.dumps(build(a.video,k=a.k),indent=1))

