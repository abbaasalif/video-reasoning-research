"""Build the private offline E37 folder and verify each byte against its manifest."""
from pathlib import Path
from replay import sha,check_bytes
import json,hashlib,zipfile,sys
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def load(name):return json.loads((BASE/name).read_bytes())
def verify_package(target,contents):
    with zipfile.ZipFile(target)as z:
        assert set(z.namelist())==set(contents)|{'Start here.txt','outputs/Relations/manifest.json'}
        assert len(z.namelist())==len(contents)+2
        assert json.loads(z.read('outputs/Relations/manifest.json'))==contents
        for k,expected in contents.items():
            h=hashlib.sha256()
            with z.open(k)as f:
                for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
            assert h.hexdigest()==expected,k
        assert z.read('Start here.txt')
def build():
    assert Path.cwd().resolve()==BASE and BASE.name=='Relations'and BASE.parent.name=='outputs'
    assert load('run_record.json')['released']and load('runtime.json')['complete']
    assert load('view_check.json')['calls']==94464 and load('verification.json')['verified']
    files=set(load('preflight.json')['hashes'])|set(load('verification.json')['hashes'])
    files.update('''preflight.json receipt.json verification.json runtime.json run.log rel37-upload.json run_record.json
        source_check.json inventory.py screen.md test_scoring.py receive.py ship.py transfer.py warmup.py launch.py
        binding_audit.py binding_breakdown.csv polarity.csv
        examples.py positions.py explore.py explorer.html.in check_view.py view_check.json pages.py report.html.in
        Findings.html Findings.md Explore.html README.md bundle.py replay.py'''.split())
    files.update(f'sheets/R{i:03d}.jpg'for i in range(1,145))
    files.update(f'raw/block{i:02d}.zip'for i in range(1,13))
    include=[BASE/k for k in sorted(files)]+[ROOT/'research'/'relations_check.py']
    present={p.relative_to(BASE).as_posix() for p in BASE.rglob('*')if p.is_file()and '__pycache__'not in p.parts and p.name!='manifest.json'}
    assert present==files,(present-files,files-present)
    assert all(sha(BASE/p)==h for p,h in {**load('preflight.json')['hashes'],**load('verification.json')['hashes']}.items())
    assert all(sha(BASE/'raw'/k)==meta['sha256']for k,meta in load('runtime.json')['blocks'].items())
    contents={p.relative_to(ROOT).as_posix():sha(p)for p in include}
    check_bytes(ROOT,contents)
    manifest=BASE/'manifest.json'
    manifest.write_bytes((json.dumps(contents,indent=1)+'\n').encode('utf8'))
    target=BASE.parent/'Relations-study.zip'
    temp=target.with_suffix('.assembling')
    guide=('Extract this private research archive and open outputs/Relations/Findings.html. '
           'Inspect any prompt and its sampled frames in outputs/Relations/Explore.html. '
           'The README in the same directory explains the data, code, controls and offline replay. '
           'The only outside dependency for the research log link in protocol.md is the larger project. '
           'Original MP4s, model weights, account information and API credentials are excluded. '
           'These are real recordings. Keep this package local. Source images and labels are from Google DeepMind Perception Test, CC BY 4.0. '
           'The outputs/Relations/sources.csv file lists original video IDs and transformations.\n')
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        z.writestr('Start here.txt',guide)
        z.write(manifest,manifest.relative_to(ROOT).as_posix())
        for k in contents:z.write(ROOT/k,k)
    verify_package(temp,contents)
    assert not target.exists()or zipfile.is_zipfile(target)
    temp.replace(target)
    print('Private study archive',target.name,len(contents),'hashes verified,',target.stat().st_size,'bytes, SHA-256',sha(target))
if __name__=='__main__':build()
