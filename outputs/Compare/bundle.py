"""Verify and package only the project data and the 14 licensed source clips."""
from describe import *
import zipfile
base=Path.cwd()
archive=base.parent/'Shell-comparison.zip'
assert len(ts)==12 and len(rows)==576
sources=csvrows('sources')
assert len(sources)==14
media=[]
for x in sources:
    file=base.parent/'VSTAT'/'videos'/(x['id']+'.mp4')
    assert hashlib.sha256(file.read_bytes()).hexdigest()==x['sha256']==cases[x['id']]['info']['sha256']
    media.append(file)
for p in Path('cache').glob('*.jpg'):assert hashlib.sha256(p.read_bytes()).hexdigest()==p.stem
for key0,r in cases.items():
    assert not {'answer','answer_index','gold','truth'}&set(r)
    for mode,ids in r['indices'].items():
        assert len(set(ids))==12 and ids==sorted(ids)
        assert (Path('cache')/(r[mode]+'.jpg')).exists()
    assert len(r['visual'])==36
    for h in r['visual'].values():assert Path('cache',h+'.jpg').is_file()
    for o in list(r['actions'].values())+list(r['dense'].values()):assert Path('cache',o['hash']+'.jpg').is_file()
for t in tags:
    assert len(records(Path('runs',t+'.jsonl')))==132
    assert len({r['model'] for r in records(Path('runs',t+'.jsonl'))})==1
paths=[f for f in base.iterdir() if f.is_file() and f.suffix in ['.py','.csv','.md','.json','.jsonl','.html','.js']]
for d in ['cache','runs','corrected','retries','decisions','audit']:
    paths.extend(p for p in (base/d).glob('*') if p.suffix in ['.jpg','.json','.jsonl'])
keys=[os.environ.get(k,'').encode('utf8') for k in ['GEMINI_API_KEY','OPENAI_API_KEY','ANTHROPIC_API_KEY']]
manifest={}
with zipfile.ZipFile(archive,'w',8) as z:
    for p in sorted(paths+media):
        name=p.relative_to(base.parent).as_posix()
        d=p.read_bytes()
        if p.suffix not in ('.jpg','.mp4'):
            assert not any(k and k in d for k in keys)
        manifest[name]=hashlib.sha256(d).hexdigest()
        z.writestr(name,d,compress_type=zipfile.ZIP_STORED if p.suffix in ('.mp4','.jpg') else zipfile.ZIP_DEFLATED)
    z.writestr('SHA256SUMS.txt',''.join(h+'  '+name+'\n' for name,h in manifest.items()))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(manifest)+1
print('Verified',len(manifest),'files',archive.stat().st_size,'bytes')
