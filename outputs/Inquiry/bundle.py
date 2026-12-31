"""Build portable study after validating the score and all evidence hashes."""
from score import *
from zipfile import ZipFile,ZIP_DEFLATED
def package():
    verify_run()
    assert len(csvrows('trials'))==320*len(tags) and len(csvrows('sources'))==32 and len(csvrows('decisions'))==640*len(tags)
    assert all(len(records(Path('runs',m+'.jsonl')))==640 for m in tags)
    assert all(Path(n+'.html').exists() for n in ['Study','Findings','Tables','README','protocol','Methods'])
    assert json.loads(Path('progress.jsonl').read_text().splitlines()[-1])['rc']==0
    files=[p for p in Path('.').iterdir() if p.is_file() and p.suffix in ['.jpg','.py','.pt','.npz','.js','.md','.html','.json','.jsonl','.csv'] and p.name!='manifest.json']
    for d in ['train','videos','runs','cache','records','events']:
        files.extend(p for p in Path(d).rglob('*')if p.is_file()and p.suffix in ['.mp4','.npz','.json','.jpg','.jsonl'])
    secret=re.compile(rb'(sk-[A-Za-z0-9_-]{24,}|AIza[0-9A-Za-z\-_]{30,}|hf_[a-zA-Z0-9]{25,}|ya29\.[a-zA-Z0-9_-]{30,})')
    hashes={}
    for p in sorted(files):
        if p.suffix not in ('.mp4','.npz','.jpg'):assert not secret.search(p.read_bytes()),p
        hashes[p.as_posix()]=digest(p)
        if p.parent.name=='cache':assert p.suffix=='.jpg' and p.stem==digest(p)
        if p.suffix=='.jpg' and p.parent.name!='cache':assert p.name in ('projection.jpg','matched_projection.jpg')
    for p in files:
        if p.suffix!='.html':continue
        for href in re.findall(r'(?:href|src)="([^"]+)"',p.read_text(encoding='utf-8-sig')):
            if href!='manifest.json' and not href.startswith(('http','#')):assert href.split("#")[0] in hashes,(p,href)
    Path('manifest.json').write_text(json.dumps(hashes,indent=1))
    output=Path('../Inquiry-study.zip')
    with ZipFile(output,'w',compression=ZIP_DEFLATED,compresslevel=5)as z:
        for p in sorted(files+[Path('manifest.json')]):z.write(p,'Inquiry/'+p.as_posix())
    with ZipFile(output)as z:
        assert z.testzip()is None
        for path,h in hashes.items():assert hashlib.sha256(z.read('Inquiry/'+path)).hexdigest()==h
    print(len(hashes),'files verified',output.stat().st_size,'bytes',digest(output))
if __name__=='__main__':package()








