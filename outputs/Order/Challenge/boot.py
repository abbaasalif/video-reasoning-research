import torch,sys,subprocess,time,shutil,os,zipfile,json
from pathlib import Path
gpu=torch.cuda.get_device_name()
assert any(s in gpu.upper() for s in ['L4','A100','H100','RTX PRO 6000']),gpu
device=dict(device=gpu,bytes=torch.cuda.mem_get_info()[1],driver=subprocess.getoutput('nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv'),start=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
print(device,shutil.disk_usage('/content'))
Path('hardware.json').write_text(json.dumps(device))
zipfile.ZipFile('challenge-input.zip').extractall('/content')
order_proc=subprocess.Popen([sys.executable,'-u','launch.py'],stdout=open('order.log','w'),stderr=subprocess.STDOUT)
print('Started',order_proc.pid)
