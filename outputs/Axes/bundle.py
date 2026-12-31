"""Create a private offline E36 package with just the study evidence and required dependencies."""
from pathlib import Path
import json,zipfile
from replay import sha,validate
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def get(name):return json.loads((BASE/name).read_bytes())
def build():
    assert Path.cwd().resolve()==BASE and BASE.name=='Axes'
    check=get('verification.json')
    assert check['passed'] and check['predictions']==94720 and check['primary_checks']==4
    assert all(sha(BASE/k)==v for k,v in check['hashes'].items())
    assert get('run_record.json')['released']and get('runtime.json')['complete']
    files=set(get('preflight.json')['hashes'])|set(get('assets.json'))|set(check['hashes'])
    files.update('''verification.json run_record.json ship.py transfer.py launch.py receive.py examples.json
        axes36-upload.json score.py paired.py effects.py counterfactual.py preferences.py sanity.py verify.py
        prefix96.zip restore96.py runtime_first.json run_first.log session_check.py
        view.py viewer.html.in pages.py Findings.md Findings.html Explore.html README.md replay.py bundle.py
        ../Tracks/warmup.py ../Motion/history.json ../Motion/clips.json ../Motion/selection.json
        ../Motion/Findings.md ../Motion/protocol.md ../Motion/preflight.json'''.split())
    if (BASE/'chart.html.in').is_file():files.add('chart.html.in')
    if (BASE/'case_notes.csv').is_file():files.add('case_notes.csv')
    if (BASE/'examples.py').is_file():files.add('examples.py')
    if (BASE/'run.log').is_file():files.add('run.log')
    include=sorted((BASE/name).resolve()for name in files)
    assert len(include)==len(set(include))
    assert all(p.is_file() and any(p.is_relative_to(ROOT/'outputs'/k)for k in ('Axes','Motion','Tracks')) for p in include)
    assets={p.stem for p in include if p.parent.name=='sheets'}
    assert assets=={p.stem for p in include if p.parent.name=='masks'}==set(get('labels.json'))
    assert len(assets)==160
    files={p.relative_to(ROOT).as_posix():sha(p)for p in include}
    assert not validate(ROOT,files)
    manifest=BASE/'manifest.json'
    manifest.write_text(json.dumps(files,indent=1),encoding='utf8')
    target=BASE.parent/'Axes-study.zip'
    temp=target.with_suffix('.tmp')
    guide=('Extract this private research package. Open outputs/Axes/Findings.html first. Compare the saved prompts and original frames in outputs/Axes/Explore.html. '
           'See outputs/Axes/README.md for the evidence index and offline replay. Keep all extracted folders together. '
           'The raw 9.26 GB archive, Qwen weights and wider project history are external to this package. Earlier-study links apply in the full project workspace. '
           'Keep the extracted images local and observe the source terms.\n')
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        z.writestr('Start here.txt',guide)
        for key in files:z.write(ROOT/key,key)
        z.write(manifest,'outputs/Axes/manifest.json')
    with zipfile.ZipFile(temp)as z:
        assert z.testzip()is None and len(z.namelist())==len(files)+2
        assert json.loads(z.read('outputs/Axes/manifest.json'))==files
        assert all((ROOT/key).resolve().is_relative_to(ROOT)for key in z.namelist())
    assert not target.exists()or zipfile.is_zipfile(target)
    temp.replace(target)
    print('Private archive',target.name,'verified files',len(files),'bytes',target.stat().st_size,'SHA-256',sha(target))
if __name__=='__main__':build()
