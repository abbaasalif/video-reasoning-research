from score import *
import zipfile,hashlib
allrows=read('viewer.json')
assert len(allrows)==720
assert len(list(Path('extra').glob('*.json')))==46
assert len(list(csv.DictReader(open('supplemental.csv'))))==46
for k,r in cases.items():
    p=Path('../VSTAT/videos',k+'.mp4')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==r['info']['sha256']
    if k in gold:
        assert all(('('+letter+') '+v) in r['question'] for letter,v in zip('ABC',gold[k]['choices']))
for tag in tags:
    assert len(records(Path('runs',tag+'.jsonl')))==132 and len(records(Path('control',tag+'.jsonl')))==12
    assert all(v['invalid']==0 for v in allrows if v['model']==tag)
assert all(r['sheets']==next(v['sheets']for v in allrows if v['model']==r['model'] and v['clip']==r['clip'] and v['arm']=='evolve') for r in allrows if r['arm']=='hidden')
files=[p for p in sorted(Path('.').rglob('*')) if p.is_file() and p.suffix in ['.py','.json','.jsonl','.txt','.md','.html','.jpg','.js','.csv'] and p.parts[0] not in ['events','errors','__pycache__'] and p.name not in ['progress.py','enhance.py','notes.py','build_ui.py','patch_policy.py','rules.txt','manifest.json']]
for p in files:
    if p.suffix!='.jpg':
        assert not re.search(rb'(sk-[A-Za-z0-9_-]{24,}|AIza[0-9A-Za-z\-_]{30,}|hf_[a-zA-Z0-9]{25,}|ya29\.[a-zA-Z0-9_-]{30,})',p.read_bytes()),p
manifest={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
Path('manifest.json').write_text(json.dumps(manifest,indent=2))
out=Path('../Identity-study.zip')
with zipfile.ZipFile(out,'w',8) as z:
    for p in files+[Path('manifest.json')]:z.write(p,'Identity/'+p.as_posix())
    for k in cases:
        f=Path('../VSTAT/videos',k+'.mp4')
        z.write(f,'VSTAT/videos/'+f.name,compress_type=zipfile.ZIP_STORED)
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(len(files),out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

