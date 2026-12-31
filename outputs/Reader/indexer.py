"""Freeze a question-free visual index per new recording."""
from encoder import Encoder,torch,np,cv,sha
from pathlib import Path
import json,time,sys
out=Path('../../work/reader/index')
def extract(p,model):
    c=cv.VideoCapture(str(p));n=int(c.get(7));fps=c.get(5)
    idx=np.rint(np.linspace(0,n-1,128)).astype(int);x=[];ts=[]
    assert n>=128 and fps>0
    for i in range(n):
        assert c.grab()
        if i in idx:
            ok,y=c.retrieve();assert ok
            x.append(cv.resize(y,(192,128),interpolation=cv.INTER_AREA));ts.append(c.get(cv.CAP_PROP_POS_MSEC)/1000)
    c.release()
    t=np.array(ts);t-=t[0]
    trusted=np.all(np.diff(t)>0)and abs(t[-1]*fps/(n-1)-1)<.15
    if not trusted:t=idx/fps
    tok,_=model(np.stack(x))
    meta=dict(frame=idx.tolist(),seconds=t.tolist(),n=n,fps=fps,sha=sha(p),timing='pts'if trusted else'fps')
    np.savez(out/(p.stem+'.npz'),tokens=tok.astype('e'),meta=json.dumps(meta))
if __name__=='__main__':
    import subprocess
    if len(sys.argv)==1:
        out.mkdir(exist_ok=True,parents=True)
        jobs=[subprocess.Popen([sys.executable,'-u',__file__,str(j)])for j in range(2)]
        assert [j.wait()for j in jobs]==[0,0]
    else:
        torch.set_num_threads(3);model=Encoder()
        for i in range(int(sys.argv[1]),64,2):
            p=Path('videos/v%02d.mp4'%i)
            if (out/(p.stem+'.npz')).exists():continue
            while not p.is_file():time.sleep(4)
            start=time.time();extract(p,model);print(p.stem,round(time.time()-start,1),flush=True)

