"""Run this foreground cell in the dedicated Colab session after the weights and inputs arrive."""
from pathlib import Path
import os,sys,io,zipfile,json,hashlib,subprocess
def launch():
    def sha(b):return hashlib.sha256(b).hexdigest()
    home=Path('/content')
    assert 'ready'in (home/'weights.log').read_text().splitlines()
    info=json.loads((home/'rel37-upload.json').read_bytes())
    dest=home/'rel37';dest.mkdir(exist_ok=True)
    pid=dest/'reader.pid'
    if pid.exists():
        cmd=Path('/proc')/str(int(pid.read_text()))/'cmdline'
        assert not cmd.exists()or b'reader.py' not in cmd.read_bytes()
    meta=dest/'runtime.json'
    assert not meta.exists()or not json.loads(meta.read_bytes())['complete']
    chunks=[]
    for i,(k,h)in enumerate(info['parts'].items()):
        assert k==f'rel37-{i:02d}.bin'
        x=(home/k).read_bytes();assert sha(x)==h;chunks.append(x)
    body=b''.join(chunks);assert sha(body)==info['archive']
    with zipfile.ZipFile(io.BytesIO(body))as z:
        assert z.testzip()is None and len(z.namelist())==149 and set(z.namelist())==set(info['entries'])
        for k,h in info['entries'].items():
            assert k==Path(k).name and (k in ('questions.py','reader.py','inputs.json','preflight.json','protocol.md')or k==h+'.jpg')
            x=z.read(k);assert sha(x)==h
            file=dest/k
            if file.exists():assert sha(file.read_bytes())==h
            else:file.write_bytes(x)
    with (dest/'run.log').open('a')as log:
        print('Verified',len(info['entries']),'assets. Starting E37.',flush=True)
        task=subprocess.Popen([sys.executable,'-u','-B','reader.py'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,cwd=dest)
        pid.write_text(str(task.pid))
        for line in task.stdout:
            log.write(line);log.flush()
            if line.startswith(('Device ','Answer vocabulary','Frozen ','Scored ','CHECKPOINT ','FINISHED ')):print(line.strip(),flush=True)
        assert task.wait()==0,'Reader failed. See run.log'
launch()
