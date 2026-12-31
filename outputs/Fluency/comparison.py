"""Descriptive within-recording changes across the old and new interfaces. No new inference."""
from collections import defaultdict,Counter
from itertools import product
import numpy as np
from panel import read,table
from score import data
from inference import BOOT,SEED
from functools import lru_cache
STEPS=('restricted','tie','free','sentence','last')
PURPOSES=('all','old','new')
FIELDS=('start','end','length','count','all')
METRICS=('exact','answer_ok','accidental','valid')
def paired():
    sections=defaultdict(dict)
    for stem in ('','robust/'):
        for t in data(stem+'pairs.csv.gz'):
            if t['media']!='matched' or t['parser']!='main' or t['family']=='copy':continue
            tag,m=t['reader'],t['method']
            if t['family']=='legacy':
                rule,m=m.split('_')
                style={'first':'restricted','last':'tie','free':'free'}[rule]
            else:style='last'if stem else 'sentence'
            if m not in ('independent','conditional'):continue
            key=t['id'],t['cell'],t['wording'],t['play'],t['field']
            sig=tag,style,m
            assert key not in sections[sig]
            values=tuple(int(t[v])for v in METRICS)
            assert values[1]==values[0]+values[2]<=values[3]
            sections[sig][key]=values
    assert len(sections)==14
    return sections
def matrix(d,wording,field):
    k=sorted(k for k in d if (field=='all' or k[-1]==field) and
             (wording=='all' or (k[2]=='new')==(wording=='new')))
    rows=defaultdict(list)
    for key in k:rows[key[:2]].append(key)
    units=sorted(rows)
    n={'old':4,'new':2,'all':6}[wording]*(4 if field=='all'else 1)
    assert len(units)==160 and {len(v)for v in rows.values()}=={n}
    x=np.array([[d[p]for p in rows[u]]for u in units],dtype=np.int32)
    assert x.shape==(160,n,len(METRICS))
    return tuple(units),x
@lru_cache(maxsize=1)
def weights(u):
    """Whole recording resampling with the same seed, implemented by multiplicity."""
    by=defaultdict(list)
    for i,(_,g)in enumerate(u):by[g].append(i)
    rng=np.random.default_rng(SEED)
    out=np.zeros((BOOT,160),np.int16)
    for g in sorted(by):
        sample=rng.choice(by[g],(BOOT,len(by[g])))
        for i in by[g]:out[:,i]=(sample==i).sum(1)
    assert (out.sum(1)==160).all()
    return out
def interval(k,d,n):
    a=100*(weights(k)@d)/n
    return dict(delta_pp=float(100*d.sum()/n),lo=float(np.percentile(a,2.5)),hi=float(np.percentile(a,97.5)))
def study(bank):
    status=[];diffs=[]
    for tag in ('qwen','smol'):
        for view,f in product(PURPOSES,FIELDS):
            previous={}
            for setting in STEPS:
                if setting not in ('sentence','last')and (tag=='smol' or view!='old'):continue
                a=bank[tag,setting,'independent'];b=bank[tag,setting,'conditional']
                assert a.keys()==b.keys()
                u,x=matrix(a,view,f);v,y=matrix(b,view,f)
                assert u==v
                n=x.shape[0]*x.shape[1]
                prev={'tie':'restricted','free':'restricted','sentence':'free','last':'sentence'}.get(setting)
                e=(x[:,:,3]&y[:,:,3])==1
                assert np.array_equal(y[:,:,1]-x[:,:,1],y[:,:,0]-x[:,:,0]+y[:,:,2]-x[:,:,2])
                for j,label in enumerate(METRICS):
                    orig,alt=x[:,:,j],y[:,:,j]
                    cnt=(alt-orig).sum(1)
                    common=dict(reader=tag,wordings=view,field=f,endpoint=label,recordings=160,n=n)
                    row=dict(**common,setting=setting,independent=int(orig.sum()),conditional=int(alt.sum()),
                             fixed=int((alt>orig).sum()),lost=int((orig>alt).sum()),both_valid=int(e.sum()),
                             valid_independent=int(orig[e].sum()),valid_conditional=int(alt[e].sum()),
                             strict_independent=int(orig.min(1).sum()),strict_conditional=int(alt.min(1).sum()),**interval(u,cnt,n))
                    status.append(row)
                    if (prev,label)in previous:
                        old_u,old=previous[prev,label]
                        assert old_u==u
                        diffs.append(dict(**common,earlier=prev,later=setting,gain_before=100*float(old.sum())/n,
                            gain_after=100*float(cnt.sum())/n,more=int((cnt>old).sum()),less=int((cnt<old).sum()),
                            equal=int((cnt==old).sum()),**interval(u,cnt-old,n)))
                    previous[setting,label]=u,cnt
    return status,diffs
def verify(rows):
    def find(tag,layout,f,metric):
        return next(r for r in rows if (r['reader'],r['wordings'],r['field'],r['endpoint'],r['setting'])==(tag,'all',f,metric,layout))
    def check(registered,layout):
        for source in registered:
            r=find(source['reader'],layout,source['field'],source['endpoint'])
            for k,q in [('before','independent'),('after','conditional'),('fixed','fixed'),('lost','lost'),('delta_pp','delta_pp'),('lo','lo'),('hi','hi')]:
                assert abs(float(source[k])-r[q])<1e-10,(k,q,source[k],r[q])
    check(read('primary.csv'),'sentence')
    check([r for r in read('robust/comparisons.csv')if r['strict']=='0' and r['alternative']=='conditional'],'last')
    for row in rows:
        assert row['conditional']-row['independent']==row['fixed']-row['lost']
    print('Paired bootstrap agrees with the registered start comparisons and all supplemental fields')
if __name__=='__main__':
    rows,changes=study(paired());verify(rows)
    table('formats.csv',rows);table('gain_changes.csv',changes)
    print(len(rows),'format summaries and',len(changes),'changes in gain')
