"""Post hoc 2 x 2 test of the wording of a correct tracking result, no images or tools."""
from hosted import *
def timed_prompt(r,fs,blue_first,explicit):
    original=follow(r,'TRACK',fs)[0]
    match=re.search(r'RED (\d+), BLUE (\d+)',original)
    assert match
    if blue_first:
        original=original.replace(match.group(0),'BLUE '+match[2]+', RED '+match[1])
    if explicit:original=original.replace('Which disk','Compare the two frame numbers. The smaller number means earlier. Which disk')
    return original
def one(t):
    r,b,e=t
    msg=timed_prompt(r,frames(r),b,e)
    c=ask(msg,[],'follow',r)
    row=dict(id=r['id'],blue_first=b,explicit=e,prompt=msg,utc=utc(),**c)
    with job.lock:append(target,row)
if __name__=='__main__':
    target=Path('timing',p+'.jsonl')
    seen={(x['id'],x['blue_first'],x['explicit']) for x in read(target)}
    todo=[(r,b,e) for r in items() if r['kind']=='motion' for b in (0,1) for e in (0,1) if (r['id'],b,e) not in seen]
    job.interval=60/60
    with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(one,todo))
    print(p,len(read(target)),'timing rows')
