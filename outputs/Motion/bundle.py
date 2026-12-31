"""Archive just the local E35 evidence and the E34 dependencies required for a replay."""
from pathlib import Path
from hashlib import sha256
import json,zipfile,re
def build():
    root=Path('../..').resolve()
    here=Path('.').resolve()
    allowed={'.json','.csv','.jsonl','.npz','.py','.html','.md','.in','.log'}
    include=[f for f in here.iterdir()if f.is_file()and f.suffix in allowed and f.name!='manifest.json']
    include.extend((here/'images').glob('*.jpg'));include.extend((here/'masks').glob('*.npz'))
    for k in ['tracks.py','tracker.py','warmup.py','hardware.json','protocol.md','Findings.md','tracks.safetensors']:
        include.append((here/'../Tracks'/k).resolve())
    expected=json.loads((here/'verification.json').read_bytes())
    assert expected['passed'] and (here/'Findings.md').is_file()
    movies=json.loads((here/'movies.json').read_bytes())
    labels=json.loads((here/'labels.json').read_bytes())
    assert {f.stem for f in include if f.suffix=='.jpg'}=={m['id']for m in movies}
    assert {f.stem for f in include if f.parent.name=='masks'}=={v['video']for v in labels.values()}
    manifest={f.relative_to(root).as_posix():sha256(f.read_bytes()).hexdigest()for f in sorted(include)}
    (here/'manifest.json').write_text(json.dumps(manifest,indent=1),encoding='utf8')
    final=here.parent/'Motion-study.zip'
    temp=final.with_suffix('.tmp')
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        for key in manifest:z.write(root/key,key)
        z.write(here/'manifest.json','outputs/Motion/manifest.json')
        z.writestr('Start here.txt','Extract this archive and open outputs/Motion/Findings.html in a browser. Inspect frames and model answers in outputs/Motion/Explore.html. Read outputs/Motion/README.md to repeat the analysis locally. This archive contains private evidence. Keep the images local. Links to the complete research log and earlier collections apply in the original workspace. The original 9.26 GB dataset and Qwen base weights are outside this package.\n')
    with zipfile.ZipFile(temp)as z:
        assert z.testzip()is None
        for key,expected in manifest.items():assert sha256(z.read(key)).hexdigest()==expected
    if final.exists() and not zipfile.is_zipfile(final):raise ValueError('Check destination')
    temp.replace(final)
    print(final.name,len(manifest),'verified files',final.stat().st_size,'bytes',sha256(final.read_bytes()).hexdigest())
if __name__=='__main__':build()
