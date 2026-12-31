from pathlib import Path
import hashlib,json,cv2 as cv,numpy as np
from vision import fit,grid,jpeg,sha
from datetime import datetime,timezone
def digest(f):return sha(Path(f).read_bytes())
def utc():return datetime.now(timezone.utc).isoformat()
def verify():
    log=json.loads(Path('freeze.json').read_text())
    for f,h in {**log['files'],**log['frozen']}.items():assert digest(f)==h,f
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
def freeze():
    training=json.loads(Path('training.json').read_text())
    for p,h in training['sha'].items():assert digest(p)==h
    assert not Path('freeze.json').exists()
    files='training.json traces.py learner.py harness.py prepare.py protocol.md boundary.json holdout.py questions.json labels.json initial.pt learned.pt stage.py policy.py vision.py audit.py trial.py transport.py hosted.py open_vl.py gguf.py run8.py'.split()
    Path('freeze.json').write_text(json.dumps(dict(utc=utc(),files=training['files'],frozen={p:digest(p)for p in files}),indent=1))
    verify()
def run():
    from harness import build,models
    log=verify();nets=models()
    prior=json.loads(Path('boundary.json').read_text())['previous']
    bank={}
    for folder in ('cache','records'):Path(folder).mkdir(exist_ok=True)
    for folder in ['videos','test']:
        for f in sorted(Path(folder).glob('*.mp4')):
            rec=Path('records',f.stem+'.npz')
            row=build(f,nets,save=rec)
            row['file']=f.as_posix();row['record']=digest(rec)
            assert row['sha'] not in log['files'].values() and row['sha'] not in prior
            assert row['sha'] not in {v['sha']for v in bank.values()}
            page(f,row);bank[f.stem]=row;print(f.stem,flush=True)
    assert len(bank)==40
    Path('bank.json').write_text(json.dumps(bank))
    Path('index-lock.json').write_text(json.dumps(dict(utc=utc(),bank=digest('bank.json'),code=digest('prepare.py'),freeze=digest('freeze.json'))))
if __name__=='__main__':
    import sys
    if '--freeze' in sys.argv:freeze()
    else:run()
