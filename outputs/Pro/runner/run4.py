import os,sys,time,subprocess,zipfile,shutil
from pathlib import Path
os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_DOWNLOAD_TIMEOUT='120',HF_XET_HIGH_PERFORMANCE='1')
import torch
print(torch.cuda.get_device_name(),torch.cuda.mem_get_info(),shutil.disk_usage('/content'),flush=True)
subprocess.run([sys.executable,'-m','pip','install','-q','transformers==5.27.1','kernels','accelerate'],check=True)
from huggingface_hub import snapshot_download
from qwen4 import name,rev,processor,pr
for repo,v in [(processor,pr),(name,rev)]:
    print('Loading',repo,time.strftime('%H:%M:%S'),flush=True)
    for j in range(4):
        try:
            snapshot_download(repo,revision=v,allow_patterns=['*.json','*.txt','*.safetensors','*.jinja','*.model'],max_workers=6)
            break
        except Exception as e:
            print(type(e).__name__,flush=True)
            import huggingface_hub.constants as hfc
            hfc.HF_HUB_DISABLE_XET=True
    else:raise RuntimeError('download failed')
print('Running',time.strftime('%H:%M:%S'),flush=True)
rc=subprocess.run([sys.executable,'-u','qwen4.py'])
with zipfile.ZipFile('povout.zip','w',8) as z:
    for file in Path('runs').glob('*.jsonl'):z.write(file)
print('Finished all' if not rc.returncode else 'runner failed',flush=True)
