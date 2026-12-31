"""Run only the twelve archived and inspected Python modules."""
from audit import *
import importlib,concurrent.futures
def check(job):
    tag,task,h,r=job
    fn=importlib.import_module('reviewed.'+tag+'_'+task+str(h)).solve
    f=frames(r)
    start=time.monotonic()
    ans=fn(f)
    sec=time.monotonic()-start
    if task=='merge':
        y=sha(ans);gt=r['source']
    else:
        y=ans;gt=r['answer']
    return dict(model=tag,program=task,hint=h,id=r['id'],actual=y,target=gt,correct=int(y==gt),seconds=round(sec,5))
if __name__=='__main__':
    jobs=[]
    for tag in ['claude','gemini','gpt']:
        for task in ['cross','merge']:
            for h in (1,0):
                jobs.extend((tag,task,h,r) for r in items() if (r['kind']=='motion')==(task=='cross'))
    results=[]
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        for row in pool.map(check,jobs):
            results.append(row)
            if len(results)%16==0:print(len(results),row['model'],row['program'],row['hint'],row['seconds'],flush=True)
    save('program_results',results)
    print(Counter((x['model'],x['program'],x['hint']) for x in results if x['correct']))
