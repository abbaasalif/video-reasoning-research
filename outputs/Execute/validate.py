"""Invariants for the executor, stimuli, score bundles and comparisons."""
from engine import *
from trial import *
from pathlib import Path
import csv,zipfile
from controls import plan
def read(p):return records(Path(p+'.jsonl'))
def table(p):return list(csv.DictReader(open(p+'.csv',encoding='utf-8-sig')))
ref=Event('ref',3,5)
events=[Event('A',0,2),Event('D',6,7),Event('A',8),Event('overlap',2,5),Event('touch',5)]
assert before(events,ref).name=='A' and after(events,ref).name=='D'
assert after(events,ref,2).t==8 and not before(events,ref,2)
assert duration(ref)==2 and between(events,5,8)==[events[1]]
assert after(events+[Event('tie',6)],ref)==None
assert parse_map('0 1 2 34',3) is None and parse_map('0 1 2',3) is None
assert solve([0,2,1],'after','AB',True)[0]=='B'
assert solve([0,2,1],'after','AB')[0] is None
assert solve([4,2,2],'before','AB')[0] is None
for c in range(128):
    for rel in ['before','after']:
        ix=window(c,rel)
        assert sorted(set(ix))==ix and len(ix)==min(16,c if rel=='before' else 127-c)
        assert all(j<c if rel=='before' else j>c for j in ix)
assert gate('Flash candidate frame 4. R center-line candidate frames [1, 5]. G center-line candidate frames [4].')=='RR'
assert gate('Flash candidate frames [1, 3].',True)=='??'
req={(x['id'],x['arm']):x for x in read('requests')}
assert all(set(r)=={'id','key','arm','prompt','hashes'} for r in req.values()) and len(req)==328
queries=read('queries')
assert len(set(q['source_sha'] for q in queries))==68
for q in queries:
    uid=q['id']
    assert req[uid,'direct']['hashes']==req[q['group'],'locate']['hashes']
    assert sorted(q['window'])==q['window']
    assert all(t<q['seconds'] if q['relation']=='before' else t>q['seconds'] for t in q['window_seconds'])
imgs={h for r in req.values() for h in r['hashes']}
for h in imgs:assert hashlib.sha256(Path('cache',h+'.jpg').read_bytes()).hexdigest()==h
if Path('../Execute-input.zip').exists():
    with zipfile.ZipFile('../Execute-input.zip') as z:
        assert z.testzip() is None
        assert set(z.namelist())=={'cache/'+h+'.jpg' for h in imgs}|{'open_vl.py','gguf.py','prepare_gguf.py','requests.jsonl','run8.py','trial.py','pro.py'}
        for f in z.namelist():assert z.read(f)==Path(f).read_bytes()
rows=table('control_decisions')
tags={r['model'] for r in rows}
assert len(rows)==104*len(tags)
n=0
for tag in tags:
    main=read('runs/'+tag)
    assert len(main)==len(req)
    jobs=plan(main)
    ctr=read('controls/'+tag)
    assert len(ctr)==len(jobs)
    n+=len(ctr)
    for r in rows:
        if r['model']==tag and not int(r['eligible']):assert r['retry']==r['recheck']==r['forced']==r['force_focus']==r['direct']
for r in table('results'):
    if r['model']=='all' and r['split']=='all':
        assert int(r['correct'])==sum(x[r['arm']]==x['target'] for x in rows)
sx=table('additional')
assert len(sx)==240 and all(x['target']==y['target'][::-1] for x,y in zip(sx[::2],sx[1::2]))
print('PASS',len(tags),'checkpoints',328*len(tags),'primary responses',n,'controls',len(imgs),'unique sheets',len(rows),'real model-question rows')

