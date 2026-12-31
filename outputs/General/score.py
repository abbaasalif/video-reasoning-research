"""Offline replay and scoring, using the original immutable log and optional sensitivity parse."""
from audit import *
import csv,itertools,tempfile,statistics,collections,zipfile
import numpy as np
from collections import Counter
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def dump(name,rows):
    if not rows:return
    with open(name+'.csv','w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
models=dict(zip(tags,['GPT-5.4 mini','GPT-6.3 Astra','Claude Sonnet 4.6','Claude Sonnet 5.6','Gemini 3.5 Flash Lite','Gemini 4 Neon','Qwen2.5-VL 3B','Qwen3-VL 2B','Qwen3.5 4B','Qwen4 35B-A3B','SmolVLM2 2.2B','Muse Glimmer 1.5 30B']))
family_names=dict(cup_stacking='Cup stacking',funnel_ball='Funnel ball',keyboard='Keyboard',morse='Morse flashes',numberpad='Number pad',shuffle_puzzle='Shuffle puzzle')
case=load('cases.json')
labels=load('labels.json')
fams=list(family_names)
def check_frozen():
    freeze=load('freeze.json')
    for f,h in freeze['files'].items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
    assert len(labels)==24 and len(set(r['sha']for r in case.values()))==26
    for f in fams:
        assert sorted(x['answer']for x in labels.values() if x['family']==f)==list('ABCD')
    for k,l in labels.items():
        assert l['question']==case[k]['question'] and not any(key in case[k] for key in ['answer','choices','answer_index','source','family'])
from functools import lru_cache
@lru_cache(None)
def checked_image(h):
    read_media(dict(hashes=[h]))
def replay(tag):
    source=records(Path('runs',tag+'.jsonl'))
    if len(source)<420:return
    idx={(r['id'],r['arm'],r['phase']):r for r in source}
    assert len(source)==len(idx)==420
    with tempfile.TemporaryDirectory() as d:
        path=Path(d,tag+'.jsonl');n=0
        for jobs in rounds(path,idx):
            for q in jobs:
                row=idx[q['id'],q['arm'],q['phase']]
                assert all(row[k]==v for k,v in q.items()),(tag,q['id'],q['arm'],q['phase'])
                for h in row["hashes"]:checked_image(h)
                append(path,row);n+=1
        assert n==420
    return idx
def sheetpath(h):return ('cache/' if Path('cache',h+'.jpg').is_file() else 'derived/')+h+'.jpg'
def pages(r):
    return [r['uniform'],r['adaptive'],r['evolve'],*r['dense'],*r['ops'].values(),*(v['revision'] for v in r['ops'].values())]
def controls(ix,t,k,a):
    r=case[k];out=ix[k,a,4];gold=labels[k];ans=parse(out);audit=extra(out,r['question'])
    actions=action(r,ix,a,3 if a=='tools' else 4)if a in arms[5:]else []
    seq=[ix[k,a,j] for j in [1,2,3,4] if (k,a,j)in ix]
    fallback=sum(not parse(x) for x in seq[:-1] if 'allowed'in x)
    active=sum(v['version']==2 for v in out['journal'])
    code=out.get('execution',{})
    quality=''
    if a=='python':
        if not code['ok']:quality=code['error']
        elif re.sub(r'\s+','',code['code'])=='crop(frames(0,100),10,5,85,90)':quality='copied example'
        elif 'cv2.'in code['code']:quality='OpenCV'
        elif 'motion('in code['code']:quality='motion'
        elif 'crop('in code['code']:quality='crop'
        else:quality='sampling / grayscale'
    direct=parse(ix[k,'direct',4]);prior=parse(ix[k,'blind',4]);truth=gold['answer']
    current={x['h']:x for x in pages(r)}
    if code.get('ok'):current[code['h']]=code
    ids=set()
    for h in out['hashes']:
        for ref in current[h]['ids']:
            ids.update(int(n)for n in re.findall('[0-9]+',str(ref)))
    assert all(i>=0 and i<r['n'] for i in ids)
    reason='correct' if ans==truth else 'invalid reply' if not ans else 'no visual input' if a=='blind' else 'code failed' if a=='python' and not code.get('ok') else 'action fallback' if fallback else 'lost direct success' if direct==truth else 'matches wrong no-video answer' if ans==prior else 'wrong despite valid input'
    row=dict(model=t,group='hosted' if t in tags[:6] else 'open',family=gold['family'],clip=k,method=a,truth=truth,prediction=ans or '',correct=int(ans==truth),sensitivity=audit or '',sensitivity_correct=int(audit==truth),invalid=int(not ans),direct=direct or '',blind=prior or '',fixed=int(ans==truth and direct!=truth),broke=int(ans!=truth and direct==truth),agrees_blind=int(bool(ans) and ans==prior),actions=''.join(actions[:2]),edit=''.join(actions[2:]),revisions=active,fallback=fallback,program=quality,executed=int(code['ok']) if code else '',calls=len(seq),panels=12*len(out['hashes']),timestamps=len(ids),largest_gap_sec=round(max(np.diff(sorted(ids|{0,r['n']-1})))/r['fps'],2) if ids else '',pattern=reason)
    def view(x):
        return dict(step=x['phase'],prompt=x['prompt'],reply=x['output'],images=[sheetpath(h)for h in x['hashes']],valid=x.get('allowed',''),read=parse(x) or '' if 'allowed'in x else '',journal=x['journal'])
    return row,dict(**row,trace=[view(x)for x in seq])
def run():
    check_frozen()
    rows=[];viewer=[];usage=[];trials=[];cal=[];programs=[]
    for tag in tags:
        ix=replay(tag)
        if ix is None:continue
        dec=load('decisions/'+tag+'.json')
        for z in dec['probes']:cal.append(dict(model=tag,practice=z['name'],score=z['score'],selected=int(z==dec['winner']),dev_choices=' '.join(''.join(e['ops']) for e in z['events'])))
        for k in sorted(labels):
            for a in arms:
                row,v=controls(ix,tag,k,a)
                rows.append(row);viewer.append(v)
                if a=='python':
                    code=ix[k,a,4]['execution']
                    programs.append(dict(model=tag,clip=k,family=row['family'],execution=row['executed'],kind=row['program'],correct=row['correct'],fixed=row['fixed'],broke=row['broke'],code=code.get('code','')))
        for method in arms+['development']:
            g=[r for r in ix.values()if r['arm']==method or method=='development'and r['arm'].startswith('dev_')]
            u=[r.get('usage',r) for r in g]
            usage.append(dict(model=tag,version=g[0]['model'],revision=g[0].get('revision',''),quant=g[0].get('quant',''),method=method,calls=len(g),input_tokens=sum(v.get('input_tokens',v.get('promptTokenCount',0))for v in u),output_tokens=sum(v.get('output_tokens',v.get('candidatesTokenCount',0)+v.get('thoughtsTokenCount',0))for v in u),invalid_discrete=sum(not parse(r) for r in g if 'allowed'in r),empty=sum(not r['output'].strip()for r in g)))
        print(tag,'checked',len(ix),flush=True)
    if not rows:return
    for key,rr in [('trials',rows),('failures',[r for r in rows if not r['correct']]),('usage',usage),('calibration',cal),('programs',programs),('answer_audit',[r for r in rows if r['invalid']])]:dump(key,rr)
    Path('viewer.json').write_text(json.dumps(viewer))
    analyse(rows)
def ok(rows):return sum(r['correct']for r in rows)
def analyse(rows):
    rr=[];pairs=[];actions=[];loo=[];bi=[];bycase=[]
    for f in ['all']+fams:
        for m in ['all','hosted','open']+tags:
            subset=[r for r in rows if (f=='all'or r['family']==f)and(m=='all'or m==r['group']or m==r['model'])]
            if not subset:continue
            sets={a:[r for r in subset if r['method']==a]for a in arms}
            for a,g in sets.items():
                n=len(g);s=Counter(r['prediction']for r in g)
                val=lambda key:sum(r[key] for r in g)
                rr.append(dict(family=f,model=m,method=a,n=n,correct=ok(g),pct=round(100*ok(g)/n,2),audit_correct=val('sensitivity_correct'),fixed=val('fixed'),broke=val('broke'),invalid=val('invalid'),fallback=val('fallback'),revised=sum(r['revisions']>0 for r in g),executed=val('executed') if a=='python'else '',agrees_blind=val('agrees_blind'),distinct_times=round(val('timestamps')/n,2),**{letter:s[letter] for letter in 'ABCD'}))
                if a in arms[5:] and (m in ['all','hosted','open']or f=='all'):
                    freq=Counter(c for r in g for c in r['actions'])
                    actions.append(dict(family=f,model=m,method=a,n=2*n,**{k:freq[k] for k in catalog}))
            if f!='all':continue
            for a,b in [('direct','evolve'),('dense','evolve'),('memory','evolve'),('direct','python'),('direct','tools'),('direct','adaptive'),('direct','dense'),('blind','direct'),('blind','evolve'),('direct','memory'),('tools','memory'),('dense','memory'),('dense','tools'),('tools','evolve'),('adaptive','memory')]:
                x=sets[a];y=sets[b]
                assert all(u['clip']==v['clip']and u['model']==v['model'] for u,v in zip(x,y))
                diff=[v['correct']-u['correct'] for u,v in zip(x,y)]
                group=np.array([np.mean([change for change,v in zip(diff,y)if v['family']==name])for name in fams])
                lo,hi=np.percentile(np.random.default_rng(705).choice(group,(20000,6)).mean(1)*100,[2.5,97.5])
                valid=[i for i,(u,v) in enumerate(zip(x,y))if u['prediction']and v['prediction']]
                pairs.append(dict(model=m,base=a,new=b,n=len(diff),fixed=diff.count(1),broke=diff.count(-1),pp=round(np.mean(diff)*100,2),lo=round(lo,2),hi=round(hi,2),both_valid=len(valid),valid_pp=round(100*np.mean([diff[i]for i in valid]),2)if valid else '',sensitivity_pp=round(100*np.mean([v['sensitivity_correct']-u['sensitivity_correct']for u,v in zip(x,y)]),2)))
                for i,name in enumerate(fams):loo.append(dict(model=m,base=a,new=b,omitted=name,pp=round(100*np.delete(group,i).mean(),2)))
    for k,gold in labels.items():
        g=[r for r in rows if r['clip']==k]
        bycase.append(dict(clip=k,family=gold['family'],answer=gold['answer'],n_models=len(g)//8,**{a:ok([r for r in g if r['method']==a]) for a in arms},question=gold['question'].split('\n')[0],duration=round(case[k]['n']/case[k]['fps'],2)))
    for key,lst in [('summary',rr),('paired',pairs),('action_counts',actions),('leave_one_out',loo),('by_clip',bycase)]:dump(key,lst)
    print([(r['method'],r['correct'],r['n'])for r in rr if r['family']==r['model']=='all'])
if __name__=='__main__':run()


