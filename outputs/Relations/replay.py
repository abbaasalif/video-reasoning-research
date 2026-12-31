"""Rebuild a study from the original compressed model records inside a fresh temporary directory."""
from pathlib import Path
import hashlib,zipfile,sys,tempfile,json,subprocess,time,shutil
from collections import Counter
def sha(p):
    h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def check_bytes(root,files):
    assert len(files)>200
    diffs=[]
    for k,h in files.items():
        p=(root/k).resolve()
        allow=p.is_relative_to(root/'outputs'/'Relations')or p==root/'research'/'relations_check.py'
        if not allow or p.relative_to(root).as_posix()!=k:raise ValueError('Invalid evidence path '+k)
        if not p.is_file()or sha(p)!=h:diffs.append(k)
    if diffs:raise ValueError('Unexpected hash differences',diffs)
def restore(path):
    """Use original archive member bytes and evaluation metadata. No score files are inputs."""
    runtime=json.loads((path/'runtime.json').read_bytes())
    receipt=json.loads((path/'receipt.json').read_bytes())
    assert runtime['complete'] and len(runtime['blocks'])==12
    expected=receipt['source_sha256']
    n=rows=0
    with (path/'predictions.jsonl').open('xb')as raw:
        for j,(name,meta)in enumerate(runtime['blocks'].items(),1):
            assert name==f'block{j:02}.zip'
            src=path/'raw'/name
            assert sha(src)==meta['sha256'] and src.stat().st_size==meta['size']
            with zipfile.ZipFile(src)as z:
                assert z.testzip()is None and len(z.namelist())==12
                for member in z.namelist():
                    assert member==f'records/R{n+1:03d}.json'
                    b=z.read(member)
                    assert hashlib.sha256(b).hexdigest()==expected[n]
                    record=json.loads(b);assert Path(member).stem==record['id']
                    assert record['hashes']==runtime['hashes'] and len(record['decisions'])==656
                    for ix,r in enumerate(record['decisions']):
                        assert r['slot']==ix and 'id'not in r and 'sheet'not in r
                        row={'id':record['id'],'sheet':record['sheet'],**r}
                        raw.write((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode())
                        rows+=1
                    n+=1
                assert meta['last']==n
    assert n==144 and rows==94464 and sha(path/'predictions.jsonl')==receipt['sha256']
    print('Original Colab chunks reconstructed',rows,'decisions.',flush=True)
def rebuild(base,files,root):
    keep=set(json.loads((base/'preflight.json').read_bytes())['hashes'])
    keep.update('preflight.json receipt.json rel37-upload.json runtime.json run.log run_record.json Findings.md README.md screen.md source_check.json binding_plan.md binding_lock.json'.split())
    # Recreate every prediction and derived CSV. Copy only the fixed inputs and source code.
    scratch=root/'outputs'/'Relations'
    for key in files:
        p=base.parents[1]/key
        if p.name in keep or p.suffix in ('.in','.jpg','.zip','.py')or p.parent.name=='raw':
            dst=root/key;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
    assert not (scratch/'results.csv').exists()
    restore(scratch)
    for op in ('sanity','test_scoring','statistics37','preflight','score','summaries','changes','examples','positions','binding','binding_audit','verify','explore','pages','check_view'):
        start=time.monotonic()
        subprocess.run([sys.executable,'-B',op+'.py'],cwd=scratch,check=True)
        print('PASS',op,round(time.monotonic()-start,1),'seconds',flush=True)
    check_bytes(root,files)
def main():
    if not __debug__:raise ValueError('Enable Python assertions for replay.')
    base=Path(__file__).resolve().parent
    assert base.name=='Relations'and base.parent.name=='outputs'
    files=json.loads((base/'manifest.json').read_bytes())
    before=time.monotonic()
    check_bytes(base.parents[1],files)
    print('Verified',len(files),'original file hashes.',flush=True)
    sys.path.insert(0,str(base.parents[1]/'research'))
    from relations_check import check
    audit=check(base)
    print('Independent recount',audit['checks'],'values,',len(audit['contrasts']),'primary contrasts.',flush=True)
    if '--check-only'in sys.argv:return
    with tempfile.TemporaryDirectory(prefix='e37-replay-')as directory:
        scratch=Path(directory).resolve()
        assert scratch.parent==Path(tempfile.gettempdir()).resolve()and scratch.name.startswith('e37-replay-')
        rebuild(base,files,scratch)
    check_bytes(base.parents[1],files)
    print('PASS clean replay. All file hashes agree.',round(time.monotonic()-before,1),'seconds',flush=True)
if __name__=='__main__':main()
