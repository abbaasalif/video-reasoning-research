from pathlib import Path
import subprocess,zipfile,os,sys,json,shutil,time
def save():
    with zipfile.ZipFile('out.part','w',8) as z:
        for p in list(Path('final').glob('*.jsonl'))+list(Path('errors').glob('*.jsonl'))+[Path('hardware.json')]+list(Path('.').glob('*.log')):
            if p.name!='server.log':z.write(p)
    Path('out.part').replace('order-out.zip')
def step(name,*args):
    print(time.strftime('%H:%M:%S'),name,args,shutil.disk_usage('/content'),flush=True)
    rc=subprocess.run([sys.executable,'-u',name,*args]).returncode
    print(name,'exit',rc,flush=True)
    save()
    return rc==0
if __name__=='__main__':
    for p in ['errors','final']:Path(p).mkdir(exist_ok=True)
    os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_XET_HIGH_PERFORMANCE='1',HF_HUB_DOWNLOAD_TIMEOUT='160',HF_HUB_DISABLE_TELEMETRY='1')
    if not sys.argv[1:] or 'qwen4' in sys.argv[1:]:
        if step('prepare_gguf.py'):step('gguf.py')
    rest=[k for k in sys.argv[1:] if k!='qwen4']
    if not sys.argv[1:] or rest:step('suite.py',*rest)
    print('Order study ended',[(p.name,len(p.read_text().splitlines())) for p in Path('final').glob('*.jsonl')],flush=True)
    save()
