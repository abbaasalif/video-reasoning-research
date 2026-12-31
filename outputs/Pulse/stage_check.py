from score import *
def check():
    req=verify_run();assert len(req)==288
    prior=load('boundary.json');info=load('inputs.json')
    assert len(set(v['source']for v in labels.values())-set(prior['prior_ids']))==48
    assert not set(info['clips'].values())&set(prior['previous'].values())
    for f in families:
        for cam in ('moving','stationary'):
            ks=[k for k,l in labels.items()if l['camera']==cam and l['family']==f]
            assert sorted(labels[k]['answer']for k in ks)==list('ABC')
    for k,b in bank.items():
        assert b['sha']==info['clips'][k]
        assert set(b['picks'])==set(arms)
        assert all(len(v)==len(set(v))==12 and v==sorted(v)for v in b['picks'].values())
        r=load('records/'+k+'.json')
        assert np.min(np.diff(r['seconds']))>0
        assert len(r['anchors'])==6 and len(r['bursts'])==2
        assert sorted(r['anchors']+sum([v['frames']for v in r['bursts']],[]))==b['picks']['burst']
        for a in arms:assert req[k,a]['hashes']==[b['panels'][a]] and req[k,a]['allowed']=='ABC'
        for m,v in r['modes'].items():
            assert len(v['weights'])==len(r['points'])
            for i,q in enumerate(v['tracks']):
                assert len(q)>=1 and all(x[0]<y[0]and x[1]<y[1]for x,y in zip(q,q[1:]))
    print('verified',len(req),'trials',len(set(v['hashes'][0]for v in req.values())),'different sheets')
if __name__=='__main__':check()
