from dense import *
from engine import direction,window,gate
import runpy
cache=Path('../../work/exe/cache').resolve()
cache.mkdir(exist_ok=True,parents=True)
jobs=[];queries=[];generated=[]
def add(uid,key,arm,prompt,imgs):
    hashes=[]
    for b in imgs:
        h=sha(b);hashes.append(h)
        (cache/(h+'.jpg')).write_bytes(b)
    jobs.append(dict(id=uid,key=key,arm=arm,prompt=prompt,hashes=hashes))
def prev(n):return records(Path('../Actor',n+'.jsonl'))
tracks={t['group']:t for t in prev('tracks')}
refs={r['group']:r for r in prev('original_refs')+prev('paired_refs')}
traces={t['key']:t for t in prev('trace')}
seen={}
from evidence import emit
for t in records(Path('tasks.jsonl')):
    uid,key,g=t['id'],t['key'],t['group']
    ref=refs[g];tr=tracks[g];trace=traces[key]
    a=np.load(next(p for p in [Path('../../work',k,key,'frames.npy') for k in ('actor','adapt')] if p.exists()))
    emit(t,a,trace,ref,tr,add,queries,seen)
for name,d in [('fixed','../Order'),('moving','../Order/Challenge')]:
    old=Path.cwd()
    os.chdir(d)
    p=runpy.run_path('protocol.py')
    for uid in p['cases']():
        memo=p['pixels'](uid)[3]
        pair=gate(memo,name=='moving')
        msg=p['prompt'](uid,'G').replace(p['formatting'],'')+f'The temporal program sorted these measured crossings relative to the flash and proposes {pair} in before then after order. Check against the sheets and correct errors. '+p['formatting']
        add(name+'_'+uid,uid,'verify',msg,[encode(x) for x in p['media'](uid,'G')])
        generated.append(dict(id=name+'_'+uid,tier=name,uid=uid,memo=memo,pair=pair))
    os.chdir(old)
assert len(jobs)==328 and len(seen)==72
put('queries.jsonl',queries);put('synthetic.jsonl',generated)
random.Random(32907).shuffle(jobs)
put('requests.jsonl',jobs)
print(len(jobs),len(generated),sum(q['order_only'] for q in queries))

