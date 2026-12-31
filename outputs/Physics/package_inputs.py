from policy import *
import tempfile,zipfile,collections
bank=json.loads(Path('cases.json').read_text())
assert len(bank)==24
with tempfile.TemporaryDirectory()as tmp:
    f=Path(tmp,'preflight.jsonl')
    for batch in rounds(f):
        for q in batch:
            read_media(q)
            append(f,dict(**q,output=q['allowed'][0]))
    log=records(f)
    assert len(log)==len(set((r['id'],r['arm'],r['phase'])for r in log))==264
    for r in log:
        if r['arm']!='timeline':assert 'Sensor log' not in r['prompt']
        assert len(r['hashes'])==({'blind':0,'timeline':0,'dense':3,'memory':min(3,r['phase'])}.get(r['arm'],1))
    assert all(not set(['expected','answer','pins','pair','variant','choices'])&set(x)for x in bank.values())
base=Path('../../work/physics')
base.mkdir(exist_ok=True,parents=True)
scripts='cases.json open_vl.py gguf.py prepare_gguf.py run8.py policy.py trial.py vision.py program.py pro.py'.split()
hs=set()
for r in bank.values():
    hs.update(p['h'] for p in [r['uniform'],r['adaptive'],r['event'],r['identity'],*r['dense'],*r['ops'].values(),*[x['revision']for x in r['ops'].values()]])
archive=base/'physics-input.zip'
with zipfile.ZipFile(archive,'w',8)as z:
    for p in scripts:z.write(p)
    for h in sorted(hs):z.write('cache/'+h+'.jpg')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
frozen=scripts+' world.py film.py record.py stageworld.py prepare.py sampling.py hosted.py transport.py protocol.md labels.json worlds.json boot.py'.split()
lock=dict(utc=utc(),files={p:sha(p)for p in frozen},media=len(hs),archive=sha(archive),calls=264)
Path('freeze.json').write_text(json.dumps(lock,indent=1))
print('Verified requests',len(log),'images',len(hs),'bytes',archive.stat().st_size)
with archive.open('rb')as f:
    i=0
    while b:=f.read(9*1024*1024):
        (base/f'part-{i:02d}.bin').write_bytes(b);i+=1
print(i,'chunks')
parts=sorted(base.glob('part-*.bin'))+[Path('boot.py')]
(base/'parts.json').write_text(json.dumps({p.name:sha(p)for p in parts}))
