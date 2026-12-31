from pathlib import Path
import os,subprocess,sys
os.chdir('/content')
for f in ['gguf.py','open_vl.py']:
    assert "__import__('policy').read_media(r)" in Path(f).read_text(),f
print('Unified image loader verified')
assert not Path('resume.pid').exists()
p=subprocess.Popen([sys.executable,'-u','resume.py'],stdout=open('resume.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
Path('resume.pid').write_text(str(p.pid))
print('Queued',p.pid)
