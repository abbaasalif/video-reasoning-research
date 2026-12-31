import time,shutil,json,subprocess
from pathlib import Path
for j in range(60):
    status=order_proc.poll()
    if j%3==0 or status!=None:
        counts={p.stem:len(p.read_bytes().splitlines()) for p in Path('final').glob('*.jsonl')}
        gpu=subprocess.getoutput('nvidia-smi --query-gpu=name,utilization.gpu,memory.used --format=csv,noheader,nounits')
        last=max([p for p in Path('.').glob('*.log') if p.name!='server.log'],key=lambda p:p.stat().st_mtime)
        row=dict(utc=time.strftime('%H:%M:%S'),status=status,counts=counts,gpu=gpu,disk=round(shutil.disk_usage('/content').used/1e9,2),log=last.name,tail=last.read_text(errors='replace')[-100:])
        with open('telemetry.jsonl','a') as f:f.write(json.dumps(row)+'\n')
        if j%15==0 or status!=None:print(row,flush=True)
    if status!=None:break
    time.sleep(10)
