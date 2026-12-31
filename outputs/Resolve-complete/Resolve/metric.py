"""Monotone point affinity. A perfect match has zero cost at any time step."""
import numpy as np
def features(p,v,new,last,proto,d,sec):
    delta=new-p
    r=np.maximum(.001,np.asarray(sec))
    norm=lambda x:np.linalg.norm(x,axis=-1)
    predict=delta-v*np.minimum(r,.35)[...,None]
    den=7+24*np.minimum(r,1.8)
    x=[norm(delta)/den,norm(predict)/den]
    for prev in (last,proto):
        x.append(np.abs(prev[...,384:]-d[...,384:]).mean(-1)*6)
        x.append((1-(prev[...,:384]*d[...,:384]).sum(-1))*3)
    return np.stack(x,-1).clip(0,4).astype('f')
def metric(mode):
    z=np.load('matcher.npz');return z['motion' if mode=='motion'else 'dino']

