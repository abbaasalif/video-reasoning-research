"""Cache frozen input features. No questions, answers, or task types are loaded."""
from pathlib import Path
from prepare import digest,utc
import os,sys,subprocess,json,time
from weights import root
def run(i,n):
    from encoder import Encoder,torch,np
    from chronicle import decode_video,index,loadnet,Affinity
    torch.set_num_threads(4)
    folder=root/'features';folder.mkdir(exist_ok=True)
    pre=json.loads(Path('inputs.json').read_text())
    for f,h in pre['code'].items():assert digest(f)==h
    enc=Encoder(objects=True);prior=loadnet('learned.pt');matcher=Affinity()
    for p in sorted(Path('videos').glob('*.mp4'))[i::n]:
        assert digest(p)==pre['clips'][p.stem]
        z=folder/(p.stem+'.npz');start=time.time()
        if z.exists() and np.load(z)['key'].item()==digest('inputs.json'):continue
        b,d=index(p,prior,matcher)
        x,ids,t,base,N,F,mode=decode_video(p)
        ix=np.searchsorted(ids,base)
        toks,det=enc(x[ix]);d['modes']={'previous':d['modes']['persistent']}
        meta=dict(record=d,picks=dict(uniform=b['picks']['uniform'],raw=b['picks']['raw'],previous=b['picks']['persistent']),det=[a.tolist()for a in det],info={k:b[k]for k in ('n','fps','duration','file','sha','timing')})
        np.savez(z,meta=json.dumps(meta,separators=(',',':')),x=x,t=t,idx=ix,tokens=toks.astype('e'),key=digest('inputs.json'))
        print(p.stem,round(time.time()-start,1),flush=True)
if __name__=='__main__':
    if len(sys.argv)==3:run(int(sys.argv[1]),int(sys.argv[2]))
    else:
        previous=set(json.loads(Path('boundary.json').read_text())['previous'].values())
        clips={p.stem:digest(p)for p in sorted(Path('videos').glob('*.mp4'))}
        assert len(set(clips.values()))==len(clips)==48 and not previous.intersection(clips.values())
        code={f:digest(f)for f in 'cache_features.py encoder.py weights.py chronicle.py tracker.py association.py affinity.npz traces.py learner.py harness.py learned.pt'.split()}
        if not Path('inputs.json').exists():Path('inputs.json').write_text(json.dumps(dict(utc=utc(),clips=clips,code=code),indent=1))
        print('Independent files',len(clips),flush=True)
        ps=[subprocess.Popen([sys.executable,'-u',__file__,str(i),'2'])for i in range(2)]
        assert [p.wait()for p in ps]==[0,0]
