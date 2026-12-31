"""Transfer only explicit project files to/from one active runtime using Colab CLI."""
from colab_cli.common import state
from colab_cli.contents import ContentsClient
import sys,hashlib,json,zipfile
from pathlib import Path
base=Path('../../work/tracks')
s=state.store.get('tracksfit')
assert s and any(k in str(s.accelerator)for k in ['L4','G4','A100','H100'])
c=ContentsClient(s)
def upload():
    manifest=json.loads((base/'upload.json').read_bytes())
    assert manifest['stage']==sys.argv[1]
    for k,h in manifest['hashes'].items():
        p=Path(k) if k=='tracks.py' else base/k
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
            assert f in ['hardware.json','tracks.safetensors','probes.safetensors','steps.jsonl','validation.json','predictions.jsonl','features.jsonl']
            Path(f).write_bytes(z.read(f))
            print(f,Path(f).stat().st_size)
if sys.argv[1] in ['learn','exam']:upload()
else:download()
