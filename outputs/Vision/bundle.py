import hashlib,zipfile,json,shutil
from pathlib import Path
base=Path('../../work/visual')
files={}
def include(p,k=None):
    p=Path(p);assert p.is_file(),p
    files[k or p.as_posix()]=p
for g in ['*.md','*.html','*.csv','*.pt','*.npz','*.json','*.jsonl','*.safetensors','*.tpl','*.jpg','records/*.json','*.py']:
    for p in Path('.').glob(g):
        if p.name not in ['assemble.py','layout.py','analysis_setup.py','init.py','local.py','setup.py','manifest.json','transfer.py','bundle.py','review.py','tidy.py','enhance.py','components.py','ship.py','progress.py','launch_remote.py','trial.py','main.md','conclusion.md','validation.md','method.md','finalize.py']:include(p)
for r in json.loads(Path('requests.json').read_bytes()):
    for h in r['hashes']:include('cache/'+h+'.jpg')
include('verify.js')
for k in ['testin.zip','train.zip']:include(base/k,k)
include('../Tempo/DINOv3-LICENSE.md','DINOv3-LICENSE.md')
out=Path('../Vision-study.zip')
manifest={}
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=2)as z:
    for k,p in sorted(files.items()):
        b=p.read_bytes()
        manifest[k]=hashlib.sha256(b).hexdigest()
        z.writestr('Vision/'+k,b,compress_type=zipfile.ZIP_STORED if p.suffix in ('.jpg','.zip')else zipfile.ZIP_DEFLATED)
    Path('manifest.json').write_text(json.dumps(manifest,indent=1))
    z.write('manifest.json','Vision/manifest.json')
with zipfile.ZipFile(out)as z:
    assert z.testzip() is None
    for k,h in manifest.items():assert hashlib.sha256(z.read('Vision/'+k)).hexdigest()==h
print('Verified',len(files),'files',out.stat().st_size)
