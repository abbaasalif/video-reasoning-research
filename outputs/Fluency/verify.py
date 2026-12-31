"""Offline integrity checks, including a separate implementation of the E39 analysis."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import json,hashlib,sys,os,csv,math,re,zipfile,gzip
import numpy as np
from panel import load,read,sha,write
from references import verify_inputs
from provenance import check_locks
from score import data
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'research'))
import fluency_check
def just(rows,**filters):
    values=[t for t in rows if all(t[k]==str(v)for k,v in filters.items())]
    if len(values)!=1:raise ValueError((filters,len(values)))
    return values[0]
def verify_pairs(folder):
    extra=bool(folder)
    score=read(folder+'scores.csv')
    assert len(score)==(60 if extra else 425)
    counts=Counter();bycase=Counter();seen=set();groups=Counter();fields=Counter()
    fx=['reader','id','media','family','method','parser','play','wording','field']
    for row in data(folder+'pairs.csv.gz'):
        key=tuple(row[k]for k in fx)
        assert key not in seen
        seen.add(key)
        assert row['lo_expected']!=row['hi_expected']
        answer=all(row[p+'_answer']==row[p+'_expected']for p in ('lo','hi'))
        valid=all(row[p+'_reason']=='valid'for p in ('lo','hi'))
        assert int(row['valid'])==int(valid) and int(row['answer_ok'])==int(answer)
        exact=all(row[p+'_selected_field']==row['field'] and row[p+'_selected_op']==v for p,v in [('lo','min'),('hi','max')])
        if row['method']!='direct':
            assert int(row['exact'])==int(exact) and (not exact or answer)and int(row['accidental'])==int(answer and not exact)
        else:assert not row['exact']and not row['accidental']
        fields[row['field']]+=1
        if row['parser']=='main'and row['media']=='matched'and row['family']=='natural'and row['method']in ('independent','conditional')and row['field']=='start':
            sig=row['reader'],row['method'],row['id']
            counts[sig,'n']+=1;counts[sig,'exact']+=exact;counts[sig,'answer_ok']+=answer
            for metric,val in [('exact',exact),('answer_ok',answer)]:
                bycase[row['reader'],row['id'],row['play'],row['wording'],row['method'],metric]=int(val)
        groups[row['reader'],row['parser']]+=1
    expected=30720 if extra else 284160
    assert len(seen)==expected and len(fields)==4 and set(fields.values())=={expected//4}
    with gzip.open(folder+'trials.csv.gz','rb')as f:
        # CSV fields in the scored files are fixed categorical values or numbers.
        assert sum(1 for line in f)-1==2*expected
    return expected,counts,bycase
def verify_tests(folder):
    n,tally,bycase=verify_pairs(folder)
    extra=bool(folder)
    comparisons=read(folder+('comparisons.csv'if extra else 'primary.csv'))
    selection={r['id']:r['cell']for r in read('sources.csv')if r['id'][0]=='F'}
    assert len(selection)==160
    which=sorted(selection);cellnames=sorted(set(selection.values()))
    counts=np.zeros((20000,160),dtype=np.int16)
    rng=np.random.default_rng(390639)
    for g in cellnames:
        sub=[i for i,k in enumerate(which)if selection[k]==g]
        # Independently accumulate counts using integer draws in the offset range.
        ix=rng.integers(0,len(sub),size=(20000,len(sub)))
        for j,k in enumerate(sub):counts[:,k]=(ix==j).sum(1)
    assert (counts.sum(1)==160).all()
    checks=0
    for reader,metric in product(('qwen','smol'),('exact','answer_ok')):
        filters=dict(reader=reader,field='start',alternative='conditional',endpoint=metric)
        if extra:filters['strict']=0
        t=just(comparisons,**filters)
        def val(method):return np.array([tally[(reader,method,k),metric]for k in which],dtype=np.int64)
        before,after=map(val,('independent','conditional'))
        for method in ('independent','conditional'):assert {tally[(reader,method,k),'n']for k in which}=={6}
        d=after-before
        assert int(t['before'])==int(before.sum())and int(t['after'])==int(after.sum())
        assert int(t['n'])==960 and int(t['recordings'])==160
        dist=(counts@d)*100/960
        lo,hi=np.quantile(dist,[.025,.975])
        assert abs(float(t['lo'])-lo)<1e-10 and abs(float(t['hi'])-hi)<1e-10
        wins=losses=0
        for k,p,w in product(which,('forward','reverse'),('short','alternate','new')):
            old,new=[bycase[reader,k,p,w,m,metric]for m in ('independent','conditional')]
            wins+=new>old;losses+=new<old
        assert int(t['fixed'])==wins and int(t['lost'])==losses and wins-losses==d.sum()
        if not extra:
            assert int(t['material'])==int(abs(d.sum())>=48 and float(t['holm'])<.05 and (lo>0 or hi<0))
            local=read('by_video.csv')
            assert [int(just(local,id=k,reader=reader,endpoint=metric)['after'])-int(just(local,id=k,reader=reader,endpoint=metric)['before'])for k in which]==d.tolist()
        checks+=1
    return dict(trials=n*2,pairs=n,bootstrap_contrasts=checks)
def decisions():
    dev=load('selection.json')
    scores=read('scores.csv');one=read('singles.csv')
    tests=read('primary.csv');cuts=read('splits.csv')
    out={}
    for tag in ['qwen','smol']:
        methods=['independent','conditional']
        def series(q,measure):
            return [int(just(scores,reader=tag,family='natural',field=q,method=m,media='matched',parser='main')[measure]) for m in methods]
        def gap(q,measure):
            x,y=series(q,measure)
            return y-x
        rules=['exact','answer_ok']
        def copy_ok(m):
            r=just(one,reader=tag,media='matched',field='all',method=m,family='copy')
            return int(r['exact'])>=2304 and int(r['questions'])==2560
        main=[just(tests,reader=tag,endpoint=v)for v in rules]
        parts=[r for r in cuts if r['reader']==tag and (r['split']in ('play','wording')or (r['split'],r['value'])==('end','-'))]
        assert len(parts)==12
        gates=dict(dev_copy=dev['development_pass'][tag],test_copy=all(map(copy_ok,methods)),
                   both_primary=all(int(r['material'])and int(r['after'])>int(r['before'])for r in main),
                   both_strict=all(gap('start','strict_'+r)>=0 for r in rules),
                   all_subgroups=all(int(r['after'])>int(r['before'])for r in parts),
                   overall=all(gap('all',r)>0 for r in rules),
                   other_fields=all(gap(f,r)>-48 for f,r in product(('end','length','count'),rules)))
        gates['adopt']=all(gates.values())
        saved=just(read('decision.csv'),reader=tag)
        assert all(saved[k]==str(v)for k,v in gates.items())
        out[tag]=gates
    return out
def stability_views(payload,total):
    """Recount the comparison table directly from the archived viewer, without trial parsing."""
    for reader in ('qwen','smol'):
        first=payload['main_'+reader]['results']
        second=payload['extra_'+reader]['results']
        for s,answers in first.items():
            mode,e,p,w,q,o=s.split('/')
            if mode!='main' or e!='matched' or w=='copy':continue
            others={'swap':first[s.replace('/matched/','/other/')],
                    'remove':first[s.replace('/matched/','/text/')],
                    'format':second[s.replace('main/','extra/')],
                    'wording':first[s.replace('/'+w+'/', '/'+{'short':'alternate','alternate':'new','new':'short'}[w]+'/')]}
            for m,c in product(('independent','conditional','joint'),others):
                a,b=answers[m],others[c][m]
                usable=[x[5]=='valid'for x in (a,b)]
                f=['n']
                if all(usable):
                    f.append('both_readable')
                    if a[:2]==b[:2]:f.append('same_correct' if a[:2]==[q,o]else'same_wrong')
                    else:
                        f.extend(['different_rule','different_id' if a[2]!=b[2] else 'same_id_different_rule',
                                  'comparison_only'if a[0]==b[0]else 'quantity_only'if a[1]==b[1]else'both_changed',
                                  'one_correct'if [q,o] in [a[:2],b[:2]]else 'both_wrong_different_rules'])
                else:f.append('one_unreadable'if any(usable)else'both_unreadable')
                for target,direction in product((q,'all'),(o,'either')):
                    total[reader,m,target,direction,c].update(f)
def verify_views():
    viewers=load('chart.json');assert len(viewers)==105
    total=0;links=Counter();index=Path('cases/index.js').read_bytes()
    d=json.loads(index[len(b'loadIndex('):-3])
    assert not d['preview'] and len(d['items'])==160
    for r in read('examples.csv'):
        clip,reader,style,media,p,w,q,op=r['path'].split('#')[1].split('/')
        assert clip==r['id']and style==r['mode'] and media==r['evidence']
        links[clip]+=1
    units=Counter();stability=defaultdict(Counter)
    for k in d['items']:
        p=Path('cases')/(k+'.js')
        raw=p.read_bytes();assert raw.startswith(b'loadEvidence(')and raw.endswith(b');\n')
        payload=json.loads(raw[len(b'loadEvidence('):-3]);assert payload['id']==k
        stability_views(payload,stability)
        for run,who in d['modes']:
            rec=payload[run+'_'+who]
            units['generations']+=len(rec['replies'])
            units['cases']+=len(rec['results'])
            units['decisions']+=sum(len(group)for group in rec['results'].values())
    assert units==dict(generations=506880,cases=133120,decisions=368640),units
    for key,s in viewers.items():
        for m,r in s.items():
            assert 0<=r['exact']<=r['answers']<=r['valid']<=r['n']
            total+=1
    assert total==295 and set(links)<=d['items'].keys()
    count=len(stability)
    assert count==360
    for r in read('stability.csv'):
        key=tuple(r.pop(n)for n in ['reader','method','quantity','op','change'])
        assert Counter({k:int(v)for k,v in r.items()})==stability.pop(key),key
    assert not stability
    return dict(**units,chart_views=len(viewers),method_rows=total,example_links=sum(links.values()),stability_rows=count)
def run():
    assert __debug__
    verify_inputs();check_locks()
    for key in ('test','dev'):
        for sub in ('','robust/'):
            file=Path(sub+key+'.log')
            assert not re.search(r'(?i)https?://|token=|[?&]key=|Bearer |authorization:|secret=|[A-Za-z0-9]@[A-Za-z0-9]',file.read_text(encoding='utf8',errors='replace'))
    checks={}
    for sub in ('','robust/'):
        checks['additional'if sub else 'primary']=verify_tests(sub)
        print(sub or 'primary',checks['additional'if sub else 'primary'],flush=True)
    gates=decisions();viewer=verify_views();print('Viewer',viewer,flush=True)
    recount=fluency_check.recount(root)
    assert sum(v['bootstrap_contrasts']for v in checks.values())==8
    assert len(recount['primary'])==4
    assert sum(recount['summary_rows_recomputed'].values())+recount['supplement']['summary_rows_recomputed']==viewer['method_rows']
    raw=read('runtime.csv')
    assert len(raw)==8 and sum(int(r['replies']) for r in raw)==514560
    assert sum(int(r['replies'])for r in raw if r['split']=='test')==viewer['generations']
    results=dict(verified=True,analysis=checks,decisions=gates,viewer=viewer,recount=recount)
    path=Path('verification.json')
    if path.exists():assert results==load(path)
    else:write(path,results)
    print('Independent recount, development choices, raw prompts, paired tests, intervals, decision criteria and views verified.')
if __name__=='__main__':run()
