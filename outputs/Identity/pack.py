from policy import *
import zipfile
files=['open_vl.py','gguf.py','prepare_gguf.py','pro.py','trial.py','run8.py','cases.json','policy.py']
out=Path('../identity-input.zip')
with zipfile.ZipFile(out,'w',8) as z:
    for f in files:z.write(f)
    for f in Path('cache').glob('*.jpg'):z.write(f)
print(out.stat().st_size)

