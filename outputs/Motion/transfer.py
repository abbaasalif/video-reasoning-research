"""Run using the Colab CLI interpreter in WSL with the user's existing Colab session."""
from pathlib import Path
import json,sys,hashlib,zipfile
from colab_cli.common import state
from colab_cli.contents import ContentsClient
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def transfer(action):
    s=state.store.get('motion35')
    assert s and any(k in str(s.accelerator) for k in ('L4','A100','G4','H100'))
    client=ContentsClient(s)
    base=Path('../../work/motion')
    manifest=json.loads(Path('upload.json').read_bytes())
    if action=='upload':
        for name,code in manifest['parts'].items():
            p=base/name
            assert sha(p)==code
            client.upload(str(p),'/content/'+name)
            print(name,p.stat().st_size,flush=True)
        client.upload('upload.json','/content/upload.json')
    elif action=='results':
        p=base/'motion35.zip'
        client.download('/content/motion35.zip',str(p))
        print('download',p.stat().st_size,sha(p))
        with zipfile.ZipFile(p)as z:
            assert z.testzip()is None
            assert set(z.namelist())=={'runtime.json','predictions.jsonl','features.jsonl'}
            info=json.loads(z.read('runtime.json'))
            assert info['complete'] and info['objects']==len(json.loads(Path('movies.json').read_bytes()))
            for k,code in info['hashes'].items():assert manifest['entries'][k]==code
            for name in z.namelist():
                out=Path(name);data=z.read(name)
                if out.exists():assert data==out.read_bytes()
                else:out.write_bytes(data)
                print(name,len(data),sha(out))
    else:raise ValueError('Use upload or results')
if __name__=='__main__':transfer(sys.argv[1])
