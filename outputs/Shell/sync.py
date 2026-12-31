from trial import *
from zipfile import ZipFile
import re
z=ZipFile('../../work/shell/sync.zip')
assert not z.testzip()
meta=json.loads(z.read('progress.jsonl').splitlines()[-1])
print(meta)
for f in ('hardware.json','progress.jsonl'):
    Path(f).write_bytes(z.read(f))
valid={(j['id'],j['arm']):j for j in records(Path('requests.jsonl'))}
for t,n in meta['counts'].items():
    assert t in 'qwen25 qwen35 qwen3 smol qwen4 muse'.split()
    file='runs/'+t+'.jsonl'
    raw=z.read(file);rows=list(map(json.loads,raw.splitlines()))
    assert len({(x['id'],x['arm']) for x in rows})==n==len(rows)
    for r in rows:
        j=valid[r['id'],r['arm']]
        assert all(r[k]==v for k,v in j.items())
    if n==48:Path(file).write_bytes(raw)
for f in z.namelist():
    if f.endswith('.log') and (f=='execute.log' or f in sys.argv):
        s=z.read(f).decode(errors='ignore')
        s=re.sub(r'https?://\S+','URL',s)
        print(f,s[-600:].encode('ascii','replace').decode())

