"""Paired estimates and intervals. The sampling unit is a complete recording, never a single choice."""
from collections import defaultdict,Counter
from functools import lru_cache
import math
import numpy as np
SEED=36911
@lru_cache(maxsize=5)
def draws(n):
    return np.random.default_rng(SEED).integers(n,size=(20000,n),dtype=np.int32)
def interval(values):
    a=np.asarray(values,dtype=np.float64);assert a.ndim==1 and len(a)>0 and np.isfinite(a).all()
    # Sampling counts are shared for paired comparisons at the same n.
    cases=np.unique(a)
    if len(cases)==1:return [float(cases[0])]*2
    means=a[draws(len(a))].mean(axis=1)
    return [float(v)for v in np.percentile(means,[2.5,97.5])]
def exact(fixed,lost):
    n=fixed+lost
    return min(1.0,2*sum(math.comb(n,i) for i in range(min(fixed,lost)+1))/2**n)
def holm(raw):
    n=len(raw);order=sorted(range(n),key=raw.__getitem__);adjusted=[0.0]*n;last=0
    for j,i in enumerate(order):
        last=max(last,min(1.0,(n-j)*raw[i]));adjusted[i]=last
    return adjusted
def groups(rows,*fields):
    d=defaultdict(list)
    for r in rows:d[tuple(r[k]for k in fields)].append(r)
    return d
def paired(base,alt,field='strict'):
    a={r['id']:int(r[field])for r in base};b={r['id']:int(r[field])for r in alt}
    assert a.keys()==b.keys()and len(a)==len(base)==len(alt)
    delta=[b[k]-a[k]for k in sorted(a)]
    assert all(x in (-1,0,1) for x in delta)
    fixed=delta.count(1);lost=delta.count(-1)
    lo,hi=interval(np.array(delta)*100)
    return dict(n=len(a),before=sum(a.values()),after=sum(b.values()),fixed=fixed,lost=lost,
                neither=len(a)-sum(a.values())-fixed,both=sum(a.values())-lost,
                delta_pp=round(sum(delta)*100/len(a),6),low_pp=round(lo,6),high_pp=round(hi,6),
                p=exact(fixed,lost))
