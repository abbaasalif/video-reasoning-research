"""Paired video-level inference for E37. No assumptions of independent prompt answers."""
import numpy as np
from collections import Counter,defaultdict
import math
SEED=370617
REPS=20000
CONTRASTS=dict(A='row',B='letter',C='given_id',D='recipe',E='program')
def interval(counts,indices):
    a=np.asarray(counts,dtype=np.float64)
    return [float(k) for k in np.percentile(a[indices].mean(1),[2.5,97.5])]
def flips(vector):
    # The score for a recording is an integer number of successes at a fixed denominator.
    # Sign flipping the nonzero paired differences gives an exact distribution via convolution.
    vals=[abs(int(x))for x in vector if x]
    cutoff=abs(sum(map(int,vector)))
    if not cutoff:return 1.
    c={0:1}
    for v in vals:
        nxt=defaultdict(int)
        for j,w in c.items():nxt[j-v]+=w;nxt[j+v]+=w
        c=nxt
    assert sum(c.values())==1<<len(vals)
    return sum(w for j,w in c.items()if abs(j)>=cutoff)/(1<<len(vals))
def holm(rows):
    m=len(rows);v=0.
    for j,r in enumerate(sorted(rows,key=lambda q:q['p'])):
        v=max(v,min(1.,(m-j)*r['p']));r['holm']=v
    for r in rows:
        r['passes_rule']=int(abs(r['delta_pp'])>=5 and (r['lo']>0 or r['hi']<0) and r['holm']<.05)
def strata(items):
    rng=np.random.default_rng(SEED)
    blocks=defaultdict(list)
    for j,(_,cell) in enumerate(items):blocks[cell].append(j)
    return np.hstack([rng.choice(np.asarray(blocks[cell]),size=(REPS,len(blocks[cell])),replace=True)for cell in sorted(blocks)])
def compare(pairs,a,b,indices):
    by=defaultdict(list)
    for r in pairs:
        by[r['id']].append((int(r['ok_'+a]),int(r['ok_'+b])))
    ordered=sorted(by)
    res=np.array([by[k]for k in ordered],dtype=np.int64)
    u,v=res[:,:,0],res[:,:,1];n=int(u.size);d=v-u;obs=d.sum(1)
    assert len(ordered)==indices.shape[1] and u.shape==v.shape
    l,h=interval(100*obs/u.shape[1],indices)
    return dict(base=a,alternative=b,recordings=len(ordered),pairs=n,before=int(u.sum()),after=int(v.sum()),
                fixed=int((d==1).sum()),lost=int((d==-1).sum()),both=int(((u==1)&(v==1)).sum()),neither=int(((u==0)&(v==0)).sum()),
                videos_up=int((obs>0).sum()),videos_down=int((obs<0).sum()),videos_same=int((obs==0).sum()),
                delta_pp=100*int(obs.sum())/n,lo=l,hi=h,p=flips(obs))
def estimate(rows,variant):
    one=sorted(set((r['id'],r['cell'])for r in rows))
    assert len(one)==len({r['id']for r in rows})
    indices=strata(one)
    base=[]
    for label,b in CONTRASTS.items():
        base.append(dict(test=label,analysis=variant,**compare(rows,'id',b,indices)))
    holm(base)
    return base
def tests():
    import itertools
    for vec in [[1,2,3,-4,6,0],[0,0],[-2,1,1],[-2]*6,[1,-2,1,1,1,1],[-1,-1,-1]]:
        prob=sum(abs(sum(x*y for x,y in zip(vec,g)))>=abs(sum(vec))for g in itertools.product([-1,1],repeat=len(vec)))/(2**len(vec))
        assert flips(vec)==prob
    rows=[dict(p=p,delta_pp=6,lo=1,hi=10)for p in [.2,.001,.008,.007,.01]]
    holm(rows);assert all(math.isclose(r['holm'],p)for r,p in zip(rows,[.2,.005,.028,.028,.028]))
    print('Exact flips and Holm checks passed')
if __name__=='__main__':tests()
