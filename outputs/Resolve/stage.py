"""Lock the experiment, audit all reachable routes, and export label-free inference assets."""
from policy import *
import zipfile
from pathlib import Path
def load(p):return json.loads(Path(p).read_bytes())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check(data):
    rows={}
    for phase in [1,2,3]:
        for j,r in enumerate(generate(data,rows,phase)):
            k,a=r['id'],r['arm']
            assert len(r['hashes'])==phase and (k,a)not in rows
            assert (phase==3 or a=='initial')==(data['questions'][k]['question']in r['prompt'])
            rows[k,a]=dict(**r,output=r['allowed'][j%len(r['allowed'])])
    for k in data['questions']:
        assert rows[k,'plan']['prompt']==rows[k,'repeat']['prompt']
        assert rows[k,'plan']['prompt']!=rows[k,'permplan']['prompt']
        for phase in (1,2):
            m=mapping(k,phase,True)
            assert set(m)==set(m.values()) and all(c!=v for c,v in m.items())
        assert len({rows[k,a]['prompt'] for a in arms})==1
        assert rows[k,'swap']['hashes']==rows[partner(k),'active']['hashes']
    assert len(rows)==len(data['questions'])*13
    for v,bank in data['bank'].items():
        state=load('records/'+v+'.json')
        s=state['sheets']
        assert len(bank)==211 and len(state['frame'])==len(set(state['frame']))==148
        assert state['sha']==digest('videos/'+v+'.mp4')
        for code,h in bank.items():
            assert h==s[code]['hash']==digest('cache/'+h+'.jpg')
            assert len(s[code]['frames'])==(8 if code=='base'else 4)
        assert len(set(j for c in ['base','E1H','E2H'] for j in s[c]['frames']))==16
        for mode in 'SU':
            for a in 'ABCDEFGH':
                for b in 'ABCDEFGHIJKL':
                    codes=['base',mode+'1'+a,mode+'2'+a+b]
                    assert len(set(j for c in codes for j in s[c]['frames']))==16
    assert parse(dict(allowed='ABC',output='invalid'))is None
    assert choice({('k','plan'):dict(allowed='ABCDEFGH',output='?')},'k','plan')=='H'
def stage(test=False):
    assert not Path('inference.json').exists()
    bank={p.stem:{k:w['hash']for k,w in load(p)['sheets'].items()}for p in sorted(Path('records').glob('v*.json'))}
    qs={k:q for k,q in load('questions.json').items()if q['clip'] in bank}
    data=dict(questions=qs,bank=bank)
    assert len(qs)==2*len(bank)>0
    check(data)
    print(len(bank),'audited clips',flush=True)
    if test:return
    assert len(qs)==64
    training=load('training.json')
    assert all(digest(p)==h for p,h in {**training['sha'],**training['files']}.items())
    new=load('gain_training.json')
    assert all(digest(p)==h for p,h in {**new['sha'],**new['files']}.items())
    assert new['holdout']==training['holdout']
    boundary=load('boundary.json')
    assert not set(boundary['seen'])&{v['source']for v in load('labels.json').values()}
    hashes=[digest(p)for p in Path('videos').glob('*.mp4')]
    assert len(set(hashes))==32 and not set(boundary['earlier'].values())&set(hashes)
    Path('requests.json').write_text(json.dumps(data))
    sources='policy.py trial.py requests.json open_vl.py gguf.py run8.py pro.py prepare_gguf.py'.split()
    base=Path('../../work/resolve');base.mkdir(exist_ok=True,parents=True)
    archive=base/'selfsup-input.zip'
    with zipfile.ZipFile(archive,'w',8)as z:
        for p in sources:z.write(p)
        for h in sorted({h for obj in bank.values()for h in obj.values()}):z.write('cache/'+h+'.jpg')
    parts=[Path('boot.py')]
    with archive.open('rb')as f:
        i=0
        while b:=f.read(9*1024*1024):
            p=base/f'part-{i:02d}.bin';p.write_bytes(b);parts.append(p);i+=1
    (base/'parts.json').write_text(json.dumps({p.name:digest(p)for p in parts}))
    files=sources+' boot.py gain_training.json hosted.py transport.py stage.py questions.json keys.json labels.json boundary.json training.json matcher.npz links.py memory.py tracker.py metric.py association.py vision.py bank.py sample.py protocol.md launch.py start.py'.split()+[p.as_posix()for p in Path('records').glob('*.json')]
    files={p:digest(p)for p in files}
    files.update(new['sha']);files.update(training['sha']);files.update(training['files'])
    Path('inference.json').write_text(json.dumps(dict(utc=utc(),files=files,calls=832,archive=digest(archive)),indent=1))
    print('Total jobs',len(qs)*13*len(tags),'staged bytes',archive.stat().st_size)
if __name__=='__main__':stage('--test'in sys.argv)

