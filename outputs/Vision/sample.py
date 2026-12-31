"""Deterministic holdout. Do not expose answers, task categories, or source metadata to retrieval."""
from source_check import *
import hashlib
def load(p):return json.loads(Path(p).read_bytes())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rank(s):return hashlib.sha256(('2179043|'+s).encode()).hexdigest()
if __name__=='__main__':
    assert not Path('boundary.json').exists()
    seen=sorted({x['source']for old in ['Pulse','Chronicle','Inquiry','Resolve','Branch','Tempo','Reader'] for x in load('../'+old+'/labels.json').values()})
    history=load('../Reader/boundary.json')['earlier'];history.update({p.as_posix():digest(p)for p in Path('../Reader/videos').glob('*.mp4')})
    d=load(work/'mc.json');cuts=load(work/'cut_frame_mapping_valid.json')
    pool={}
    for k in sorted(d,key=rank):
        if k in seen or cuts.get(k)!=-1:continue
        picks={}
        for q in sorted(d[k]['mc_question'],key=lambda q:rank(k+'/'+str(q['id']))):
            if len(q['options'])!=3:continue
            picks.setdefault(' '.join(q['question'].casefold().split()),q)
        if len(picks)>=2 and d[k]['metadata']['num_frames']>=130:pool[k]=list(picks.values())
    cases={};questions={};keys={}
    counts={'random':64}
    chosen=list(pool)[:64]
    for j,k in enumerate(chosen):
        key='v%02d'%j
        cases[key]=dict(stratum='random',source=k,metadata=d[k]['metadata'],cut=cuts[k])
        for letter,q in zip('xy',pool[k]):
            stem=q['question']
            questions[key+letter]=dict(clip=key,stem=stem,question=stem+'\n'+'\n'.join(f'({c}) {t}'for c,t in zip('ABC',q['options'])))
            keys[key+letter]=dict(clip=key,source=k,original=q,answer='ABC'[q['answer_id']])
    assert len(cases)==64 and len(questions)==128
    for name,data in [('labels',cases),('questions',questions),('keys',keys),('boundary',dict(earlier=history,seen=seen,counts=counts,eligible=len(pool),seed=2179043,metadata=digest(work/'mc.json'),cuts=digest(work/'cut_frame_mapping_valid.json')))]:
        Path(name+'.json').write_text(json.dumps(data,indent=1))
    print(len(pool),'eligible',len(history),'prior files',len(seen),'prior sources',len(questions),'questions')

