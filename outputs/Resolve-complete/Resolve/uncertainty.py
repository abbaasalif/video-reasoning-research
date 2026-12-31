"""Estimate the value of another observation given a visual index and returned frames."""
from retrieval import np,stats,score
def features(d,ts,ids,mem,lo,hi):
    base=stats(d,ts,ids,mem,lo,hi)
    pool=np.arange(lo,hi+1)
    scale=max(.012,float(d[np.ix_(pool,pool)].mean()))
    left=np.array([mem[mem<i].max()for i in ids])
    right=np.array([mem[mem>i].min()for i in ids])
    a,b,c=d[ids,left],d[ids,right],d[left,right]
    rel=(ts[ids]-ts[left])/(ts[right]-ts[left])
    frac=(ts[ids]-ts[lo])/(ts[hi]-ts[lo])
    loc=[frac,frac*(1-frac),rel,rel*(1-rel),(ts[right]-ts[left])/(ts[hi]-ts[lo]),a/scale,b/scale,c/scale,np.minimum(a,b)/scale,(a+b-c)/scale]
    for frac in [.055,.14,.26]:
        w=max(1,round(frac*(hi-lo)))
        x=np.maximum(lo,ids-w);y=np.minimum(hi,ids+w)
        loc.extend([d[x,y]/scale,(d[x,ids]+d[ids,y])/scale])
    loc.extend([base[:,i]/scale for i in [0,1,5,6,7,8,10]])
    return np.column_stack([base]+loc).astype('f')
def resolve(d,ts,ids,mem,lo,hi,net,n=4):
    left=list(ids);selected=[];trace=[]
    for _ in range(n):
        u=np.asarray(left)
        v=score(features(d,ts,u,np.array(list(mem)+selected),lo,hi),net)
        j=int(v.argmax())
        trace.append(dict(index=int(u[j]),estimated_bits=round(float(v[j]),6)))
        selected.append(int(left.pop(j)))
    return sorted(selected),trace
