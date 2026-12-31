"""Build label-free GPU input, excluding all answer keys, response logs and credentials."""
from trial import *
from zipfile import ZipFile
files=['requests.jsonl','open_vl.py','gguf.py','pro.py','run8.py','trial.py','prepare_gguf.py']
with ZipFile('../Timeline-input.zip','w') as z:
    for f in files:z.write(f)
    for h in sorted({h for r in records(Path('requests.jsonl')) for h in r['hashes']}):
        p=Path('cache',h+'.jpg')
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h
        z.write(p)


