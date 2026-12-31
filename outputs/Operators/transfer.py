"""Study-specific transfers, using the authenticated Colab CLI. No output of URLs or credentials."""
import hashlib,json,sys,zipfile,re,io
from pathlib import Path
from colab_cli.common import state
from colab_cli.contents import ContentsClient
base=Path('../../work/operators')
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def show(b,limit=14):
    for line in b.decode('utf8',errors='replace').splitlines()[-limit:]:
        if any(x in line.lower()for x in ['token=','key=','http','huggingface.co','bearer ','signature=','proxy','api_key','password','secret','authorization']):continue
        print(line[:350],flush=True)
def run(action):
    s=state.get_session('ops38')
    assert s and any(k in str(s.accelerator)for k in ('L4','A100','H100','G4'))
    client=ContentsClient(s)
    print('Assigned',s.accelerator,flush=True)
    def get(src,out,optional=False):
        try:client.download('/content/'+src,str(base/out))
        except Exception:
            if optional:return b''
            raise
        return (base/out).read_bytes()
    if action=='weights':
        show(get('weights.log','weights.log'));return
    manifest=load('ops38-upload.json')
    if action=='upload':
        for k,h in manifest['parts'].items():
            assert k==Path(k).name and re.fullmatch(r'ops38-\d\d\.bin',k)
            p=base/k;assert sha(p.read_bytes())==h
            client.upload(str(p),'/content/'+k)
            print('Uploaded',k,len(p.read_bytes()),flush=True)
        client.upload('ops38-upload.json','/content/ops38-upload.json')
        print('Uploaded manifest',flush=True)
        show(get('weights.log','weights.log',True));return
    assert action in ('status','backup','results','log')
    show(get('ops38/run.log','run.log'))
    if action=='log':return
    status=get('ops38/runtime.json','progress.json',True)
    if not status:
        if action=='results':raise ValueError('No runtime record')
        return
    meta=json.loads(status)
    assert meta['videos']*720==meta['decisions']and meta['expected']==184320
    assert meta['hashes']=={k:h for k,h in manifest['entries'].items()if not k.endswith('.jpg')}
    print('Checkpoint',meta['videos'],meta['decisions'],'complete',meta['complete'],flush=True)
    if action=='status':return
    if action=='results':assert meta['complete'] and meta['videos']==256
    total=0
    for j,(k,v)in enumerate(meta['blocks'].items()):
        assert k==f'block{j+1:02d}.zip'
        path=base/k
        old=path.read_bytes()if path.is_file()else None
        if old and sha(old)==v['sha256']:total=v['last'];continue
        b=get('ops38/'+k,'incoming-'+k)
        if sha(b)!=v['sha256']:
            # A live partial block can grow between reading status and downloading it.
            assert action=='backup'and v['last']%16
            print('Partial block advanced during download. Retain last verified archive.');break
        with zipfile.ZipFile(io.BytesIO(b))as z:
            assert z.testzip()is None
            names=[f'records/O{i:03}.json'for i in range(16*j+1,v['last']+1)]
            assert names==z.namelist()
            if old:
                with zipfile.ZipFile(io.BytesIO(old))as p:
                    assert all(p.read(n)==z.read(n)for n in p.namelist())
            for name in names:
                r=json.loads(z.read(name));assert r['id']==Path(name).stem and r['hashes']==meta['hashes'] and len(r['decisions'])==720
        path.write_bytes(b);total=v['last']
        print('Verified',k,len(b),'bytes',total,'recordings',flush=True)
    if total==meta['videos']:(base/'backup.json').write_bytes(status)
    if action=='results':
        assert total==256;(base/'runtime.json').write_bytes(status)
    print('Local copies through',total,flush=True)
if __name__=='__main__':
    try:run(sys.argv[1])
    except Exception as exc:
        print('Transfer incomplete',type(exc).__name__,flush=True)
        import traceback
        print('Line',traceback.extract_tb(exc.__traceback__)[-1].lineno,flush=True)
        sys.exit(1)
