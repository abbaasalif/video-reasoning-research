"""Visual value functions. No question text, class labels or simulator state."""
import numpy as np
from math import erf
def ndtr(x):
    a=np.asarray(x,dtype=float)
    return (1+np.array([erf(t/np.sqrt(2))for t in a.ravel()]).reshape(a.shape))/2
def normalize(a):return a/np.linalg.norm(a,axis=-1,keepdims=True).clip(1e-7)
def metric(x,y):
    # Cosine distances between corresponding spatial cells and their pooled view.
    return .5*((x-y)**2).sum(-1)
def maps(x):
    n=len(x);g=x.transpose(1,0,2)
    d=np.clip(1-g@g.transpose(0,2,1),0.,2.)
    return d
def features(x):
    # Sixteen candidate observations in one stratum, with index 4 already retained.
    f=[];idx=np.arange(16)
    for d in maps(x):
        scale=max(.008,float(d.mean()))
        row=np.sort(d,axis=1)
        f.extend([d[:,4],d[:,0],d[:,-1],d.mean(1),d.max(1),row[:,3],row[:,8],row[:,12],d[:,4]/scale,d.mean(1)/scale])
        for h in (1,3):
            pre=np.maximum(idx-h,0);post=np.minimum(idx+h,15)
            f.extend([d[idx,pre],d[idx,post],d[pre,post]])
    raw=np.stack(f,1).reshape(16,7,-1)
    return np.column_stack([raw[:,-1],raw[:,:6].mean(1),raw[:,:6].max(1),idx/15,(idx-4)**2/121]).astype('f')
def observable(pair):
    # Bayes accuracy for two equiprobable alternatives observed through isotropic noise.
    # Cell vectors are scaled by 1/sqrt(7), so concatenated embeddings have unit norm.
    d=metric(*pair).mean(-1)
    # Gain over the already exposed frame under independent noisy observations.
    return (ndtr(np.sqrt(2*(d+d[4]))/.36)-ndtr(np.sqrt(2*d[4])/.36)).astype('f')
def window(x,rng):
    # Generate two competing histories from one sequence. First and last frames match.
    n=len(x);span=rng.integers(16,n+1);lo=rng.integers(0,n-span+1)
    t=np.linspace(0,1,16);base=np.rint(t*(span-1)).astype(int)
    kind=int(rng.integers(4))
    left=int(rng.integers(1,8));right=int(rng.integers(max(left+4,9),16))
    alt=base.copy();rngdir=rng.choice([-1,1])
    if kind==0:alt[left:right]=alt[left:right][::-1]
    if kind==1:alt[left:right]=base[left-1]if rngdir<0 else base[right]
    if kind==2:
        alt=np.rint((t+rngdir*rng.uniform(.12,.30)*np.sin(np.pi*t))*(span-1)).astype(int)
    if kind==3:
        alt[left:right]=np.roll(alt[left:right],(right-left)//2)
    return x[lo+np.stack([base,alt])]
def predictions(f,net):
    z=((f-net['mean'])/net['std']).clip(-5,5)
    return ((np.maximum(0,z@net['w']+net['b'])@net['v'])+net['c'])[...,0]
def getnet(name):return dict(np.load('head_'+name+'.npz'))
def rank(x,nets):
    x=normalize(x.astype('f'))
    f=features(x)
    s={name:predictions(f,net)for name,net in nets.items()}
    s.update(novelty=maps(x)[:,:,4].mean(0),uniform=-abs(np.arange(16)-12).astype('f'))
    for v in s.values():v[4]=-100.
    return s
def compact(tok):
    x=tok.astype('f')
    a=np.stack([a.mean((1,2))for row in np.array_split(x,2,axis=1)for a in np.array_split(row,3,axis=2)],1)
    return normalize(np.concatenate([a,x.mean((1,2))[:,None,:]],axis=1))
