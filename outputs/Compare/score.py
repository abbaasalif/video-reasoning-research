"""Replay and score all complete model traces. Labels enter only at this point."""
from repair import *
from robust import explicit
from collections import Counter
import csv,math,itertools,statistics,tempfile
import numpy as np
names=dict(zip(tags,['GPT-5.4 mini','GPT-6.3 Astra','Claude Sonnet 4.6','Claude Sonnet 5.6','Gemini 3.5 Flash Lite','Gemini 4 Neon','Qwen2.5-VL 3B','Qwen3-VL 2B','Qwen3.5 4B','Qwen4 35B-A3B','SmolVLM2 2.2B','Muse Glimmer 1.5 30B']))
def dump(name,rows):
    if not rows:return
    with open(name+'.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def key(r):return r['id'],r['arm'],r['phase']
def replay(tag):
    fixed=tag in ['gemini','claude']
    p=Path('audit' if tag=='gemini' else 'corrected' if fixed else 'runs',tag+'.jsonl')
    allrows=records(p); idx={key(r):r for r in allrows}
    assert len(idx)==len(allrows)==132
    policy.parse=explicit if tag=='gemini' else extract if fixed else initial
    # Reconstruct every downstream request from its actual preceding actions.
    with tempfile.TemporaryDirectory() as d:
        temp=Path(d,tag+'.jsonl')
        decisions=Path('decisions',tag+'.json')
        expected=json.loads(decisions.read_text())
        for batch in rounds(temp):
            for task in batch:
                row=idx[key(task)]
                assert same(row,task),(tag,key(task))
                read_media(row)
                append(temp,row)
        assert json.loads(decisions.read_text())==expected
    retries=records(Path('retries',tag+'.jsonl'))
    for r in retries:
        old=idx[key(r)]
        assert old['phase']==3 and not old['output'].strip() and old['stop'] in ['MAX_TOKENS','incomplete','max_tokens']
        assert same(r,{k:old[k] for k in ('id','arm','phase','hashes','prompt','allowed')})
        if extract(r):idx[key(r)]=r
    return idx,expected
def observe():
    cases=json.loads(Path('cases.json').read_text())
    goldfile=Path('gold.json')
    if not goldfile.exists():
        raw=json.loads(Path('../VSTAT/questions.json').read_text())
        goldfile.write_text(json.dumps({r['id']:dict(answer=r['answer'],choices=r['choices']) for r in raw if r['id'] in cases and cases[r['id']]['split']=='test'},indent=2))
    gold=json.loads(goldfile.read_text())
    assert len(gold)==12
    results=[];responses=[];probes=[]
    for t in tags:
        if len(records(Path('runs',t+'.jsonl')))!=132:continue
        idx,dec=replay(t)
        for z in dec['probes']:
            probes.append(dict(model=t,candidate=z['trial'],score=z['score'],selected=int(z==dec['selected']),choices=' '.join(str(ev['first'] or '?')+str(ev['second'] or '?') for ev in z['evidence'])))
        for k,g in sorted(gold.items()):
            c=cases[k]
            assert c['split']=='test'
            for arm in arms:
                acts=[];flags=[];messages=[];fallback=0;lost=0;flow=0
                inds=c['indices']['uniform' if arm in ['direct','tools'] else 'adaptive' if arm=='memory' else 'evolve']
                viewed=set(inds)
                for n in ([] if arm=='direct' else [1,2]):
                    r=idx[k,arm,n];letter=policy.parse(r)
                    if not letter:fallback+=1;letter='D' if n==1 else 'F'
                    o=branch(c,n,letter);acts.append(letter);messages.append(o['summary'])
                    viewed.update(o['frames'])
                    if letter in 'ABC':
                        flow+=1;lost+=int(o['lost']);flags.append(o['flag'])
                    else:flags.append('window')
                    if arm in ['memory','evolve']:viewed.update(m['frame'] for m in c['recall'][str(n)+letter])
                a=idx[k,arm,3];value=explicit(a)
                pos=lambda l:g['choices']['ABC'.index(l)] if l else 'Invalid'
                dup=int(bool(acts) and acts[0]==acts[1] and acts[0] in 'DEF')
                row=dict(model=t,clip=k,scene='rotation' if 'rotate' in k else 'real',prior_demo=int(k in ['shell_game_rotate-0047','shell_game-0001']),arm=arm,truth=pos(g['answer']),letter=value or '',prediction=pos(value),correct=int(value==g['answer']),choices=''.join(acts),flow=flow,lost=lost,duplicate=dup,fallback=fallback,flags=' / '.join(flags),seen=len(viewed),gap=max(np.diff(sorted(viewed))).item(),guidance=dec['selected']['trial'] if arm=='evolve' else '',policy=c['selection']['winner'] if arm=='evolve' else '',invalid=int(not value))
                results.append(row)
                responses.append(dict(**row,sheets=a['hashes'],summaries=messages,question=c['question'],indices=inds,prompt=a['prompt']))
    assert len(results)%48==0
    dump('trials',results);dump('failures',[r for r in results if not r['correct']]);dump('probes',probes)
    Path('viewer.json').write_text(json.dumps(responses))
    return results
def table(rows):
    report=[]
    for t in tags+['hosted','open','all']:
        group=[t] if t in tags else tags[:6] if t=='hosted' else tags[6:] if t=='open' else tags
        rr=[r for r in rows if r['model'] in group]
        if not rr:continue
        for arm in arms:
            sub=[r for r in rr if r['arm']==arm]
            counts=lambda key:sum(r[key] for r in sub)
            pos=Counter(r['prediction'] for r in sub)
            report.append(dict(model=t,arm=arm,n=len(sub),correct=counts('correct'),rate=round(100*counts('correct')/len(sub),2),real=sum(r['correct'] for r in sub if r['scene']=='real'),rotation=sum(r['correct'] for r in sub if r['scene']=='rotation'),other_ten=sum(r['correct'] for r in sub if not r['prior_demo']),**{k:counts(k) for k in ['flow','lost','duplicate','fallback','invalid']},left=pos['Left'],center=pos['Center'],right=pos['Right'],mean_seen=round(statistics.mean(r['seen'] for r in sub),1)))
    dump('summary',report)
    return report
def pairs(rows):
    records0=[]
    for group,ts in [('all',tags),('hosted',tags[:6]),('open',tags[6:])]+[(t,[t]) for t in tags]:
        idx={(r['model'],r['clip'],r['arm']):r for r in rows if r['model'] in ts}
        if not idx:continue
        for a,b in itertools.combinations(arms,2):
            transitions=[(r,idx[t,k,b]) for (t,k,m),r in idx.items() if m==a]
            delta=[y['correct']-x['correct'] for x,y in transitions]
            byclip=[np.mean([y['correct']-x['correct'] for x,y in transitions if x['clip']==k]) for k in sorted({r['clip'] for r,s in transitions})]
            v=np.array(byclip)
            sim=np.random.default_rng(113).choice(v,(20000,len(v))).mean(1)
            lo,hi=np.percentile(sim,[2.5,97.5])
            records0.append(dict(model=group,base=a,new=b,n=len(delta),rescued=delta.count(1),regressed=delta.count(-1),unchanged=delta.count(0),same_inputs=sum(x['sheets']==y['sheets'] and x['prompt']==y['prompt'] for x,y in transitions),changed_same_inputs=sum(x['sheets']==y['sheets'] and x['prompt']==y['prompt'] and x['letter']!=y['letter'] for x,y in transitions),delta_pp=round(100*sum(delta)/len(delta),2),low_pp=round(100*lo,2),high_pp=round(100*hi,2)))
    dump('paired',records0)
if __name__=='__main__':
    results=observe();table(results);pairs(json.loads(Path('viewer.json').read_text()))
    print('Scored',len(results),'decisions')
