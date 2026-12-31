"""Deterministic holdout. Do not expose answers, task categories, or source metadata to retrieval."""
from source_check import *
import hashlib
def load(p):return json.loads(Path(p).read_bytes())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rank(s):return hashlib.sha256(('813722|'+s).encode()).hexdigest()
if __name__=='__main__':
    assert not Path('boundary.json').exists()
    seen=sorted({x['source']for old in ['Pulse','Chronicle','Inquiry','Resolve','Branch','Tempo'] for x in load('../'+old+'/labels.json').values()})
    history={p.as_posix():digest(p)for p in Path('..').glob('*/**/*.mp4')if p.parts[1]!='Reader'}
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
    import re
    chosen=[];counts={}
    for group in ['before','after','random']:
        def accept(q):
            return group=='random' or (re.search(r'\b'+group+r'\b',q['question'].lower()) and ('after' if group=='before' else 'before') not in q['question'].lower())
        eligible=[k for k in pool if k not in chosen and any(map(accept,pool[k]))]
        counts[group]=len(eligible)
        n=32 if group=='random' else 16
        print(group,len(eligible),flush=True)
        assert len(eligible)>=n
        for k in eligible[:n]:
            chosen.append(k)
            first=next(q for q in pool[k] if accept(q))
            pool[k]=[first,next(q for q in pool[k] if q!=first)]
    for j,k in enumerate(chosen):
        key='v%02d'%j
        cases[key]=dict(stratum='before' if j<16 else 'after' if j<32 else 'random',source=k,metadata=d[k]['metadata'],cut=cuts[k])
        for letter,q in zip('xy',pool[k]):
            stem=q['question']
            questions[key+letter]=dict(clip=key,stem=stem,question=stem+'\n'+'\n'.join(f'({c}) {t}'for c,t in zip('ABC',q['options'])))
            keys[key+letter]=dict(clip=key,source=k,original=q,answer='ABC'[q['answer_id']])
    assert len(cases)==64 and len(questions)==128
    for name,data in [('labels',cases),('questions',questions),('keys',keys),('boundary',dict(earlier=history,seen=seen,counts=counts,eligible=len(pool),seed=813722,metadata=digest(work/'mc.json'),cuts=digest(work/'cut_frame_mapping_valid.json')))]:
        Path(name+'.json').write_text(json.dumps(data,indent=1))
    print(len(pool),'eligible',len(history),'prior files',len(seen),'prior sources',len(questions),'questions')

