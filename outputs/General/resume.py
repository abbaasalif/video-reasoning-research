"""Resume interrupted GPU requests using the saved per-model decision graphs."""
import subprocess,sys,os,time,json,zipfile,hashlib
from pathlib import Path
os.chdir('/content')
def count(tag):
    p=Path('runs',tag+'.jsonl')
    return len(p.read_bytes().splitlines()) if p.is_file() else 0
def snapshot(done):
    with zipfile.ZipFile('resume.tmp','w',8) as z:
        counts={}
        for f in Path('runs').glob('*.jsonl'):
            b=f.read_bytes();b=b[:b.rfind(b'\n')+1]
            z.writestr(f.as_posix(),b);counts[f.stem]=b.count(b'\n')
        for f in Path('decisions').glob('*.json'):z.write(f)
        for f in Path('derived').glob('*.jpg'):
            b=f.read_bytes()
            if hashlib.sha256(b).hexdigest()==f.stem:z.writestr(f.as_posix(),b)
        for f in Path('.').glob('*.log'):z.writestr(f.name,f.read_bytes()[-5000:])
        gpu=subprocess.getoutput('nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader')
        row=dict(timestamp=time.time(),counts=counts,gpu=gpu,rc=done,resume=True)
        with open('resume.jsonl','a') as fp:print(json.dumps(row),file=fp)
        z.writestr('progress.jsonl',Path('progress.jsonl').read_bytes()+Path('resume.jsonl').read_bytes())
        z.write('hardware.json')
    Path('resume.tmp').replace('resume.zip')
if __name__=='__main__':
    while True:
        try:
            if json.loads(Path('progress.jsonl').read_text().splitlines()[-1])['rc'] is not None:break
        except Exception:pass
        time.sleep(6)
    os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    tags=['qwen3','qwen4','smol','qwen25','qwen35','muse']
    for t in tags:
        if count(t)==420:continue
        print('Resuming',t,count(t),flush=True)
        args=['gguf.py'] if t=='qwen4' else ['open_vl.py',t]
        with open('resume.log','a') as log:
            p=subprocess.Popen([sys.executable,'-u',*args],stdout=log,stderr=subprocess.STDOUT)
            while p.poll() is None:
                snapshot(None)
                try:p.wait(timeout=25)
                except subprocess.TimeoutExpired:pass
            print('Finished',t,count(t),p.returncode,flush=True)
    snapshot(int(any(count(t)!=420 for t in tags)))
