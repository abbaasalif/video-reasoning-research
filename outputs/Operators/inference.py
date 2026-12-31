"""E38 inferential plan. Each unit is a recording. Do not flip labels per question."""
import numpy as np
from collections import defaultdict,Counter
from itertools import product
from math import isclose
from panel import read,table,load,write
SEED=380633
BOOT=20000
CONTRASTS=[('letters','separate','joint'),('quantity_first','plain','q_first'),('comparison_first','plain','o_first')]
SCOPES=('all','start')
MAIN=('short','alternate')
MEASURES=('exact','answer_ok')
def sign_flips(diff):
    # Exact two-sided reference distribution. Signed sums on an integer lattice.
    limit=abs(sum(int(x)for x in diff))
    if limit==0:return 1.
    nums=[abs(int(x))for x in diff if x]
    hist={0:1}
    for k in nums:
        nxt=defaultdict(int)
        for i,n in hist.items():
            nxt[i-k]+=n;nxt[i+k]+=n
        hist=nxt
    den=2**len(nums)
    assert sum(hist.values())==den
    return sum(n for x,n in hist.items()if abs(x)>=limit)/den
def correct(rows):
    high=0.
    for i,d in enumerate(sorted(rows,key=lambda r:r['p'])):
        high=max(high,min(1.,d['p']*(len(rows)-i)))
        d.update(holm=high,material=int(abs(d['delta_pp'])>=5 and (d['lo']>0 or d['hi']<0)and high<.05))
def blocks(items):
    strata=defaultdict(list)
    for i,(k,cell)in enumerate(items):strata[cell].append(i)
    rng=np.random.default_rng(SEED)
    return np.column_stack([rng.choice(strata[cell],size=(BOOT,len(strata[cell])))for cell in sorted(strata)])
def match_table(rows,mode='ordinary'):
    wide={}
    for r in rows:
        if r['wording']not in MAIN:continue
        key=(r['id'],r['play'],r['wording'],r['field'],r['book'])
        group=wide.setdefault(key,{})
        assert r['method']not in group
        group[r['method']]=r
    return wide
def pairs_for(wide,base,treatment,only='all',match=None):
    for k,items in wide.items():
        if base not in items or (only!='all' and k[3]!=only):continue
        if match=='A'and k[-1]!='A' or match=='B'and k[-1]!='B':continue
        a=items[base]
        if treatment=='combined':b=wide[k[:-1]+('AB',)][treatment]
        elif treatment in items:b=items[treatment]
        elif treatment in ('separate','joint','marginal'):b=wide[k[:-1]+('A',)][treatment]
        else:b=wide[k[:-1]+('words',)][treatment]
        assert tuple(a[t]for t in ('id','play','wording','field'))==tuple(b[t]for t in ('id','play','wording','field'))
        yield a,b
def contrast(group,metric,ix=None):
    by=defaultdict(list);sc=Counter()
    for a,b in group:
        u,v=int(a[metric]),int(b[metric])
        by[a['id']].append(v-u)
        sc[u,v]+=1
    assert by and len(set(map(len,by.values())))==1
    d=np.array([sum(by[k])for k in sorted(by)],dtype=np.int64)
    width=len(next(iter(by.values())));n=len(by)*width
    assert n==sum(sc.values())
    ans=dict(endpoint=metric,recordings=len(by),pairs=n,before=sc[1,1]+sc[1,0],after=sc[1,1]+sc[0,1],
         fixed=sc[0,1],lost=sc[1,0],both=sc[1,1],neither=sc[0,0],videos_up=int((d>0).sum()),videos_down=int((d<0).sum()),
         videos_same=int((d==0).sum()),delta_pp=100*int(d.sum())/n)
    if ix is not None:
        assert ix.shape[1]==len(by)
        pct=100*d[ix].sum(axis=1)/n
        lo,hi=map(float,np.percentile(pct,[2.5,97.5]))
        ans.update(lo=lo,hi=hi,p=sign_flips(d))
    return ans
