"""Build a local, private results browser from scored rows and original requests."""
from pathlib import Path
from trial import *
import csv,shutil
def read(n):return list(csv.DictReader(open(n+'.csv',encoding='utf-8-sig')))
def rows(n):return records(Path(n+'.jsonl'))
rr=read('control_decisions')
tags=sorted(set(r['model'] for r in rr))
names={tag:rows('runs/'+tag)[0]['model'].split('/')[-1] for tag in tags}
req={r['id']+'_'+r['arm']:r['hashes'] for r in rows('requests')}
payload=dict(rows=rr,names=names,scores=read('results'),questions={r['id']:r for r in rows('tasks')},queries={r['id']:r for r in rows('queries')},req=req,sy=read('synthetic_results'),memo=rows('synthetic'),sd=read('synthetic_decisions'))
src=Path('../../work/exe/cache')
dst=Path('cache');dst.mkdir(exist_ok=True)
for h in set(h for hashes in req.values() for h in hashes):
    name=h+'.jpg'
    if not (dst/name).exists():shutil.copyfile(src/name,dst/name)
    assert hashlib.sha256((dst/name).read_bytes()).hexdigest()==h
template=Path('browser.txt').read_text('utf-8-sig')
Path('Study.html').write_text(template.replace('PAYLOAD',json.dumps(payload).replace('</','<\\/')),'utf8')
