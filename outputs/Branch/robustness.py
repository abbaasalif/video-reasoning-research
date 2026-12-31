"""Post-hoc sensitivity only. Fit in a temporary directory. Never replace frozen weights."""
import os,tempfile,hashlib
import learn as L
from history import *
from pathlib import Path
import csv,json
def run():
    L.torch.set_num_threads(2)
    root=Path.cwd()
    original=L.seed
    test=[L.data('p',[i],48)for i in range(48,64)]
    # For a fixed history, absolute separation at the anchor and each time suffices.
    # Mirror cases() to recover the unscaled distances, independent of observer sigma.
    def gaps(i):
        rng=np.random.default_rng(original+i)
        x=normalize(np.load(Path('features',f'p{i:02d}.npz'))['features'].astype('f'))
        for _ in range(48):
            order=np.rint(np.linspace(0,39,16)+rng.uniform(-1,1,16)).astype(int).clip(0,39)
            order[0]=0;order[-1]=39;pair=x[:,order]
            if rng.random()<.5:pair=pair[:,::-1]
            if rng.random()<.65:pair=pair[:,:,np.r_[rng.choice(6,6,replace=True),6]]
            rng.integers(2)
            yield np.sqrt(2*metric(*pair).mean(-1))
    d=np.stack([np.stack(list(gaps(i)))for i in range(48,64)])
    t=np.stack([q[0]for q in test])
    calc=lambda sigma:ndtr(np.hypot(d,d[:,:,4:5])/(2*sigma))-ndtr(d[:,:,4:5]/(2*sigma))
    assert np.allclose(calc(.18),np.stack([q[1]for q in test]),atol=5e-7)
    targets={s:calc(s)for s in [.09,.18,.36]}
    ref={k:getnet(k)for k in ['simulation','shuffle']}
    def check(nets,seed,kind):
        scores={k:predictions(t,n)for k,n in nets.items()}
        scores['novelty']=(t[:,:,:,16]*6+t[:,:,:,0])/7
        scores['uniform']=np.broadcast_to(-abs(np.arange(16)-12.),d.shape).copy()
        for s in scores.values():s[:,:,4]=-100
        for noise,y in targets.items():
            vals={k:100*np.take_along_axis(y,s.argmax(2)[:,:,None],2).mean((1,2))for k,s in scores.items()}
            yield dict(seed=seed,kind=kind,sigma=noise,**{k:round(float(p.mean()),5)for k,p in vals.items()},wins_uniform=int((vals['simulation']>vals['uniform']).sum()),wins_shuffle=int((vals['simulation']>vals['shuffle']).sum()))
    rows=list(check(ref,original,'frozen'))
    assert abs(rows[1]['simulation']-100*json.loads(Path('training.json').read_bytes())['all']['simulation'])<1e-4
    # Different augmentations, initialization and minibatches. Same 16 test worlds and test draws.
    for seed in range(original+1,original+6):
        L.seed=seed
        x,y=L.data('p',range(48),64)
        with tempfile.TemporaryDirectory() as temp:
            os.chdir(temp)
            try:
                for k in ref:L.fit(x,y,k)
                nets={k:getnet(k)for k in ref}
            finally:os.chdir(root)
        rows.extend(check(nets,seed,'sensitivity'))
        print(seed,rows[-2],flush=True)
    L.seed=original
    with Path('robustness.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':run()
