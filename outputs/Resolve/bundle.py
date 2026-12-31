"""Build portable study after validating the score and all evidence hashes."""
from analysis_run import *
from zipfile import ZipFile,ZIP_DEFLATED
def package():
    verify_run(False)
    from concurrent.futures import ThreadPoolExecutor
    import hashlib
    assert len(csvrows('trials'))==384*len(tags) and len(csvrows('sources'))==32 and len(csvrows('decisions'))==sum(int(r['calls']) for r in csvrows('inventory'))
    assert all(len(records(Path('runs',m+'.jsonl')))==832 for m in tags)
    assert all(Path(n+'.html').exists() for n in ['Study','Findings','Tables','README','protocol','Methods'])
    assert json.loads(Path('progress.jsonl').read_text().splitlines()[-1])['rc']==0
    files=[p for p in Path('.').iterdir() if p.is_file() and p.suffix in ['.svg','.jpg','.py','.pt','.npz','.js','.md','.html','.json','.jsonl','.csv'] and p.name!='manifest.json']
    for d in ['train','videos','runs','cache','records','events','review']:
        files.extend(p for p in Path(d).rglob('*')if p.is_file()and p.suffix in ['.mp4','.npz','.json','.jpg','.jsonl'])
    secret=re.compile(rb'(sk-[A-Za-z0-9_-]{24,}|AIza[0-9A-Za-z\-_]{30,}|hf_[a-zA-Z0-9]{25,}|ya29\.[a-zA-Z0-9_-]{30,})')
    required={h for s in load('requests.json')['bank'].values()for h in s.values()}
    assert required=={p.stem for p in files if p.parent.name=='cache'}
    def inspect(p):
        data=p.read_bytes()
        if p.suffix not in ('.mp4','.npz','.jpg'):assert not secret.search(data),p
        h=hashlib.sha256(data).hexdigest()
        if p.suffix=='.jpg':assert p.parent.name in ('review','cache') and p.stem==h
        return p.as_posix(),h
    with ThreadPoolExecutor(6)as pool:hashes=dict(pool.map(inspect,sorted(files)))
    print('Validated',len(hashes),'files',flush=True)
    for p in files:
        if p.suffix!='.html':continue
        for href in re.findall(r'(?:href|src)="([^"]+)"',p.read_text(encoding='utf-8-sig')):
            if href!='manifest.json' and not href.startswith(('http','#')):assert href.split("#")[0] in hashes,(p,href)
    Path('manifest.json').write_text(json.dumps(hashes,indent=1))
    output=Path('../Resolve-study-updated.zip')
    with ZipFile(output,'w',compression=ZIP_DEFLATED,compresslevel=5)as z:
        with ThreadPoolExecutor(6)as pool:
            names=sorted(files+[Path('manifest.json')])
            for i in range(0,len(names),100):
                ps=names[i:i+100]
                for p,b in zip(ps,pool.map(Path.read_bytes,ps)):z.writestr('Resolve/'+p.as_posix(),b)
    with ZipFile(output)as z:
        assert z.testzip()is None
        for path,h in hashes.items():assert hashlib.sha256(z.read('Resolve/'+path)).hexdigest()==h
    print(len(hashes),'files verified',output.stat().st_size,'bytes',digest(output))
if __name__=='__main__':package()








