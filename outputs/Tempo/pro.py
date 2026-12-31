import sys,os,subprocess,zipfile,time,json,shutil,traceback
from pathlib import Path
from datetime import datetime,timezone
def stamp():return datetime.now(timezone.utc).isoformat()
hardware=json.loads(Path('hardware.json').read_text())
print(hardware,shutil.disk_usage('/content'),flush=True)
os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_XET_HIGH_PERFORMANCE='1',HF_HUB_DOWNLOAD_TIMEOUT='160',HF_HUB_DISABLE_TELEMETRY='1')
big=hardware['bytes']>75e9
fp8=big and hardware['capability'][0]>=9
def run(script,*args):
    print(stamp(),script,args,flush=True)
    ret=subprocess.run([sys.executable,'-u',script,*args])
    print(stamp(),script,ret.returncode,flush=True)
    return not ret.returncode
def count(tag):
    p=Path('runs',tag+'.jsonl')
    return len(p.read_text().splitlines()) if p.is_file() else 0
def save():
    with zipfile.ZipFile('pro-out.tmp','w',8) as z:
        for f in list(Path('runs').glob('*.jsonl'))+list(Path('.').glob('*.log'))+[Path('hardware.json')]:
            z.write(f)
    Path('pro-out.tmp').replace('pro-out.zip')
def gg():
    if not run('prepare_gguf.py'):return
    run('gguf.py')
    if Path('server.log').exists():Path('server.log').replace('qwen-server.log')
prefetch=subprocess.Popen([sys.executable,'-u','warm.py'],stdout=open('warm.log','w'),stderr=subprocess.STDOUT)
gg()
os.environ['BATCH']='6'
run('run8.py','qwen3','smol','qwen25','qwen35')
prefetch.wait()
run('run8.py','muse')
print('Completion counts',{k:count(k)for k in ('qwen4','qwen3','qwen35','qwen25','smol','muse')},flush=True)
assert all(count(k)==1024 for k in ('qwen4','qwen3','qwen35','qwen25','smol','muse'))




