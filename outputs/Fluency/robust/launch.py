"""Run both readers in one foreground Colab call per split. Never overwrite results."""
from pathlib import Path
import os,sys,io,zipfile,json,hashlib,subprocess
def launch():
    def sha(b):return hashlib.sha256(b).hexdigest()
    root=Path('/content')
    split=os.environ['FLOW_SPLIT'];assert split in ('dev','test')
    folder='flow39b'+split
    assert 'ready'in (root/'flow39-weights.log').read_text().splitlines()
    info=json.loads((root/(folder+'-upload.json')).read_bytes())
    assert info['split']==split
    dest=root/folder;dest.mkdir(exist_ok=True)
    pid=dest/'reader.pid'
    if pid.is_file():
        cmd=Path('/proc')/str(int(pid.read_text()))/'cmdline'
        assert not cmd.exists()or b'reader.py' not in cmd.read_bytes()
    chunks=[]
    for i,(k,h)in enumerate(info['parts'].items()):
        assert k==folder+f'-{i:02d}.bin'
        x=(root/k).read_bytes();assert sha(x)==h;chunks.append(x)
    body=b''.join(chunks);assert sha(body)==info['archive']
    with zipfile.ZipFile(io.BytesIO(body))as z:
        assert z.testzip()is None and len(z.namelist())==(22 if split=='dev'else 168) and set(z.namelist())==set(info['entries'])
        for k,h in info['entries'].items():
            assert k==Path(k).name and (k in ('questions.py','legacy.py','engine.py','reader.py',split+'.json','protocol.md','preflight.json','selection.json')or k==h+'.jpg')
            x=z.read(k);assert sha(x)==h
            file=dest/k
            if file.exists():assert sha(file.read_bytes())==h
            else:file.write_bytes(x)
    with (dest/'run.log').open('a')as log:
        print('Verified',len(info['entries']),split,'assets',flush=True)
        for tag in ['qwen','smol']:
            task=subprocess.Popen([sys.executable,'-u','-B','reader.py',tag,split],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,cwd=dest)
            pid.write_text(str(task.pid))
            for line in task.stdout:
                log.write(line);log.flush()
                if line.startswith(('Reader ','Scored ','CHECKPOINT ','FINISHED ','Already complete')):print(line.strip(),flush=True)
            assert task.wait()==0,'Reader stopped. See run.log'
    print('E39 complete',split,flush=True)
launch()
