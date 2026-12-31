"""Answer only the new requests. Run in the same Colab after the primary run."""
import sys,os,time,subprocess,zipfile,json
from pathlib import Path
root=Path('/content')
os.chdir(root)
sys.path.insert(0,str(root))
from trial import records
work=root/'search_answer'
work.mkdir(exist_ok=True)
os.chdir(work)
for name in ['cache','hardware.json','llama','gguf','prepare_gguf.py','trial.py','gguf.py']:
    if not Path(name).exists():Path(name).symlink_to(root/name)
with zipfile.ZipFile(root/'search-answer.zip') as z:
    assert all(f=='requests.jsonl' or (f.startswith('cache/') and f.endswith('.jpg') and '..' not in f) for f in z.namelist())
    z.extractall()
Path('open_vl.py').write_text((root/'open_vl.py').read_text().replace("['direct','focus','extent','persist','gap','assisted','verify']","['semantic']"))
os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_OFFLINE='1',BATCH='6')
for tag in ['qwen4','muse','qwen35','qwen3','qwen25','smol']:
    path=Path('runs',tag+'.jsonl')
    if len(records(path))==104:continue
    with open(tag+'.log','w') as log:
        rc=subprocess.call([sys.executable,'-u']+(['gguf.py'] if tag=='qwen4' else ['open_vl.py',tag]),stdout=log,stderr=subprocess.STDOUT)
    print(tag,len(records(path)),rc,flush=True)
    with zipfile.ZipFile('/content/check.tmp','w',8) as z:
        for f in Path('runs').glob('*.jsonl'):z.write(f,'followup/'+f.name)
        for f in Path('.').glob('*.log'):z.writestr(f.name,f.read_bytes()[-1800:])
    Path('/content/check.tmp').replace('/content/check.zip')
print('complete',flush=True)
