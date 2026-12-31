"""Image-only training data. Deliberately independent from annotation and QA code."""
from encoder import *
import time
seed=8047
types=['static','pan','zoom_roll','handheld']
def read(path):
    c=cv.VideoCapture(str(path));xs=[]
    while True:
        ok,x=c.read()
        if not ok:break
        xs.append(cv.resize(x,(192,128),interpolation=cv.INTER_AREA))
    c.release();assert len(xs)==80
    return np.stack(xs)
def warp(xs,i):
    rng=np.random.default_rng(seed+i);a,b=rng.uniform(-1,1,2)
    out=[];ms=[]
    for j,x in enumerate(xs):
        t=j/25.;s=np.sin(2*t);c=np.cos(t*1.5)
        z,rot,dx,dy=[(1,0,0,0),(1.1,0,18*s,10*c),(1.1+.14*s,8*c*a,6*c,4*s),(1.14+.07*c,6*s*b+rng.normal(),15*s+rng.normal(0,2),9*c+rng.normal(0,1.5))][i%4]
        m=cv.getRotationMatrix2D((96,64),float(rot),float(z));m[:,2]+=[dx,dy]
        out.append(cv.warpAffine(x,m,(192,128),borderMode=cv.BORDER_REFLECT));ms.append(m)
    return np.stack(out),np.array(ms,'f')
if __name__=='__main__':
    net=Encoder();folder=root/'pretrain';folder.mkdir(exist_ok=True)
    for i,p in enumerate(sorted(Path('train').glob('*.mp4'))):
        dest=folder/(p.stem+'.npz');start=time.time()
        key=sha(p)+sha('pretrain.py')+sha('encoder.py')
        if dest.exists() and np.load(dest)['key'].item()==key:continue
        x,m=warp(read(p),i);tokens,_=net(x)
        np.savez(dest,key=key,t=tokens.astype('e'),x=x,m=m)
        print(p.stem,types[i%4],round(time.time()-start,2),flush=True)

