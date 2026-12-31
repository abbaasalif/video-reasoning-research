from diagnose import *
from control import control
import tempfile,itertools,statistics
names=dict(zip(tags,['GPT-5.4 mini','GPT-6.3 Astra','Claude Sonnet 4.6','Claude Sonnet 5.6','Gemini 3.5 Flash Lite','Gemini 4 Neon','Qwen2.5-VL 3B','Qwen3-VL 2B','Qwen3.5 4B','Qwen4 35B-A3B','SmolVLM2 2.2B','Muse Glimmer 1.5 30B']))
methods=arms+['hidden']
past={(r['model'],r['clip'],r['arm']):r for r in csv.DictReader(open('previous.csv'))}
def replay(t):
    main=records(Path('runs',t+'.jsonl'))
    extra=records(Path('control',t+'.jsonl'))
    if len(main)!=132 or len(extra)!=12:return None,None
    index={(r['id'],r['arm'],r['phase']):r for r in main+extra}
    assert len(index)==144
    dec=read('decisions/'+t+'.json')
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp,t+'.jsonl')
        for gen in (rounds,control):
            if gen==control:path=Path(tmp,'controls',t+'.jsonl')
            for batch in gen(path):
                for q in batch:
                    r=index[q['id'],q['arm'],q['phase']]
                    assert all(r[k]==v for k,v in q.items()),(t,q['id'],q['arm'])
                    read_media(q)
                    append(path,r)
    assert read('decisions/'+t+'.json')==dec
    return index,dec
def trial(t,k,a,ix,dec):
    r=cases[k];track=tracks[k];d=diagnostic(k)
    base='evolve' if a=='hidden' else a
    c=resolve(ix,r,base,3)
    first=[ix[k,base,n] for n in range(1,len(c)+1)]
    actual=ix[k,a,3]
    pred=parse(actual)
    cues=[r['actions'][x] for x in c]
    mode='uniform' if base in ['direct','tools'] else 'adaptive' if base=='memory' else 'evolve'
    overview=r['indices'][mode]
    seen=set(overview)
    for v in cues:seen.update(v['frames'])
    if base in ['memory','evolve']:seen.update([track['offset'],*track['peaks'],r['info']['frames']-1])
    got=position(gold[k],pred)
    prev=past.get((t,k,a),{})
    fallback=sum(parse(u)==None for u in first)
    stopped=sum(parse(u)==None and u['output'].strip().upper() in list('ABCDEF') and u['output'].strip().upper() not in u['allowed'] for u in first)
    assert len(set(actual['hashes']))==len(actual['hashes'])
    correct=int(got==truth(k))
    diag='correct' if correct else 'other wrong endpoint'
    if not pred:diag='unparsed answer'
    elif a in ('memory','evolve','hidden'):
        if d['stitched']==got:diag='agreed with correct track' if correct else 'agreed with wrong track'
        elif d['stitched']==truth(k):diag='departed from correct track'
        elif correct:diag='recovered from wrong track'
    elif not correct:diag='wrong direct answer' if a=='direct' else 'wrong with path' if set(c)&set('BC') else 'wrong without path'
    row=dict(model=t,clip=k,scene='rotation' if 'rotate' in k else 'real',prior_demo=int(k in ['shell_game-0001','shell_game_rotate-0047']),arm=a,truth=truth(k),letter=pred or '',prediction=got,correct=correct,previous=prev.get('prediction',''),change=correct-int(prev['correct']) if prev else '',choices=''.join(c),requested=' '.join(parse(u) or (u['output'].strip() if len(u['output'].strip())==1 else '?') for u in first),fallback=fallback,blocked=stopped,duplicate=0,invalid=int(not pred),seen=len(seen),gap=int(max(np.diff(sorted(seen)))),guidance=dec['selected']['trial'] if base=='evolve' else '',tracker=d['stitched'],agreement=int(d['stitched']==got),conflict=int(r['conflict']),diagnosis=diag)
    return row,dict(**row,sheets=actual['hashes'],summaries=[v['summary'] for v in cues],prompt=actual['prompt'],question=r['question'],indices=overview,output=actual['output'])
