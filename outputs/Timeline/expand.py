"""Retry only outputs stopped by the provider's token cap, once per item.
Optional --follow processes already completed items while first passes finish.
"""
from hosted import *
def limited(r):
    return r['stop'] in {'max_tokens','MAX_TOKENS'} or (
        r['stop']=='incomplete' and r.get('incomplete_reason','max_output_tokens')=='max_output_tokens')
def retry(tag,follow=False):
    p=Path('expanded',tag+'.jsonl')
    items=records(Path('requests.jsonl'))+records(Path('lookup.jsonl'))
    deadline=time.monotonic()+2100
    while True:
        done={(r['arm'],r['id']) for r in records(p)}
        received=records(Path('runs',tag+'.jsonl'))+records(Path('control',tag+'.jsonl'))
        todo={(r['arm'],r['id']) for r in received if limited(r)}-done
        jobs=[]
        for r in items:
            if (r['arm'],r['id']) in todo:
                bs=[Path('cache',h+'.jpg').read_bytes() for h in r['hashes']]
                assert [hashlib.sha256(b).hexdigest() for b in bs]==r['hashes']
                jobs.append((r,bs))
        if jobs:
            print(tag,'first pass',len(received),'retrying',len(jobs),flush=True)
            execute(tag,p,jobs,extended=True)
        if not follow or len(received)==len(items) or time.monotonic()>deadline:break
        if not jobs:time.sleep(20)
if __name__=='__main__':retry(sys.argv[1],'--follow' in sys.argv)
