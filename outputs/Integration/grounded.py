"""Pass measured positions to the model. Never include the target label or source indices."""
from ordering import order_job,locate
from trial import *
import concurrent.futures as cf
def position_prompt(a,b):
    msg=f'A visual matcher searched the test sequence for two reference images. Position of reference A = {a}. Position of reference B = {b}. Positions are numbered in presentation order starting from 1. Which reference occurs earlier in this sequence? Compare the two numbers. A smaller position means earlier. Answer only A or B. If positions are equal, answer F.'
    return msg
def prepare(cache,i,rev):
    r,bs=order_job(cache,i,'local',rev)
    _,a,b=locate(bs)
    msg=position_prompt(a,b)
    return dict(id=i,variant='s256',arm='positions',rev=rev,prompt=msg,hashes=[],located_a=a,located_b=b),[]
def schedule(cache,path,invoke):
    done={(r['id'],r['rev']) for r in records(path)}
    jobs=[(t['id'],rev) for t in records(cache/'tasks.jsonl') for rev in [0,1] if (t['id'],rev) not in done]
    random.Random(762).shuffle(jobs)
    with cf.ThreadPoolExecutor(5) as pool:
        for j,_ in enumerate(pool.map(lambda x:invoke(prepare(cache,*x)),jobs)):
            if j%25==24:print(j+1,flush=True)
