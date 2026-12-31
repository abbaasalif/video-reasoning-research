"""Exploratory check for relative-time shortcuts. Never changes a route or answer."""
from learn import data,heads
from history import predictions,getnet,window,features,observable,normalize
import numpy as np,json,csv
from pathlib import Path

def edit(i):
    f=np.load(f'features/t{i:02d}.npz')['features']
    x=normalize(f.astype('f'))
    x=x[np.rint(np.linspace(0,len(x)-1,40)).astype(int)]
    rng=np.random.default_rng(917038+i)
    out=[]
    for _ in range(32):
        p=window(x,rng)
        out.append((features(p[int(rng.integers(2))]),observable(p)))
    return tuple(np.stack(q)for q in zip(*out))

def check_positions():
    _,y=data('p',range(48),64)
    v=y.mean(0);v[4]=-1
    fixed=int(v.argmax())
    print('training only fixed offset',fixed)
    net=getnet('simulation')
    rows=[]
    for group,indices in [('paired',range(48,64)),('edited',range(48))]:
        for i in indices:
            x,y=edit(i) if group=='edited' else data('p',[i],48)
            scores=predictions(x,net);scores[:,4]=-100.
            pos=scores.argmax(1)
            gain=y[np.arange(len(y)),pos].mean()
            perm=float(y[:,pos].mean())
            rows.append(dict(group=group,id=i,uniform=y[:,12].mean(),fixed_offset=fixed,fixed=y[:,fixed].mean(),physics=gain,position_replay=perm))
    with Path('positions.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    for group in ['paired','edited']:
        col=lambda k:np.array([r[k]for r in rows if r['group']==group])
        for key in ['uniform','fixed','position_replay','physics']:
            d=100*(col('physics')-col(key));lo,hi=np.percentile(np.random.default_rng(177).choice(d,(20000,len(d))).mean(1),[2.5,97.5])
            print(group,key,round(col(key).mean()*100,3),round(d.mean(),3),round(lo,3),round(hi,3))
if __name__=='__main__':check_positions()
