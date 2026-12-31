"""Repeat the unchanged wide view after abstention. Never load a label."""
from api import execute
from metrics import *
def control(tag,root):
    first=records(Path('runs',tag+'.jsonl'))
    ext={(q['id'],q['arm']):q for q in records(Path('extensions',tag+'.jsonl'))}
    path=Path('repeat',tag+'.jsonl')
    done={r['id'] for r in records(path)}
    jobs=[]
    for x in first:
        r=ext.get((x['id'],x['arm']),x)
        if r['arm']!='global32' or r['id'] in done or parse(r['output'])!=r['valid'][-1]:continue
        q={k:r[k] for k in ('id','key','arm','hashes','prompt','valid')}
        images=[(root/(h+'.jpg')).read_bytes() for h in q['hashes']]
        assert [hashlib.sha256(b).hexdigest() for b in images]==q['hashes']
        jobs.append((q,images))
    print(tag,len(jobs),flush=True)
    execute(tag,path,jobs,extended=tag in ['claude','neon'])
if __name__=='__main__':control(sys.argv[1],Path(sys.argv[2]))
