"""Assign IDs and response keys before predictions. The three permutations are independent of time."""
from panel import *
import itertools
def plan(selected):
    # The six relative orderings of the three roles are equally common in every cell, per code.
    # Block index is separately permuted for each kind of code. This does not force joint independence.
    perms=list(itertools.permutations(range(3)))
    alloc={k:{} for k in selected}
    for cell in sorted({r['cell']for r in selected.values()}):
        group=[k for k,r in selected.items()if r['cell']==cell]
        assert len(group)==36
        for part in ['id','row','letter','mention','tie','internal']:
            order=sorted(group,key=lambda k:key('assignment',part,k))
            for k,perm in zip(order,perms*6,strict=True):alloc[k][part]=perm
    return alloc
def create():
    assert not Path('preflight.json').exists()
    selected=load('selected.json');mapping=plan(selected)
    inputs=[];rows=[]
    for k,r in selected.items():
        d=mapping[k]
        # Neutral one-token labels. X is reserved for an equal value.
        pool='DFGHJKLMNPQRSTVZ'
        ids=sorted(sorted(pool,key=lambda letter:key('labels',k,letter))[:3])
        alpha={'id':ids,'row':'123','letter':'ABC'}
        names='abc'
        content=[]
        for i,m in enumerate(names):
            label=r[m]
            spans=sorted(e['frame_ids'] for e in r['events']if e['label']==label)
            a={name:alpha[name][d[name][i]]for name in alpha}
            content.append(dict(**a,title=label,spans=spans))
            rows.append(dict(id=k,role=m,action=label,event=a['id'],row=a['row'],letter=a['letter'],first=spans[0][0],length=frames(spans),count=len(spans),spans=' '.join(f'{x}-{y}'for x,y in spans)))
        def pair(part,a,b):
            i,j=[d['internal'].index(u)for u in (a,b)]
            return [i,j] if d[part][0]<d[part][1]else[j,i]
        inputs.append(dict(id=k,events=[content[j]for j in d['internal']],frames=r['metadata']['num_frames'],
                           pair=pair('mention',0,1),tie=pair('tie',1,2)))
    table('codes.csv',rows)
    write('allocation.json',inputs)
    print('Assigned',len(inputs),'recordings, unique ID sets',len({tuple(sorted(e['id']for e in x['events']))for x in inputs}))
def merge():
    assert not Path('preflight.json').exists()
    items=load('allocation.json');samples=load('samples.json')
    for r in items:
        s=samples[r['id']]
        assert r['frames']==s['nominal']
        r.update(sheet=s['sheet'],frames=s['n'])
    write('inputs.json',items)
if __name__=='__main__':
    if len(sys.argv)>1:merge()
    else:create()
