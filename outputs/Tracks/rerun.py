import os,sys,subprocess
from pathlib import Path
os.chdir('/content')
assert 'non contiguous tensor' in Path('learn.log').read_text() and not Path('movies.json').exists()
assert 'contiguous()'in Path('tracks.py').read_text()
assert not Path('retry.pid').exists()
Path('learn.log').rename('initial.log')
Path('tracks.safetensors').rename('initial.safetensors')
p=subprocess.Popen([sys.executable,'-u','tracks.py'],stdout=open('learn.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
Path('retry.pid').write_text(str(p.pid))
print(p.pid)
