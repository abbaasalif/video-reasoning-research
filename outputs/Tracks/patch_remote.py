import os,sys,subprocess,zipfile,shutil
from pathlib import Path
os.chdir('/content')
assert 'FINISHED test' in Path('exam.log').read_text()
folder=Path('/content/fixed')
folder.mkdir(exist_ok=True)
for k in ['tracks.py','tracks.safetensors','probes.safetensors','hardware.json']:shutil.copy(k,folder/k)
with zipfile.ZipFile('patch.zip')as z:z.extractall(folder)
assert not Path('fix.pid').exists()
p=subprocess.Popen([sys.executable,'-u','tracks.py'],cwd=folder,stdout=open('fix.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
Path('fix.pid').write_text(str(p.pid))
print(p.pid)
