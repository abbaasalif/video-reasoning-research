"""Deterministic holdout. Do not expose answers, task categories, or source metadata to retrieval."""
from source_check import *
import hashlib
def load(p):return json.loads(Path(p).read_bytes())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rank(s):return hashlib.sha256(('4511907|'+s).encode()).hexdigest()
if __name__=='__main__':
    assert not Path('boundary.json').exists()
    seen=sorted({x['source']for old in ['Pulse','Chronicle','Inquiry','Resolve','Branch'] for x in load('../'+old+'/labels.json').values()})
    history={p.as_posix():digest(p)for p in Path('..').glob('*/**/*.mp4')if p.parts[1]!='Tempo'}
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
    tags={'action counting','sequencing','change detection','object permanence','occlusion','pattern breaking'}
    temporal=lambda q:bool(tags.intersection(q['tag']))
    chosen=list(pool)[:32]
    chosen+=[k for k in list(pool)[32:] if any(map(temporal,pool[k]))][:32]
    for j,k in enumerate(chosen):
        if j>=32:
            first=next(q for q in pool[k]if temporal(q))
            pool[k]=[first,next(q for q in pool[k] if q!=first)]
        key='v%02d'%j
        cases[key]=dict(stratum='random'if j<32 else'temporal',source=k,metadata=d[k]['metadata'],cut=cuts[k])
        for letter,q in zip('xy',pool[k]):
            stem=q['question']
            questions[key+letter]=dict(clip=key,stem=stem,question=stem+'\n'+'\n'.join(f'({c}) {t}'for c,t in zip('ABC',q['options'])))
            keys[key+letter]=dict(clip=key,source=k,original=q,answer='ABC'[q['answer_id']])
    assert len(cases)==64 and len(questions)==128
    for name,data in [('labels',cases),('questions',questions),('keys',keys),('boundary',dict(earlier=history,seen=seen,eligible=len(pool),seed=4511907,metadata=digest(work/'mc.json'),cuts=digest(work/'cut_frame_mapping_valid.json')))]:
        Path(name+'.json').write_text(json.dumps(data,indent=1))
    print(len(pool),'eligible',len(history),'prior files',len(seen),'prior sources',len(questions),'questions')

