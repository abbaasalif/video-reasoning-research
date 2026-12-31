from policy import *
from prepare import verify,digest
import zipfile
def stage():
    verify();lock=json.loads(Path('index-lock.json').read_text())
    assert lock['bank']==digest('bank.json') and lock['freeze']==digest('freeze.json')
    bank=json.loads(Path('bank.json').read_text())
    qs=json.loads(Path('questions.json').read_text())
    jobs=[]
    for k,q in qs.items():
        r=bank[k]
        prompt='Silent video, duration %.2f seconds. Each sheet reads across rows from top left. F denotes source frame.\n'%(r['n']/r['fps'])+q+'\nRespond with exactly one uppercase letter A, B or C. No additional text.'
        for a in arms:
            jobs.append(dict(id=k,arm=a,phase=4,hashes=[r['panels'][a]],prompt=prompt,allowed='ABC'))
    for q in jobs:read_media(q)
    assert len(jobs)==288
    Path('requests.json').write_text(json.dumps(jobs))
    sources='policy.py trial.py requests.json open_vl.py gguf.py run8.py pro.py prepare_gguf.py'.split()
    base=Path('../../work/pulse');base.mkdir(exist_ok=True,parents=True)
    archive=base/'selfsup-input.zip'
    with zipfile.ZipFile(archive,'w',8)as z:
        for p in sources:z.write(p)
        for h in sorted({q['hashes'][0]for q in jobs}):z.write('cache/'+h+'.jpg')
    parts=[Path('boot.py')]
    with archive.open('rb')as f:
        i=0
        while b:=f.read(9*1024*1024):
            p=base/f'part-{i:02d}.bin';p.write_bytes(b);parts.append(p);i+=1
    (base/'parts.json').write_text(json.dumps({p.name:digest(p)for p in parts}))
    files=sources+['boot.py','hosted.py','transport.py','stage.py','index-lock.json','questions.json']
    Path('inference.json').write_text(json.dumps(dict(utc=utc(),files={p:digest(p)for p in files},calls=288,archive=digest(archive)),indent=1))
    print('Requests',len(jobs),'staged bytes',archive.stat().st_size)
if __name__=='__main__':stage()




