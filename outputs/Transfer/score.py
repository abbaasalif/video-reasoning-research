"""Verify evidence and score by whole clip without treating model votes as new videos."""
from audit import *
from prepare import verify,digest
import numpy as np,csv
from collections import Counter
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def rows(p):return list(csv.DictReader(Path(p+'.csv').open(encoding='utf-8-sig')))
def dump(p,x):
    with open(p+'.csv','w',newline='',encoding='utf8')as f:
        w=csv.DictWriter(f,x[0].keys());w.writeheader();w.writerows(x)
models=dict(zip(tags,['GPT-5.4 mini','GPT-6.3 Astra','Claude Sonnet 4.6','Claude Sonnet 5.6','Gemini 3.5 Flash Lite','Gemini 4 Neon','Qwen2.5-VL 3B','Qwen3-VL 2B','Qwen3.5 4B','Qwen4 35B-A3B','SmolVLM2 2.2B','Muse Glimmer 1.5 30B']))
labels=load('labels.json');bank=load('bank.json')
families=sorted(set(v['family']for v in labels.values()))
def verify_run():
    verify();lock=load('index-lock.json')
    assert (lock['bank'],lock['code'],lock['freeze'])==(digest('bank.json'),digest('prepare.py'),digest('freeze.json'))
    for f,h in load('inference.json')['files'].items():assert digest(f)==h
    assert len(labels)==24 and len(bank)==40
    for group in families:assert sorted(x['answer']for x in labels.values() if x['family']==group)==list('ABCD')
    for src in rows('sources'):assert src['sha256']==bank[src['id']]['sha']
    for k,b in bank.items():
        assert digest(b['file'])==b['sha']
        for arm,h in b['panels'].items():assert digest('cache/'+h+'.jpg')==h
    packets={(r['id'],r['arm']):r for r in load('requests.json')}
    for (k,a),q in packets.items():
        assert bank[k]['panels'][a]==q['hashes'][0] and labels[k]['question'] in q['prompt']
        assert q['prompt']==packets[k,'uniform']['prompt']
    return packets
def summarize(ms):
    req=verify_run();out=[];usage=[]
    for t in ms:
        x=records(Path('runs',t+'.jsonl'));assert len(x)==len(req)==72,(t,len(x))
        assert set((r['id'],r['arm'])for r in x)==set(req)
        for r in x:
            k=r['id'];a=r['arm'];q=req[k,a];l=labels[k]
            for f,v in q.items():assert r[f]==v,(t,k,a,f)
            p=parse(r);z=extra(r,l['question']);ok=l['answer']
            out.append(dict(model=t,family=l['family'],clip=k,method=a,answer=ok,prediction=p or '',correct=int(ok==p),invalid=int(not p),audit_correct=int(z==ok),evidence=q['hashes'][0]))
            usage.append(dict(model=t,clip=k,method=a,checkpoint=r['model'],seconds=r.get('seconds',''),stop=r.get('stop',''),usage=json.dumps(r.get('usage',{}))))
    dx={(r['model'],r['clip'],r['method']):r for r in out}
    for r in out:
        for prev in ['raw','uniform']:
            s=dx[r['model'],r['clip'],prev]
            r['change_vs_'+prev]=r['correct']-s['correct']
    dump('trials',out);dump('usage',usage);dump('failures',[x for x in out if not x['correct']])
    keys=['all','hosted','open']+list(ms)
    by={'all':ms,'hosted':ms[:6],'open':ms[6:],**{m:[m]for m in ms}}
    summaries=[];paired=[]
    rng=np.random.default_rng(701)
    for family in ['all']+families:
        groups=[[k for k,v in labels.items()if v['family']==f]for f in (families if family=='all'else[family])]
        files=sum(groups,[])
        draws=(rng.integers(0,4,(20000,len(groups),4))+4*np.arange(len(groups))[None,:,None]).reshape(20000,-1)
        for key in keys:
            models_in=by[key]
            if not models_in:continue
            for a in arms:
                sub=[dx[m,k,a]for k in files for m in models_in]
                n=len(sub);correct=sum(x['correct']for x in sub)
                summaries.append(dict(family=family,model=key,method=a,n=n,correct=correct,accuracy=round(100*correct/n,2),invalid=sum(x['invalid']for x in sub),audit=sum(x['audit_correct']for x in sub)))
            for prev in ['raw','uniform']:
                changes=np.array([[dx[m,k,'learned']['change_vs_'+prev] for m in models_in]for k in files])
                ci=np.percentile(changes.mean(1)[draws].mean(1)*100,[2.5,97.5])
                paired.append(dict(family=family,model=key,baseline=prev,n=changes.size,gained=int((changes>0).sum()),lost=int((changes<0).sum()),delta=round(changes.mean()*100,2),low=round(ci[0],2),high=round(ci[1],2)))
    dump('scores',summaries);dump('paired',paired);print(summaries[:3],paired[:2])
    return dx
def quality():
    q=rows('quality');assert len(q)==120
    res=[]
    for group in ('simulation','VSTAT','cascade','rotor',*families):
        for arm in arms:
            sub=[x for x in q if group in (x['split'],x['family']) and x['method']==arm]
            res.append(dict(group=group,method=arm,clips=len(sub),**{m:round(np.mean([float(x[m])for x in sub]),5)for m in list(q[0])[5:] if m!='queries'}))
    dump('quality_summary',res)
def export(dx):
    q={(r['clip'],r['method']):r for r in rows('quality')}
    clips={}
    for k,b in bank.items():
        l=labels.get(k,{})
        clips[k]=dict(**b,family=l.get('family',k.rstrip('0123456789')),question=l.get('question',''),truth=l.get('answer',''),
           quality={a:q[k,a]for a in arms},predictions={m:[dx[m,k,a]['prediction'] or '?'for a in arms]for m in tags if(m,k,'raw')in dx})
    obj=dict(clips=clips,models=models,arms=arms,summary=rows('scores'),paired=rows('paired'))
    Path('data.js').write_text('const study='+json.dumps(obj)+';\n')
if __name__=='__main__':
    dx=summarize(tags);quality();export(dx)

