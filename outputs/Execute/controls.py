"""Same-evidence visual recheck on real questions without a substantive direct answer."""
from trial import *
from metrics import parse
def plan(rows):
    jobs=[]
    focused={v['id']:v for v in rows if v['arm']=='focus'}
    for r in rows:
        if r['arm']!='direct':continue
        before,tail=r['prompt'].rsplit(' cannot answer',1)
        allowed='ABCDEF'[:'ABCDEF'.index(before[-2])]
        if parse(r['output']) in allowed:continue
        for mode in ['recheck','forced','force_focus']:
            v=focused[r['id']] if mode=='force_focus' else r
            prompt='Inspect the same timeline carefully for the event and the requested side. '+v['prompt']
            if mode!='recheck':
                prompt=prompt.rsplit('\n',2)[0]+'\nChoose the most likely option even if uncertain. Reply with only one option letter.'
            jobs.append(dict(id=r['id'],key=r['key'],hashes=v['hashes'],arm=mode,prompt=prompt))
    return jobs
if __name__=='__main__':
    from hosted import execute
    tag=sys.argv[1]
    path=Path('controls',tag+'.jsonl')
    done={(r['id'],r['arm']) for r in records(path)}
    cache=Path('cache') if Path('cache').exists() else Path('../../work/exe/cache')
    jobs=[]
    for r in plan(records(Path('runs',tag+'.jsonl'))):
        if (r['id'],r['arm']) in done:continue
        b=[(cache/(h+'.jpg')).read_bytes() for h in r['hashes']]
        assert [hashlib.sha256(x).hexdigest() for x in b]==r['hashes']
        jobs.append((r,b))
    execute(tag,path,jobs)
    print(tag,len(jobs))
