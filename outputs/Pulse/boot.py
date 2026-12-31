import sys,os,json,zipfile,time,torch,subprocess
from pathlib import Path
os.chdir('/content')
device=torch.cuda.get_device_name()
assert any(m in device for m in ['A100','H100','L4','RTX PRO 6000','RTX Pro 6000']),device
hardware=dict(device=device,bytes=torch.cuda.get_device_properties(0).total_memory,capability=torch.cuda.get_device_capability(),torch=str(torch.__version__))
Path('hardware.json').write_text(json.dumps(hardware))
if not Path('selfsup-input.zip').exists():
    with open('selfsup-input.zip','wb') as out:
        for f in sorted(Path('.').glob('part-*.bin')):out.write(f.read_bytes())
zipfile.ZipFile('selfsup-input.zip').extractall()
Path('runs').mkdir(exist_ok=True)
proc=subprocess.Popen([sys.executable,'-u','pro.py'],stdout=open('execute.log','w'),stderr=subprocess.STDOUT)
while True:
    rc=proc.poll()
    with zipfile.ZipFile('sync.tmp','w',8) as z:
        counts={}
        for f in Path('runs').glob('*.jsonl'):
            data=f.read_bytes()
            data=data[:data.rfind(b'\n')+1]
            counts[f.stem]=data.count(b'\n')
            z.writestr(f.as_posix(),data)
        for f in Path('decisions').glob('*.json'):z.write(f)
        for f in Path('derived').glob('*.jpg'):
            import hashlib
            b=f.read_bytes()
            if hashlib.sha256(b).hexdigest()==f.stem:z.writestr(f.as_posix(),b)
        gpu=subprocess.getoutput('nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader')
        row=dict(timestamp=time.time(),counts=counts,gpu=gpu,rc=rc)
        with open('progress.jsonl','a') as fd:print(json.dumps(row),file=fd)
        z.write('progress.jsonl');z.write('hardware.json')
        for f in Path('.').glob('*.log'):
            z.writestr(f.name,f.read_bytes()[-5000:])
    Path('sync.tmp').replace('sync.zip')
    if rc is not None:break
    try:proc.wait(20)
    except subprocess.TimeoutExpired:pass
print(row)







