"""Build portable study after validating the score and all evidence hashes."""
from score import *
from zipfile import ZipFile,ZIP_DEFLATED
def package():
    verify_run()
    assert len(rows('trials'))==864 and len(rows('stability'))==15 and len(rows('quality'))==120
    assert all(len(records(Path('runs',m+'.jsonl')))==72 for m in tags)
    assert all(Path(n+'.html').exists() for n in ['Study','Findings','Tables','README','protocol'])
    assert json.loads(Path('progress.jsonl').read_text().splitlines()[-1])['rc']==0
    files=[p for p in Path('.').iterdir() if p.is_file() and p.suffix in ['.py','.npz','.js','.md','.html','.json','.jsonl','.csv'] and p.name!='manifest.json']
    for d in ['scenes','train','videos','test','runs','cache']:
        files.extend(p for p in Path(d).rglob('*')if p.is_file()and p.suffix in ['.mp4','.json','.jpg','.jsonl'])
    secret=re.compile(rb'(sk-[A-Za-z0-9_-]{24,}|AIza[0-9A-Za-z\-_]{30,}|hf_[a-zA-Z0-9]{25,}|ya29\.[a-zA-Z0-9_-]{30,})')
    hashes={}
    for p in sorted(files):
        if p.suffix not in ('.mp4','.npz','.jpg'):assert not secret.search(p.read_bytes()),p
        hashes[p.as_posix()]=digest(p)
        if p.suffix=='.jpg':assert p.stem==digest(p)
    for p in files:
        if p.suffix!='.html':continue
        for href in re.findall(r'(?:href|src)="([^"]+)"',p.read_text(encoding='utf-8-sig')):
            if not href.startswith(('http','#')):assert href in hashes,(p,href)
    Path('manifest.json').write_text(json.dumps(hashes,indent=1))
    output=Path('../Transfer-study.zip')
    with ZipFile(output,'w',compression=ZIP_DEFLATED,compresslevel=5)as z:
        for p in sorted(files+[Path('manifest.json')]):z.write(p,'Transfer/'+p.as_posix())
    with ZipFile(output)as z:
        assert z.testzip()is None
        for path,h in hashes.items():assert hashlib.sha256(z.read('Transfer/'+path)).hexdigest()==h
    print(len(hashes),'files verified',output.stat().st_size,'bytes',digest(output))
if __name__=='__main__':package()
