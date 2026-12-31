"""Label-isolated paired study scoring and clip bootstrap."""
from trial import *
from engine import gate
from policies import answers,decide
from collections import defaultdict,Counter
from metrics import csvout
from functools import lru_cache
import numpy as np
names=dict(gpt='GPT-5.4 mini',astra='GPT-6.3 Astra',claude='Sonnet 4.6',sonnet='Sonnet 5.6',gemini='Gemini 3.5 Flash-Lite',neon='Gemini 4 Neon',qwen25='Qwen2.5-VL 3B',qwen3='Qwen3-VL 2B',qwen35='Qwen3.5 4B',qwen4='Qwen4 35B-A3B',smol='SmolVLM2 2.2B',muse='Muse Glimmer 1.5 30B')
def data(n):return records(Path(n+'.jsonl'))
def index(n):return {r['id']:r for r in data(n)}
def group(rows,field):
    out=defaultdict(list)
    for r in rows:out[r[field]].append(r)
    return out
@lru_cache(None)
def draws(n):
    return np.random.default_rng(291).integers(0,n,(5000,n))
def interval(rows,arm,base):
    clips=group(rows,'key')
    delta=np.array([hits(part,arm)-hits(part,base) for part in clips.values()])
    size=np.array([len(part) for part in clips.values()])
    picks=draws(len(clips))
    return tuple(np.percentile(100*delta[picks].sum(1)/size[picks].sum(1),[2.5,97.5]).round(2))
def hits(rows,arm):
    return sum(r[arm]==r['target'] for r in rows)
def pairparse(s):
    last=s.replace('*','').replace(chr(96),'').strip().upper().splitlines()
    m=re.fullmatch(r'(?:THE )?(?:(?:FINAL )?ANSWER(?: IS)?\s*[:=]?\s*)?[\[(]?([RGBY?])[, /\-→]*([RGBY?])[\]).! ]*',last[-1].strip()) if last else None
    return ''.join(m.groups()) if m else '--'
def load(tag):
    rows=data('runs/'+tag)
    if len(rows)!=328:return {}
    out={}
    for r in rows:
        idx=r['arm'],r['id']
        assert idx not in out and all(r[k]==v for k,v in jobs[idx].items())
        out[idx]=r['output']
    return out
jobs={(r['arm'],r['id']):r for r in data('requests')}
queries=index('queries')
tasks=index('tasks')
assert len(jobs)==328 and len(tasks)==len(queries)==104
runs={k:load(k) for k in names}
fresh=[k for k in names if runs[k]]
def previous(name):
    return {(r['tag'],r['id'],r['condition']):r['answer'] for r in data('prior_'+name)}
prior=previous('real')
preds=[];replay=[]
for tag in fresh:
    rr=runs[tag]
    for uid,q in queries.items():
        p,x=answers(rr['direct',uid],rr['focus',uid],rr['locate',q['group']],q,tasks[uid]['question'])
        preds.append(dict(model=tag,id=uid,**p,status=x['status'],times=json.dumps(x['times']),candidates=''.join(x['candidates']),window_count=len(set(q['window']))))
if runs['sonnet']:
    for tag in names:
        for uid,q in queries.items():
            d=prior[tag,uid,'global32'];tr=prior[tag,uid,'tracked']
            x=decide(d,runs['sonnet']['locate',q['group']],q)
            alt=d
            if d not in q['letters'] and not tasks[uid]['question'].lower().startswith('why') and x['execution'] in q['letters']:
                alt=x['execution']
            replay.append(dict(model=tag,id=uid,direct=d,tracked=tr,shared=x['selective'],shared_rescue=alt))
labels=index('labels')
for r in preds+replay:
    uid=r['id'];label=labels[uid]
    assert queries[uid]['relation']==label['relation']
    assert queries[uid]['order_only']==(label['origin']=='authored')
    assert label['target'] in queries[uid]['letters']
    r.update(label)
