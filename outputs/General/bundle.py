"""Create a portable study archive from a complete validation run."""
from diagnostics import *
def main():
    check_frozen()
    assert len(csvrows('trials'))==2304 and len(csvrows('program_replay'))==288
    assert all(len(records(Path('runs',t+'.jsonl')))==420 for t in tags)
    assert len(load('viewer.json'))==2304 and sum(int(r['calls'])for r in csvrows('usage'))==5040
    assert all(Path(k+'.html').exists()for k in ['Findings','Tables','README','protocol','Study'])
    items=[p for p in Path('.').iterdir() if p.is_file() and p.suffix.lower() in ('.md','.py','.html','.js','.csv','.json','.jsonl') and p.name!='manifest.json']
    for d in ['runs','videos','bank','cache','derived','decisions','development']:
        items.extend(p for p in Path(d).iterdir()if p.is_file() and p.suffix in ('.jpg','.mp4','.json','.jsonl'))
    manifest={}
    secret=re.compile(rb'(sk-[A-Za-z0-9_-]{24,}|AIza[0-9A-Za-z\-_]{30,}|hf_[a-zA-Z0-9]{25,}|ya29\.[a-zA-Z0-9_-]{30,})')
    for p in sorted(items):
        b=p.read_bytes()
        if p.suffix not in ('.jpg','.mp4'):assert not secret.search(b),p
        h=hashlib.sha256(b).hexdigest()
        if p.parent.name in ('cache','derived'):assert h==p.stem
        manifest[p.as_posix()]=h
    for p in items:
        if p.suffix=='.html':
            for link in re.findall(r'(?:href|src)="([^"]+)"',p.read_text(encoding='utf-8-sig')):
                if link.startswith(('https:','#')):continue
                assert link.split('#')[0].split('?')[0] in manifest,(p,link)
    for r in load('viewer.json'):
        for step in r['trace']:assert all(link in manifest for link in step['images'])
    Path('manifest.json').write_text(json.dumps(manifest,indent=1))
    target=Path('../General-study.zip')
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for name in [*manifest,'manifest.json']:z.write(name,'General/'+name,compress_type=zipfile.ZIP_STORED if name.endswith(('.jpg','.mp4')) else zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        assert all(hashlib.sha256(z.read('General/'+name)).hexdigest()==h for name,h in manifest.items())
    print(len(manifest),'verified files plus manifest,',target.stat().st_size,'bytes',hashlib.sha256(target.read_bytes()).hexdigest())
if __name__=='__main__':main()

