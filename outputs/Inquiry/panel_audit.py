"""Coverage and worst-case bounds for the original panel, without imputing missing outcomes."""
from stage import *
import collections,csv
def audit_coverage():
    lock_time=load('inference.json')['utc'];data=load('requests.json');keys=load('keys.json')
    inventory=[];outcomes=[];journal=[]
    for t in tags:
        log=records(Path('runs',t+'.jsonl'))
        rows={(r['id'],r['arm']):r for r in log}
        assert len(log)==len(rows)<=640
        available={}
        for phase in (1,2,3):
            expected=list(generate(data,rows,phase))
            for req in expected:
                k=req['id'],req['arm']
                if k in rows:
                    assert all(rows[k][field]==v for field,v in req.items())
                    assert rows[k]['utc']>=lock_time
                    available[k]=rows[k]
            if len(rows)<sum([64,256,320][:phase]):break
        assert set(rows)==set(available)
        for row in log:
            journal.append(dict(model=t,version=row['model'],id=row['id'],arm=row['arm'],phase=row['phase'],parsed=parse(row)or'',stop=row['stop'],utc=row['utc'],hashes=' '.join(row['hashes'])))
        correct={(k,a):int(parse(row)==keys[k]['answer'])for (k,a),row in rows.items() if a in arms}
        shared=[k for k in keys if all((k,a)in correct for a in arms)]
        compared=[k for k in keys if (k,'active') in correct and (k,'uniform')in correct]
        inventory.append(dict(model=t,complete=int(len(log)==640),responses=len(log),missing=640-len(log),plans=sum(r['phase']==1 for r in log),reviews=sum(r['phase']==2 for r in log),answers=len(correct),common_items=len(shared),**{'common_'+a:sum(correct[k,a]for k in shared)for a in arms},matched=len(compared),matched_active=sum(correct[k,'active']for k in compared),matched_uniform=sum(correct[k,'uniform']for k in compared)))
        for k in keys:
            for a in arms:
                r=rows.get((k,a))
                outcomes.append(dict(model=t,id=k,arm=a,observed=int(r is not None),gold=keys[k]['answer'],prediction=(parse(r)or'?')if r else '',correct=correct.get((k,a),'')))
    for name,items in [('coverage',inventory),('all_outcomes',outcomes),('all_decisions',journal)]:
        with open(name+'.csv','w',encoding='utf-8-sig',newline='')as f:
            w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
    ranges={}
    for a in arms:
        rows=[r for r in outcomes if r['arm']==a]
        known=sum(r['correct']or 0 for r in rows);miss=sum(not r['observed']for r in rows)
        ranges[a]=[known,known+miss]
    bounds={a:[100*(ranges['active'][0]-hi)/768,100*(ranges['active'][1]-lo)/768]for a,(lo,hi)in ranges.items()if a!='active'}
    Path('bounds.json').write_text(json.dumps(dict(fixed_denominator=768,correct_min_max=ranges,active_minus_control_points=bounds),indent=1))
    print('Observed',sum(r['responses']for r in inventory),'answers',sum(r['answers']for r in inventory),'of 3840')
if __name__=='__main__':audit_coverage()
