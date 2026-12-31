"""E38. Assign neutral event labels and two balanced answer maps before inference."""
from panel import read,sha,load,write,key,table,Path,Counter
from itertools import product
from questions import FIELDS,OPS,PROGRAMS
CODES='ABCDEFGH'
EVENTS='JKLMNPQRSTVWYZ'
def perm(vals,*args):
    return sorted(vals,key=lambda v:key(*args,v))
def menus(chosen):
    # Within each stratum each interpretation occupies every position equally.
    # Each block of eight recordings covers all output tokens for each interpretation.
    # Reassign labels by a nonzero cyclic offset in the same list. Do not move meanings.
    parts=dict(quantity=FIELDS,comparison=OPS,program=PROGRAMS)
    out={k:{'A':{},'B':{}}for k in chosen}
    for cell in sorted({r['cell']for r in chosen.values()}):
        group=[k for k,r in chosen.items()if r['cell']==cell]
        assert len(group)==32
        for stage,meanings in parts.items():
            m=len(meanings)
            # Shift the meanings within each group of m. Assign codes using
            # an independently ordered alphabet, shifted across eight videos.
            keys=perm(group,cell,stage,'pool')
            for start in range(0,32,8):
                seed=(cell,stage,start)
                letters=perm(CODES,*seed,'letters')
                rows=perm(meanings,*seed,'order')
                offsets=perm([i for i in range(8)],*seed,'letter_offset')
                distance=perm(range(1,m),*seed,'recode')[0]
                for i,k in enumerate(keys[start:start+8]):
                    original=rows[i%m:]+rows[:i%m]
                    tags={v:letters[(j+offsets[i])%8]for j,v in enumerate(rows)}
                    for form,d in [('A',0),('B',distance)]:
                        code={v:tags[rows[(rows.index(v)+d)%m]]for v in original}
                        out[k][form][stage]=code
    return out
def make():
    assert not Path('preflight.json').exists()
    chosen=load('selected.json')
    menu=menus(chosen)
    assign={}
    for cell in sorted({r['cell']for r in chosen.values()}):
        group=[k for k,r in chosen.items()if r['cell']==cell]
        for k,indices in zip(perm(group,cell,'order'),list(product([0,1],repeat=3))*4,strict=True):
            assign[k]=indices
    inputs=[];mapping=[];keyrows=[]
    for k,r in chosen.items():
        high,first,lead=assign[k]
        ids=sorted(perm(EVENTS,k,'event IDs')[:2])
        items=[]
        for idx,v in enumerate('ab'):
            label=r[v];spans=sorted(e['frame_ids']for e in r['events']if e['label']==label)
            items.append(dict(id=ids[idx^high],title=label,spans=spans))
        order=items[first:]+items[:first]
        pair=[items[lead]['id'],items[1-lead]['id']]
        for i,e in enumerate(items):
            ranges=e['spans']
            mapping.append(dict(id=k,source=r['source'],cell=r['cell'],event_id=e['id'],name=e['title'],row=(i^first)+1,mention=(i^lead)+1,
                start=ranges[0][0],end=ranges[-1][1],length=sum(z-a+1 for a,z in ranges),count=len(ranges),intervals=' '.join(f'{a}-{b}' for a,b in ranges)))
        inputs.append(dict(id=k,events=order,pair=pair,menus=menu[k]))
        for form,parts in menu[k].items():
            for stage,answer in parts.items():
                for n,(meaning,token)in enumerate(answer.items(),1):
                    keyrows.append(dict(id=k,book=form,stage=stage,position=n,meaning=meaning,token=token))
    table('events.csv',mapping)
    table('mappings.csv',keyrows)
    write('assignment.json',inputs)
    return inputs
def merge():
    inputs=make()
    samples=load('samples.json')
    for r in inputs:
        s=samples[r['id']]
        r.update(frames=s['n'],sheet=s['sheet'])
    write('inputs.json',inputs)
if __name__=='__main__':merge()
