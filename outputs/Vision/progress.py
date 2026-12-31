from pathlib import Path
import os,subprocess
os.chdir('/content')
for f in ['weights.log','train.log','testin.log']:
    if Path(f).exists():
        print(f,Path(f).read_text()[-750:])
for f in ['fit.zip','test.zip','predictions.jsonl.tmp']:
    if Path(f).exists():print(f,Path(f).stat().st_size)
print(subprocess.getoutput('nvidia-smi --query-gpu=name,memory.used,utilization.gpu --format=csv'))
