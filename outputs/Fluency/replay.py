"""Recompute E39 from the saved replies in a clean temporary workspace, offline."""
import hashlib,os,re,shutil,subprocess,sys,tempfile,zipfile,json,gzip
from pathlib import Path
root=Path(__file__).resolve().parent
project=root.parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def check_release():
    manifest=load(root/'manifest.json')
    for name,h in manifest.items():
        p=(project/name).resolve()
        assert p.is_relative_to(root)or p==project/'research'/'fluency_check.py'
        assert p.exists() and digest(p)==h,name
    print('Verified',len(manifest),'files',flush=True)
def copy_inputs(workspace,dev=False):
    home=workspace/'outputs'/'Fluency'
    (workspace/'research').mkdir(parents=True,exist_ok=True)
    shutil.copyfile(project/'research'/'fluency_check.py',workspace/'research'/'fluency_check.py')
    names=set()
    for area in ['','robust/']:
        names.update(area+p for p in ['development.json','preflight.json','selection.json','dev_receipt.json','dev.log'])
        for phase in ('development','preflight'):
            names.update(area+n for n in load(root/(area+phase+'.json'))['hashes'])
        if not dev:names.update(area+p for p in ['test_receipt.json','test.log'])
    names.update({'registration.json','interpretation.md','robust/measure.py','chart.js','chart.html','casebook.css',
                  'casebook.js','Explore.html','report.css','viewer_test.cjs','chart_test.cjs','reading.md'})
    for p in root.rglob('*'):
        if not p.is_file() or '__pycache__'in p.parts:continue
        rel=p.relative_to(root);k=rel.as_posix()
        if k.startswith('raw/')or k.startswith('robust/raw/'):
            if not dev or '/dev/'in k:names.add(k)
        elif k.startswith('sheets/')or (len(rel.parts)<=2 and p.suffix=='.py')or k.endswith('-upload.json'):
            names.add(k)
    if not dev:names.update(['Findings.md','README.md'])
    for k in sorted(names):
        target=home/k;assert home in target.resolve().parents
        target.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(root/k,target)
    return home
def run(dev=False):
    if not dev:check_release()
    workspace=project/'work'/'fluency'
    workspace.mkdir(parents=True,exist_ok=True)
    assert workspace.resolve()==workspace and root not in workspace.parents
    with tempfile.TemporaryDirectory(prefix='replay-',dir=workspace)as scratch:
        assert Path(scratch).resolve().parent==workspace
        home=copy_inputs(Path(scratch),dev)
        def step(script,*args):
            path=home/script
            cmd=['node',path.name]if path.suffix=='.cjs'else [sys.executable,'-B','-u',path.name,*args]
            print('Replaying',script,flush=True)
            proc=subprocess.run(cmd,cwd=path.parent,encoding='utf8',errors='replace',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=dict(os.environ,PYTHONUTF8='1'))
            if proc.returncode:print(proc.stdout[-2200:]);raise SystemExit(proc.returncode)
        for name in ['responses.py','test_scoring.py','calibrate.py','robust/calibrate.py']:step(name)
        if dev:
            step('provenance.py','--dev')
            print('Both development sets passed. No test scores or model calls used.')
            return
        for name in ['provenance.py','score.py','inference.py','diagnostics.py','robust/measure.py','missing.py','comparison.py',
                     'examples.py','patterns.py','stability.py','cases.py','appendix.py','render.py','verify.py']:
            step(name)
        if shutil.which('node'):
            step('viewer_test.cjs');step('chart_test.cjs')
        outputs=[]
        for file in home.rglob('*'):
            if not file.is_file():continue
            name=file.relative_to(home);orig=root/name
            assert orig.exists(),name
            if file.suffix=='.gz':
                with gzip.open(file)as a,gzip.open(orig)as b:assert a.read()==b.read(),name
            elif file.suffix=='.json':
                assert load(file)==load(orig),name
            else:assert digest(file)==digest(orig),name
            outputs.append(name.as_posix())
        assert all(name in outputs for name in ['cases/index.js','primary.csv','secondary.csv','decision.csv','sensitivity.csv',
           'robust/comparisons.csv','trials.csv.gz','robust/trials.csv.gz','missing.csv','stability.csv','stability_examples.csv','Findings.html','verification.json'])
        print('Recreated the study from saved generations. Matched',len(outputs),'input and derived files.')
if __name__=='__main__':run('--dev'in sys.argv)
