"""Offline integrity, isolation, track and replay checks."""
from score import *
import cv2 as cv
from recall import Memory
def check():
    req=verify_run()
    assert len(req)==180 and len(rows('sources'))==36
    assert len({q['hashes'][0]for q in req.values()})==180
    assert len({q['prompt']for q in req.values()})==36
    assert all(q['allowed']=='ABC'for q in req.values())
    prior=load('boundary.json')['previous'];train=load('training.json')['files']
    assert len(train)==48 and not set(b['sha']for b in bank.values())&(set(prior.values())|set(train.values()))
    assert len({l['source']for l in labels.values()})==36
    for f in families:
        for c in ('moving','stationary'):
            assert sorted(v['answer']for v in labels.values()if v['family']==f and v['camera']==c)==list('ABC')
    dim=set();n=links=0
    for k,b in bank.items():
        rec=load('records/'+k+'.json');assert rec['source_hash']==b['sha']
        assert b==load('index/'+k+'.json')
        assert set(b['picks'])==set(arms)
        for a,p in b['picks'].items():
            assert sorted(set(p))==p and len(p)==12 and p[0]==0 and p[-1]==b['n']-1
            im=cv.imread('cache/'+b['panels'][a]+'.jpg');dim.add(im.shape)
        assert min(np.diff(rec['seconds']))>0 and min(np.diff(rec['frame']))>0
        timestamps=dict(zip(rec['frame'],rec['seconds']));idx={f:j for j,f in enumerate(timestamps)}
        assert not rec['modes']['reset']['events']
        for m,d in rec['modes'].items():
            per=Counter()
            logs=set()
            for i,tr in enumerate(d['tracks']):
                prev=None
                for f,t,x,y,w,h in tr:
                    per[f]+=1;n+=1
                    assert abs(timestamps[f]-t)<.00001 and 0<w<=192 and 0<h<=128 and 0<=x<=192 and 0<=y<=128
                    if prev is not None:
                        assert f>prev
                        if idx[f]-idx[prev]>1:logs.add((i,f,prev))
                    prev=f
            assert max(per.values())<=20
            assert logs=={(e['id'],e['at'],e['previous'])for e in d['events']}
            for e in d['events']:
                assert .0<e['gap']<=8.001 and abs(timestamps[e['at']]-timestamps[e['previous']]-e['gap'])<.0001
            links+=len(logs)
        mem=Memory(b['file'],'records/'+k+'.json')
        q=mem.find(b['duration']/2,[.55,.55])
        assert len(q)==5
        for _,i,f,t in q:
            obs=mem.retrieve(i);assert len(obs)<=8 and mem.tracks[i][0]==obs[0] and mem.tracks[i][-1]==obs[-1]
    assert len(dim)==1
    print(n,'tracked observations, both modes.',links,'returns.',dim,'panel size.',len(prior),'earlier files.')
    if '--replay' in sys.argv:
        from chronicle import build,Affinity,loadnet
        import tempfile,shutil,torch
        torch.set_num_threads(2)
        with tempfile.TemporaryDirectory()as d:
            k='r01';b=bank[k]
            copy=Path(d,'opaque.mp4');shutil.copy(b['file'],copy)
            new=build(copy,d,loadnet('learned.pt'),Affinity())
            assert new['picks']==b['picks'] and new['panels']==b['panels']
            old=Memory(copy,'records/'+k+'.json')
            assert old.write(old.find(5)[0][1],d)
            try:Memory(copy,'records/r02.json')
            except ValueError:pass
            else:raise AssertionError('Accepted unmatched video.')
            print('Renamed video replay matched. Retrieval passed. Wrong file rejected.')
    if '--manifest'in sys.argv:
        hashes=load('manifest.json')
        for p,h in hashes.items():assert digest(p)==h,p
        print('Verified',len(hashes),'files.')
if __name__=='__main__':check()
