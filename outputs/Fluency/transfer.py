"""Transfer the study inputs and audited output blocks through the user's Colab CLI."""
import hashlib,json,sys,zipfile,re,io
from pathlib import Path
from colab_cli.common import state
from colab_cli.contents import ContentsClient
base=Path('../../work/fluency')
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def show(b,limit=15):
    for line in b.decode('utf8',errors='replace').splitlines()[-limit:]:
        if any(x in line.lower()for x in ['token=','key=','http','huggingface.co','bearer ','signature=','proxy','api_key','password','secret','authorization']):continue
        print(line[:420],flush=True)
def run(action,split='dev'):
    assert split in ('dev','test')
    s=state.get_session('flow39')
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
        show(get('flow39-weights.log','weights.log'));return
    folder='flow39'+split
    filename=folder+'-upload.json'
    manifest=load(filename)
    assert manifest['split']==split
    if action=='upload':
        for k,h in manifest['parts'].items():
            assert k==Path(k).name and re.fullmatch(folder+r'-\d\d\.bin',k)
            p=base/k;assert sha(p.read_bytes())==h
            client.upload(str(p),'/content/'+k)
            print('Uploaded',k,len(p.read_bytes()),flush=True)
        client.upload(filename,'/content/'+filename)
        print('Uploaded manifest',flush=True)
        show(get('flow39-weights.log','weights.log',True));return
    assert action in ('status','backup','results','log')
    show(get(folder+'/run.log',split+'.log'),30 if action=='log'else 6)
    if action=='log':return
    n_expected=16 if split=='dev'else 160
    for tag in ('qwen','smol'):
        dest=base/split/tag;dest.mkdir(exist_ok=True,parents=True)
        rel=dest.relative_to(base)
        src=folder+'/'+tag+'/'
        status=get(src+'runtime.json',rel/'progress.json',True)
        if not status:
            if action=='results':raise ValueError('No run metadata')
            continue
        meta=json.loads(status)
        count=80 if split=='dev'else 1344 if tag=='qwen'else 1184
        assert meta['tag']==tag and meta['split']==split and meta['per_video']==count
        assert meta['videos']*count==meta['requests']and meta['expected']==n_expected*count
        assert meta['hashes']=={k:h for k,h in manifest['entries'].items()if not k.endswith('.jpg')}
        print('Checkpoint',tag,meta['videos'],meta['requests'],'complete',meta['complete'],flush=True)
        if action=='status':continue
        if action=='results':assert meta['complete'] and meta['videos']==n_expected
        total=0
        for j,(k,v)in enumerate(meta['blocks'].items()):
            assert k==f'block{j:02d}.zip'
            path=dest/k
            old=path.read_bytes()if path.is_file()else None
            if old and sha(old)==v['sha']:total=v['through'];continue
            b=get(src+k,rel/('incoming-'+k))
            if sha(b)!=v['sha']:
                assert action=='backup'and v['through']%8
                print('Partial block advanced during download. Last valid archive retained.');break
            with zipfile.ZipFile(io.BytesIO(b))as z:
                assert z.testzip()is None
                names=[('D'if split=='dev'else'F')+f'{i:03}.json'for i in range(8*j+1,v['through']+1)]
                assert names==z.namelist()
                if old:
                    with zipfile.ZipFile(io.BytesIO(old))as p:
                        assert all(p.read(n)==z.read(n)for n in p.namelist())
                for name in names:
                    r=json.loads(z.read(name));assert r['id']==Path(name).stem and r['tag']==tag and r['hashes']==meta['hashes'] and len(r['rows'])==count
            path.write_bytes(b);total=v['through']
            print('Verified',tag,k,len(b),'bytes',total,'recordings',flush=True)
        if total==meta['videos']:(dest/'backup.json').write_bytes(status)
        if action=='results':
            assert total==n_expected;(dest/'runtime.json').write_bytes(status)
        print('Local copies through',tag,total,flush=True)
if __name__=='__main__':
    try:run(*sys.argv[1:])
    except Exception as exc:
        print('Transfer incomplete',type(exc).__name__,flush=True)
        import traceback
        print('Line',[(Path(row.filename).name,row.lineno)for row in traceback.extract_tb(exc.__traceback__)][-6:],flush=True)
        sys.exit(1)
