"""Time-conditioned association from appearance, stabilized position and elapsed seconds."""
from pathlib import Path
import numpy as np,cv2 as cv
cv.setNumThreads(1)
S=np.float32([192,128])
def appearance(frame,boxes):
    # Spatial 4x4 mean color representation and whole-region statistics.
    out=[]
    for x,y,w,h in boxes:
        a=cv.getRectSubPix(frame,(max(4,int(w)),max(4,int(h))),(float(x),float(y)))
        q=cv.resize(a,(4,4),interpolation=cv.INTER_AREA).astype('f')/255.
        out.append(q.reshape(-1))
    return np.array(out,dtype='f').reshape(-1,48)
def pair_features(past,velocity,positions,latest,prototype,candidate,dt,age):
    # Inputs broadcast over rows and columns of possible assignments.
    dt=np.maximum(np.asarray(dt,'f'),.001)
    delta=(positions-past)/S
    v=velocity/S
    dist=lambda x:np.linalg.norm(x,axis=-1)
    now=dist(delta)
    residual=dist(delta-v*dt[...,None])
    vals=[np.log1p(10*dt),np.log1p(5*np.asarray(age)),now,residual,dist(v),now/(dt+.08),residual/(dt+.08)]
    for a in (latest,prototype):
        b=a.reshape(*a.shape[:-1],16,3);c=candidate.reshape(*candidate.shape[:-1],16,3)
        vals += [np.abs(a-candidate).mean(-1),dist(b.mean(-2)-c.mean(-2)),dist(b.std(-2)-c.std(-2)),np.abs((b-b.mean(-2,keepdims=True))-(c-c.mean(-2,keepdims=True))).mean((-2,-1))]
    return np.stack(np.broadcast_arrays(*vals),-1).astype('f')
class Affinity:
    def __init__(self,weights='affinity.npz'):
        self.w=dict(np.load(weights))
    def __call__(self,x):
        z=np.clip((x-self.w['mean'])/self.w['sd'],-6,6)
        for i in range(3):
            z=z@self.w['a%d'%i]+self.w['b%d'%i]
            if i<2:z=np.maximum(0,z)
        return z[...,0]
def transform(p,m):return p@m[:,:2].T+m[:,2]
def camera(a,b):
    pts=cv.goodFeaturesToTrack(a,180,.01,6)
    if pts is None or len(pts)<10:return np.eye(2,3,dtype='f')
    q,ok,e=cv.calcOpticalFlowPyrLK(a,b,pts,None,winSize=(19,19),maxLevel=3)
    use=(ok[:,0]>0)&(e[:,0]<22)
    if use.sum()>=8:
        M,keep=cv.estimateAffinePartial2D(pts[use],q[use],method=cv.RANSAC,ransacReprojThreshold=2.3)
        if M is not None and keep.sum()>=max(7,.35*use.sum()) and .78<np.linalg.det(M[:,:2])<1.3 and np.linalg.norm(M[:,2])<55:return M.astype('f')
    return np.eye(2,3,dtype='f')
