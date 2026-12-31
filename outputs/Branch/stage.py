"""Hash the experiment and check every menu and request before the first answer."""
from policy import *
import zipfile
def load(p):return json.loads(Path(p).read_bytes())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check(data):
    assert len(data['questions'])==96 and len(data['bank'])==48
    for v,routes in data['bank'].items():
        rec=load('records/'+v+'.json')
        assert rec['sha']==digest('videos/'+v+'.mp4') and len(rec['frame'])==128
        assert len(routes)==17
        for c,hs in routes.items():
            r=rec['routes'][c]
            assert hs==r['hashes']
            assert r['frames']==[rec['frame'][i] for i in r['idx']]
            assert len(r['frames'])==len(set(r['frames']))==(8 if c=='initial'else 16)
            assert sorted(r['frames'])==r['frames']
            assert set(rec['routes']['initial']['frames'])<=set(r['frames'])
            for h in hs:assert h==digest('cache/'+h+'.jpg')
    rows={}
    for phase in [1,2]:
        for i,r in enumerate(generate(data,rows,phase)):
            k,a=r['id'],r['arm']
            assert len(r['hashes'])==phase
            assert (k,a)not in rows and data['questions'][k]['question']in r['prompt']
            rows[k,a]=dict(**r,output=r['allowed'][i%len(r['allowed'])])
    assert len(rows)==1056
    for k in data['questions']:
        assert len({rows[k,a]['prompt']for a in arms if a!='timeline'})==1
        assert rows[k,'timeline']['hashes']==rows[k,'uniform']['hashes']
        assert rows[k,'initial']['hashes']==rows[k,'plan']['hashes']
        assert parse(rows[k,'plan']) in '12345678'
        assert rows[k,'reviewer']['hashes']==data['bank'][k[:-1]]['review'+k[-1]]
def stage():
    assert not Path('inference.json').exists()
    train=load('training.json');labels=load('labels.json');boundary=load('boundary.json')
    assert not {r['source'] for r in labels.values()}&set(boundary['seen'])
    assert all(digest(p)==h for p,h in train['files'].items())
    hashes=[digest(p)for p in Path('videos').glob('*.mp4')]
    assert len(set(hashes))==len(hashes)==48 and not set(hashes)&set(boundary['earlier'].values())
    action={};bank={};events=load('intervals.json')
    for v in labels:
        rec=load('records/'+v+'.json')
        bank[v]={k:r['hashes']for k,r in rec['routes'].items()}
        pieces=[]
        for e in sorted(events[v],key=lambda e:e['frame_ids'][0]):
            l,h=e['frame_ids']
            pieces.append('%.2f to %.2f s  %s'%(l/rec['fps'],h/rec['fps'],e['label']))
        action[v]='\n'.join(pieces)or'No action intervals provided.'
    data=dict(questions=load('questions.json'),bank=bank,actions=action)
    check(data);print('Validated',len(bank),'clips',flush=True)
    Path('requests.json').write_text(json.dumps(data))
    export='requests.json policy.py trial.py open_vl.py gguf.py prepare_gguf.py run8.py warm.py pro.py'.split()
    base=Path('../../work/branch');base.mkdir(exist_ok=True,parents=True)
    archive=base/'selfsup-input.zip'
    with zipfile.ZipFile(archive,'w',8)as z:
        for p in export:z.write(p)
        for h in sorted(set(h for r in bank.values()for hs in r.values()for h in hs)):z.write('cache/'+h+'.jpg')
    parts=[Path('boot.py')]
    with archive.open('rb')as f:
        i=0
        while b:=f.read(9*1024*1024):
            p=base/f'part-{i:02d}.bin';p.write_bytes(b);parts.append(p);i+=1
    (base/'parts.json').write_text(json.dumps({p.name:digest(p)for p in parts}))
    files=export+' review.py stage.py launch.py boot.py start.py hosted.py transport.py indexer.py bank.py sample.py fetch.py source_check.py vision.py overlap.py design.md labels.json questions.json keys.json training.json overlap.json boundary.json intervals.json review/claude.jsonl review/gemini.jsonl'.split()
    locked={p:digest(p)for p in files}
    for g in ['records/*.json','videos/*.mp4','train/*.mp4','review/*.json']:locked.update({p.as_posix():digest(p)for p in Path('.').glob(g)})
    locked.update(train['files'])
    Path('inference.json').write_text(json.dumps(dict(utc=utc(),files=locked,calls=1056,archive=digest(archive)),indent=1))
    print('Frozen',archive.stat().st_size,'bytes',len(locked),'files',flush=True)
if __name__=='__main__':stage()
