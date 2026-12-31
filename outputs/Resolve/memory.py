"""Video-only memory. No question, benchmark identifier, task tag or key."""
from weights import sha
from encoder import Encoder,cv,torch,np
from links import link,stream
from pathlib import Path
import json,sys,time
scratch=Path('../../work/resolve')
def encode(p,net):
    c=cv.VideoCapture(str(p));fps=float(c.get(5));n=int(c.get(7));assert n>=148 and fps>0
    ids=np.rint(np.linspace(0,n-1,148)).astype(int)
    frames=[];seconds=[];view=set(ids)
    for i in range(n):
        assert c.grab()
        if i in view:
            ok,x=c.retrieve();assert ok
            frames.append(cv.resize(x,(192,128),interpolation=cv.INTER_AREA));seconds.append(c.get(cv.CAP_PROP_POS_MSEC)/1000)
    c.release()
    t=np.array(seconds);t-=t[0]
    valid=np.all(np.diff(t)>0)and abs(t[-1]*fps/(n-1)-1)<.15
    if not valid:t=ids/fps
    x=np.stack(frames);z,boxes=net(x)
    state=link(stream(x,z,boxes),ids,t,'dino')
    return dict(n=n,fps=fps,timing='pts'if valid else'fps',sha=sha(p),**state),z.astype('e')
def prep(i,n):
    torch.set_num_threads(4)
    dest=scratch/'encoded';dest.mkdir(exist_ok=True,parents=True)
    net=Encoder(True)
    key=''.join(sha(f) for f in 'memory.py weights.py encoder.py links.py matcher.npz tracker.py metric.py association.py'.split())
    for p in sorted(Path('videos').glob('*.mp4'))[i::n]:
        out=dest/(p.stem+'.npz')
        if out.exists() and np.load(out)['key'].item()==key+sha(p):continue
        start=time.time();state,tokens=encode(p,net)
        np.savez(out,meta=json.dumps(state),tokens=tokens,key=key+sha(p))
        print(p.stem,round(time.time()-start,1),flush=True)
if __name__=='__main__':
    import subprocess
    if len(sys.argv)==3:prep(*map(int,sys.argv[1:]))
    else:
        paths=sorted(Path('videos').glob('*.mp4'))
        old=set(json.loads(Path('boundary.json').read_text())['earlier'].values())
        unique=set(map(sha,paths))
        assert len(paths)==len(unique)==32 and not unique&old
        jobs=[subprocess.Popen([sys.executable,'-u',__file__,str(i),'2'])for i in range(2)]
        assert [j.wait()for j in jobs]==[0,0]

