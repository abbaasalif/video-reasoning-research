"""Colab cell. Verify the file list and hashes, then run without notebook timeouts."""
from pathlib import Path
import os,sys,json,io,hashlib,zipfile,subprocess
os.chdir('/content')
def h(b):return hashlib.sha256(b).hexdigest()
def start():
    assert 'ready' in Path('weights.log').read_text().splitlines()
    manifest=json.loads(Path('upload.json').read_bytes());data=[]
    for part,sha in manifest['parts'].items():
        b=Path(part).read_bytes()
        assert h(b)==sha
        data.append(b)
    raw=b''.join(data)
    assert h(raw)==manifest['archive']
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        assert z.testzip()is None and set(z.namelist())==set(manifest['entries'])
        for name,sha in manifest['entries'].items():
            assert name==Path(name).name and name.endswith(('.jpg','.py','.json','.safetensors','.md'))
            b=z.read(name)
            assert h(b)==sha
            Path(name).write_bytes(b)
    if Path('run.pid').exists():
        pid=int(Path('run.pid').read_text())
        if Path(f'/proc/{pid}/cmdline').exists():
            assert b'reader.py'not in Path(f'/proc/{pid}/cmdline').read_bytes()
    batch=32 if any(k in Path('weights.log').read_text()for k in ['A100','H100','RTX PRO 6000'])else 16
    env=dict(os.environ,E35_BATCH=str(batch),E35_FULL='0')
    if Path('options.json').exists():
        overrides=json.loads(Path('options.json').read_bytes())
        assert set(overrides)<=set(['E35_BATCH','E35_FULL'])
        env.update(overrides)
    p=subprocess.Popen([sys.executable,'-u','reader.py'],stdout=open('run.log','a'),stderr=subprocess.STDOUT,env=env,start_new_session=True)
    Path('run.pid').write_text(str(p.pid))
    print('Verified',len(manifest['entries']),'files. Started reader',p.pid,env['E35_BATCH'],env['E35_FULL'])
start()
