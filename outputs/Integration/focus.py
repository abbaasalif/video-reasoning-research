"""Event localization and an equal-image-budget uniformly sampled comparison."""
from trial import *
import concurrent.futures as cf
def location(reply):
    possible=re.findall(r'(?m)^\s*[* ]*([1-8])[* .]*\s*$',reply)
    return int(possible[-1]) if possible else None
def request(cache,task,arm,loc=None):
    r,bs=load(cache,'s256','local',task)
    r.update(arm=arm)
    if arm=='locate':
        r['prompt']=('Here are eight frames sampled in order, numbered 1 through 8. Which frame best locates the event or object in this question? For a question asking what happened after X, select the frame closest to X. Return only one digit, 1 to 8. Do not answer the question.\n'+task['question']+'?')
    else:
        dense=cache/'dense'/task['id']
        assert len(json.loads((dense/'trace.json').read_text())['anchors'])==32
        indices=list(range(1,32,4))
        if arm=='focus' and loc:
            # Anchor k lies between dense indices 4k-3 and 4k-2.
            start=max(0,min(24,4*(loc-1)-2+(2 if 'after' in task['question'].lower().split() else 0)))
            indices=list(range(start,start+8))
        # Interleave wide and close views at their actual relative times.
        samples=[(4*j+1.5,im) for j,im in enumerate(bs)]+[(i,(dense/f'local{i}.jpg').read_bytes()) for i in indices]
        bs=[x[1] for x in sorted(samples)]
        r.update(locator=loc,extra_indices=indices,hashes=[hashlib.sha256(x).hexdigest() for x in bs])
    return r,bs
def schedule(cache,path,invoke):
    tasks=records(cache/'tasks.jsonl')
    for stage in [['locate'],['uniform','focus']]:
        done={(x['arm'],x['id']):x for x in records(path)}
        batch=[]
        for arm in stage:
            for t in tasks:
                if (arm,t['id']) in done:continue
                loc=location(done['locate',t['id']]['output']) if arm=='focus' else None
                batch.append((t,arm,loc))
        random.Random(761).shuffle(batch)
        with cf.ThreadPoolExecutor(6) as pool:
            for j,_ in enumerate(pool.map(lambda x:invoke(request(cache,*x)),batch)):
                if j%25==24:print(stage,j+1,flush=True)
