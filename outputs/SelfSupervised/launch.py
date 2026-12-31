import os,sys,subprocess,hashlib,json
from pathlib import Path
os.chdir('/content')
assert not Path('selfsup.pid').exists()
for p,h in json.loads(Path('parts.json').read_text()).items():
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
proc=subprocess.Popen([sys.executable,'-u','boot.py'],stdout=open('boot.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
Path('selfsup.pid').write_text(str(proc.pid))
print('Started',proc.pid)

