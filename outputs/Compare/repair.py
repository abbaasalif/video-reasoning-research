"""Recover explicit terminal choices. Replay only exact matches, before scoring."""
import policy
from policy import *
initial=policy.parse
def extract(r):
    hit=initial(r)
    if hit:return hit
    s=re.sub('[*\x60#]','',r['output']).strip()
    abc='(['+r['allowed']+'])'
    end=r'(?:[.\s!]+)?$'
    options=[r'(?:^|\n)\s*(?:[-:]\s*)?'+abc, r'(?:^|[\s:])\('+abc+r'\)(?:\s*(?:Right|Left|Center))?',r'(?i:answer|action|letter|option|choice)(?:\s+(?i:is|would be))?\s*[:=]?\s*'+abc,r'(?:^|\n)'+abc+r'[.)\-:]\s*(?:Right|Left|Center)']
    for opt in options:
        m=re.search(opt+end,s)
        if m:return m[1]
    if r['phase']!=3:
        choices=set(re.findall(r'(?i:choose|choose action|select|select action|action|choice|use|pick|option|I would like to run)\s*[:=]?\s*\(?'+abc+r'\b',s))
        if len(choices)==1:return choices.pop()
    else:
        m=re.search(r'(?i)(?:^|\n|answer[: ]+)\s*(left|right|center)'+end,s)
        if m:
            letter=re.search(r'\(([A-C])\) '+m[1],r['prompt'],re.I)
            if letter:return letter[1]
    return None
def same(r,j):
    return all(r[k]==v for k,v in j.items())
def repair(tag):
    import hosted
    policy.parse=extract
    orig=records(Path('runs',tag+'.jsonl'))
    assert len(orig)==132
    Path('corrected').mkdir(exist_ok=True)
    dest=Path('corrected',tag+'.jsonl')
    for jobs in policy.rounds(dest):
        new=[]
        for j in jobs:
            match=next((r for r in orig if same(r,j)),None)
            if match:append(dest,dict(match,source='first pass'))
            else:new.append((j,read_media(j)))
        if new:
            print(tag,'replay changed',len(new),new[0][0]['phase'],flush=True)
            hosted.execute(tag,dest,new,extended=True)
    print(tag,len(records(dest)),flush=True)
if __name__=='__main__':repair(sys.argv[1])
