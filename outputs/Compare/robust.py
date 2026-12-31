"""Additional audit for a single standalone action followed by an explanation."""
from repair import *
import shutil
def explicit(r):
    option=extract(r)
    if option or r['phase']==3:return option
    singles=set(m.group(1) for line in r['output'].splitlines() if (m:=re.fullmatch(r'[\s*(]*([A-F])[\s*.)]*',line)))
    return singles.pop() if len(singles)==1 else None
def run():
    import hosted
    tag='gemini'
    policy.parse=explicit
    orig=records(Path('corrected/gemini.jsonl'))
    assert len(orig)==132
    base=Path('audit');base.mkdir(exist_ok=True)
    if not (base/'previous.json').exists():shutil.copyfile('decisions/gemini.json',base/'previous.json')
    dest=base/'gemini.jsonl'
    for jobs in rounds(dest):
        new=[]
        for j in jobs:
            match=next((r for r in orig if same(r,j)),None)
            if match:append(dest,dict(match,reused=True))
            else:new.append((j,read_media(j)))
        if new:
            print(tag,'changed requests',len(new),new[0][0]['phase'],flush=True)
            hosted.execute(tag,dest,new,extended=True)
    print(len(records(dest)),sum(not explicit(r) for r in records(dest)),flush=True)
if __name__=='__main__':run()
