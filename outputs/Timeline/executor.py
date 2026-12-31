"""Closed-grammar baseline. Only the rendered text reaches solve()."""
import re,json
from pathlib import Path
def solve(text):
    rows=sorted((int(t),ev) for t,ev in re.findall(r'^(\d+) \| (.+)$',text,re.M))
    flashes=[t for t,z in rows if z=='flash']
    events=[(t,z.split()[0]) for t,z in rows if z.endswith(' crossing')]
    assert len(flashes)==3 and len(events)==10
    start,mid,end=flashes
    question=next(x for x in text.splitlines() if x.startswith('Which color'))
    if 'at time' in question:
        t=int(re.search(r'at time (\d+)',question)[1])
        answer,=[x for x in events if x[0]==t]
    else:
        rank=['first','second','third','fourth'].index(re.search(r'\b(first|second|third|fourth)\b',question)[1])
        if 'very next' in question:
            ref=re.search(r'(red|green|blue|yellow) crossing',question)[1]
            pos=[i for i,x in enumerate(events) if x[1]==ref][rank]
            answer=events[pos+1]
        elif 'between' in question:
            left,right=(start,mid) if 'first and middle' in question else (mid,end)
            answer=[x for x in events if left<x[0]<right][rank]
        elif 'before' in question:
            answer=[x for x in reversed(events) if x[0]<mid][rank]
        elif 'after' in question:
            answer=[x for x in events if x[0]>mid][rank]
        else:raise ValueError(question)
    t,color=answer
    choices={s:a for a,s in re.findall(r'([ABCD])\. (red|green|blue|yellow)',text)}
    return dict(time=t,color=color,letter=choices[color])
if __name__=='__main__':
    with open('execution.jsonl','w') as out:
        for name in ('requests','lookup'):
            for x in map(json.loads,Path(name+'.jsonl').read_text().splitlines()):
                if 'Complete event log' in x['prompt']:
                    print(json.dumps(dict(id=x['id'],arm=x['arm'],**solve(x['prompt']))),file=out)
    lab={r['id']:r for r in map(json.loads,Path('labels.jsonl').read_text().splitlines())}
    results=list(map(json.loads,Path('execution.jsonl').read_text().splitlines()))
    assert len(results)==768
    for r in results:
        l=lab[r['id']]
        assert (r['time'],r['color'][0].upper(),r['letter'])==(l['time'],l['color'],l['target'])
    print('All 768 text prompts solved with matching timestamp, color and letter.')

