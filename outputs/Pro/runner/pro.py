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
try:
    if fp8:
        run('run4.py')
        if count('native')+count('qwen4')==0:gg()
    else:gg()
    save()
    os.environ['BATCH']='6' if not big else '8'
    run('run8.py')
    if count('muse')==0:
        if not Path('llama').exists():run('prepare_gguf.py')
        if run('muse_gguf.py'):run('gguf.py','muse')
finally:
    print(stamp(),'ended',[(tag,count(tag)) for tag in ['native','qwen4','qwen35','qwen3','qwen25','smol','muse']],flush=True)
    save()
