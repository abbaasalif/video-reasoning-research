"""Single-threaded recovery of missing requests. Payloads and parsing remain frozen."""
import transport,hosted,policy,sys,re,time
from pathlib import Path
tag=sys.argv[1];assert tag in ['neon','gemini']
log=Path('runs',tag+'.jsonl')
post=transport.requests.Session.post
def diagnosed(self,*args,**kwargs):
    r=post(self,*args,**kwargs)
    if r.status_code in (402,429):
        er=r.json().get('error',{})
        msg=re.sub(r'[\w-]{20,}|\d{6,}','[redacted]',er.get('message',''))
        print(tag,r.status_code,msg[:360],flush=True)
        if re.search('prepay|billing|spend|payment|credit|per day|daily',msg,re.I):raise SystemExit(9)
    return r
transport.requests.Session.post=diagnosed
if __name__=='__main__':
    for batch in policy.rounds(log):
        for i,r in enumerate(batch):
            if i%8==0:print(tag,len(policy.records(log)),flush=True)
            hosted.execute(tag,log,[(r,policy.read_media(r))],extended='retry'if tag=='neon'else True)
            time.sleep(.28)
    print('Done',len(policy.records(log)))

