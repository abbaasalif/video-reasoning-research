from viewer import *
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from audit import check
check()
for p in Path('.').glob('*.md'):
    assert all(k not in p.read_text(encoding='utf-8-sig') for k in ['BUDGET_RESULT','_HERE'])
    for q in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8-sig')):assert Path(q).exists(),q
assert len(read('coverage'))==12 and sum(int(r['complete']) for r in read('coverage'))==12
assert len(read('budget_answers'))==64
assert len(read('order_decisions'))==12*128
for pre,n in [('main_',12),('',12),('fixed_',6),('expanded_',12)]:
    rows=read(pre+'decisions');assert len(rows)==n*266
    for r in read(pre+'scores'):
        if r['subset'] not in ['controlled','real',*kinds]:continue
        s=r['subset']
        z=[x for x in rows if (r['tag']=='all' or r['tag']==x['tag']) and (x['source']!='controlled' if s=='real' else x['source']=='controlled' and (s=='controlled' or x['kind']==s))]
        assert len(z)==int(r['n'])
        for a in arms:
            if s=='real' and a=='lookup':continue
            assert counts(z,a)==int(r[a])
            if pre=='fixed_':assert int(r[a+'_invalid'])==0
assert len(data('execution'))==768
assert len(read('completion'))==12 and all(int(x['unique'])==1310 for x in read('completion'))
assert len(read('order_scores'))==36
index={(r['tag'],r['id']):r for r in read('main_decisions')}
view=json.loads(Path('Study.html').read_text(encoding='utf8').split('const data=',1)[-1].split(', el=id=>',1)[0])['runs']['Main comparison']['rows']
assert len(view)==len(index)==3192
for row in view:
    r=index[row['tag'],row['id']]
    assert all(row[k]==r[k] for k in arms)
for n in ['main','order']:
    assert len(read(n+'_decisions'))==12*(266 if n=='main' else 128)
assert all(0<int(r['inputs']) and 0<int(r['outputs']) for f in ('order_usage','usage') for r in read(f))

print('All scores, model counts, links, controlled events and inputs checked.')
if 'package' in sys.argv:
    files=sorted(p for p in Path('.').rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='SHA256SUMS.txt')
    assert all(p.suffix.lower() in ('.jpg','.avi','.py','.jsonl','.json','.html','.csv','.js','.psv','.md') for p in files)
    for p in files:
        if p.suffix not in ['.jpg','.avi']:
            assert not re.search(rb'(?:sk-ant-|sk-proj-|AIza)[\w-]{18,}',p.read_bytes()),p
    sums=Path('SHA256SUMS.txt')
    sums.write_text(''.join(sha256(p.read_bytes()).hexdigest()+'  '+p.as_posix()+'\n' for p in files),encoding='ascii')
    out=Path('../Timeline-study.zip')
    with ZipFile(out,'w',8) as z:
        for p in files+[sums]:z.write(p,'Timeline/'+p.as_posix())
    with ZipFile(out) as z:assert z.testzip()==None
    print(out,len(files),out.stat().st_size)
