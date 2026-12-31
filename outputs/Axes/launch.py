"""Colab launch cell for E36 only. Checks package contents and starts the background reader."""
from pathlib import Path
import os,sys,json,io,hashlib,zipfile,subprocess
def launch():
    def sha(b):return hashlib.sha256(b).hexdigest()
    home=Path('/content')
    assert 'ready'in (home/'weights.log').read_text().splitlines()
    manifest=json.loads((home/'axes36-upload.json').read_bytes())
    dest=home/'axes36'
    dest.mkdir(exist_ok=True)
    file=dest/'run.pid'
    if file.exists():
        prev=int(file.read_text())
        cmd=Path(f'/proc/{prev}/cmdline')
        assert not cmd.exists()or b'reader.py'not in cmd.read_bytes()
    if (dest/'runtime.json').exists():
        assert not json.loads((dest/'runtime.json').read_bytes())['complete']
    data=[]
    for name,h in manifest['parts'].items():
        assert name==Path(name).name and name.startswith('axes36-')and name.endswith('.bin')
        b=(home/name).read_bytes()
        assert sha(b)==h;data.append(b)
    raw=b''.join(data);assert sha(raw)==manifest['archive']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip()is None and set(z.namelist())==set(manifest['entries'])and len(z.namelist())==164
        for name,h in manifest['entries'].items():
            assert name==Path(name).name and (name in ['questions.py','reader.py','inputs.json','protocol.md'] or name.endswith('.jpg'))
            b=z.read(name);assert sha(b)==h
            dst=dest/name
            if dst.exists():assert sha(dst.read_bytes())==h
            else:dst.write_bytes(b)
    # The resumed run is an active Colab execution until the reader exits.
    # Only the launcher changed after the initial runtime timed out. All
    # model code and prompt/input hashes remain identical across runtimes.
    with (dest/'run.log').open('a')as log:
        p=subprocess.Popen([sys.executable,'-u','-B','reader.py'],cwd=dest,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        file.write_text(str(p.pid))
        print('Verified',len(manifest['entries']),'files. Started E36 reader',p.pid,flush=True)
        for line in p.stdout:
            log.write(line);log.flush()
            if line.startswith(('Device ','Frozen ','Scored ','CHECKPOINT ','FINISHED ')):print(line.strip(),flush=True)
        assert p.wait()==0,'See E36 run.log for workflow errors'
launch()
