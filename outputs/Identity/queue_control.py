from pathlib import Path
import os,subprocess,sys
os.chdir('/content')
assert not Path('visual.pid').exists()
p=subprocess.Popen([sys.executable,'-u','control.py','after'],stdout=open('visual.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
Path('visual.pid').write_text(str(p.pid));print(p.pid)
