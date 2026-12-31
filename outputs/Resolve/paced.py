"""Bounded backoff for temporary rate limits. The locked request and decoding are unchanged."""
import hosted,transport,policy,time,sys,threading
from pathlib import Path
post=transport.requests.Session.post
stop=threading.Event()
def gate(session,*a,**kw):
    if stop.is_set():raise Slow()
    r=post(session,*a,**kw)
    if r.status_code in (402,429):
        msg=r.json().get('error',{}).get('message','').lower()
        if 'temporarily rate-limited' in msg:
            stop.set()
            raise Slow()
        if r.status_code==402 or any(k in msg for k in ('payment','billing','prepay','credit','spend','daily','per day')):
            stop.set()
            raise Unavailable()
    return r
# Run.request catches Exception. Use BaseException signals for an immediate pause.
class Slow(BaseException):pass
class Unavailable(BaseException):pass
transport.requests.Session.post=gate
def run(t):
    p=Path('runs',t+'.jsonl')
    for jobs in policy.rounds(p):
        if not jobs:continue
        print(policy.utc(),t,len(policy.records(p)),flush=True)
        hosted.execute(t,p,[(r,policy.read_media(r))for r in jobs],extended='retry'if t=='neon'else True)
def count():
    return [len(policy.records(Path('runs',t+'.jsonl')))for t in ('gemini','neon')]
if __name__=='__main__':
    # Pause both endpoints together on a project-level rate limit.
    stalls=0
    for idx in range(12):
        before=count()
        print('before',policy.utc(),before,flush=True)
        if min(before)==832:break
        stop.clear()
        try:
            # Fill the smaller remaining arm first, then the other model.
            for name in ['gemini','neon']:run(name)
        except Unavailable:
            print('billing or hard cap',flush=True);break
        except Slow:
            stalls=stalls+1 if count()==before else 0
            print('temporary project limit',policy.utc(),count(),stalls,flush=True)
            if stalls>=3:break
            time.sleep([360,540,720][stalls])
        else:break
    print('after',policy.utc(),count(),flush=True)
