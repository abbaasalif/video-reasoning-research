"""Measure errors in mirrored questions without inferring hidden reasoning."""
from review import *
def table(name):
    with open(name+'.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def analyze():
    lookup={x['id']:x for x in load('tasks')}
    rows=table('decisions')+[dict(x,model='qwen4') for x in table('routed_decisions') if x['run']=='rerun' and '_then_' in x['arm']]
    pairs=[];summary=[];sources=[]
    for tag,arm in sorted(set((x['model'],x['arm']) for x in rows)):
        group=[dict(x,hit=int(x['hit'])) for x in rows if (x['model'],x['arm'])==(tag,arm)]
        for name,items in subsets(group).items():
            for src in ['NExT-QA','Video-MME']:
                pick=[x for x in items if x['source']==src]
                if not pick or arm=='phrase' and name!='original':continue
                sources.append(dict(model=tag,arm=arm,subset=name,source=src,**summarize(pick)))
        if arm=='phrase':continue
        direction={(x['key'],x['relation']):x for x in group if x['origin']=='authored'}
        assert len(direction)==64
        for (key,rel),b in direction.items():
            if rel!='before':continue
            a=direction[key,'after']
            assert lookup[a['id']]['options']==lookup[b['id']]['options']
            assert a['target']!=b['target']
            tries=sum(x['result'] in ('correct','wrong') for x in [a,b])
            same=b['pred']==a['pred']
            opposite=int(b['pred']==a['target'])+int(a['pred']==b['target'])
            both=a['hit']*b['hit']
            result='both correct' if both else 'neither attempted' if tries==0 else 'one attempted' if tries==1 else 'repeated option' if same else 'swapped' if opposite==2 else 'other error'
            pairs.append(dict(model=tag,arm=arm,source=b['source'],key=key,before_id=b['id'],after_id=a['id'],before=b['pred'],after=a['pred'],expected_before=b['target'],expected_after=a['target'],opposite_errors=opposite,category=result))
        z=[x for x in pairs if (x['model'],x['arm'])==(tag,arm)]
        assert len(z)==32
        ct=Counter(x['category'] for x in z)
        summary.append(dict(model=tag,arm=arm,solved=ct['both correct'],neither=ct['neither attempted'],one=ct['one attempted'],repeated=ct['repeated option'],swapped=ct['swapped'],other=ct['other error'],opposite_errors=sum(x['opposite_errors'] for x in z)))
    csvout('failure_cases',pairs);csvout('failures',summary);csvout('by_source',sources)
if __name__=='__main__':analyze()
