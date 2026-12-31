from score import *
from gap import locate_visual
import hashlib,zipfile
jobs={(x['id'],x['arm']):x for x in data('requests')+data('extra')}
assert len(jobs)==696
assert all(set(x)=={'id','arm','key','hashes','prompt'} for x in jobs.values())
all_media=set()
def verify(folder,hashes):
    for h in hashes:
        if (folder,h) in all_media:continue
        assert hashlib.sha256(Path(folder,h+'.jpg').read_bytes()).hexdigest()==h
        all_media.add((folder,h))
for r in jobs.values():verify('cache',r['hashes'])
for r in data('blind')+data('audit_jobs'):verify('annotation_media',r['hashes'])
for tag in ['claude','sonnet']:
    assert len(data('annotations/'+tag))==71 and len(data('annotations/box_'+tag))==67
    for r in data('annotations/'+tag):
        assert 'target' not in r and 'options' not in r
assert len(data('intervals'))==72
assert len(read('reentry_audit'))==67
for r in data('selection'):
    v=r['views']
    assert len(v)==16 and sorted(v)==v
    assert all(i<r['span'][0] if r['relation']=='before' else i>r['span'][1] for i in v)
    a,b=[jobs[r['id'],name] for name in ['extent','persist']]
    assert a['prompt']==b['prompt'] and a['hashes'][0]==b['hashes'][0]
    assert (a['hashes']!=b['hashes'])==r['changed']
cases=data('gap_keys')
assert len(cases)==64
for key,z in split(cases,'key').items():
    assert len(z)==2 and {v['relation'] for v in z}=={'before','after'}
    assert sum(x['target']=='E' for x in z)==1
    for x in z:
        uid=x['id'];orig=x['order'];alt=x['alternative_order']
        assert sorted(orig)==sorted(alt) and len(set(orig))==8
        assert {i for i in range(8) if orig[i]!=alt[i]}==set(x['hidden'])
        slot=x['ref']+(-1 if x['relation']=='before' else 1)
        answers={'ABCD'[x['options'].index(order[slot])] for order in [orig,alt]}
        assert (answers=={x['target']} if x['target']!='E' else len(answers)==2)
        a,b=[jobs[uid,name] for name in ['gap','assisted']]
        assert a['hashes']==b['hashes']==jobs[z[0]['id'],'gap']['hashes']
        images=[Path('cache',h+'.jpg').read_bytes() for h in a['hashes']]
        v=locate_visual(*images,x['relation'])
        assert v['match']==x['target'] and v['anchor']==x['ref']+1
for dataset in ['NExT-QA','Video-MME']:
    for rel in ['before','after']:
        c=Counter(x['target'] for x in cases if x['source']==dataset and x['relation']==rel)
        assert c==Counter(A=2,B=2,C=2,D=2,E=8),c
tags=[x['tag'] for x in read('coverage') if int(x['completed'])==592]
for t in tags:
    r=data('runs/'+t)+data('followup/'+t)
    assert len(r)==696==len(set((x['id'],x['arm']) for x in r))
    for x in r:assert all(x[k]==v for k,v in jobs[x['id'],x['arm']].items())
for file,n in [('decisions',104),('gap_decisions',64),('motion_decisions',48),('search_decisions',104)]:
    r=read(file)
    assert len(r)==len(tags)*n
    assert all(len(z)==n for z in split(r,'tag').values())
for filename in ['Intervals-input.zip','Search-answer.zip','Semantic-input.zip']:
    path=Path('..',filename)
    if not path.exists():continue
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        for name in z.namelist():
            assert not any(x in name for x in ('labels','keys','outputs','audited','predictions','trajectory','seeds','annotations','intervals.jsonl'))
            if name.endswith('.jpg') and '/' in name:
                assert hashlib.sha256(z.read(name)).hexdigest()==Path(name).stem
print('PASS',len(tags),'answer models,',len(tags)*696,'fresh answer calls,',len(all_media),'image files, 64 visibility cases, 142 timing and 134 identity annotations')