csvout('decisions',preds);csvout('replay',replay)
def matched(part,arm):
    pc=[]
    for m,rs in group(part,'model').items():
        for key,ab in group(rs,'key').items():
            b,a=sorted(ab,key=lambda r:r['relation'],reverse=True)
            assert b['relation']=='before' and a['relation']=='after' and b['target']!=a['target']
            pc.append(dict(key=key,target=1,arm=int(hits(ab,arm)==2),direct=int(hits(ab,'direct')==2),same=int(b[arm]==a[arm] and b[arm] in 'ABCD'),swap=int(b[arm]==a['target'] and a[arm]==b['target'])))
    return pc
def summarize(rows,arms,name):
    if not rows:return
    out=[];pairs=[];cross=[]
    for tag,rs in [*group(rows,'model').items(),('all',rows)]:
        splits={'all':rs}
        for field in ['origin','relation','source']:splits.update(group(rs,field))
        for o,part in group(rs,'origin').items():
            for field in ['source','relation']:
                for v,sub in group(part,field).items():splits[o+' '+v]=sub
        for which,sub in splits.items():
            for arm in arms:
                n=len(sub);correct=hits(sub,arm)
                gain=sum(r[arm]==r['target']!=r['direct'] for r in sub)
                loss=sum(r[arm]!=r['target']==r['direct'] for r in sub)
                new=sum(r[arm]==r['target'] and r['direct'] not in queries[r['id']]['letters'] for r in sub)
                attempted=sum(r[arm] in queries[r['id']]['letters'] for r in sub)
                lo,hi=interval(sub,arm,'direct') if arm!='direct' and which in ('all','original','authored','before','after','NExT-QA','Video-MME') else ('','')
                out.append(dict(model=tag,split=which,arm=arm,n=n,correct=correct,accuracy=round(100*correct/n,2),attempted=attempted,fixes=gain,from_nonanswers=new,losses=loss,delta_pp=round(100*(gain-loss)/n,2),low=lo,high=hi))
        for arm in arms:
            pc=matched(splits['authored'],arm)
            low,high=interval(pc,'arm','direct')
            pairs.append(dict(model=tag,arm=arm,n=len(pc),both=hits(pc,'arm'),same_answer=sum(p['same'] for p in pc),swapped=sum(p['swap'] for p in pc),low=low,high=high))
        if 'strict' in arms:
            for s,part in group(rs,'origin').items():
                for status,z in group(part,'status').items():
                    cross.append(dict(model=tag,origin=s,status=status,n=len(z),strict_hits=hits(z,'strict'),direct_hits=hits(z,'direct')))
    csvout(name,out);csvout(name+'_pairs',pairs);csvout(name+'_status',cross)
summarize(preds,'direct focus strict selective retry hybrid backup'.split(),'results')
summarize(replay,'direct tracked shared shared_rescue'.split(),'historical')
syn=index('synthetic')
pr=previous('synthetic')
sk=index('synthetic_keys')
rows=[]
for uid,s in syn.items():
    assert gate(s['memo'],s['tier']=='moving')==s['pair']
    for tag in ['OpenCV']+list(names):
        if tag=='OpenCV':arms={'program':s['pair']}
        else:
            arms={k:pr[tag,uid,k] for k in 'YDEFG' if (tag,uid,k) in pr}
            if tag in fresh:arms['verify']=pairparse(runs[tag]['verify',uid])
        for arm,p in arms.items():
            target=sk[uid]['target']
            rows.append(dict(tier=s['tier'],model=tag,arm=arm,pred=p,hit=int(p==target),before=int(p[0]==target[0]),after=int(p[-1]==target[1]),**sk[uid]))
csvout('synthetic_decisions',rows)
table=[]
for tier,part in group(rows,'tier').items():
    for tag,z in group(part,'model').items():
        for k,rr in group(z,'arm').items():
            both=sum(len(p)==2 and all(v['hit'] for v in p) for p in group(rr,'scene').values())
            table.append(dict(tier=tier,model=tag,arm=k,n=len(rr),exact=sum(r['hit'] for r in rr),before=sum(r['before'] for r in rr),after=sum(r['after'] for r in rr),both_versions=both))
csvout('synthetic_results',table)
print('Fresh',fresh,'Real',len(preds),'Historical',len(replay),'Synthetic including prior',len(rows))
