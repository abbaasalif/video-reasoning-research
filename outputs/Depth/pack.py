from trial import *
from zipfile import ZipFile
with ZipFile('../Depth-input.zip','w',8) as z:
    for f in ('requests.jsonl','trial.py','gguf.py','prepare_gguf.py','open_vl.py','run8.py','pro.py'):
        z.write(f)
