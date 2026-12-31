"""Sample official MCQs by answer stratum without modifying the questions. Separate from model process."""
from trial import *
import itertools,collections
root=Path('../../work/vstat')
d=json.loads((root/'vstat_qa_clean.json').read_text(encoding='utf8'))['data']
families=['cup_stacking','funnel_ball','keyboard','morse','numberpad','shuffle_puzzle']
def key(v):return hashlib.sha256(('general-v1-705 '+v).encode()).hexdigest()
pool=[]
for name in families:
    subset=[r for k,rs in d.items() if k==name or k.startswith(name+'_') for r in rs]
    parts=[sorted((r for r in subset if r['answer']==x),key=lambda r:key(r['video_path']+r['question']))for x in 'ABCD']
    group=next(g for g in itertools.product(*parts) if len(set(r['video_path']for r in g))==4)
    for r in group:
        assert len(r['choices'])==4 and 'ABCD'[r['answer_index']]==r['answer']
        assert r['video_path'].startswith(('videos/self_recorded/','videos/synthetic/'))
        pool.append(dict(family=name,source=r['video_path'],question=r['question'],answer=r['answer'],complexity=r['perceptual_complexity'],choices=r['choices']))
assert len(set(r['source']for r in pool))==24
prev={r['video_path'] for r in json.loads(Path('../VSTAT/questions.json').read_text())}
assert not prev&set(r['source']for r in pool)
sel={'v'+str(100+i):r for i,r in enumerate(sorted(pool,key=lambda r:key('order'+r['source'])))}
Path('labels.json').write_text(json.dumps(sel,indent=1))
Path('questions.json').write_text(json.dumps({k:r['question'] for k,r in sel.items()},indent=1))
print('unique videos',len(sel),'prior overlap 0')

