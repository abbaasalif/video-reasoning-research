import os,sys,subprocess,hashlib,zipfile,json
from pathlib import Path
os.chdir('/content')
manifest=json.loads(Path('upload.json').read_bytes())
for k,h in manifest['hashes'].items():
    assert hashlib.sha256(Path(k).read_bytes()).hexdigest()==h,k
stage=manifest['stage']
z=Path(stage+'.zip')
with z.open('wb') as f:
    for k in manifest['parts']:f.write(Path(k).read_bytes())
with zipfile.ZipFile(z) as data:data.extractall()
assert 'ready' in Path('weights.log').read_text()
assert not Path(stage+'.pid').exists()
if stage=='exam':assert Path('fit.zip').exists()
p=subprocess.Popen([sys.executable,'-u','tracks.py'],stdout=open(stage+'.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
Path(stage+'.pid').write_text(str(p.pid))
print(stage,p.pid,z.stat().st_size)
