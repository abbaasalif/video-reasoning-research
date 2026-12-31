from score import *
from zipfile import ZipFile
import verify,stress
def main():
    verify.check();stress.check()
    assert all(len(read(f))==12 and set(r['tag'] for r in read(f))==set(names) for f in ['coverage','completion'])
    assert all(r['complete']=='1' and r['cutoffs']==r['retried'] for r in read('completion'))
    z=read('all_trials')
    assert len(z)==len({(r['tag'],r['id']) for r in z})==10080
    idx={(r['tag'],r['id']):r for r in z}
    assert len(read('failures'))==sum(r['hit']=='0' for r in z)
    lab={r['id']:r for f in ['labels','stress_labels'] for r in data(f)}
    assert len(lab)==840
    for r in z:
        x=lab[r['id']]
        assert x['target']==r['target'] and (r['hit']=='1')==(x['target']==r['choice'])
        assert (r['long_hit']=='1')==(x['answer']==r['long_pred'])
    for row in read('scores')+read('stress_scores'):
        if row['tag'] not in names:continue
        k=row['subset']
        if k not in core+extras+['primary','32','96','tie','near','live','blocks','union']:continue
        s=[r for r in z if r['tag']==row['tag'] and (r['kind']==k or (r['primary']=='1' and k in ['primary',r['size']]))]
        assert len(s)==int(row['n']) and sum(r['hit']=='1' for r in s)==int(row['correct'])
    for r in read('effects')+read('stress_effects'):
        assert int(r['base'])+int(r['fixed'])-int(r['lost'])==int(r['comparison'])
    for f in ['Findings.md','README.md','Tables.md']:
        for link in re.findall(r'\]\(([^)]+)\)',Path(f).read_text(encoding='utf-8-sig')):assert Path(link).exists(),link
    print('Verified 10,080 trials, 840 answer keys, scores, matched effects, retries and file links.')
    if 'package' not in sys.argv:return
    files=sorted(p for p in Path('.').rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='SHA256SUMS.txt')
    for f in files:
        assert f.suffix.lower() in ['.jsonl','.py','.csv','.md','.js','.html','.json']
        assert not re.search(rb'(?:sk-ant-|sk-proj-|AIza)[\w-]{18,}',f.read_bytes()),f
    dataset=[Path(x) for x in ['DATASET.md','build.py','stress.py','trial.py','verify.py','labels.jsonl','requests.jsonl','logs.jsonl','stress_labels.jsonl','stress_jobs.jsonl','stress_logs.jsonl']]
    for title,grouped in [('Depth-study',files),('Depth-dataset',dataset)]:
        out=Path('../'+title+'.zip')
        sums=''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.as_posix()+'\n' for f in grouped)
        if title=='Depth-study':Path('SHA256SUMS.txt').write_text(sums)
        with ZipFile(out,'w',8) as pack:
            for f in grouped:pack.write(f,'Depth/'+f.as_posix())
            pack.writestr('Depth/SHA256SUMS.txt',sums)
        with ZipFile(out) as pack:assert pack.testzip()==None
        print(out,len(grouped),out.stat().st_size)
if __name__=='__main__':main()
