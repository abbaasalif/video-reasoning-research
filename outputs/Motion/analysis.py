"""Deterministic paired comparisons. Recording IDs are the resampling units."""
from collections import defaultdict,Counter
from functools import lru_cache
import numpy as np
SEED=52891
@lru_cache(maxsize=16)
def sample(n):
    return np.random.default_rng(SEED).integers(0,n,(20000,n),dtype=np.int32)
def signflip(changes):
    # Exact distribution of the signed sum under exchangeability within recordings.
    hist=Counter({0:1})
    for change in changes:
        if not change:continue
        new=Counter()
        for value,num in hist.items():
            new[value+int(change)]+=num;new[value-int(change)]+=num
        hist=new
    obs=abs(sum(int(v)for v in changes))
    return sum(v for k,v in hist.items()if abs(k)>=obs)/sum(hist.values())
def contrast(scope,unit,rows,left,right,metric=''):
    # Always compare the same set of rows. Denominators are equal by design for fixed scopes.
    p=defaultdict(list);fix=loss=base=end=0
    for row in rows:
        a=int(row[left+metric]);b=int(row[right+metric])
        assert a in (0,1) and b in (0,1)
        p[row['video']].append(b-a)
        fix+=int(b>a);loss+=int(a>b);base+=a;end+=b
    assert len({len(g)for g in p.values()})==1 and len(rows)>0
    seqs=sorted(p);delta=np.array([sum(p[k])for k in seqs])
    n=len(rows);g=len(seqs)
    dist=100*delta[sample(g)].sum(axis=1)/n
    low,high=np.percentile(dist,[2.5,97.5])
    return dict(scope=scope,unit=unit,baseline=left,comparison=right,recordings=g,n=n,
                before=base,after=end,fixed=fix,lost=loss,net=end-base,
                delta_pp=round((end-base)*100/n,4),low_pp=round(float(low),4),high_pp=round(float(high),4),
                p_signflip=float('%.9g'%signflip(delta)),videos_better=int((delta>0).sum()),videos_worse=int((delta<0).sum()),
                videos_tied=int((delta==0).sum()))
def group(rows,*columns):
    result=defaultdict(list)
    for r in rows:result[tuple(r[c]for c in columns)].append(r)
    return result
def tests(panel,rows):
    yield panel,rows
    for axis in ('x','y'):
        same=[r for r in rows if r['axis']==axis]
        if not same:continue
        yield panel+' '+axis,same
        if 'form'in rows[0]:
            for form in ('direction','endpoint'):
                yield panel+' '+axis+' '+form,[r for r in same if r['form']==form]
    if 'form'in rows[0]:
        for form in ('direction','endpoint'):
            yield panel+' '+form,[r for r in rows if r['form']==form]
