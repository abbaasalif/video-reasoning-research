import os,sys,subprocess
from pathlib import Path
os.chdir('/content')
assert Path('open_vl.py').exists()
code="""import os
os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_DOWNLOAD_TIMEOUT='160')
from huggingface_hub import snapshot_download
from open_vl import models
name,rev=models['muse']
print('Preloading',name,flush=True)
snapshot_download(name,revision=rev,allow_patterns=['*.json','*.txt','*.safetensors','*.jinja','*.model'],max_workers=3)
print('Ready',flush=True)
"""
if not Path('preload.log').exists():
    p=subprocess.Popen([sys.executable,'-u','-c',code],stdout=open('preload.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
    print('Preloading Muse during the four smaller checkpoints',p.pid)
print(Path('progress.jsonl').read_text().splitlines()[-1])
