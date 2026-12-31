"""Evaluate secondary same-image retry controls and compare *on the same misses*."""
from score import *
from controls import plan,parse
rows=[];covered=[]
for tag in fresh:
    ctrl=data('controls/'+tag)
    jobs=plan(data('runs/'+tag))
    if len(ctrl)!=len(jobs):
        print('Pending',tag,len(ctrl),len(jobs))
        continue
    covered.append(tag)
    output={(r['arm'],r['id']):r for r in ctrl}
    for job in jobs:
        assert all(output[job['arm'],job['id']][k]==v for k,v in job.items())
    for x in preds:
        if x['model']!=tag:continue
        r=x.copy()
        uid=x['id']
        r['eligible']=int(x['direct'] not in queries[uid]['letters'])
        for arm in ['recheck','forced','force_focus']:
            r[arm]=parse(output[arm,uid]['output']) if r['eligible'] else r['direct']
        rows.append(r)
csvout('control_decisions',rows)
results=[]
for tag,rs in [*group(rows,'model').items(),('all',rows)]:
    for name,part in {**group(rs,'origin'),**group(rs,'source'),**group(rs,'relation'),'all':rs}.items():
        if not part:continue
        sub=[x for x in part if x['eligible']]
        for arm in ['direct','retry','recheck','forced','force_focus','hybrid','backup']:
            lo,hi=interval(part,'retry',arm)
            flo,fhi=interval(part,'force_focus','forced')
            results.append(dict(force_focus_minus_forced_low=flo,force_focus_minus_forced_high=fhi,model=tag,split=name,arm=arm,n=len(part),correct=sum(x[arm]==x['target'] for x in part),eligible=len(sub),rescued=sum(x[arm]==x['target'] for x in sub),retry_wins=sum(x['retry']==x['target']!=x[arm] for x in part),retry_losses=sum(x['retry']!=x['target']==x[arm] for x in part),retry_minus_arm_low=lo,retry_minus_arm_high=hi))
csvout('control_results',results)
print('Controlled',covered)


