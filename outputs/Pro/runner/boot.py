from pathlib import Path
import zipfile, subprocess,sys,json,os,time
from datetime import datetime,timezone
import torch
device=torch.cuda.get_device_name()
allowed=['A100','H100','L4','RTX PRO 6000']
if not any(name in device.upper() for name in allowed):raise RuntimeError('Unapproved GPU: '+device)
hardware=dict(device=device,bytes=torch.cuda.mem_get_info()[1],capability=torch.cuda.get_device_capability(),start=datetime.now(timezone.utc).isoformat(),driver=subprocess.check_output(['nvidia-smi','--query-gpu=name,driver_version,memory.total','--format=csv'],text=True))
print(hardware)
Path('hardware.json').write_text(json.dumps(hardware))
for z in ['input.zip','video.zip','runner.zip']:zipfile.ZipFile(z).extractall('/content')
pov_proc=subprocess.Popen([sys.executable,'-u','pro.py'],stdout=open('pro.log','w'),stderr=subprocess.STDOUT)
print('launched',pov_proc.pid)
