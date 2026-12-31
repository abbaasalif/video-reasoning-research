import os,sys,subprocess,zipfile,json
from pathlib import Path
os.chdir('/content')
dest=Path('budget');dest.mkdir(exist_ok=True)
zipfile.ZipFile('timeline-budget.zip').extractall(dest)
os.chdir(dest)
for name in ('llama','gguf','hardware.json'):
    p=Path(name)
    if not p.exists():p.symlink_to(p.absolute().parent.parent/name)
os.environ['BATCH']='6'
for args in [('gguf.py',),('open_vl.py','qwen3')]:
    with open(args[0]+'.log','w') as log:
        ret=subprocess.run([sys.executable,'-u',*args],stdout=log,stderr=subprocess.STDOUT)
    print(ret.returncode,Path(args[0]+'.log').read_text()[-350:])
    with zipfile.ZipFile('../budget.zip','w',8) as z:
        for f in Path('runs').glob('*.jsonl'):z.write(f)
print({p.stem:len(p.read_text().splitlines()) for p in Path('runs').glob('*.jsonl')})
