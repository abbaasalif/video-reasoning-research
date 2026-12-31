"""Offline verification, paired analysis and costs."""
from trial import *
from collections import Counter,defaultdict
from compare import decide
import memory, numpy as np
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

MODELS=['gpt','claude','gemini','qwen25','qwen3','smol','muse']
def summarize(rows):
    return dict(n=len(rows),clips=len({x['key'] for x in rows}),correct=sum(r['hit'] for r in rows),accuracy=round(100*mean(r['hit'] for r in rows),2),abstain=sum(r['result']=='abstain' for r in rows),invalid=sum(r['result']=='invalid' for r in rows))
def contrast(rows,base,arm,subset,tag):
    by={(x['model'],x['id'],x['arm']):x for x in rows}
    ds=defaultdict(list)
    for x in rows:
        if x['arm']!=arm:continue
        y=by[x['model'],x['id'],base]
        ds[x['key']].append(x['hit']-y['hit'])
    d=[i for arr in ds.values() for i in arr]
    rng=np.random.default_rng(932)
    keys=sorted(ds)
    z=np.array([(sum(ds[k]),len(ds[k])) for k in keys])
    samp=z[rng.integers(len(keys),size=(5000,len(keys)))].sum(1)
    lo,hi=np.percentile(100*samp[:,0]/samp[:,1],[2.5,97.5])
    return dict(model=tag,subset=subset,base=base,arm=arm,n=len(d),clips=len(keys),gained=d.count(1),lost=d.count(-1),delta_pp=round(100*mean(d),2),lo_pp=round(float(lo),2),hi_pp=round(float(hi),2))
def score(tags):
    truth={x['id']:x for x in records(Path('labels.jsonl'))}
    questions={x['id']:x for x in memory.tasks()}
    probes={x['key']:x for x in csv.DictReader(Path('probes.tsv').read_text().splitlines(),delimiter='\t')}
    look={x['id']:x for x in records(Path('retrieval.jsonl'))}
    traces={x['key']:x for x in records(Path('trace.jsonl'))}
    for i,x in questions.items():
        if i in truth:
            assert x.get('direction','')==truth[i]['relation']
            continue
        k=x['key'];m=probes[k]
        assert int(m['early'])<int(m['pivot'])<int(m['late'])
        ref=m['view1' if x['direction']=='before' else 'view2']
        label=next(w for w in 'AB' if x['phrases'][w]==ref)
        truth[i]=dict(id=i,key=k,source='Probes',video=k,kind='Pair',relation=x['direction'],target=label)
    assert len(truth)==251 and len(look)==72
    assert Counter(x['target'] for x in truth.values() if x['kind']=='Pair' and x['relation']=='before')==dict(A=8,B=8)
    req={(r['id'],r['arm']):r for r in records(Path('requests.jsonl'))}
    assert len(req)==646
    rows=[];usage=[];summ=[];comp=[];pairs=[];case=[]
    for f in ['log','matches']:usage.append(dict(model='writer/'+f,**cost('gpt',records(Path('writer',f+'.jsonl')))))
    for tag in tags:
        raw=records(Path('runs',tag+'.jsonl'))
        assert len(raw)==len(req) and set(req)=={(r['id'],r['arm']) for r in raw},tag
        usage.append(dict(model=tag,**cost(tag,raw)))
        for r in raw:
            i=r['id'];a=r['arm'];k=r['key'];l=truth[i]
            assert all(r[w]==val for w,val in req[i,a].items())
            assert r['hashes']==[traces[k]['local']] and l['key']==k
            pred=parse(r['output']);p=l['kind']=='Pair'
            def add(arm,y,method):
                hit=int(y==l['target'])
                status='correct' if hit else 'invalid' if y not in r['valid'] else 'abstain' if not p and y==r['valid'][-1] else 'wrong'
                rows.append(dict(model=tag,**l,arm=arm,prediction=y,hit=hit,result=status,method=method,question=questions[i]['question'],options=questions[i]['options']))
            add(a,pred,'model')
            if a=='memory' and p:
                comp_pred=decide(look[i]['slots'],l['relation'])
                add('compare',comp_pred or pred,'numeric' if comp_pred else 'memory fallback')
    for tag in tags+['combined']:
        group=[x for x in rows if x['model']==tag or tag=='combined']
        base=[x for x in group if x['source']!='Probes']
        rel=[x for x in base if x['relation']]
        pr=[x for x in group if x['source']=='Probes']
        by={(x['model'],x['key'],x['arm'],x['relation']):x for x in pr}
        po=[]
        for x in pr:
            if x['relation']!='before':continue
            y=by[x['model'],x['key'],x['arm'],'after']
            hit=x['hit']*y['hit']
            status='both' if hit else 'invalid' if 'invalid' in [x['result'],y['result']] else 'unchanged' if x['prediction']==y['prediction'] else 'inverted'
            po.append(dict(model=x['model'],id=x['key'],key=x['key'],arm=x['arm'],hit=hit,result=status,before=x['prediction'],after=y['prediction'],target_before=x['target'],target_after=y['target'],method=x['method']))
        if tag!='combined':pairs+=po
        groups={'all':base,'NExT-QA':[x for x in base if x['source']=='NExT-QA'],'Video-MME':[x for x in base if x['source']=='Video-MME'],'events':rel,'before':[x for x in rel if x['relation']=='before'],'after':[x for x in rel if x['relation']=='after'],'N-events':[x for x in rel if x['key'][0]=='N'],'M-events':[x for x in rel if x['key'][0]=='M'],'N-TN':[x for x in rel if x['kind']=='TN'],'M-temporal':[x for x in base if x['kind'].startswith('Temporal')],'M-reasoning':[x for x in base if x['kind']=='Temporal Reasoning'],'retrieved':[x for x in rel if look[x['id']]['neighbors']],'unavailable':[x for x in rel if not look[x['id']]['neighbors']],'probes':pr,'pairs':po}
        for label,gr in groups.items():
            arms=['direct','memory']
            if len(gr)==sum(1 for x in gr if x.get('relation') or label=='pairs'):arms+=['focus','reverse']
            if label in ['pairs','probes']:arms+=['compare']
            for a in arms:
                sub=[x for x in gr if x['arm']==a]
                summ.append(dict(model=tag,subset=label,arm=a,**summarize(sub)))
                if a!='direct':comp.append(contrast(gr,'direct',a,label,tag))
            if 'focus' in arms:
                for b,a in [('reverse','memory'),('memory','focus')]:comp.append(contrast(gr,b,a,label,tag))
    idx={(r['model'],r['id'],r['arm']):r for r in rows}
    for i,l in truth.items():
        if not l['relation']:continue
        for tag in tags:
            d,m,f,b=[idx[tag,i,a] for a in ('direct','memory','focus','reverse')]
            case.append(dict(model=tag,**l,direct=d['prediction'],memory=m['prediction'],focus=f['prediction'],reverse=b['prediction'],memory_delta=m['hit']-d['hit'],focus_delta=f['hit']-d['hit'],matched_pivot=look[i]['slots']['pivot'],neighbors=str(look[i]['neighbors']),question=d['question'],options=d['options']))
    for name,data in [('scores',summ),('changes',comp),('decisions',rows),('pairs',pairs),('cases',case),('usage',usage)]:csvout(name,data)
    for x in summ:
        if x['subset'] in ['all','events','pairs'] and x['arm']=='direct':
            print(x['model'],x['subset'],[(r['arm'],r['correct'],r['n']) for r in summ if r['model']==x['model'] and r['subset']==x['subset']])
if __name__=='__main__':score(sys.argv[1:] or MODELS)
