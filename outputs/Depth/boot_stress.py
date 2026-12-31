import os,sys,subprocess,zipfile,json,time
from pathlib import Path
os.chdir('/content')
dest=Path('stress');dest.mkdir(exist_ok=True)
zipfile.ZipFile('depth-stress.zip').extractall(dest)
os.chdir(dest)
os.environ['BATCH']='3'
for name in ('llama','gguf','hardware.json'):
    p=Path(name)
    if not p.exists():p.symlink_to(p.absolute().parent.parent/name)
def sync():
    with zipfile.ZipFile('ctrl.tmp','w',8) as z:
        for f in list(Path('runs').glob('*.jsonl'))+list(Path().glob('*.log')):
            z.write(f)
    Path('ctrl.tmp').replace('../stress.zip')
for script in ('gguf','run8'):
    with open(script+'.log','w') as out:
        s=subprocess.Popen([sys.executable,'-u',script+'.py'],stdout=out,stderr=subprocess.STDOUT)
        while s.poll()==None:
            try:s.wait(35)
            except subprocess.TimeoutExpired:sync()
    sync()
    print(script,s.returncode,Path(script+'.log').read_text()[-420:])
print({p.stem:len(p.read_text().splitlines()) for p in Path('runs').glob('*.jsonl')})



