from pathlib import Path
from score import load,H
import json,zipfile
base=Path('../../work/tracks')
files={}
for g in ['*.md','*.html','*.csv','*.json','*.jsonl','*.safetensors','*.tpl','images/*.jpg','*.py','verify.js','masks/*.npz']:
    for p in Path('.').glob(g):
        if p.name not in ['setup.py','patch_remote.py','finish.py','fix.py','plumb.py','package.py','bundle.py','transfer.py','launch_remote.py','ship.py','lookup.py','manifest.json','rerun.py','check_gpu.py','progress.py','build_report.py','trial.py','quick.py','reportpart.md']:files[p.as_posix()]=p
for k in ['learn.zip','exam.zip']:files[k]=base/k
out=Path('../Tracks-study.zip')
manifest={}
with zipfile.ZipFile(out,'w',8,compresslevel=3)as z:
    for k,p in sorted(files.items()):
        b=p.read_bytes();manifest[k]=H(b)
        z.writestr('Tracks/'+k,b,compress_type=0 if p.suffix in ('.jpg','.zip')else 8)
    Path('manifest.json').write_text(json.dumps(manifest,indent=1))
    z.write('manifest.json','Tracks/manifest.json')
with zipfile.ZipFile(out)as z:
    assert z.testzip() is None
    assert all(H(z.read('Tracks/'+k))==h for k,h in manifest.items())
print('Verified',len(files),'files',out.stat().st_size)
