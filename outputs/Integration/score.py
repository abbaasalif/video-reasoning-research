"""Offline verification, paired analysis and costs."""
from trial import *
from collections import Counter,defaultdict
from focus import request,location
import csv,math
from statistics import mean
def parse(s):
    # Entire one-letter reply, then terminal stand-alone option, then leading option and text.
    s=s.strip().replace('**','').replace('\x60','').upper()
    for line in reversed(s.splitlines()):
        m=re.fullmatch(r'\s*(?:ANSWER\s*:\s*)?[(]?([A-F])[).]?\s*',line)
        if m:return m[1]
    m=re.match(r'^(?:ANSWER:\s*)?[(]?([A-F])[).:](?:\s|$)',s)
    return m[1] if m else '?'
def csvout(name,rows):
    if not rows:return
    with open(name+'.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def cost(tag,rows):
    a=b=c=0
    for x in rows:
        u=x.get('usage',{})
        a+=u.get('input_tokens',u.get('promptTokenCount',x.get('input_tokens',0)))+u.get('cache_read_input_tokens',0)
        b+=u.get('input_tokens_details',{}).get('cached_tokens',u.get('cachedContentTokenCount',u.get('cache_read_input_tokens',0)))
        c+=u.get('output_tokens',u.get('candidatesTokenCount',x.get('output_tokens',0)))+u.get('thoughtsTokenCount',0)
    price={'gpt':(.75,.075,4.5),'gemini':(.3,.03,2.5),'claude':(3,.30,15)}.get(tag)
    return dict(calls=len(rows),inputs=a,cached=b,outputs=c,estimated_usd=round(((a-b)*price[0]+b*price[1]+c*price[2])/1e6,6) if price else '')
def compare(tag,v,base,target,group,refs,alt):
    same=sorted(set(refs)&set(alt))
    delta=[alt[k]['hit']-refs[k]['hit'] for k in same]
    rng=random.Random(67021)
    draws=sorted(sum(rng.choices(delta,k=len(delta))) for _ in range(3000))
    gain=delta.count(1);loss=delta.count(-1);n=gain+loss
    p=min(1.,2*sum(math.comb(n,j) for j in range(min(gain,loss)+1))/2**n)
    return dict(model=tag,variant=v,base=base,target=target,subset=group,n=len(delta),gain=gain,loss=loss,delta_pp=round(100*mean(delta),1),lo_pp=round(100*draws[75]/len(delta),1),hi_pp=round(100*draws[2924]/len(delta),1),mcnemar_p=float('%.8g'%p))
def score(cache=None,partial=False):
    truth={t['id']:t for t in records(Path('labels.jsonl'))}
    assert len(truth)==50 and len({t['filename'] for t in truth.values()})==50
    tasks={t['id']:t for t in records((cache if cache else Path('.'))/'tasks.jsonl')}
    assert set(truth)==set(tasks)
    rows=[];usage=[];locators=[];summary=[];pairs=[]
    tags=sorted(p.stem for p in Path('runs').glob('*.jsonl'))
    for tag in tags:
        f=records(Path('focus',tag+'.jsonl'))
        main=records(Path('runs',tag+'.jsonl'))
        schema=records(Path('schema',tag+'.jsonl'))
        if schema and not partial:
            assert len(schema)==100 and {(x['arm'],x['id']) for x in schema}=={(a,i) for i in truth for a in ['local','raw']}
        loc={x['id']:location(x['output']) for x in f if x['arm']=='locate'}
        if not partial:
            assert len(main)==len(plan(cache if cache else Path('.'),tag)),tag
            assert {(x['variant'],x['arm'],x['id']) for x in main}=={(a,b,t['id']) for a,b,t in plan(cache if cache else Path('.'),tag)}
            if f:assert len(f)==150 and len(loc)==50 and len({(x['id'],x['arm']) for x in f})==150
        for phase,raw in [('main',main),('second pass',f),('schema',schema)]:
            if raw:usage.append(dict(model=tag,phase=phase,**cost(tag,raw)))
            for x in raw:
                a=x['arm'];v=x['variant'];i=x['id'];y=truth[i]
                if cache:
                    expect,_=load(cache,v,a,tasks[i]) if phase!='second pass' else request(cache,tasks[i],a,loc.get(i) if a=='focus' else None)
                    assert all(x[k]==val for k,val in expect.items()),(tag,i,a)
                if a=='locate':
                    locators.append(dict(model=tag,id=i,location=loc[i],fallback=int(not loc[i])));continue
                pred=parse(x['output']);correct=int(pred==y['answer'])
                if phase=='schema':a='enum_'+a
                rows.append(dict(model=tag,variant=v,arm=a,id=i,group=y['group'],kind=y['kind'],target=y['answer'],pred=pred,hit=correct,
                    category='correct' if correct else 'abstain' if pred=='F' else 'invalid' if pred=='?' else 'incorrect option',
                    strict=int(x['output'].strip().upper()==y['answer']),capped=int(x['stop'] in ['limit','incomplete','max_tokens','MAX_TOKENS']),question=tasks[i]['question']))
    by=defaultdict(dict)
    for x in rows:
        for g in ['all',x['group'],x['kind']]:
            key=(x['model'],x['variant'],g,x['arm'])
            assert x['id'] not in by[key];by[key][x['id']]=x
    for (tag,v,g,a),rr in sorted(by.items()):
        sub=list(rr.values());n=len(sub);hits=sum(r['hit'] for r in sub)
        abst=sum(r['pred']=='F' for r in sub);invalid=sum(r['pred']=='?' for r in sub);attempt=n-abst-invalid
        summary.append(dict(model=tag,variant=v,arm=a,subset=g,n=n,hits=hits,accuracy_pct=round(100*hits/n,2),abstain=abst,invalid=invalid,wrong=attempt-hits,attempted=attempt,accuracy_answered_pct=round(100*hits/attempt,2) if attempt else '',strict=sum(r['strict'] for r in sub),capped=sum(r['capped'] for r in sub)))
        if not partial:
            for b in {'local':['raw','maxima','blind','reverse'],'focus':['uniform','local'],'uniform':['local'],'enum_local':['enum_raw','local'],'enum_raw':['raw']}.get(a,[]):
                if (tag,v,g,b) in by:pairs.append(compare(tag,v,b,a,g,by[tag,v,g,b],rr))
    change=[];cases=[]
    for m in tags:
        for i in sorted(truth):
            x=by[m,'s256','all','local'].get(i)
            y=by[m,'s256','all','reverse'].get(i)
            if not x or not y:continue
            change.append(dict(model=m,id=i,kind=x['kind'],original_key=x['target'],local=x['pred'],reverse=y['pred'],
                               same_parsed=int(x['pred']==y['pred']!='?'),both_valid=int('?' not in [x['pred'],y['pred']])))
    for i in sorted(truth):
        group=[by[m,'s256','all','local'].get(i) for m in tags]
        if not all(group):continue
        cases.append(dict(id=i,kind=truth[i]['kind'],question=tasks[i]['question'],target=truth[i]['answer'],
                          models=len(group),correct=sum(x['hit'] for x in group),abstain=sum(x['pred']=='F' for x in group),
                          invalid=sum(x['pred']=='?' for x in group),**{x['model']:x['pred'] for x in group}))
    for k,data in [('predictions',rows),('summary',summary),('paired',pairs),('failures',[r for r in rows if not r['hit']]),('usage',usage),('locations',locators),('reversal',change),('cases',sorted(cases,key=lambda x:x['correct']))]:
        if not partial:csvout(k,data)
    for r in summary:
        if r['variant']=='s256' and r['subset']=='all':print(*(r[k] for k in ['model','arm','hits','n','abstain','invalid']))
    print(len(rows),'scored',len(locators),'locators',round(sum(x['estimated_usd'] or 0 for x in usage),4),'USD')
if __name__=='__main__':score(Path(sys.argv[1]) if len(sys.argv)>1 else None)
