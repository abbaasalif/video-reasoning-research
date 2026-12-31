from indexer import *
from vision import fit,grid,jpeg,sha
from datetime import datetime,timezone
def verify():
    log=json.loads(Path('freeze.json').read_text())
    for f,h in {**log['files'],**log['frozen']}.items():assert digest(f)==h
    return log
def page(path,row):
    c=cv.VideoCapture(str(path));ids=set(sum(row['picks'].values(),[]));buf={}
    for i in range(row['n']):
        assert c.grab()
        if i in ids:
            ok,f=c.retrieve();assert ok
            buf[i]=fit(f,384,384)
    c.release()
    row['panels']={}
    for m,j in row['picks'].items():
        tiles=[('F%d  %.2fs'%(i,i/row['fps']),buf[i])for i in j]
        b=jpeg(grid(tiles,4,222,156));h=sha(b);Path('cache',h+'.jpg').write_bytes(b);row['panels'][m]=h
if __name__=='__main__':
    log=verify();Path('cache').mkdir(exist_ok=True)
    bank={}
    for folder in ['test','videos']:
        for f in sorted(Path(folder).glob('*.mp4')):
            row=build(f);row['file']=f.as_posix()
            assert row['sha'] not in log['files'].values()
            assert row['sha']not in {v['sha']for v in bank.values()}
            page(f,row);bank[f.stem]=row;print(f.stem,flush=True)
    Path('bank.json').write_text(json.dumps(bank,indent=1))
    Path('index-lock.json').write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),bank=digest('bank.json'),code=digest('prepare.py'),freeze=digest('freeze.json'))))

