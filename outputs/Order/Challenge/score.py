"""Audit media hashes, answer keys, paired outcomes, tool calls, and treatment effects."""
from protocol import *
from collections import Counter,defaultdict
import csv
names=dict(gpt='GPT-5.4 mini',astra='GPT-6.3 Astra',claude='Sonnet 4.6',sonnet='Sonnet 5.6',gemini='Gemini 3.5 Flash-Lite',neon='Gemini 4 Neon',qwen25='Qwen2.5-VL 3B',qwen3='Qwen3-VL 2B',qwen35='Qwen3.5 4B',qwen4='Qwen4 35B-A3B',smol='SmolVLM2 2.2B',muse='Muse Glimmer 1.5 30B')
conditions=dict(X='Clean sheets',Y='Masked sheets',C='Separate masked images',D='Python',E='Guided Python',F='Restored sheets',G='Restored + tracks',A='Clean video',B='Masked video')
def export(filename,rows):
    if not rows:return
    with open(filename+'.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def parse(s):
    s=s.replace('*','').replace('`','').strip().upper()
    if not s:return '--'
    last=s.splitlines()[-1].strip()
    match=re.fullmatch(r'(?:THE )?(?:(?:FINAL )?ANSWER(?: IS)?\s*[:=]?\s*)?[\[(]?([RGBY?])[, /\-→]*([RGBY?])[\]).! ]*',last)
    return ''.join(match.groups()) if match else '--'
def load_runs(tag):
    first=records(Path('final',tag+'.jsonl'))
    corrections=records(Path('corrections',tag+'.jsonl'))
    by={(r['id'],r['arm']):r for r in first}
    assert len(by)==len(first)
    assert len(corrections)==len({(r['id'],r['arm']) for r in corrections})
    for x in corrections:
        idx=x['id'],x['arm'];old=by[idx]
        assert old['calls'][0]==x['calls'][0] and old['tool']['feedback']!=x['tool']['feedback']
        by[idx]=x
    return by
def checkkeys():
    gold={r['id']:r for r in records(Path('keys.jsonl'))}
    assert sorted(gold)==cases() and len(gold)==24
    scenes=defaultdict(list);diagnostics=[]
    for uid,row in gold.items():
        x,m,r,memo=pixels(uid)
        assert digest(x)==row['clean'] and digest(m)==row['mask']
        assert np.all(((x==m).all(axis=-1))|((m==0).all(axis=-1)))
        scenes[row['scene']].append(uid)
        lo=[(t,c) for t,c in row['events'] if t<row['anchor']][-2]
        hi=[(t,c) for t,c in row['events'] if t>row['anchor']][1]
        assert lo[1]+hi[1]==row['target']
        found=sorted((int(t),c) for c,ts in re.findall(r'([RGBY]) gate candidate frames \[([0-9, ]*)\]',memo) for t in ts.split(', ') if t)
        flash=json.loads(memo.split('frames ')[1].split('.')[0])
        t=int(flash[1]) if len(flash)==3 else -1
        before=[c for a,c in found if a<t];after=[c for a,c in found if a>t]
        rule=(before[-2] if len(before)>1 else '?')+(after[1] if len(after)>1 else '?')
        diagnostics.append(dict(id=uid,scene=row['scene'],target=row['target'],anchor=row['anchor'],detected=t,flash_hit=int(t==row['anchor']),true_hits=str(row['events']),memo=memo,recalled=len(set(found)&set(map(tuple,row['events']))),proposed=len(found),rule=rule,rule_hit=int(rule==row['target'])))
    assert len(scenes)==12 and set(Counter(x['target'] for x in gold.values()).values())=={2}
    for a,b in scenes.values():
        assert gold[a]['target']==gold[b]['target'][::-1] and gold[a]['reverse']!=gold[b]['reverse']
        for j in [0,1]:assert np.array_equal(pixels(a)[j],pixels(b)[j][::-1])
    export('tracking',diagnostics)
    return gold
def effect(rows,members,group,a,b):
    by={(r['model'],r['id'],r['arm']):r for r in rows}
    ds=[];gain=loss=0
    for j in range(1,13):
        arr=[r for r in rows if r['model'] in members and r['scene']==j and r['arm']==a]
        assert len(arr)==2*len(members)
        d=[by[x['model'],x['id'],b]['hit']-x['hit'] for x in arr]
        gain+=d.count(1);loss+=d.count(-1);ds.append(np.mean(d))
    rng=np.random.default_rng(714)
    lo,hi=np.percentile(np.array(ds)[rng.integers(0,12,(10000,12))].mean(1)*100,[2.5,97.5])
    return dict(group=group,base=a,other=b,n=len(members)*24,gained=gain,lost=loss,delta_pp=round(np.mean(ds)*100,2),lo=round(lo,2),hi=round(hi,2))
def score():
    gold=checkkeys();raw=[];status=[];versions=[];complete=[];summary=[];pairs=[];patterns=[];totals=[];errors=[]
    for tag in TAGS:
        run=load_runs(tag);want=set(jobs(tag));assert set(run)<=want
        status.append(dict(model=tag,planned=len(want),observed=len(run),missing=len(want)-len(run),video='image controls only' if 'A' not in arms(tag) else 'supported',done=int(set(run)==want)))
        if not run:continue
        full=set(run)==want
        if full:complete.append(tag)
        meta=next(iter(run.values()))['calls'][0]
        versions.append(dict(tag=tag,name=names[tag],engine=meta.get('engine',meta.get('transformers','API')),model=meta['model'],revision=meta.get('revision',''),dtype=meta.get('dtype',''),quant=meta.get('quant',''),device=meta.get('device','hosted'),versions=' | '.join(sorted(set(c['model'] for r in run.values() for c in r['calls'])))))
        for (uid,a),r in sorted(run.items()):
            g=gold[uid];t=g['target'];calls=r['calls'];pred=parse(r['output']);tool=r['tool']
            assert tag==r['tag'] and digest(media(uid,a))==r['hash']
            assert len(calls)==1+(a in 'DE') and r['output']==calls[-1]['output']
            assert calls[0]['prompt']==prompt(uid,a) and bool(tool)==(a in 'DE')
            if tool:
                assert calls[-1]['prompt']==prompt(uid,a,tool['feedback'])
                if tool['status']=='error':errors.append(dict(tag=tag,id=uid,arm=a,error=tool['feedback'].split('Output:')[-1].strip()))
            if tag in TAGS[6:]:assert all(c['device']==meta['device'] for c in calls)
            raw.append(dict(model=tag,arm=a,id=uid,scene=g['scene'],reverse=int(g['reverse']),pattern=g['pattern'],hidden=g['hidden'],target=t,answer=pred,hit=int(pred==t),before=int(pred[0]==t[0]),after=int(pred[1]==t[1]),invalid=int(pred=='--'),abstain=int('?' in pred),swap=int(pred==t[::-1]),tool=tool['status'] if tool else '',code_limit=int(tool is not None and calls[0]['stop'] in ['limit','length','max_tokens','MAX_TOKENS','incomplete']),answer_limit=int(calls[-1]['stop'] in ['limit','length','max_tokens','MAX_TOKENS','incomplete']),strict=int(r['output'].strip().upper()==t),calls=len(calls)))
        if not full:continue
        for a in arms(tag):
            z=[x for x in raw if x['model']==tag and x['arm']==a]
            assert len(z)==24
            solved=repeat=0
            for j in range(1,13):
                f,b=sorted([x for x in z if x['scene']==j],key=lambda x:x['reverse'])
                both=f['hit']*b['hit'];same=int(f['answer']==b['answer'] and re.fullmatch('[RGBY]{2}',b['answer']) is not None)
                solved+=both;repeat+=same
                pairs.append(dict(model=tag,arm=a,scene=j,forward=f['id'],reverse=b['id'],target=f['target'],f_ans=f['answer'],r_ans=b['answer'],solved=both,unchanged=same))
            stat={k:sum(x[k] for x in z) for k in ['hit','before','after','invalid','abstain','swap','strict','code_limit','answer_limit','calls']}
            printed=[x for x in z if x['tool']=='printed']
            summary.append(dict(model=tag,arm=a,n=len(z),**stat,both_orders=solved,unchanged=repeat,printed=len(printed),right_if_printed=sum(x['hit'] for x in printed),errors=sum(x['tool']=='error' for x in z)))
            for factor in ['pattern','hidden','reverse']:
                for level in sorted(set(x[factor] for x in z)):
                    zz=[x for x in z if x[factor]==level]
                    patterns.append(dict(model=tag,arm=a,factor=factor,level=level,n=len(zz),hit=sum(x['hit'] for x in zz)))
    partial=[]
    for tag in TAGS:
        if tag in complete:continue
        for a in arms(tag):
            z=[x for x in raw if x['arm']==a and x['model']==tag]
            if z:partial.append(dict(model=tag,arm=a,n=len(z),hit=sum(x['hit'] for x in z),invalid=sum(x['invalid'] for x in z),printed=sum(x['tool']=='printed' for x in z)))
    export('partial',partial)
    for a in conditions:
        z=[x for x in summary if x['arm']==a]
        if z:totals.append(dict(arm=a,name=conditions[a],models=len(z),**{k:sum(x[k] for x in z) for k in list(z[0])[2:]}))
    effects=[]
    for group,members in [('all',complete),('hosted',[t for t in complete if t in TAGS[:6]]),('open',[t for t in complete if t in TAGS[6:]])]+[(k,[k]) for k in complete]:
        for a,b in ['XY','YC','YD','YE','YF','YG','DE','EG','FG','AB','BY','BG','BC','AX']:
            matched=[k for k in members if a in arms(k) and b in arms(k)]
            if matched:effects.append(effect(raw,matched,group,a,b))
    for key,data in dict(decisions=raw,completion=status,models=versions,summary=summary,totals=totals,reversal=pairs,effects=effects,strata=patterns,tool_errors=errors).items():export(key,data)
    print('Finished',complete,'decisions',len(raw))
if __name__=='__main__':score()
