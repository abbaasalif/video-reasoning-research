from tracker import *
from score import lines
def merge():
    changes=load('corrections.json')
    before=base/'initial'
    before.mkdir(exist_ok=True)
    for name in ['predictions.jsonl','features.jsonl','movies.json','labels.json','opencv.json']:
        if not (before/name).exists():(before/name).write_bytes(Path(name).read_bytes())
    movies=load(before/'movies.json');labels=load(before/'labels.json')
    with zipfile.ZipFile('patch.zip')as z:
        for r in movies:
            k=r['id']
            if k not in changes:continue
            a=changes[k];assert r['h']==a['old_hash'] and r['anchor']==a['old']
            p=Path('images',k+'.jpg')
            if not (before/p.name).exists():(before/p.name).write_bytes(p.read_bytes())
            b=z.read(a['new_hash']+'.jpg');assert H(b)==a['new_hash']
            p.write_bytes(b)
            for target in [r,labels[k]]:target.update(anchor=a['new'],h=a['new_hash'])
    dump('movies.json',movies);dump('labels.json',labels)
    with zipfile.ZipFile(base/'exam.zip','w') as z:
        for r in movies:z.write('images/'+r['id']+'.jpg',r['h']+'.jpg')
        z.write('movies.json')
    with zipfile.ZipFile(base/'fixed.zip')as z:
        assert z.testzip() is None
        for n,col in [('predictions.jsonl','j'),('features.jsonl','id')]:
            old=lines(before/n);patch=[json.loads(v)for v in z.read(n).splitlines()]
            assert {x['id'] for x in patch}==set(changes)
            bank={r[col]:r for r in patch}
            assert len(bank)==(60 if col=='j'else 10)
            first=[v for v in old if v[col]in bank]
            assert len(first)==len(bank)
            Path('initial_'+n).write_text(''.join(json.dumps(x)+'\n'for x in first))
            Path(n).write_text(''.join(json.dumps(bank.get(v[col],v))+'\n'for v in old))
    print('Patched 10 targets with the same inputs except central dot location')
if __name__=='__main__':merge()
