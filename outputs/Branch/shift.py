"""Post-hoc transfer tests. No path from these measures back into selection."""
import numpy as np,csv,json
from pathlib import Path
from history import *
from learn import evaluate
from vision import grid,jpeg
def write(f,rows):
    with Path(f+'.csv').open('w',encoding='utf-8-sig',newline='') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def profiles(x):
    z=normalize(x.astype('f'))
    ids=np.rint(np.linspace(0,len(z)-1,40)).astype(int);z=z[ids]
    a=metric(z[1:],z[:-1]);b=maps(z)
    return dict(step=float(a.mean()),p90=float(np.percentile(a,90)),spread=float(b.mean()),endpoint=float(b[:,0,-1].mean()),spatial=float(a.max(1).mean()-a.mean())),normalize(z[:,6].mean(0))
def auc(x,y):
    return float((np.greater.outer(x,y)+.5*np.equal.outer(x,y)).mean())
def separate(a,b):
    # Train centroids on 42+42 clips per fold, evaluate on the held out 6+6.
    scores=[]
    for f in range(8):
        test=np.arange(48)%8==f
        a0=a[~test];b0=b[~test]
        sd=np.r_[a0,b0].std(0).clip(min=1e-5)
        def score(x):
            return (((x-b0.mean(0))/sd)**2-((x-a0.mean(0))/sd)**2).mean(1)
        scores.append(auc(score(a[test]),score(b[test])))
    return dict(mean=float(np.mean(scores)),folds=scores)
def transfer():
    results={};rows=[];diagnostics=[];matrix={};appear={}
    for src in ['p','s','r','t']:
        A=[];B=[]
        for i in range(48):
            path=Path('features',f'{src}{i:02d}.npz')
            if src=='t' and not path.exists():
                with np.load('../../work/branch/index/v%02d.npz'%i)as z:
                    np.savez(path,features=compact(z['tokens']).astype('e'),source=json.loads(z['meta'].item())['sha'])
            x=normalize(np.load(path)['features'].astype('f'))
            if x.ndim==4:x=x[i%2]
            d,z=profiles(x);A.append(list(d.values()));B.append(z)
            rows.append(dict(source=src,id=i,**d))
            # Common edit test, same 40 normalized times, fresh independent seed.
            x=x[np.rint(np.linspace(0,len(x)-1,40)).astype(int)]
            rng=np.random.default_rng(917038+i)
            ex=[]
            for j in range(32):
                pair=window(x,rng)
                ex.append((features(pair[int(rng.integers(2))]),observable(pair)))
            diagnostics.append(dict(source=src,id=i,**evaluate(*[np.stack(q)for q in zip(*ex)])))
        matrix[src]=np.array(A);appear[src]=np.stack(B)
        results[src]=dict(descriptors=dict(zip(d,map(float,matrix[src].mean(0)))),proxy={k:float(np.mean([r[k]for r in diagnostics if r['source']==src]))for k in list(diagnostics[-1])[2:]})
        print(src,results[src]['descriptors']['step'],flush=True)
    for src in 'psr':
        results[src]['motion_auc']=separate(matrix[src],matrix['t'])
        results[src]['appearance_auc']=separate(appear[src],appear['t'])
    prototype=normalize(appear['p'].mean(0))
    for r in rows:r['distance']=float(1-appear[r['source']][r['id']]@prototype)
    write('domains',rows);write('edit_transfer',diagnostics)
    Path('shift.json').write_text(json.dumps(results,indent=1))
    for i in [1,60]:
        x=np.load(f'pairs/p{i:02d}.npz')['rgb']
        Path('pair%d.jpg'%i).write_bytes(jpeg(grid([('World %s    %d'%('AB'[h],j),x[h,j,:,:,::-1])for h in (0,1)for j in (0,14,20,24,39)],5,194,132)))
if __name__=='__main__':transfer()
