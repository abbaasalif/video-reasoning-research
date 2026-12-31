"""E39. Exact paired sign flips and whole-recording, within-cell resampling, before any GPU test."""
from collections import defaultdict,Counter
import numpy as np
from panel import read,table,load,write
from score import data,TAGS
SEED=390639
BOOT=20000
ENDPOINTS=('exact','answer_ok')
def flips(values):
    d=abs(sum(map(int,values)))
    if not d:return 1.
    dist=Counter({0:1})
    for i in values:
        if not i:continue
        step=abs(int(i));z=defaultdict(int)
        for j,n in dist.items():
            z[j+step]+=n;z[j-step]+=n
        dist=z
    return sum(v for j,v in dist.items()if abs(j)>=d)/sum(dist.values())
def adjust(tests):
    running=0
    for i,t in enumerate(sorted(tests,key=lambda r:r['p'])):
        running=max(running,min(1.,(len(tests)-i)*t['p']))
        t.update(holm=running,material=int(abs(t['delta_pp'])>=5 and running<.05 and (t['lo']>0 or t['hi']<0)))
def draws(keys):
    rng=np.random.default_rng(SEED);strata=defaultdict(list)
    for i,(k,cell)in enumerate(keys):strata[cell].append(i)
    blocks=[rng.choice(strata[m],(BOOT,len(strata[m])))for m in sorted(strata)]
    return np.column_stack(blocks)
def collect():
    store=defaultdict(dict)
    for r in data('pairs.csv.gz'):
        k=tuple(r[c]for c in ('reader','media','family','parser','method'))
        unit=tuple(r[c]for c in ('id','cell','play','wording','field','ranks'))
        assert unit not in store[k]
        store[k][unit]=tuple(int(r[f]or 0) for f in (*ENDPOINTS,'valid','field_ok','op_ok'))
    return store
def compare_rows(a,b,field='start',split='all',v='',strict=False,exclude=None):
    assert a.keys()==b.keys()
    for k,u in a.items():
        if field!='all'and k[4]!=field or (exclude and k[0]in exclude):continue
        if split=='play' and k[2]!=v or split=='wording'and k[3]!=v:continue
        if split in ('end','length','count') and k[5][('end','length','count').index(split)]!=v:continue
        if split=='parseable'and not(u[2]and b[k][2]):continue
        if split=='old'and k[3]=='new':continue
        if split=='cell'and k[1]!=v:continue
        yield k,u,b[k]
def contrast(records,index,strict=False,uncertainty=True,test=False):
    group=defaultdict(list)
    for key,x,y in records:
        group[key[:2]].append((x[index],y[index]))
    assert group
    listing=sorted(group)
    if strict:
        sizes={len(x)for x in group.values()};assert len(sizes)==1
        for k,items in group.items():group[k]=[(min(a for a,b in items),min(b for a,b in items))]
    totals=Counter(t for ls in group.values()for t in ls)
    n=sum(totals.values());u=totals[1,1]+totals[1,0];v=totals[1,1]+totals[0,1]
    d=np.array([sum(b-a for a,b in group[k])for k in listing],dtype=int)
    w=np.array([len(group[k])for k in listing],dtype=int)
    assert sum(d)==v-u==totals[0,1]-totals[1,0]
    row=dict(endpoint=(*ENDPOINTS,'valid','field_ok','op_ok')[index],recordings=len(group),n=n,before=u,after=v,
             fixed=totals[0,1],lost=totals[1,0],both=totals[1,1],neither=totals[0,0],
             videos_up=int((d>0).sum()),videos_down=int((d<0).sum()),delta_pp=100*(v-u)/n,lo='',hi='',p='')
    if uncertainty:
        ix=draws(listing);dist=100*d[ix].sum(1)/w[ix].sum(1)
        row['lo'],row['hi']=map(float,np.percentile(dist,[2.5,97.5]))
    if test:
        assert set(w)=={6}and len(listing)==160 and n==960
        row['p']=flips(d)
    return row
