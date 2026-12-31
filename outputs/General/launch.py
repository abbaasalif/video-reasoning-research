import os,subprocess,sys,zipfile
from pathlib import Path
os.chdir('/content')
import json,hashlib
m=json.loads(Path('parts.json').read_text())
for f,h in m.items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
assert not Path('workbench.pid').exists()
proc=subprocess.Popen([sys.executable,'-u','boot.py'],stdout=open('boot.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
Path('workbench.pid').write_text(str(proc.pid))
print('Starting',proc.pid)

