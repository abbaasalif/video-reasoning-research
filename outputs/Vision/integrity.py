"""Cross-check the split, training package, pseudo-targets, and saved updates."""
from score import *
import zipfile
base=Path('../../work/visual') if Path('../../work/visual/train.zip').is_file() else Path('.')
train=load('ssl.json')
part=load('split.json')
seen=load('boundary.json')
prev=set(seen['earlier'].values())
lab=load('labels.json')
print('earlier',len(prev),'eligible',seen['eligible'])
assert len({x['source'] for x in part})==len({x['sha'] for x in part})==196
assert not {x['source']for x in part}&{x['source']for x in lab.values()}
with zipfile.ZipFile(base/'train.zip')as z:
    assert set(z.namelist())=={'ssl.json'}|{r['hash']+'.jpg' for r in train}
    assert json.loads(z.read('ssl.json'))==train
    for k in z.namelist():
        if k.endswith('.jpg'):assert hashlib.sha256(z.read(k)).hexdigest()==k[:-4]
    print(len(z.namelist())-1,'verified training and validation image sheets')
for r in train:
    assert set(r)=={'frames','source','split','hash','task'}
    f=r['frames']
    when={'near':f[2],'gap':(f[1]+f[2])/2,'direction':2*f[2]-f[1]}[r['task']]
    assert np.count_nonzero(np.abs(np.array(f[3:])-when)==min(abs(t-when) for t in f[3:]))==1
for field in ['hash','source']:
    assert {x[field] for x in train if x['split']=='train'}.isdisjoint(x[field]for x in train if x['split']=='validation')
meta=load('hardware.json')
assert H('visual.safetensors')==meta['weights']
steps=lines('steps.jsonl')
assert len(steps)==meta['steps']
assert all(all(np.isfinite(g) and g>0 for g in s['grad_by_layer'].values()) for s in steps)
for epoch in [1,2]:
    group=[x for x in steps if x['epoch']==epoch]
    print(epoch,'online correct',sum(x['correct']for x in group), 'mean loss',np.average([x['loss']for x in group],weights=[x['n']for x in group]))
for r in load('events.json').values():
    ix=sorted(r['frames'],key=lambda v:r['frames'][v][0])
    assert r['options']['ABC'.index(r['answer'])]==ix[ix.index(r['reference'])+(-1 if r['direction']=='before'else 1)]
print('Verified training archive, distinct time targets, gradients and first starts')
