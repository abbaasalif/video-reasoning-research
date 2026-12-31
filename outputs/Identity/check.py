from policy import *
import zipfile
from collections import Counter
with zipfile.ZipFile('../identity-input.zip','r') as z:
    for f in z.namelist():assert z.read(f)==Path(f).read_bytes()
    assert not any('gold' in x or 'trials' in x for x in z.namelist())
print('frozen package matches files')
for tag in tags:
    a=records(Path('runs',tag+'.jsonl'))
    b=records(Path('control',tag+'.jsonl'))
    n=len(a)
    assert n==len(set((r['id'],r['arm'],r['phase'])for r in a))
    if n==132:
        assert Counter((r['arm'],r['phase'])for r in a)==Counter({(x,y):2 if x.startswith('cal_') else 12 for x in arms+['cal_base','cal_track','cal_compose'] for y in ([1,2] if x.startswith('cal_') else [3] if x=='direct' else [1,2,3])})
        assert all(parse(r) for r in a+b if r['phase']==3)
    print(tag,n,len(b),sum(not parse(r) for r in a if r['phase']!=3))
print('additional tracker files',len(list(Path('extra').glob('*.json'))))
