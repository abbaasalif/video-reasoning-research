"""Compare timing and QA outcomes with bootstrap resampling at video level."""
from score import *
pairs=read('timing_comparison')
responses=read('search_decisions')
tasks=index('tasks')
out=[];changes=[]
for tag,z in split(pairs,'source').items():
    a={r['group']:r for r in z if r['method']=='semantic'}
    b={r['group']:r for r in z if r['method']=='adaptive'}
    vals={k:float(a[k]['tiou'])-float(b[k]['tiou']) for k in a}
    clips=list(split(list(a.values()),'key').values())
    ids=picks(len(clips))
    shift=np.array([sum(vals[r['group']] for r in c) for c in clips])
    sizes=np.array([len(c) for c in clips])
    lo,hi=np.percentile(shift[ids].sum(1)/sizes[ids].sum(1),[2.5,97.5])
    out.append(dict(source=tag,n=len(a),delta=round(mean(vals.values()),4),low=round(lo,4),high=round(hi,4)))
    for condition,op in [('higher',lambda x:x>0),('lower',lambda x:x<0),('same',lambda x:x==0)]:
        groups={g for g,v in vals.items() if op(v)}
        q=[r for r in responses if tasks[r['id']]['group'] in groups]
        if q:changes.append(dict(source=tag,overlap=condition,groups=len(groups),**compare(q,'semantic','persist')))
csvout('timing_effects',out);csvout('timing_and_answers',changes)

