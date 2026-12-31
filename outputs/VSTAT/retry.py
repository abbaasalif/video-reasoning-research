from hosted import *
tag=sys.argv[1]
path=Path('runs',tag+'.jsonl')
done=records(path)
jobs=[]
for r in done:
    if not r['output'].strip() and r['stop'] in ('MAX_TOKENS','max_tokens','incomplete'):
        j=next(x for x in records(Path('requests.jsonl')) if x['id']==r['id'] and x['arm']==r['arm'])
        jobs.append((j,[Path('cache',h+'.jpg').read_bytes() for h in j['hashes']]))
if jobs:
    dest=Path('retries',tag+'.jsonl')
    execute(tag,dest,jobs,extended='retry')
