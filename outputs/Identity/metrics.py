"""Paired and descriptive diagnostic summaries for the frozen panel."""
from score import *
rows=read('viewer.json')
groups=[('all',tags),('hosted',tags[:6]),('open',tags[6:])]+[(t,[t])for t in tags]
records_out=[];delta=[];flow=[];byclip=[];routing=[]
def right(rr):return sum(r['correct'] for r in rr)
def crit(t):return t['seed']['verified'] and not any(seg[2]for seg in t['segments']) and t['scores']['forward']==t['scores']['reverse']==t['scores']['stitched']
for name,group in groups:
    ix={(r['model'],r['clip'],r['arm']):r for r in rows if r['model'] in group}
    if not ix:continue
    for a in methods:
        pairs=[(ix[t,k,'direct'],v) for (t,k,m),v in ix.items() if m==a]
        subset=[v for _,v in pairs]
        for w,s in [('all',subset),('real',[r for r in subset if r['scene']=='real']),('rotation',[r for r in subset if r['scene']=='rotation'])]:
            if not s:continue
            hits=sum(r['tracker']==r['truth'] for r in s)
            agree_good=sum(r['agreement'] and r['correct'] for r in s)
            agree_bad=sum(r['agreement'] and not r['correct'] for r in s)
            flow.append(dict(model=name,arm=a,scene=w,n=len(s),correct=right(s),tracker_correct=hits,agreed_correct=agree_good,agreed_wrong=agree_bad,recovered=right(s)-agree_good,departed_correct=hits-agree_good,alternate_wrong=len(s)-hits-agree_bad-right(s)+agree_good,blocked=sum(r['blocked']for r in s),fallback=sum(r['fallback']for r in s)))
        counts=Counter(r['letter'] for r in subset);pos=Counter(r['prediction']for r in subset)
        def avg(p):return np.mean([r['correct'] for r in subset if r['truth']==p])
        records_out.append(dict(model=name,arm=a,n=len(subset),A=counts['A'],B=counts['B'],C=counts['C'],left=pos['Left'],center=pos['Center'],right=pos['Right'],balanced_accuracy=round(100*np.mean(list(map(avg,positions))),2),calls_with_path=sum(bool(set(r['choices'])&set('BC'))for r in subset),identical_to_evolved=sum(r['sheets']==ix[r['model'],r['clip'],'evolve']['sheets'] and r['prompt']==ix[r['model'],r['clip'],'evolve']['prompt'] for r in subset)))
        if a in ('memory','evolve'):
            routed=[v if crit(tracks[v['clip']]) else d for d,v in pairs]
            routing.append(dict(model=name,arm=a,n=len(pairs),assisted=sum(crit(tracks[r['clip']])for r in subset),always_direct=sum(d['correct'] for d,v in pairs),always_assisted=right(subset),posthoc_routed=right(routed)))
        if a in ('tools','memory','evolve'):
            # Differential gain controls for changes in direct results between runs.
            diff=np.array([np.mean([v['change']-d['change'] for d,v in pairs if v['clip']==k]) for k in sorted(gold)])
            lo,hi=np.percentile(np.random.default_rng(113).choice(diff,(20000,12)).mean(1)*100,[2.5,97.5])
            delta.append(dict(model=name,arm=a,n=len(pairs),old_gain=sum(v['correct']-v['change']-d['correct']+d['change'] for d,v in pairs),new_gain=sum(v['correct']-d['correct'] for d,v in pairs),difference_pp=round(100*diff.mean(),2),low=round(lo,2),high=round(hi,2)))
for k in sorted(gold):
    t=tracks[k]
    for a,b,dis,j,s1,s2 in t['segments']:
        if dis:byclip.append(dict(clip=k,start_frame=a+t['offset'],end_frame=b+t['offset'],selected=['forward','reverse'][j],forward_cost=s1,reverse_cost=s2))
for file,data in [('bias',records_out),('changes',delta),('adherence',flow),('intervals',byclip),('posthoc',routing)]:dump(file,data)
print('No-dispute route', [label(k) for k in sorted(gold) if crit(tracks[k])])
print('Agreement with specialist')
for r in flow:
    if r['model']=='all' and r['scene']=='all':print(r['arm'],r['agreed_correct'],r['agreed_wrong'],r['recovered'],r['departed_correct'])

