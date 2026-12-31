"""Extend the original questions and partition paired diagnostics."""
from dense import *
import csv
def new_tasks():
    rows=list(csv.DictReader(Path('annotations.psv').read_text('utf8').splitlines(),delimiter='|'))
    assert len(rows)==32
    rr=random.Random(8261)
    tasks=[];labels=[];refs=[]
    for block in (rows[:16],rows[16:]):
        ix=list(range(4))*4;rr.shuffle(ix)
        other=ix.copy()
        while any(a==b for a,b in zip(ix,other)):rr.shuffle(other)
        for j,r in enumerate(block):
            k=r['key'];group='P'+k
            lo,pivot,hi=map(int,r['example_slots'].split())
            assert 1<=lo<pivot<hi<=16
            a,b=ix[j],other[j]
            options=['']*4;options[a]=r['earlier'];options[b]=r['later']
            foils=[r['foil1'],r['foil2']];rr.shuffle(foils)
            options=[v or foils.pop() for v in options]
            opt='\n'.join(letter+'. '+v for letter,v in zip('ABCDE',options+['cannot answer']))
            refs.append(dict(group=group,key=k,context='Locate the specified reference scene and its primary subject.',phrase=r['pivot'],start=False))
            for d,t in [('before',a),('after',b)]:
                id=group+'-'+d
                q=f"Which of the listed views appears {d.upper()} the scene in which {r['pivot']}?"
                tasks.append(dict(id=id,key=k,group=group,question=q,options=opt))
                labels.append(dict(id=id,key=k,source='Video-MME' if k.startswith('M') else 'NExT-QA',relation=d,kind='paired',target='ABCD'[t],origin='authored',suite='balanced' if d=='before' else 'mirror'))
    return tasks,labels,refs
def build():
    tasks,labels,refs=new_tasks()
    orig=records(Path('original.jsonl'))
    truth=records(Path('original_labels.jsonl'))
    assert len({t['key'] for t in tasks+orig})==68
    assert len({x['id'] for x in labels+truth})==104
    put('tasks.jsonl',orig+tasks);put('labels.jsonl',truth+labels);put('paired_refs.jsonl',refs)
if __name__=='__main__':build()