def observe():
    rows=[];viewer=[];probes=[];usage=[]
    for t in tags:
        ix,dec=replay(t)
        if ix is None:continue
        for p in dec['probes']:
            probes.append(dict(model=t,hint=p['trial'],score=p['score'],selected=int(p==dec['selected']),actions=' '.join(v['first']+v['second'] for v in p['evidence'])))
        for k in sorted(gold):
            for a in methods:
                row,obj=trial(t,k,a,ix,dec)
                rows.append(row);viewer.append(obj)
        for a in methods+['calibration']:
            group=[v for v in ix.values() if v['arm']==a or a=='calibration' and v['arm'].startswith('cal_')]
            def units(v,inp):
                u=v.get('usage',v)
                return u.get('input_tokens',u.get('promptTokenCount',0)) if inp else u.get('output_tokens',u.get('candidatesTokenCount',0)+u.get('thoughtsTokenCount',0))
            usage.append(dict(model=t,checkpoint=group[0]['model'],arm=a,calls=len(group),inputs=sum(units(v,1) for v in group),outputs=sum(units(v,0) for v in group),revision=group[0].get('revision',''),quant=group[0].get('quant',''),invalid_steps=sum(not parse(v) for v in group)))
    for a,group in [('trials',rows),('failures',[r for r in rows if not r['correct']]),('probes',probes),('usage',usage)]:dump(a,group)
    Path('viewer.json').write_text(json.dumps(viewer))
    return rows
def tables(rows):
    scores=[];pairs=[];clips=[]
    for name,ts in [('all',tags),('hosted',tags[:6]),('open',tags[6:])]+[(t,[t])for t in tags]:
        sub=[r for r in rows if r['model'] in ts]
        if not sub:continue
        sets={a:[r for r in sub if r['arm']==a] for a in methods}
        for a,rr in sets.items():
            n=len(rr);ok=sum(r['correct']for r in rr)
            hits=lambda key,val:sum(r['correct'] for r in rr if r[key]==val)
            scores.append(dict(model=name,arm=a,n=n,correct=ok,rate=round(ok*100/n,2),prior=ok-sum(r['change']for r in rr) if a!='hidden' else '',real=hits('scene','real'),rotation=hits('scene','rotation'),other_ten=hits('prior_demo',0),**{f:sum(r[f] for r in rr) for f in ['agreement','duplicate','blocked','invalid','fallback']},left=sum(r['prediction']=='Left' for r in rr),center=sum(r['prediction']=='Center' for r in rr),right=sum(r['prediction']=='Right' for r in rr),mean_views=round(statistics.mean(r['seen'] for r in rr),1)))
        for a,b in list(itertools.combinations(methods,2))+[('previous',u) for u in arms]:
            x=sets[b] if a=='previous' else sets[a];y=sets[b]
            assert all(s['model']==r['model'] and s['clip']==r['clip'] for s,r in zip(x,y))
            change=[r['change'] if a=='previous' else r['correct']-s['correct'] for s,r in zip(x,y)]
            diff=[np.mean([v for v,r in zip(change,y) if r['clip']==k]) for k in sorted(gold)]
            low,high=np.percentile(np.random.default_rng(113).choice(diff,(20000,12)).mean(1)*100,[2.5,97.5])
            pairs.append(dict(model=name,base=a,new=b,n=len(x),rescued=change.count(1),regressed=change.count(-1),same_score=change.count(0),pp=round(100*np.mean(diff),2),low=round(low,2),high=round(high,2)))
    for k in sorted(gold):
        clips.append(dict(**diagnostic(k),**{a:sum(r['correct'] for r in rows if r['clip']==k and r['arm']==a) for a in methods}))
    dump('summary',scores);dump('paired',pairs);dump('per_clip',clips)
    for r in scores:
        if r['model'] in ['all','hosted','open']:print(*(r[j]for j in ['model','arm','n','correct','real','rotation','agreement','invalid']))
if __name__=='__main__':tables(observe())
