"""Colab cell. Short progress report, without secrets or signed download URLs."""
from pathlib import Path
import os,json,hashlib,re
os.chdir('/content')
for file in ['weights.log','run.log']:
    if Path(file).exists():
        for line in Path(file).read_text(errors='replace').splitlines()[-14:]:
            if any(k in line.lower()for k in ('token=','key=','http','huggingface.co','bearer ','signature=')):continue
            print(line[:350])
if Path('runtime.json').exists():
    r=json.loads(Path('runtime.json').read_bytes())
    print('saved',r['objects'],'complete',r['complete'],'checked',len(r['verification']))
    if r['complete']:
        f=Path('motion35.zip');print(f.name,f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest())
