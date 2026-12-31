"""Local analysis replay using only the extracted E36 evidence. No network or GPU."""
from pathlib import Path
import json,hashlib,time,subprocess,sys
def sha(p):
    h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def validate(root,expected):
    diffs=[]
    for name,h in expected.items():
        path=(root/name).resolve()
        assert path.is_relative_to(root/'outputs')
        if not path.is_file()or sha(path)!=h:diffs.append(name)
    return diffs
def main():
    assert __debug__,'Enable Python assertions.'
    base=Path(__file__).resolve().parent
    assert base==Path.cwd().resolve()and base.name=='Axes'
    root=base.parents[1]
    files=json.loads((base/'manifest.json').read_bytes())
    before=validate(root,files)
    if before:raise ValueError('Pre-replay file differences. Use an unchanged extraction.',before)
    print(len(files),'hashes verified',flush=True)
    start=time.monotonic()
    for name in ('sanity','score','effects','counterfactual','preferences','examples','session_check','verify','view','pages'):
        t=time.monotonic()
        subprocess.run([sys.executable,'-B',name+'.py'],cwd=base,check=True)
        print('PASS',name,round(time.monotonic()-t,2),'seconds',flush=True)
    after=validate(root,files)
    if after:raise ValueError('Regenerated files differ. Check the platform, packages and outputs.',after)
    print('Full replay OK. All hashes agree.',round(time.monotonic()-start,2),'seconds.')
if __name__=='__main__':main()
