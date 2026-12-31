"""Replay every condition, including the model's choices. Statistical unit is a whole twin pair."""
from policy import *
from world import load,save,COLORS,N,FPS,answer
import tempfile,csv,collections,itertools,numpy as np
models=dict(zip(tags,['GPT-5.4 mini','GPT-6.3 Astra','Claude Sonnet 4.6','Claude Sonnet 5.6','Gemini 3.5 Flash Lite','Gemini 4 Neon','Qwen2.5-VL 3B','Qwen3-VL 2B','Qwen3.5 4B','Qwen4 35B-A3B','SmolVLM2 2.2B','Muse Glimmer 1.5 30B']))
questions=['before','after','duration']
bank=load('cases.json');labels=load('labels.json')
def dump(name,rows):
    if not rows:return
    with open(name+'.csv','w',newline='',encoding='utf8')as f:
        w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
def replay(t):
    raw=records(Path('runs',t+'.jsonl'))
    if len(raw)<264:return
    source={(x['id'],x['arm'],x['phase']):x for x in raw}
    assert len(source)==len(raw)==264
    with tempfile.TemporaryDirectory()as tmp:
        path=Path(tmp,t+'.jsonl')
        for group in rounds(path):
            for job in group:
                row=source[job['id'],job['arm'],job['phase']]
                assert all(row[key]==value for key,value in job.items())
                read_media(job);append(path,row)
        assert len(records(path))==264
    return source
