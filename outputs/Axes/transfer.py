"""Upload to or retrieve from the named Colab session. Never print credentials, URLs or model choices."""
from pathlib import Path
import json,sys,hashlib,zipfile
from colab_cli.common import state
from colab_cli.contents import ContentsClient
base=Path('../../work/axes')
def sha(b):return hashlib.sha256(b).hexdigest()
def show(data):
    for s in data.decode('utf8',errors='replace').splitlines()[-14:]:
        if any(x in s.lower()for x in ['token=','key=','http','huggingface.co','bearer ','signature=','proxy','api_key']):continue
        print(s[:265])
def transfer(mode):
    # The study outlasts a single Colab access token. Use the CLI's normal
    # renewal path for this exact session without creating another assignment.
    s=state.get_session('axes36')
    assert s and any(k in str(s.accelerator) for k in ('L4','A100','G4','H100'))
    c=ContentsClient(s)
    def get(filename,where,optional=False):
        try:c.download('/content/'+filename,str(base/where))
        except Exception as ex:
            if optional:return b''
            print('Download failed',filename,type(ex).__name__,flush=True)
            raise
        return (base/where).read_bytes()
    if mode=='weights':
        show(get('weights.log','weights.log'));return
    manifest=json.loads(Path('axes36-upload.json').read_bytes())
    if mode in ('upload','resume96'):
        if mode=='resume96':
            archive=base/'prefix96.zip'
            assert s.accelerator=='L4' and sha(archive.read_bytes())=='339cd9ae608867c99eff39898f0e09b21a48658fba2a37dafef652d5523be583'
        for name,h in manifest['parts'].items():
            path=base/name
            assert sha(path.read_bytes())==h
            c.upload(str(path),'/content/'+name);print('Uploaded',name,path.stat().st_size,flush=True)
        c.upload('axes36-upload.json','/content/axes36-upload.json')
        print('Uploaded manifest',flush=True)
        if mode=='resume96':
            c.upload(str(archive),'/content/prefix96.zip')
            print('Uploaded verified 96-recording prefix for recovery',flush=True)
        show(get('weights.log','weights.log',True))
        return
    show(get('axes36/run.log','run.log'))
    info=get('axes36/runtime.json','progress.json',True)
    if not info:
        if mode in ('progress','backup'):return
        raise RuntimeError('Missing final status')
    meta=json.loads(info)
    assert meta['videos']*592==meta['decisions']and meta['expected']==94720
    print('Saved',meta['videos'],meta['decisions'],'complete',meta['complete'])
    if mode=='progress':return
    assert mode in ('backup','results')
    if mode=='results':assert meta['complete']
    b=get('axes36/axes36.zip','download36.zip')
    with zipfile.ZipFile(base/'download36.zip')as z:
        assert z.testzip()is None
        data=json.loads(z.read('runtime.json'))
        assert set(data['hashes'])=={'questions.py','reader.py','inputs.json','protocol.md'}
        assert all(h==manifest['entries'][k] for k,h in data['hashes'].items())
        assert data['videos']>=meta['videos']
        assert set(z.namelist())=={'runtime.json'}|{'records/A%03d.json'%j for j in range(1,data['videos']+1)}
        if mode=='results':assert data['complete'] and data['videos']==160
        prevfile=base/'checkpoint36.zip'
        if prevfile.exists():
            with zipfile.ZipFile(prevfile)as p:
                for k in p.namelist():
                    if k!='runtime.json':assert p.read(k)==z.read(k)
                print('Prefix matches previous backup of',len(p.namelist())-1,'videos')
        out='axes36.zip'if mode=='results'else 'checkpoint36.zip'
        (base/out).write_bytes(b)
        print('Checked',out,len(b),'bytes',sha(b))
if __name__=='__main__':
    try:transfer(sys.argv[1])
    except Exception as exc:
        print('Transfer issue',type(exc).__name__)
        sys.exit(1)
