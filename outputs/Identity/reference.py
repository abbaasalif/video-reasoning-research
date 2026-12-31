from score import *
data=read('viewer.json')
assert len(data)==720
stats=[]
for m in methods:
    for reference in ['Right','Tracker','Direct','Previous']:
        if reference=='Previous' and m=='hidden' or reference=='Direct' and m=='direct':continue
        for scene in ['all','real','rotation']:
            rr=[v for v in data if v['arm']==m and scene in ['all',v['scene']]]
            now={(r['model'],r['clip']):r['prediction'] for r in data if r['arm']=='direct'}
            baseline=lambda r:dict(Right='Right',Tracker=r['tracker'],Direct=now[r['model'],r['clip']],Previous=r['previous'])[reference]
            old=sum(baseline(r)==r['truth']for r in rr)
            new=sum(r['correct']for r in rr)
            diff=np.array([np.mean([r['correct']-int(baseline(r)==r['truth'])for r in rr if r['clip']==k]) for k in sorted({r['clip'] for r in rr})])
            lo,hi=np.percentile(np.random.default_rng(113).choice(diff,(20000,len(diff))).mean(1)*100,[2.5,97.5])
            stats.append(dict(method=m,reference=reference,scene=scene,n=len(rr),old=old,new=new,change_pp=round(diff.mean()*100,2),low=round(lo,2),high=round(hi,2)))
dump('reference',stats)
for s in stats:
    if s['method']=='evolve' and s['scene']=='all':print(s)

