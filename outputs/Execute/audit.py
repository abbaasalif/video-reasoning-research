"""Coverage, usage, paired localization failures and reversal analysis."""
from trial import *
from metrics import csvout
from collections import Counter,defaultdict
import csv
def table(n):return list(csv.DictReader(open(n+'.csv',encoding='utf-8-sig')))
def rows(n):return records(Path(n+'.jsonl'))
r=table('decisions')
tags=sorted(set(x['model'] for x in r))
q={x['id']:x for x in rows('queries')}
usage=[];fails=[];breakdown=[]
for tag in tags:
    for phase in ['runs','controls']:
        log=rows(phase+'/'+tag)
        if not log:continue
        row=log[0]
        for arm in sorted(set(v['arm'] for v in log)):
            a=[v for v in log if v['arm']==arm]
            usage.append(dict(tag=tag,arm=arm,model=row['model'],compute=row.get('device','API'),quant=row.get('quant',''),revision=row.get('revision',''),requests=len(a),inputs=sum(v.get('usage',v).get('input_tokens',0) for v in a),outputs=sum(v.get('usage',v).get('output_tokens',0) for v in a),cache_read=sum(v.get('usage',{}).get('cache_read_input_tokens',0) for v in a),cache_write=sum(v.get('usage',{}).get('cache_creation_input_tokens',0) for v in a),stops=json.dumps(Counter(v['stop'] for v in a)),first=min(v['utc'] for v in a),last=max(v['utc'] for v in a)))
    for x in r:
        if x['model']!=tag:continue
        uid=x['id'];v=json.loads(x['times'])
        t=ord(x['target'])-64
        correct=x['strict']==x['target']
        if correct:reason='correct'
        elif not v:reason='unparseable map'
        elif not v[0] and not q[uid]['start']:reason='missing reference'
        elif not v[t]:reason='missing target'
        elif v[t]==v[0] and not q[uid]['start']:reason='same view'
        elif x['target'] not in x['candidates'] and x['status']!='tie':reason='wrong side'
        elif x['status']=='tie':reason='tied first'
        else:reason='nearer distractor'
        fails.append(dict(model=tag,id=uid,origin=x['origin'],source=x['source'],reason=reason,direct=x['direct'],strict=x['strict'],target=x['target'],times=x['times']))
    for origin in ['authored','original']:
        z=[x for x in r if x['model']==tag and x['origin']==origin]
        breakdown.append(dict(tag=tag,origin=origin,invalid_direct=sum(x['direct']=='?' for x in z),direct_abstain=sum(x['direct']!='?' and x['direct'] not in q[x['id']]['letters'] for x in z),strict_attempted=sum(x['strict']!='?' for x in z),direct_correct=sum(x['direct']==x['target'] for x in z),strict_correct=sum(x['strict']==x['target'] for x in z),hybrid_rescued=sum(x['hybrid']==x['target'] and x['direct'] not in q[x['id']]['letters'] for x in z),hybrid_corrected_wrong=sum(x['hybrid']==x['target']!=x['direct'] and x['direct'] in q[x['id']]['letters'] for x in z),hybrid_lost=sum(x['hybrid']!=x['target']==x['direct'] for x in z)))
csvout('usage',usage);csvout('map_audit',fails);csvout('breakdown',breakdown)

