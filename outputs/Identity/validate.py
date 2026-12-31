from policy import *
from itertools import product
data=json.load(open('cases.json'))
n=0
assert len(data)==14
prev=json.load(open('../Compare/cases.json'))
for k,r in data.items():
    assert r['uniform']==prev[k]['uniform']
    assert not set(r)&{'gold','answer','truth','correct'}
    assert r['seed_ok'],k
    assert len(set(r['actions'][c]['hash'] for c in menu))>=5
    for a in menu:
        legal=available(r,a)
        assert a not in legal
        for b in legal:
            assert r['actions'][a]['hash']!=r['actions'][b]['hash']
            for arm in arms[1:]:
                job=case_job(r,arm,3,'',a,b);read_media(job);n+=1
                assert len(set(job['hashes']))==len(job['hashes'])
                assert job['allowed']=='ABC'
                assert 0<=score(r,a,b)<=1
        ix={(k,'tools',t):dict(phase=t,allowed='ABCDEF' if t==1 else legal,output=a) for t in [1,2]}
        assert resolve(ix,r,'tools',3)[-1] in legal
    for z in r['actions'].values():assert min(z['frames'])>=0 and max(z['frames'])<r['info']['frames']
print(n,'possible final prompts verified')

