"""Prepare a fresh runtime with a saved prefix and only the media still needed."""
from stage import *
import shutil
base=Path('../../work/resolve/restart')
base.mkdir(exist_ok=True)
prefix=Path('runs/muse.jsonl')
assert not Path('restore.json').exists()
assert len(records(prefix))==560
jobs=[r for group in rounds(prefix) for r in group]
assert len(jobs)==272 and all(r['phase']==3 for r in jobs)
hs={h for r in jobs for h in r['hashes']}
lock=load('inference.json')
for k,h in lock['files'].items():assert digest(k)==h
archive=base/'selfsup-input.zip'
with zipfile.ZipFile(archive,'w',8) as z:
    for file in ['trial.py','policy.py','open_vl.py','run8.py','requests.json','runs/muse.jsonl']:z.write(file)
    z.writestr('pro.py',"import os,sys,subprocess\nos.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_XET_HIGH_PERFORMANCE='1',HF_HUB_DOWNLOAD_TIMEOUT='160',HF_HUB_DISABLE_TELEMETRY='1')\nsubprocess.run([sys.executable,'-u','run8.py','muse'],check=True)\n")
    for h in sorted(hs):
        p='cache/'+h+'.jpg';assert digest(p)==h;z.write(p)
parts=[Path('boot.py')]
with archive.open('rb')as f:
    i=0
    while b:=f.read(9*1024*1024):
        p=base/f'part-{i:02d}.bin';p.write_bytes(b);parts.append(p);i+=1
(base/'parts.json').write_text(json.dumps({p.name:digest(p)for p in parts}))
for f in ['progress.jsonl','hardware.json']:shutil.copyfile(f,'original_'+f)
Path('restore.json').write_text(json.dumps(dict(time=utc(),sha256_prefix=digest(prefix),rows=560,remaining=len(jobs),sha256_archive=digest(archive),media_count=len(hs)),indent=1))
print('Restored',len(jobs),len(hs),archive.stat().st_size)
