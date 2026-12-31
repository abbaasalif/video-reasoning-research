"""Offline decision rules. No correctness information is used for selection."""
from diagnostics import *
rr=[];summary=[]
for x in cases:
    i=x['id'];t=x['model']
    wide=ixrows[t,i,'global32'];zoom=ixrows[t,i,'tracked'];actor=ixrows[t,i,'actor']
    for rule,take in [
        ('retry_abstain',wide['result'] in ('abstain','invalid')),
        ('zoom_if_changed',bool(int(zoom['changed_pixels']))),
        ('full_track',int(zoom['zoomed'])==16)]:
        pick=zoom if take else wide
        rr.append(dict(**pick,rule=rule,uses_replay=int(take)))
csvout('routing',rr)
for tag in sorted({r['model'] for r in rr})+['pool']:
    for rule in ['retry_abstain','zoom_if_changed','full_track']:
        a=[dict(r,hit=int(r['hit']),arm=rule) for r in rr if (tag=='pool' or r['model']==tag) and r['rule']==rule]
        w=[dict(r,hit=int(r['hit'])) for r in rows if (tag=='pool' and r['model']!='native' or r['model']==tag) and r['arm']=='global32']
        for sub,b in subsets(a).items():
            if sub not in ['original','pairs','balanced']:continue
            comp=contrast(b+subsets(w)[sub],'global32',rule,sub,tag)
            summary.append(dict(**comp,correct=sum(r['hit'] for r in b),replays=sum(r['uses_replay'] for r in b)))
csvout('policies',summary)
