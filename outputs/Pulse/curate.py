"""Curator only. No benchmark data used to fit or calibrate the tracker."""
from source_check import *
import hashlib
def hashfile(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def rank(s):return hashlib.sha256(('341880 / '+s).encode()).hexdigest()
mc=work/'mc.json';cut=work/'cut_frame_mapping_valid.json'
d=json.loads(mc.read_bytes());c=json.loads(cut.read_bytes())
selected=['object permanence','event recall','action counting','sequencing','change detection','collision','action recognition','spatial relations']
used={v['source']for v in json.loads(Path('../Chronicle/labels.json').read_text()).values()}
pool={}
for t in selected:
    for m in [0,1]:
        for a in range(3):
            candidates=[(rank(k+'-'+str(q['id'])),k,q)for k,v in d.items()if k not in pool and k not in used and c.get(k)==-1 and v['metadata']['is_cup_game']==0 and v['metadata']['is_camera_moving']==m for q in v['mc_question']if t in q['tag'] and q['answer_id']==a and len(q['options'])==3]
            _,k,q=min(candidates)
            meta=d[k]['metadata']
            pool[k]=dict(family=t,source=k,camera='moving'if m else 'stationary',original=q,choices=q['options'],answer='ABC'[a],question=q['question']+'\n\n'+'\n'.join('('+x+') '+y for x,y in zip('ABC',q['options'])),cut=c[k],metadata=meta)
cases={'r%02d'%j:pool[k]for j,k in enumerate(sorted(pool,key=lambda k:rank('order'+k)))}
assert len(cases)==48
previous={p.as_posix():hashfile(p)for p in Path('..').glob('*/**/*.mp4')if p.parts[1]!='Pulse'}
for name,data in [('labels',cases),('questions',{k:r['question']for k,r in cases.items()}),('boundary',dict(prior_ids=sorted(used),previous=previous,selected=selected,mc=hashfile(mc),cuts=hashfile(cut),code=hashfile(Path(__file__))))]:
    Path(name+'.json').write_text(json.dumps(data,indent=1))
print(len(cases),'unique candidates',len(previous),'prior MP4s')

