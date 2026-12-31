import hashlib,json,datetime
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify():
    m=json.loads(Path('lock.json').read_text())
    for f,h in m['files'].items():assert sha(f)==h,f
if __name__=='__main__':
    files=['world.py','film.py','record.py','learn.py','extract.py','memory.py','frozen/training.json','frozen/weights.pt','protocol.md','labels.json','worlds.json','run_pixels.py']
    with open('lock.json','x')as f:json.dump(dict(frozen=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={p:sha(p)for p in files}),f,indent=1)