def tests(rows,label):
    listing=sorted(set((x['id'],x['cell'])for x in rows));ix=blocks(listing)
    assert len(listing)==len({x['id']for x in rows})
    wide=match_table(rows)
    out=[];groups=[];details=[]
    for name,a,b in CONTRASTS:
        for scope in SCOPES:
            unit=list(pairs_for(wide,a,b,scope))
            for m in MEASURES:
                sample=contrast(unit,m,ix)
                out.append(dict(analysis=label,interface=name,base=a,alternative=b,scope=scope,**sample))
                assert sample['pairs']==len(listing)*(8 if name=='letters'else 4)*(4 if scope=='all'else 1)
                if scope=='start':
                    subsets=[('wording',t)for t in MAIN]+[('play',t)for t in ('forward','reverse')]
                    if name=='letters':subsets+=[('book',t)for t in ('A','B')]
                    subsets+=[('conflict_'+q,str(v))for q in ('length','end','count')for v in (1,0)]
                    for col,value in subsets:
                        part=[(x,y)for x,y in unit if str(x[col])==value]
                        if not part:continue
                        recs=sorted(set((x['id'],x['cell'])for x,_ in part))
                        ind=ix if recs==listing else blocks(recs)
                        # In some conflicts a recording contributes once per direction, in others
                        # only one direction. Report paired totals and bootstrap the actual ratios.
                        z=subgroup(part,m,ind)
                        groups.append(dict(analysis=label,interface=name,scope=scope,split=col,value=value,**z))
                if scope=='all':
                    tally=defaultdict(Counter)
                    for x,y in unit:tally[x['id']][int(x[m]),int(y[m])]+=1
                    for k,c in sorted(tally.items()):
                        details.append(dict(analysis=label,id=k,interface=name,endpoint=m,pairs=sum(c.values()),fixed=c[0,1],lost=c[1,0],both=c[1,1],neither=c[0,0]))
    correct(out);assert len(out)==12
    return out,groups,details
def subgroup(part,m,ix):
    c=Counter((int(x[m]),int(y[m]))for x,y in part);tot=defaultdict(list)
    for x,y in part:tot[x['id']].append(int(y[m])-int(x[m]))
    n=len(part);delta=np.array([sum(tot[k])for k in sorted(tot)]);w=np.array([len(tot[k])for k in sorted(tot)])
    ratios=100*delta[ix].sum(1)/w[ix].sum(1)
    lo,hi=map(float,np.percentile(ratios,[2.5,97.5]))
    return dict(endpoint=m,recordings=len(tot),pairs=n,before=c[1,1]+c[1,0],after=c[1,1]+c[0,1],fixed=c[0,1],lost=c[1,0],delta_pp=100*(c[0,1]-c[1,0])/n,lo=lo,hi=hi)
def decide(rows,sub):
    out=[]
    for label,_,_ in CONTRASTS:
        base=[r for r in rows if r['interface']==label]
        checks=[r for r in sub if r['interface']==label and (r['split']in ('wording','play')or r['split'].startswith('conflict_')and r['value']=='1')]
        assert len(base)==8 and len(checks)==28
        primary=sum(r['material']and r['delta_pp']>0 for r in base)
        robust=sum(r['delta_pp']>0 for r in checks)
        out.append(dict(interface=label,primary_pass=primary,primary_checks=len(base),start_direction_pass=robust,start_direction_checks=len(checks),replace=int(primary==len(base)and robust==len(checks))))
    return out
def unit_test():
    for v in [[0,0],[1,-2,1,1,2],[2,3,-7,-3,0,2],[4,4,4,4],[2,-1,1,-2,1,2]]:
        assert sign_flips(v)==sum(abs(sum(i*j for i,j in zip(v,z)))>=abs(sum(v))for z in product([-1,1],repeat=len(v)))/2**len(v)
    d=[dict(p=x,delta_pp=5,lo=.01,hi=6)for x in [.1,.02,.03,.01,.95]]
    correct(d)
    assert all(isclose(r['holm'],a)for r,a in zip(d,[.2,.08,.09,.05,.95]))
    print('Sign flip and Holm tests passed.')
if __name__=='__main__':
    unit_test()
    primary=[];sub=[];diag=[]
    for dest,flag in [('pairs.csv','first'),('pairs_last.csv','last')]:
        rows=read(dest);results,groups,details=tests(rows,flag)
        primary+=results;sub+=groups;diag+=details
        del rows
    table('primary.csv',primary[:12]);table('tie_check.csv',primary);table('start_splits.csv',sub);table('by_video.csv',diag)
    table('decision.csv',decide(primary,sub))
    print('Primary comparisons',len(primary),'including second tie rule.')
