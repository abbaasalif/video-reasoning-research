from screen import *
from shutil import copyfile
labels,requests=synthetic()
aud=screen()
def source(name):
    p=Path('paired_'+name+'.jsonl')
    if not p.exists():write('paired_'+name,[r for r in records(Path('../Intervals',name+'.jsonl')) if r['id'].startswith('P')])
    return {r['id']:r for r in records(p)}
qs=source('tasks');gold=source('labels')
for x in aud:
    k=x['key']
    if k=='N002':x['exclude']='review: hands below mouth at view 15'
    if x['exclude']:continue
    h=hashlib.sha256(Path('review',k+'.jpg').read_bytes()).hexdigest()
    copyfile(Path('review',k+'.jpg'),Path('cache',h+'.jpg'))
    desc=[f"{e['view']:02d} | {e['description']}" for e in x['events']]
    mixed=desc.copy()
    rng=random.Random(k)
    while mixed==desc:rng.shuffle(mixed)
    k=x['key']
    for ix,rel in [(0,'before'),(2,'after')]:
        uid='P'+k+'-'+rel
        task=qs[uid];label=gold[uid];ev=x['events'][ix]
        target,=[line[0] for line in task['options'].splitlines() if line[3:]==ev['description']]
        assert target==label['target'] and label['relation']==rel and x['events'][1]['description'] in task['question']
        labels.append(dict(id=uid,key=k,scene=k,source=label['source'],reverse=False,kind=rel,n=1,side='',ref='',time=ev['view'],color='',target=target,choices='',question=task['question']))
        for arm in ['image','ordered','shuffled']:
            prefix='The sheet shows views 01 to 32 in chronological row order, left to right.' if arm=='image' else 'Three recorded views. Use view number for time. Rows are '+('chronological.' if arm=='ordered' else 'shuffled.')+'\nview | description\n'+'\n'.join(desc if arm=='ordered' else mixed)
            requests.append(dict(id=uid,key=k,arm=arm,prompt=prefix+'\n'+task['question']+'\n'+task['options']+'\nReply with only one option letter.',hashes=[h] if arm=='image' else []))
write('screen',aud)
random.Random(488).shuffle(requests)
write('labels',labels);write('requests',requests)
assert len(requests)==3*len(labels)==len(set((r['id'],r['arm']) for r in requests))
for path in Path('runs').glob('*.jsonl'):
    for r in records(path):assert {k:r[k] for k in requests[0]} in requests
print(len(requests),'requests per checkpoint')
