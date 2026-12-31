from policy import *
import tempfile,collections
cases=json.load(open('cases.json'))
assert len(cases)==26 and len(set(r['sha']for r in cases.values()))==26
for k,r in cases.items():
    assert not ({'answer','family','label','choices','source','truth'}&set(r))
    for a in ['A','C','F','H','L']:
        for b in allowed(r,[a]):
            assert r['ops'][a]['h']!=r['ops'][b]['h']
            for t in 'ABCD':
                job=inspect(r,'memory',4,'',[a,b,t])
                assert len(job['hashes'])==3
    for z in [r['uniform'],r['adaptive'],r['evolve'],*r['dense'],*r['ops'].values(),*(v['revision']for v in r['ops'].values())]:
        assert len(z['ids'])==12 and min(z['ids'])>=0 and max(z['ids'])<r['n']
        read_media(dict(hashes=[z['h']]))
with tempfile.TemporaryDirectory() as d:
    file=Path(d,'probe.jsonl')
    got=set()
    for batch in rounds(file):
        for q in batch:
            key=q['id'],q['arm'],q['phase'];assert key not in got;got.add(key)
            ans=q.get('allowed','Z')[0] if 'allowed'in q else 'frames(0,100)'
            row=dict(**q,output=ans)
            read_media(row)
            if 'execution'in row:assert row['execution']['ok']
            if 'allowed'in row:assert parse(row)==ans
            append(file,row)
    assert len(got)==420,len(got)
    Path('decisions/probe.json').unlink()
for code in ['xyz()','open("file")','frames(0,999)','import math','frames(0,100).__class__','cv2.imread("unknown")','while True:pass']:
    assert not program.run(r,code)['ok']
for code in ['cv2.absdiff(frames(0,90),frames(10,100))','x=frames(10,60)\ncv2.Canny(crop(x,12,10,80,90),40,130)','motion(gray(frames(0,100)))']:
    assert program.run(r,code)['ok']
print('valid',len(got),'unique calls. All input hashes, labels, action branches and code boundaries checked.')
