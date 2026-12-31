"""GPU batch dispatcher for direct, fixed and two-stage interactive trials."""
from protocol import *
from guarded import inspect_code
def run_batches(tag,batch,size,selected=None):
    path=Path('final',tag+'.jsonl')
    ready={(r['id'],r['arm']) for r in records(path)}
    def step(tasks,a,code=False,feedback=None):
        msgs=[prompt(i,a,None if feedback is None else feedback[i]['feedback']) for i in tasks]
        try:
            calls=batch(tasks,a,msgs,code)
            assert len(calls)==len(tasks)
        except Exception as ex:
            import gc,torch
            gc.collect();torch.cuda.empty_cache()
            if len(tasks)>1:
                mid=len(tasks)//2
                return {**step(tasks[:mid],a,code,feedback),**step(tasks[mid:],a,code,feedback)}
            msg=str(ex)[:300]
            print('ERROR',a,tasks[0],type(ex).__name__,msg,flush=True)
            append(Path('errors',tag+'.jsonl'),dict(arm=a,id=tasks[0],error=msg,utc=utc()))
            return {}
        return dict(zip(tasks,calls))
    for a in (selected or 'XYFGABCDE'):
        pending=[uid for uid,arm in jobs(tag,a) if (uid,a) not in ready]
        bs=size(a)
        for j in range(0,len(pending),bs):
            tasks=pending[j:j+bs]
            tool=a in 'DE'
            first=step(tasks,a,tool)
            if not first and j==0:break
            feedback={uid:inspect_code(c['output'],pixels(uid)[1]) for uid,c in first.items()} if tool else {}
            last=step(list(first),a,False,feedback) if tool and first else first
            for uid,c in last.items():
                calls=[first[uid],c] if tool else [c]
                append(path,decision(tag,uid,a,calls,feedback.get(uid)))
            if last and (j==0 or j+bs>=len(pending) or tool):
                print(utc(),tag,a,j+len(last),next(iter(last.values()))['input_tokens'],[f['status'] for f in feedback.values()],flush=True)
    print('Total',tag,len(records(path)),flush=True)
