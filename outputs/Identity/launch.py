import os,subprocess,sys,zipfile
from pathlib import Path
os.chdir('/content')
assert zipfile.ZipFile('identity-input.zip').testzip() is None
assert not Path('workbench.pid').exists()
proc=subprocess.Popen([sys.executable,'-u','boot.py'],stdout=open('boot.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
Path('workbench.pid').write_text(str(proc.pid))
print('Starting',proc.pid)

