"""Verify combined Colab outputs against the manifest, then split by experiment."""
from memory import *
def split(path):
    req={(r['id'],r['arm']):r for r in records(Path('complete.jsonl'))}
    rows=records(path)
    if len(rows)==646:return
    assert len(req)==len(rows)==len({(r['id'],r['arm']) for r in rows})==750
    for r in rows:
        assert all(r[k]==v for k,v in req[r['id'],r['arm']].items())
    m={(r['id'],r['arm']) for r in records(Path('requests.jsonl'))}
    for folder,main in [('forced',False),('runs',True)]:
        Path(folder).mkdir(exist_ok=True)
        put(Path(folder,path.name),[r for r in rows if ((r['id'],r['arm']) in m)==main])
    print(path.name,'verified 750')
if __name__=='__main__':
    for p in map(Path,sys.argv[1:]):
        if p.is_dir():
            for f in p.glob('*.jsonl'):split(f)
        else:split(p)
