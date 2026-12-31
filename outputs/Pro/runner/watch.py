import time,subprocess,shutil
from pathlib import Path
import json
p=Path("telemetry.jsonl")
for j in range(54):
    done=pov_proc.poll()
    if j%3==0 or done!=None:
        stats=subprocess.getoutput('nvidia-smi --query-gpu=name,utilization.gpu,memory.used --format=csv,noheader,nounits')
        counts={r.stem:len(r.read_text().splitlines()) for r in Path('runs').glob('*.jsonl')}
        data=dict(when=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),status=done,counts=counts,gpu=stats,used_gb=round(shutil.disk_usage('/content').used/1e9,2))
        with p.open('a') as f:f.write(json.dumps(data)+'\n')
        if j%18==0 or done!=None:print(data['when'],stats,data['used_gb'],counts,flush=True)
    if done!=None:break
    time.sleep(10)
print('exit',pov_proc.poll(),'progress',Path('pro.log').read_text(errors='replace')[-350:])
