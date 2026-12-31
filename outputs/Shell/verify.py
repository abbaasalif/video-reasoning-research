from build import *
assert len(V)==56 and len(panel)==12 and not panel-set(V)
assert len(greedy)==60
def replay(prompt):
    s=N.index(re.search('starts at (Left|Center|Right)',prompt).group(1))
    if 'segment' in prompt:
        for ln in prompt.splitlines()[1:5]:
            moves=dict(x.split('->') for x in ln.split())
            assert set(moves.keys())==set(moves.values())==set('LCR')
            s='LCR'.index(moves['LCR'[s]])
    else:
        for op in prompt.split('changes. ')[-1].splitlines()[0].split():
            assert op in ['LC','CR']
            i=int(op=='CR')
            if s in (i,i+1):s=i+1-(s-i)
    return N[s]
req=records(Path('requests.jsonl'))
assert len(req)==48
reqmap={(r['id'],r['arm']):r for r in req}
for k in keys:
    for p in [logs[k],updated(k)]:
        assert list(sorted(p['end']))==[0,1,2]
        assert p['segments'][0][0]==0 and p['segments'][-1][1]==len(p['track'])-1
        assert all(a[1]==b[0] for a,b in zip(p['segments'],p['segments'][1:]))
        for i,arm in enumerate(['forward','reverse','end']):
            assert sorted(p[arm])==[0,1,2]
        a=[0,1,2]
        for j,x in p['swaps']:a[x],a[x+1]=a[x+1],a[x]
        assert a==p['end']
    if k in panel:
        for arm in arms:
            r=reqmap[k,arm];assert by[k]['question'] in r['prompt']
            assert len(r['hashes'])==(3 if arm=='direct' else 0)
            for h in r['hashes']:assert hashlib.sha256(Path('cache',h+'.jpg').read_bytes()).hexdigest()==h
            if arm!='direct':
                assert replay(r['prompt'])==base[k]['original' if arm=='dense' else 'verified']
print('All 60 trajectories and 36 log prompts replayed. All 36 contact sheets verified.')
for t in tags:
    a=get(t)
    if not a and 'partial' in sys.argv:continue
    assert len(a)==48 and all(x['pred'] in N for x in a),t
    assert len({(x['id'],x['arm']) for x in a})==48
    for kind in ['runs','retries']:
        for r in records(Path(kind,t+'.jsonl')):
            j=reqmap[r['id'],r['arm']]
            assert all(r[k]==v for k,v in j.items())
    print(t,'ok')

