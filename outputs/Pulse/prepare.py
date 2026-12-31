from pathlib import Path
import hashlib,json,sys
from datetime import datetime,timezone
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def utc():return datetime.now(timezone.utc).isoformat()
def verify():
    d=json.loads(Path('freeze.json').read_text())
    for f,h in {**d['files'],**d['frozen']}.items():assert digest(f)==h,f
    return d
def freeze():
    training=json.loads(Path('training.json').read_text())
    for p,h in training['sha'].items():assert digest(p)==h
    assert not Path('freeze.json').exists()
    files='training.json association.py inputs.json cache_features.py pulse.py weights.py links.py train.py metric.py encoder.py pretrain.py matcher.npz stage_check.py affinity.npz tracker.py chronicle.py traces.py learner.py harness.py prepare.py protocol.md boundary.json curate.py questions.json labels.json learned.pt stage.py policy.py score.py vision.py audit.py trial.py transport.py hosted.py open_vl.py gguf.py run8.py'.split()
    Path('freeze.json').write_text(json.dumps(dict(utc=utc(),files=training['files'],frozen={p:digest(p)for p in files}),indent=1))
    verify()
def run(shard,n):
    from pulse import build,root
    import time
    import torch
    torch.set_num_threads(2)
    log=verify()
    prior=set(json.loads(Path('boundary.json').read_text())['previous'].values())
    Path('index').mkdir(exist_ok=True)
    for f in sorted(Path('videos').glob('*.mp4'))[shard::n]:
        p=Path('index',f.stem+'.json')
        if p.exists()and json.loads(p.read_text())['freeze']==digest('freeze.json'):continue
        h=digest(f);assert h not in prior and h not in log['files'].values()
        z=root/'features'/(f.stem+'.npz')
        for _ in range(360):
            if z.exists() and time.time()-z.stat().st_mtime>2:break
            time.sleep(3)
        row=build(f,'.');row['freeze']=digest('freeze.json')
        p.write_text(json.dumps(row));print(f.stem,flush=True)
def combine():
    verify()
    bank={p.stem:json.loads(p.read_text())for p in sorted(Path('index').glob('*.json'))}
    assert len(bank)==len(set(x['sha'] for x in bank.values()))==48
    assert all(x['freeze']==digest('freeze.json')for x in bank.values())
    Path('bank.json').write_text(json.dumps(bank))
    Path('index-lock.json').write_text(json.dumps(dict(utc=utc(),bank=digest('bank.json'),code=digest('prepare.py'),freeze=digest('freeze.json'))))
if __name__=='__main__':
    if '--freeze' in sys.argv:freeze()
    elif '--combine'in sys.argv:combine()
    elif len(sys.argv)==3:run(int(sys.argv[1]),int(sys.argv[2]))
    else:run(0,1);combine()
