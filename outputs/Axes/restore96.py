"""Technical recovery after losing the first Colab runtime. Run before launch.py in a fresh runtime only."""
from pathlib import Path
import json,zipfile,hashlib,os,sys
def restore():
    import torch,transformers,PIL
    root=Path('/content');work=root/'axes36';records=work/'records'
    b=root/'prefix96.zip'
    assert hashlib.sha256(b.read_bytes()).hexdigest()=='339cd9ae608867c99eff39898f0e09b21a48658fba2a37dafef652d5523be583'
    manifest=json.loads((root/'axes36-upload.json').read_bytes())
    assert not (work/'run.pid').exists() and not (work/'runtime.json').exists()
    with zipfile.ZipFile(b)as z:
        assert z.testzip()is None
        m=json.loads(z.read('runtime.json'))
        assert m['videos']==96 and m['decisions']==56832 and not m['complete']and not m['resumed']
        assert m['revision']=='89644892e4d85e24eaac8bacfd4f463576704203'
        assert m['model']=='Qwen/Qwen3-VL-2B-Instruct'
        print('New device',torch.cuda.get_device_name(),torch.__version__,transformers.__version__,PIL.__version__,flush=True)
        assert m['gpu']==torch.cuda.get_device_name()=='NVIDIA L4'
        assert m['torch']==str(torch.__version__)and m['transformers']==transformers.__version__ and m['pillow']==PIL.__version__
        assert all(manifest['entries'][name]==value for name,value in m['hashes'].items())
        names=['records/A%03d.json'%i for i in range(1,97)]
        assert set(z.namelist())==set(names)|{'runtime.json'}
        records.mkdir(parents=True,exist_ok=True)
        assert not set(p.name for p in records.iterdir())-{Path(name).name for name in names}
        for name in names:
            raw=z.read(name);d=json.loads(raw);path=work/name
            assert d['id']==path.stem and d['hashes']==m['hashes'] and len(d['predictions'])==592
            assert d['sheet']+'.jpg'in manifest['entries']
            if path.exists():assert path.read_bytes()==raw
            else:path.write_bytes(raw)
        print('Restored 96 complete and unchanged E36 records. Next is A097.',flush=True)
restore()
