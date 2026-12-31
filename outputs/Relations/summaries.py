"""Matched summaries and E37 paired tests."""
from panel import load,read,write,table
from questions import CORE,TRANSFORMS,METRICS,CONTROLS
from statistics37 import estimate,compare,strata,SEED,REPS
from collections import Counter,defaultdict
from pathlib import Path
import json,itertools
def pick(rows,modes,field='all'):
    return [r for r in rows if r['mode']in modes and (field=='all'or r['field']==field)]
def values(q,p):
    names=[x[3:]for x in q[0]if x.startswith('ok_')]
    out=[]
    for name in names:
        k='ok_'+name
        y=[int(r[k])for r in q if r[k]!='']
        z=[(r['id'],r['field'],int(r[k]))for r in p if r[k]!='']
        if not z:continue
        groups=defaultdict(list)
        for code,m,v in z:groups[code,m].append(v)
        assert len(y)==2*len(z)and len(set(len(x)for x in groups.values()))==1
        out.append(dict(method=name,singles=len(y),correct=sum(y),pairs=len(z),both=sum(v for _,_,v in z),
                    recordings=len(set(k for k,m in groups)),recording_fields=len(groups),presentations=len(z)//len(groups),
                    strict=sum(int(all(x))for x in groups.values())))
    return out
def aggregate(q,p):
    out=[]
    for scope,modes in [('core',CORE),('standard',CORE[:2]),('tie',('tie','tie_reverse')),('main_all',TRANSFORMS)]+[(s,(s,))for s in TRANSFORMS]:
        for field in (('count',)if scope=='tie'else ('all',*METRICS)):
            a=pick(q,modes,field);b=pick(p,modes,field)
            for r in values(a,b):
                if scope in ('core','main_all')and r['method'] in (*CONTROLS,'follow_wrong'):continue
                out.append(dict(scope=scope,relation=field,**r))
    return out
def tests(q,p,tag):
    primary=pick(p,CORE)
    assert len(primary)==1728
    rows=estimate(primary,tag)
    return rows
def summary():
    q=read('questions.csv');p=read('pairs.csv')
    qa=read('questions_alt.csv');pa=read('pairs_alt.csv')
    base=aggregate(q,p);alt=aggregate(qa,pa)
    table('results.csv',base);table('results_alt.csv',alt)
    pr=tests(q,p,'first');sen=tests(qa,pa,'last')
    omit=estimate([r for r in pick(p,CORE)if r['id'] not in ('R024','R104')],'omit_kitchen')
    table('primary.csv',pr);table('sensitivity.csv',sen+omit)
    write('primary.json',dict(seed=SEED,resamples=REPS,primary=pr,tie_check=sen,distinct_setting_check=omit))
    groups=[];byclip=[]
    for scope,fieldnames in [('cell',set(r['cell']for r in q)),('moving',{'0','1'}),('count',{'2','3','4','5'})]:
        codes={r['id']:r['count']for r in read('codes.csv')if r['role']=='a'}
        moving={r['id']:r['camera_moving']for r in read('sources.csv')}
        def group(r):return r['cell'] if scope=='cell' else moving[r['id']]if scope=='moving'else codes[r['id']]
        for key in sorted(fieldnames):
            for m in ('all',*METRICS):
                chunk=[r for r in pick(q,CORE,m)if group(r)==key]
                pairs=[r for r in pick(p,CORE,m)if group(r)==key]
                for row in values(chunk,pairs):groups.append(dict(group=scope,level=key,relation=m,**row))
    for ix in range(1,145):
        code=f'R{ix:03d}';part=[r for r in p if r['id']==code and r['mode']in CORE]
        assert len(part)==12
        row=dict(id=code,cell=part[0]['cell'])
        for name in (k for k in part[0] if k.startswith('ok_')and all(r[k]!=''for r in part)):
            row[name[3:]]=sum(int(r[name])for r in part)
        byclip.append(row)
    table('subgroups.csv',groups);table('by_video.csv',byclip)
    extra=[];seen=set()
    def add(scope,modes,metric,x,y):
        data=pick(p,modes,metric)
        indices=strata(sorted(set((r['id'],r['cell'])for r in data)))
        k=(scope,metric,x,y)
        if k in seen:return
        seen.add(k);extra.append(dict(scope=scope,field=metric,**compare(data,x,y,indices)))
    for metric in ('all',*METRICS):
        for y in ('program','recipe','given_id','row','letter','all_forms','exact'):
            add('core',CORE,metric,'id',y)
        for y in ('fix_field','fix_operator','fix_pair','fix_field_operator','fix_field_pair','fix_operator_pair','reference'):
            add('core',CORE,metric,'program',y)
        for name in ('id','row','letter'):
            add('core',CORE,metric,name,'given_'+name)
            add('standard',CORE[:2],metric,'visual_'+name,name)
            add('standard',CORE[:2],metric,'text_'+name,name)
    table('secondary.csv',extra)
    print('Primary',[(r['test'],r['before'],r['after'],round(r['delta_pp'],3),r['passes_rule'])for r in pr])
    for field in ('all',*METRICS):
        print(field,{r['method']:r['both']for r in base if r['scope']=='core' and r['relation']==field and r['method']in ('id','row','letter','given_id','given_row','given_letter','recipe','field','operator','args','exact','program')})
if __name__=='__main__':summary()
