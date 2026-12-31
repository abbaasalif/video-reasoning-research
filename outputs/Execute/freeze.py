"""Export historical predictions and isolated scoring keys from prior studies."""
from trial import *
import csv
def read(d):
    with open('../'+d+'/decisions.csv',encoding='utf-8-sig') as f:yield from csv.DictReader(f)
def dump(n,rows):Path(n+'.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows),'utf8')
results={}
for d in ['Actor','Pro']:
    for r in read(d):
        if r['arm'] in ('global32','tracked'):
            results[r['model'],r['id'],r['arm']]=dict(tag=r['model'],id=r['id'],condition=r['arm'],answer=r['pred'],study=d)
assert len(results)==2496
dump('prior_real',results.values())
s=[];keys=[]
for tier,d in [('fixed','Order'),('moving','Order/Challenge')]:
    for r in records(Path('..',d,'keys.jsonl')):
        keys.append(dict(id=tier+'_'+r['id'],target=r['target'],scene=r['scene'],reverse=r['reverse'],pattern=r['pattern']))
    for r in read(d):
        if r['arm'] in ('Y','G','D','E','F'):
            s.append(dict(id=tier+'_'+r['id'],tag=r['model'],condition=r['arm'],answer=r['answer']))
dump('prior_synthetic',s);dump('synthetic_keys',keys)
