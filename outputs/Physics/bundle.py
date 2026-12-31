"""Seal the portable offline deliverable after scoring all checkpoints."""
from diagnose import *
import zipfile
def main():
    assert len(readcsv('trials'))==2304 and len(readcsv('pairs'))==1152
    assert all(len(records(Path('runs',t+'.jsonl')))==264 for t in tags)
    assert len(readcsv('crossings'))==192 and all(x['agrees']=='True' for x in readcsv('crossings'))
    assert len(readcsv('control_trials'))==144
    assert all(Path(u).is_file()for u in ['Study.html','Findings.html','Tables.html','README.html','protocol.html','Races.mp4','data.js','timeline.js','viewer.js'])
    for f,h in load('freeze.json')['files'].items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
    files=[p for p in Path('.').iterdir() if p.is_file() and p.suffix in ('.md','.py','.html','.js','.csv','.json','.jsonl','.mp4')and p.name!='manifest.json']
    for d in ['runs','videos','cache','controls','audit','truth','xml']:
        files.extend(p for p in Path(d).iterdir() if p.is_file()and p.suffix in ('.jpg','.mp4','.json','.jsonl','.xml'))
    manifest={}
    pattern=re.compile(rb'(sk-[A-Za-z0-9_-]{24,}|AIza[0-9A-Za-z\-_]{30,}|hf_[a-zA-Z0-9]{25,}|ya29\.[a-zA-Z0-9_-]{30,})')
    for p in sorted(files):
        b=p.read_bytes()
        if p.suffix not in ('.jpg','.mp4'):assert not pattern.search(b),p
        h=hashlib.sha256(b).hexdigest()
        if p.suffix=='.jpg':assert h==p.stem
        manifest[p.as_posix()]=h
    for p in files:
        if p.suffix=='.html':
            for link in re.findall(r'(?:href|src)="([^"]+)"',p.read_text(encoding='utf-8-sig')):
                if link.startswith(('https:','#')):continue
                assert link.split('#')[0].split('?')[0]in manifest,(p,link)
    save('manifest.json',manifest)
    target=Path('../Physics-pilot.zip')
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
        for name in [*manifest,'manifest.json']:z.write(name,'Physics/'+name,compress_type=zipfile.ZIP_STORED if name.endswith(('.jpg','.mp4'))else zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(target)as z:
        assert z.testzip()is None
        assert all(hashlib.sha256(z.read('Physics/'+name)).hexdigest()==h for name,h in manifest.items())
    print(len(manifest),'files checked plus manifest,',target.stat().st_size,'bytes',hashlib.sha256(target.read_bytes()).hexdigest())
if __name__=='__main__':main()
