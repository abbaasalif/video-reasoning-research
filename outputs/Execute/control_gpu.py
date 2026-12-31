import os,sys,re,json,torch,time,zipfile,subprocess
from pathlib import Path
os.chdir('/content')
sys.path.insert(0,os.getcwd())
from trial import records
root=Path.cwd()
tags=['qwen4','muse','qwen35','qwen3','qwen25','smol']
def parse(s):
    # Entire one-letter reply, then terminal stand-alone option, then leading option and text.
    s=s.strip().replace('**','').replace('\x60','').upper()
    m=re.search(r'(?:^|\s)(?:THE )?(?:FINAL )?ANSWER (?:IS|:)\s*[(]?([A-F])[).]?\s*$',s)
    if m:return m[1]
    for line in reversed(s.splitlines()):
        m=re.fullmatch(r'\s*(?:ANSWER\s*:\s*)?[(]?([A-F])[).]?\s*',line)
        if m:return m[1]
    m=re.match(r'^(?:ANSWER:\s*)?[(]?([A-F])[).:](?:\s|$)',s)
    return m[1] if m else '?'
def plan(rows):
    jobs=[]
    focused={v['id']:v for v in rows if v['arm']=='focus'}
    for r in rows:
        if r['arm']!='direct':continue
        before,tail=r['prompt'].rsplit(' cannot answer',1)
        allowed='ABCDEF'[:'ABCDEF'.index(before[-2])]
        if parse(r['output']) in allowed:continue
        for mode in ['recheck','forced','force_focus']:
            v=focused[r['id']] if mode=='force_focus' else r
            prompt='Inspect the same timeline carefully for the event and the requested side. '+v['prompt']
            if mode!='recheck':
                prompt=prompt.rsplit('\n',2)[0]+'\nChoose the most likely option even if uncertain. Reply with only one option letter.'
            jobs.append(dict(id=r['id'],key=r['key'],hashes=v['hashes'],arm=mode,prompt=prompt))
    return jobs

work=root/'control'
work.mkdir(exist_ok=True)
os.chdir(work)
for f in ['cache','hardware.json','llama','gguf','prepare_gguf.py','trial.py','gguf.py']:
    if not Path(f).exists():Path(f).symlink_to(root/f)
Path('open_vl.py').write_text((root/'open_vl.py').read_text().replace("['direct','focus','locate','verify']","['recheck','forced','force_focus']"))
os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_OFFLINE='1',BATCH='6')
expected={}
for tag in tags:
    data=records(root/'runs'/(tag+'.jsonl'))
    assert len(data)==328
    jobs=plan(data)
    expected[tag]=len(jobs)
    if not jobs:continue
    Path('requests.jsonl').write_text(''.join(json.dumps(x)+chr(10) for x in jobs))
    with open(tag+'.log','w') as log:
        rc=subprocess.call([sys.executable,'-u']+(['gguf.py'] if tag=='qwen4' else ['open_vl.py',tag]),stdout=log,stderr=subprocess.STDOUT)
    n=len(records(Path('runs',tag+'.jsonl')))
    print(tag,n,len(jobs),rc,flush=True)
    with zipfile.ZipFile('/content/check.tmp','w',8) as z:
        z.writestr('expected.json',json.dumps(expected))
        for f in Path('runs').glob('*.jsonl'):z.write(f,'controls/'+f.name)
        for f in Path('.').glob('*.log'):z.writestr(f.name,f.read_bytes()[-1800:])
    Path('/content/check.tmp').replace('/content/check.zip')
print('done',flush=True)
