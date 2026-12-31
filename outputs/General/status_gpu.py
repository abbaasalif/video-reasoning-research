"""Read model cache progress, storage remaining and GPU utilization on the active runtime."""
import subprocess,shutil
from pathlib import Path
print('Free GB',round(shutil.disk_usage('/content').free/1e9,2))
print(subprocess.getoutput('nvidia-smi --query-gpu=name,memory.used,utilization.gpu --format=csv,noheader'))
p=Path.home()/'.cache'/'huggingface'/'hub'/'models--meta-models--Muse-Glimmer-1.5-30B'/'blobs'
if p.exists():
    print('Muse staged GB',round(sum(f.stat().st_size for f in p.iterdir())/1e9,2),'partial files',len(list(p.glob('*.incomplete'))))
for name in ['progress.jsonl','resume.jsonl','execute.log','muse.log','resume.log']:
    path=Path('/content',name)
    if path.is_file():print(name,path.read_text(errors='replace').splitlines()[-1][:190] if path.stat().st_size else 'empty')