def run():
    for f,h in load('freeze.json')['files'].items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
    rows=[];twins=[];usage=[];views=[]
    combos=[('direct','event'),('event','identity'),('identity','timeline'),('direct','dense'),('dense','memory'),('direct','memory'),('direct','adaptive'),('blind','direct'),('direct','timeline'),('dense','event'),('dense','timeline')]
    for k,r in bank.items():
        assert hashlib.sha256(Path('videos',k+'.mp4').read_bytes()).hexdigest()==r['sha']
        w=labels[k];tr=load('truth/'+k+'.json')
        assert all(answer(np.array(tr[x]),w['query'],w['ref'])==w['expected'] for x in ['crossings','half_step'])
        assert w['choices']['ABCD'.index(w['answer'])]==COLORS[w['expected']]
    for t in tags:
        g=replay(t)
        if not g:continue
        cohort='hosted' if t in tags[:6]else 'open'
        print(t,len(g),flush=True)
        for m in arms:
            calls=[v for v in g.values()if v['arm']==m]
            u=[v.get('usage',v)for v in calls]
            usage.append(dict(tag=t,provider_name=calls[0]['model'],revision=calls[0].get('revision',''),quant=calls[0].get('quant',''),arm=m,calls=len(u),input_tokens=sum(v.get('input_tokens',v.get('promptTokenCount',0))for v in u),output_tokens=sum(v.get('output_tokens',v.get('candidatesTokenCount',0)+v.get('thoughtsTokenCount',0))for v in u),empty=sum(not v['output'].strip() for v in calls)))
            for k,r in bank.items():
                gold=labels[k];truth=gold['answer'];final=g[k,m,4]
                pred=parse(final)or '';prior=parse(g[k,'direct',4])or ''
                seq=[g[k,m,i]for i in range(1,5)if(k,m,i)in g]
                actions=action(r,g,m,4)if m=='memory'else []
                pages=[r['uniform'],r['event'],r['identity'],r['adaptive'],*r['dense'],*r['ops'].values(),*[v['revision']for v in r['ops'].values()]]
                ids=sorted({i for p in pages if p['h']in final['hashes'] for i in p['ids']})
                times=np.array(load('truth/'+k+'.json')['crossings'])
                coverage=sum(any(abs(t0-i/FPS)<=1/FPS for i in ids)for t0 in times.ravel())
                ev=dict(tag=t,cohort=cohort,query=gold['query'],pair=gold['pair'],clip=k,arm=m,answer=truth,pred=pred,correct=int(pred==truth),invalid=int(not pred),fixed=int(prior!=truth and pred==truth),lost=int(prior==truth and pred!=truth),decisions=''.join(actions),fallback=sum(not parse(q)for q in seq[:-1]),revised=int(any(x['version']==2 for x in final['journal'])),n_frames=len(ids),events_nearby=int(coverage)if ids else '',source_indices=' '.join(map(str,ids)))
                rows.append(ev)
                views.append(dict(**ev,steps=[dict(prompt=s['prompt'],output=s['output'],images=s['hashes'])for s in seq]))
            for pair in sorted(set(v['pair']for v in labels.values())):
                a,b=sorted([v for v in rows if v['tag']==t and v['arm']==m and v['pair']==pair],key=lambda v:labels[v['clip']]['variant'])
                assert a['answer']!=b['answer']
                twins.append(dict(tag=t,cohort=cohort,query=a['query'],pair=pair,arm=m,a=a['clip'],b=b['clip'],ref=a['answer']+b['answer'],pred=(a['pred']or '-')+(b['pred']or '-'),hits=a['correct']+b['correct'],both=a['correct']*b['correct'],unchanged=int(a['pred']==b['pred']!=''),neither=int(a['correct']+b['correct']==0)))
    if not rows:return
    for name,d in [('usage',usage),('trials',rows),('failures',[r for r in rows if not r['correct']]),('pairs',twins)]:dump(name,d)
    scored=[];changes=[];rng=np.random.default_rng(8241)
    draw=(rng.integers(0,4,(20000,3,4))+np.arange(3)[None,:,None]*4).reshape(20000,12)
    def val(r,metric):return sum(x[metric]for x in r)
    for team in ['all','hosted','open']+tags:
        for q in ['all']+questions:
            def match(r):return team in ['all',r['cohort'],r['tag']]and q in ['all',r['query']]
            rr=[r for r in rows if match(r)];tt=[r for r in twins if match(r)]
            if not rr:continue
            for m in arms:
                s=[r for r in rr if r['arm']==m];z=[r for r in tt if r['arm']==m];n=len(s)
                scored.append(dict(model=team,query=q,arm=m,n=n,correct=val(s,'correct'),pct=round(val(s,'correct')*100/n,2),pairs=len(z),both=val(z,'both'),same=val(z,'unchanged'),neither=val(z,'neither'),invalid=val(s,'invalid'),fixed=val(s,'fixed'),lost=val(s,'lost'),fallback=val(s,'fallback'),revised=val(s,'revised'),coverage=round(val(s,'events_nearby')*100/(8*n),1)if s[0]['n_frames']else ''))
            if q!='all':continue
            for a,b in combos:
                left=[r for r in rr if r['arm']==a];right=[r for r in rr if r['arm']==b]
                assert all((x['clip'],x['tag'])==(y['clip'],y['tag'])for x,y in zip(left,right))
                diff=[y['correct']-x['correct'] for x,y in zip(left,right)]
                means=np.array([np.mean([d for d,x in zip(diff,left)if x['pair']==g+str(j)])for g in questions for j in range(1,5)])
                lo,hi=np.percentile(means[draw].mean(axis=1)*100,[2.5,97.5])
                changes.append(dict(model=team,base=a,new=b,n=len(diff),fixed=diff.count(1),lost=diff.count(-1),delta=round(100*np.mean(diff),2),lower=round(lo,2),upper=round(hi,2)))
    dump('summary',scored);dump('paired_changes',changes)
    print([(v['arm'],v['correct'],v['n'],v['both']) for v in scored if v['model']==v['query']=='all'])
    data=dict(rows=views,models=models,methods=dict(zip(arms,names)),actions=catalog,clips={k:dict(**w,log=bank[k]['timeline'],measures=load('truth/'+k+'.json')['crossings'])for k,w in labels.items()})
    Path('data.js').write_text('const study='+json.dumps(data).replace('<',r'\u003c')+';',encoding='utf8')
if __name__=='__main__':run()