def main():
    bank=collect();tests=[];others=[];splits=[];decisions=[];videos=[];robust=[]
    flagged={r['id']for r in read('overlap.csv')if min(float(r['panel_distance']),float(r['previous_distance']))<=.30}
    timing={d['id']for d in load('timing.json')}
    choice=load('selection.json')
    for tag in TAGS:
        def retrieve(method,media='matched',family='natural',parser='main'):
            return bank[tag,media,family,parser,method]
        a=retrieve('independent');b=retrieve('conditional')
        cases=list(compare_rows(a,b))
        for i in range(2):
            tests.append(dict(reader=tag,base='independent',alternative='conditional',field='start',**contrast(cases,i,test=True)))
            for k in sorted({c[0][0]for c in cases}):
                row=contrast([t for t in cases if t[0][0]==k],i,uncertainty=False)
                videos.append(dict(reader=tag,id=k,**row))
        for split,vs in [('play',['forward','reverse']),('wording',['short','alternate','new']),('end',['+','-']),('length',['+','-']),('count',['+','-']),
                         ('old',['both']),('parseable',['both']),('cell',sorted({k[1]for k in a}))]:
            for v in vs:
                records=list(compare_rows(a,b,split=split,v=v))
                if not records:continue
                for i in range(2):
                    splits.append(dict(reader=tag,split=split,value=v,**contrast(records,i,uncertainty=split!='cell')))
        for i in range(2):
            rows=[r for r in splits if r['reader']==tag and r['split']=='cell'and r['endpoint']==ENDPOINTS[i]]
            assert len(rows)==8
            robust.append(dict(reader=tag,endpoint=ENDPOINTS[i],check='equal_cells',excluded=0,delta_pp=sum(t['delta_pp']for t in rows)/8))
            for label,drop in [('timing',timing),('similar',flagged),('union',timing|flagged)]:
                stat=contrast(compare_rows(a,b,exclude=drop),i,uncertainty=False)
                robust.append(dict(reader=tag,endpoint=ENDPOINTS[i],check=label,excluded=160-stat['recordings'],delta_pp=stat['delta_pp']))
        def describe(name,base,alt,left,right,fields,indices=(0,1),strict=False):
            for field in fields:
                records=list(compare_rows(left,right,field))
                for i in indices:
                    others.append(dict(reader=tag,comparison=name,base=base,alternative=alt,field=field,strict=int(strict),**contrast(records,i,strict=strict)))
        all_fields=['start','end','length','count','all']
        describe('natural','independent','conditional',a,b,all_fields)
        describe('consistency','independent','conditional',a,b,all_fields,strict=True)
        describe('components','independent','conditional',a,b,['start','all'],(2,3,4))
        for method in ['joint','followup']:
            describe('alternatives','independent',method,a,retrieve(method),all_fields)
        describe('strict_syntax','independent','conditional',retrieve('independent',parser='strict'),retrieve('conditional',parser='strict'),['start','all'])
        for media in ['other','text']:
            describe(media,'independent','conditional',retrieve('independent',media),retrieve('conditional',media),all_fields)
            for method in ['independent','joint','conditional','direct']:
                describe('input_'+method,media,'matched',retrieve(method,media),retrieve(method),['start','all'],(1,)if method=='direct'else(0,1))
        for baseline,alt in [('names','bare'),('wrong','bare'),('bare','matched')]:
            describe('direct',baseline,alt,retrieve('direct',baseline),retrieve('direct',alt),all_fields,(1,))
        describe('copy','independent','conditional',retrieve('independent',family='copy'),retrieve('conditional',family='copy'),['start','all'])
        if tag=='qwen':
            for p in ('first','last','free'):
                left=retrieve(p+'_independent',family='legacy');right=retrieve(p+'_conditional',family='legacy')
                describe('legacy_'+p,'independent','conditional',left,right,all_fields)
                describe('legacy_'+p,'independent','conditional',left,right,['start'],strict=True)
            for method in ('independent','conditional','joint'):
                describe('decode_'+method,'constrained','free',retrieve('first_'+method,family='legacy'),retrieve('free_'+method,family='legacy'),['start','all'])
    assert len(tests)==4;adjust(tests)
    table('primary.csv',tests);table('secondary.csv',others);table('splits.csv',splits);table('by_video.csv',videos);table('sensitivity.csv',robust)
    singles=defaultdict(Counter)
    for r in data('trials.csv.gz'):
        if r['family']=='copy' and r['parser']=='main':
            v=singles[r['reader'],r['method']]
            v['n']+=1;v['exact']+=int(r['exact'])
    for tag in TAGS:
        p=[r for r in tests if r['reader']==tag]
        s=[r for r in others if r['reader']==tag and r['comparison']=='consistency'and r['field']=='start']
        m=[r for r in splits if r['reader']==tag and (r['split']in('wording','play')or(r['split']=='end'and r['value']=='-'))]
        allq=[r for r in others if r['reader']==tag and r['comparison']=='natural'and r['field']=='all']
        extra=[r for r in others if r['reader']==tag and r['comparison']=='natural'and r['field']in('end','length','count')]
        cp=[singles[tag,k]for k in ('independent','conditional')]
        assert [len(x)for x in (p,s,m,allq,extra)]==[2,2,12,2,6] and all(a['n']==2560 for a in cp)
        check=dict(dev_copy=choice['development_pass'][tag],test_copy=all(a['exact']>=.9*a['n']for a in cp),
                  both_primary=all(x['material']and x['delta_pp']>0 for x in p),both_strict=all(x['delta_pp']>=0 for x in s),
                  all_subgroups=all(x['delta_pp']>0 for x in m),overall=all(x['delta_pp']>0 for x in allq),other_fields=all(x['delta_pp']>-5 for x in extra))
        decisions.append(dict(reader=tag,**check,adopt=all(check.values())))
    table('decision.csv',decisions);print(decisions)
if __name__=='__main__':main()
