from policy import *
import zipfile,platform
sources='open_vl.py gguf.py prepare_gguf.py pro.py trial.py run8.py cases.json policy.py vision.py program.py'.split()
file=Path('../general-input.zip')
with zipfile.ZipFile(file,'w',8) as z:
    for p in sources:z.write(p)
    for folder in ['cache','bank']:
        for p in sorted(Path(folder).glob('*.jpg')):z.write(p)
chunks={}
with file.open('rb') as f:
    while b:=f.read(9*1024*1024):
        p='part-%02d.bin'%len(chunks)
        chunks[p]=hashlib.sha256(b).hexdigest()
        Path('../../work/general',p).write_bytes(b)
Path('parts.json').write_text(json.dumps(chunks))
code=sources+['prepare.py','sampling.py','select_panel.py','hosted.py','transport.py','protocol.md','questions.json','development.json','labels.json','boot.py','launch.py','parts.json']
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
Path('freeze.json').write_text(json.dumps(dict(utc=utc(),files={p:digest(p) for p in code},archive=digest(file),calls=420),indent=2))
print('Package',file.stat().st_size,'bytes',len(chunks),'parts')

