"""Transfer only explicit project files to/from one active runtime using Colab CLI."""
from colab_cli.common import state
from colab_cli.contents import ContentsClient
import sys,hashlib,json,zipfile
from pathlib import Path
base=Path('../../work/visual')
s=state.store.get('visionfit')
assert s and 'L4' in str(s.accelerator)
c=ContentsClient(s)
def upload():
    manifest=json.loads((base/'upload.json').read_bytes())
    assert manifest['stage']==sys.argv[1]
    for k,h in manifest['hashes'].items():
        p=Path(k) if k=='reader.py' else base/k
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h
        c.upload(str(p),'/content/'+k)
        print(k,p.stat().st_size,flush=True)
    c.upload(str(base/'upload.json'),'/content/upload.json')
def download():
    k=sys.argv[1]
    assert k in ['test.zip','fit.zip']
    c.download('/content/'+k,str(base/k))
    with zipfile.ZipFile(base/k)as z:
        assert z.testzip() is None
        for f in z.namelist():
            assert f in ['hardware.json','lora.safetensors','steps.jsonl','validation.jsonl','predictions.jsonl','timelines.jsonl','rotations.jsonl','components.jsonl','other_video.jsonl','motion.jsonl']
            Path(f).write_bytes(z.read(f))
            print(f,Path(f).stat().st_size)
if sys.argv[1]=='weights':
    h=json.loads(Path('hardware.json').read_bytes())['weights']
    data=b''
    for i in range(12):
        k='weight%d.bin'%i
        c.download('/content/'+k,str(base/k));data+=(base/k).read_bytes()
        if hashlib.sha256(data).hexdigest()==h:break
    assert hashlib.sha256(data).hexdigest()==h
    Path('visual.safetensors').write_bytes(data);print('verified',len(data))
elif sys.argv[1] in ['train','testin']:upload()
else:download()
