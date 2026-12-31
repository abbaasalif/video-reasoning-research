"""Replay the same evolved final turn with the endpoint sentences removed."""
from policy import *
import subprocess
def control(path):
    rows=records(Path('runs',path.name))
    assert len(rows)==132
    done={r['id'] for r in records(path)}
    jobs=[]
    for r in rows:
        if r['arm']!='evolve' or r['phase']!=3 or r['id'] in done:continue
        q={k:r[k] for k in ['id','arm','phase','allowed','hashes','prompt']}
        q['arm']='hidden'
        q['prompt'],n=re.subn(r'Forward ends (?:left|center|right), reverse ends (?:left|center|right)\. After checking accelerations, separation and missing detections between anchors, the revised track ends (?:left|center|right)\. ','',q['prompt'])
        assert n==1
        jobs.append(q)
    yield jobs
def call(t):
    path=Path('control',t+'.jsonl')
    if t in tags[:6]:
        import hosted
        jobs=next(control(path))
        hosted.execute(t,path,[(r,read_media(r)) for r in jobs],extended='retry' if t=='neon' else True)
    else:
        import policy
        policy.rounds=control
        # Reuse the pinned local checkpoint. Only redirect the output file.
        name='gguf' if t=='qwen4' else 'open_vl'
        import importlib
        runner=importlib.import_module(name)
        def redirect(*a,**kw):
            p=Path(*a,**kw)
            return path if p==Path('runs',t+'.jsonl') else p
        runner.Path=redirect
        if name=='gguf':runner.run()
        else:runner.run(t)
    assert len(records(path))==12
def group(items):
    Path('control').mkdir(exist_ok=True)
    for t in items:
        rc=subprocess.call([sys.executable,'-u','control.py',t])
        print(t,rc,flush=True)
def after():
    import zipfile
    while True:
        if Path('progress.jsonl').exists() and records(Path('progress.jsonl'))[-1]['rc'] is not None:break
        time.sleep(8)
    for t in ['qwen4','qwen3','smol','qwen25','qwen35','muse']:
        if len(records(Path('runs',t+'.jsonl')))==132:group([t])
        with zipfile.ZipFile('visual.tmp','w',8) as z:
            for p in Path('control').glob('*.jsonl'):z.write(p)
            z.writestr('visual.log',Path('visual.log').read_bytes()[-2500:])
        Path('visual.tmp').replace('visual.zip')
if __name__=='__main__':
    t=sys.argv[1]
    if t=='after':after()
    elif t=='api':group(tags[:6])
    else:call(t)
