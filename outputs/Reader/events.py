"""Matched pairs from published action labels. Intervals have no effect on retrieval."""
import json,hashlib,random,itertools
from pathlib import Path
def load(f):return json.loads(Path(f).read_bytes())
def make():
    pairs={};rng=random.Random(171536)
    for clip,rows in sorted(load('intervals.json').items()):
        first={}
        for r in sorted(rows,key=lambda r:r['frame_ids'][0]):
            if r['label'] not in ['Other','Holding something in a state','Moving object(s) around']:
                first.setdefault(r['label'],r['frame_ids'])
        cases=[]
        for labels in itertools.combinations(first,4):
            times=[first[l][0] for l in labels]
            gap=min(b-a for a,b in zip(times,times[1:]))
            if gap<6:continue
            cases.append((gap,labels))
        if not cases:continue
        gap,labels=max(cases)
        i=rng.choice([1,2]);ref=labels[i];options=[x for x in labels if x!=ref];rng.shuffle(options)
        for j,d in [(-1,'before'),(1,'after')]:
            answer=labels[i+j]
            q=f'Consider only the first time each listed action starts. Which option starts closest in time {d} the first start of "{ref}"?'
            pairs[clip+d[0]]=dict(clip=clip,options=options,reference=ref,direction=d,stem=q,question=q+'\n'+'\n'.join(f'({a}) {b}'for a,b in zip('ABC',options)),answer='ABC'[options.index(answer)],frames={k:first[k]for k in labels},gap=gap)
    print('Matched pairs',len(pairs)//2)
    Path('events.json').write_text(json.dumps(pairs,indent=2))
if __name__=='__main__':make()
