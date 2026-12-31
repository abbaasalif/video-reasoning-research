"""Greedy retrieval from a model-selected temporal range. No text parser or task rules."""
import numpy as np
def normalize(x):return x/np.maximum(1e-7,np.linalg.norm(x,axis=-1,keepdims=True))
def distance(tokens,rect=None):
    # Arbitrary fractional region or full frame. Pool four ordered subregions and the center.
    l,t,r,b=(0.,0.,1.,1.)if rect is None else rect
    z=np.asarray(tokens,'f')
    u,v=max(1,int(round(r*15))),max(1,int(round(b*10)))
    x,y=min(u-2,int(l*15)),min(v-2,int(t*10))
    z=z[:,y:v,x:u];a,c=z.shape[1]//2,z.shape[2]//2
    feat=normalize(np.stack([q.mean((1,2))for q in (z,z[:,:a,:c],z[:,a:,:c],z[:,:a,c:],z[:,a:,c:])],1))
    f=feat.reshape(len(feat),-1)
    return np.clip(1-f@f.T/5,0,2)
def stats(d,ts,idx,mem,lo,hi):
    a=np.arange(lo,hi+1);ts=(ts-ts[lo])/max(.001,ts[hi]-ts[lo])
    dm=d[np.ix_(idx,mem)];dt=np.abs(ts[idx,None]-ts[mem][None,:])
    near=dt.argmin(1)
    q=np.arange(len(idx))
    pre=np.maximum(0,idx-1);post=np.minimum(len(d)-1,idx+1)
    local=np.sort(d[np.ix_(idx,a)],1)
    vals=[dm.min(1),dm[q,near],dm.mean(1),dt.min(1),dt[q,dm.argmin(1)],d[idx,pre],d[idx,post],d[pre,post],local.mean(1),local[:,len(a)//3],local[:,len(a)//2],local[:,:max(2,len(a)//6)].mean(1)]
    return np.stack(vals,1).astype('f')
def readnet():
    with np.load('selector.npz')as z:return dict(z)
def score(x,net):
    x=np.clip((x-net['mean'])/net['std'],-6,6)
    return (np.maximum(0,x@net['w']+net['b'])@net['v']+net['a']).ravel()
def rank(d,ts,ids,mem,lo,hi,net,n=4):
    left=list(ids);selected=[];trace=[]
    for _ in range(n):
        u=np.asarray(left)
        vals=score(stats(d,ts,u,np.asarray(list(mem)+selected),lo,hi),net)
        j=int(vals.argmax())
        trace.append(dict(index=int(u[j]),utility=round(float(vals[j]),6)))
        selected.append(int(left.pop(j)))
    return sorted(selected),trace

