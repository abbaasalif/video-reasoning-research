"""One sequential video decode per source. Frozen selectors identical to the previous experiment."""
from encoder import Encoder,torch,np,cv,sha
from history import compact,rank,getnet
from temporal import restore,encode,scores
from vision import grid,jpeg
from pathlib import Path
import json,sys,time,hashlib
torch.set_num_threads(2)
def extract(v):
    path=Path('videos',v+'.mp4')
    c=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2]) if hasattr(cv,'CAP_PROP_N_THREADS') else cv.VideoCapture(str(path))
    n=int(c.get(7));fps=c.get(5);assert n>=128 and fps>0
    frames=np.rint(np.linspace(0,n-1,128)).astype(int).tolist()
    ts=[];thumb=[];im=[]
    for i in range(n):
        assert c.grab()
        if i in frames:
            ok,y=c.retrieve();assert ok
            thumb.append(cv.resize(y,(192,128),interpolation=cv.INTER_AREA));ts.append(c.get(cv.CAP_PROP_POS_MSEC)/1000)
            h,w=y.shape[:2];k=min(1,470/max(h,w))
            im.append(cv.resize(y,None,fx=k,fy=k,interpolation=cv.INTER_AREA))
    c.release()
    t=np.asarray(ts);t-=t[0]
    trusted=np.all(np.diff(t)>0)and abs(t[-1]*fps/(n-1)-1)<.15
    seconds=t.tolist() if trusted else (np.array(frames)/fps).tolist()
    tiles=[('F%d  %.2fs'%(f,s),y)for f,s,y in zip(frames,seconds,im)]
    rec=dict(n=n,frame=frames,seconds=seconds,fps=fps,sha=sha(path),routes={})
    tok=compact(enc(np.stack(thumb))[0].astype('e'))
    a=scores(encode(tok,models)['adapter'])
    sim=np.stack([rank(tok[i:i+16],nets)['simulation'] for i in range(0,128,16)])
    anchors=list(range(4,128,16))
    routes=dict(uniform=list(range(4,128,8)))
    for name,z in [('simulation',sim),('adapter',a)]:routes[name]=sorted(anchors+[16*i+int(r.argmax())for i,r in enumerate(z)])
    for name,ids in routes.items():
        assert len(set(ids))==16 and set(anchors)<=set(ids)
        hs=[]
        for i in (0,8):
            b=jpeg(grid([tiles[j] for j in ids[i:i+8]],4,208,126));h=hashlib.sha256(b).hexdigest()
            Path('cache',h+'.jpg').write_bytes(b);hs.append(h)
        rec['routes'][name]=dict(hashes=hs,idx=ids,frames=[frames[i]for i in ids],seconds=[seconds[i]for i in ids])
    out=Path('records',v+'.json');out.with_suffix('.tmp').write_text(json.dumps(rec));out.with_suffix('.tmp').replace(out)
if __name__=='__main__':
    enc=Encoder();nets=dict(simulation=getnet('simulation'));models=dict(adapter=restore('adapter'))
    for d in ['cache','records']:Path(d).mkdir(exist_ok=True)
    for i in range(int(sys.argv[1]),64,2):
        v='v%02d'%i
        if Path('records',v+'.json').is_file():continue
        start=time.time()
        while not Path('videos',v+'.mp4').exists():
            time.sleep(2);assert time.time()-start<600
        extract(v);print(v,round(time.time()-start,1),flush=True)
