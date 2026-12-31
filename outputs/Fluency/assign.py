"""E39. Deterministic allocation with independently balanced ID, row and mention order."""
from panel import key,sha,read,write,load,table,Path,Counter,DEV,TEST
from itertools import product
EVENTS='JKLMNPQRSTVWYZ'
def perm(vals,*args):
    return sorted(vals,key=lambda v:key(*args,v))
def match(ids,chosen):
    """One-to-one control sheets. Neither target label may be annotated on its donor."""
    options={}
    for k in ids:
        labels={chosen[k][v]for v in 'ab'}
        options[k]=perm([j for j in ids if not labels.intersection(e['label']for e in chosen[j]['events'])],'donor',k)
    used={}
    def take(k,seen):
        for v in options[k]:
            if v in seen:continue
            seen.add(v)
            if v not in used or take(used[v],seen):
                used[v]=k;return True
        return False
    for k in sorted(ids,key=lambda k:len(options[k])):
        assert take(k,set()),(k,len(options[k]))
    return {v:k for k,v in used.items()}
def prepare():
    assert not Path('preflight.json').exists()
    chosen=load('selected.json')
    dev=[k for k in chosen if k[0]=='D']
    test=[k for k in chosen if k[0]=='F']
    donors=match(test,chosen)
    assign=dict(zip(perm(dev,'dev-assign'),list(product([0,1],repeat=3))*2,strict=True))
    for j,cell in enumerate(sorted({chosen[k]['cell']for k in test})):
        group=[k for k in test if chosen[k]['cell']==cell]
        # Orthogonal array of four rows. Across all eight cells balance full triples too.
        choices=[(a,b,a^b^(j%2))for a,b in product([0,1],repeat=2)]
        assert len(group)in(4,36)
        assign.update(zip(perm(group,cell,'assign'),choices*(len(group)//4),strict=True))
    mapping=[];inputs=[]
    for k,r in chosen.items():
        high,first,lead=assign[k]
        ids=sorted(perm(EVENTS,k,'event IDs')[:2]);items=[]
        for idx,v in enumerate('ab'):
            label=r[v];spans=sorted(e['frame_ids']for e in r['events']if e['label']==label)
            items.append(dict(id=ids[idx^high],title=label,spans=spans))
        order=items[first:]+items[:first]
        pair=[items[lead]['id'],items[1-lead]['id']]
        for i,e in enumerate(items):
            spans=e['spans']
            mapping.append(dict(id=k,source=r['source'],cell=r['cell'],event_id=e['id'],name=e['title'],row=(i^first)+1,mention=(i^lead)+1,
                start=spans[0][0],end=spans[-1][1],length=sum(z-a+1 for a,z in spans),count=len(spans),intervals=' '.join(f'{a}-{b}' for a,b in spans)))
        inputs.append(dict(id=k,events=order,pair=pair,donor=donors.get(k)))
    table('events.csv',mapping);write('assignment.json',inputs)
    return inputs
def merge():
    inputs=prepare()
    samples=load('samples.json')
    for r in inputs:
        s=samples[r['id']]
        r.update(frames=s['n'],sheet=s['sheet'],other=samples[r['donor']]['sheet']if r['donor'] else None)
    write('inputs.json',inputs)
    write('dev.json',inputs[:DEV]);write('test.json',inputs[DEV:])
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['prep']:prepare()
    else:merge()
