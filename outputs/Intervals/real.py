from persistent import *
from engine import direction
import shutil
def inputs(key):
    return np.load(next(p for p in [Path('../../work',k,key,'frames.npy') for k in ('actor','adapt')] if p.exists()),allow_pickle=False)
def index(n,k):return {v[k]:v for v in records(Path(n+'.jsonl'))}
def save(b):
    s=sha(b);p=Path('cache',s+'.jpg')
    if not p.exists():p.write_bytes(b)
    return s
def build():
    tracks=index('tracks','group');clocks=index('clocks','key');seeds=index('seeds','group')
    refs=index('references','group');series={};queries=[];requests=[]
    for r in records(Path('../Execute/requests.jsonl')):
        if r['arm'] not in ('direct','focus'):continue
        for h in r['hashes']:assert save(Path('../Execute/cache',h+'.jpg').read_bytes())==h
        requests.append(r)
    for t in records(Path('tasks.jsonl')):
        g,key=t['group'],t['key'];ref=refs[g];c=tracks[g]['center']
        a=inputs(key);s=seeds[g];times=clocks[key]['seconds']
        assert sha(a.tobytes())==clocks[key]['frames_hash']
        if g not in series:
            assert s['center']==c
            tr={n:track(a,c,s[n]) for n in ('actor','object')}
            span=locate(a,c,ref['start'])
            series[g]=dict(group=g,key=key,point=c,span=span,seconds=[times[i] for i in span],tracks=tr)
        z=series[g];rel=direction(t['question'])
        ix=select(z['span'],rel)
        if not ix:ix=window(c,rel)
        assert ix
        ix=[ix[round(i*(len(ix)-1)/15)] for i in range(16)]
        wide=save(board(a,list(range(4,128,8))))
        clean=save(board(a,ix,17));marked,vis=render(a,ix,z['tracks'])
        marked=save(marked)
        prompt=f"Read each sheet left to right in row order. Views 01-16 sample the whole video. Views 17-32 restart a separate timeline with {len(set(ix))} distinct chronological samples strictly {rel.upper()} the estimated reference ({ref['phrase']}). Some may repeat. The reference estimate and pixel reconstruction can be wrong. Check both sheets."
        for arm,b in [('extent',clean),('persist',marked)]:
            msg=prompt+'\n'+t['question']+'\n'+t['options']+'\nReply with only one option letter.'
            requests.append(dict(id=t['id'],key=key,arm=arm,prompt=msg,hashes=[wide,b]))
        queries.append(dict(id=t['id'],key=key,group=g,relation=rel,point=c,span=z['span'],views=ix,seconds=[times[i] for i in ix],visible=vis,changed=clean!=marked))
    put('trajectory.jsonl',series.values());put('selection.jsonl',queries);put('real.jsonl',requests)
    print(len(series),len(queries),sum(r['changed'] for r in queries))
if __name__=='__main__':build()
