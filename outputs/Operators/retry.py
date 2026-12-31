"""Restart E38 after the first score file and before the first status print. Only a timer name changes."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,time
def digest(b):return hashlib.sha256(b).hexdigest()
def corrected(src):
    assert digest(src)=='3f1c2a5ebc6b52d6017c5aaa3fafc939e12f7f14b134ebad558d650e36566d38'
    for old,new in [(b'        for t in ((',b'        for suffix_token in (('),
                    (b'encode(p+t,add_special_tokens=False)==ids[p]+ids[t]',b'encode(p+suffix_token,add_special_tokens=False)==ids[p]+ids[suffix_token]')]:
        assert src.count(old)==1
        src=src.replace(old,new)
    compile(src,'reader_fixed.py','exec')
    return src
def resume():
    dest=Path('/content/ops38');old=dest/'reader.py';new=dest/'reader_fixed.py'
    manifest=json.loads(Path('/content/ops38-upload.json').read_bytes())
    for k,h in manifest['entries'].items():assert digest((dest/k).read_bytes())==h
    assert not (dest/'runtime.json').exists()
    pid=dest/'reader.pid'
    if pid.exists():
        task=Path('/proc')/str(int(pid.read_text()))/'cmdline'
        assert not task.exists() or b'reader' not in task.read_bytes()
    first=dest/'records'/'O001.json'
    assert list((dest/'records').glob('*.json'))==[first]
    r=json.loads(first.read_bytes())
    assert r['id']=='O001'and len(r['decisions'])==720
    assert r['hashes']=={k:v for k,v in manifest['entries'].items()if not k.endswith('.jpg')}
    body=corrected(old.read_bytes())
    if new.exists():assert new.read_bytes()==body
    else:new.write_bytes(body)
    log=dest/'run.log'
    assert 'unsupported operand type(s)'in log.read_text()
    info=dict(reason='Token validation shadowed the elapsed-time variable. Stopped at the first progress print after O001 was saved.',
              original=digest(old.read_bytes()),executed=digest(new.read_bytes()),preserved=digest(first.read_bytes()),
              original_runtime_file_mtime=old.stat().st_mtime,first_record_mtime=first.stat().st_mtime,
              failed_log_sha256=digest(log.read_bytes()),resume_utc_unix=time.time(),prior_records=1)
    (dest/'resume.json').write_bytes((json.dumps(info,indent=1)+'\n').encode())
    print('Verified the original input digests and 720 saved decisions. Restarting with O002.',flush=True)
    with log.open('a')as f:
        p=subprocess.Popen([sys.executable,'-u','-B',new.name],cwd=dest,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        pid.write_text(str(p.pid))
        for line in p.stdout:
            f.write(line);f.flush()
            if line.startswith(('Device ','Frozen ','Scored ','CHECKPOINT ','FINISHED ')):print(line.strip(),flush=True)
        assert p.wait()==0,'Check the reader log'
if __name__=='__main__':resume()
