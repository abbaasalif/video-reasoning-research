"""Separate wrong choices, unchanged directions, abstentions and formatting failures."""
from score import *
def load(f):return list(csv.DictReader(Path(f+'.csv').open(encoding='utf-8-sig')))
def run():
    raw=load('decisions')
    idx={(x['model'],x['id'],x['arm']):x for x in raw}
    pairs=load('pairs')
    out=[];results=[]
    for tag in MODELS+['combined']:
        if not any(x['model']==tag for x in raw) and tag!='combined':continue
        def keep(x):return tag=='combined' or tag==x['model']
        base=[x for x in raw if keep(x) and x['source']!='Probes' and x['relation']]
        for a in ('direct','memory','focus','reverse'):
            sel=[x for x in base if x['arm']==a]
            def direct(x):return idx[x['model'],x['id'],'direct']
            lost=[x for x in sel if x['hit']=='0' and direct(x)['hit']=='1']
            gains=[x for x in sel if x['hit']=='1' and direct(x)['hit']=='0']
            sub=Counter(x['result'] for x in sel)
            drop=Counter(x['result'] for x in lost)
            p=Counter(x['result'] for x in pairs if keep(x) and x['arm']==a)
            out.append(dict(model=tag,arm=a,correct=sub['correct'],wrong=sub['wrong'],abstained=sub['abstain'],invalid=sub['invalid'],lost_to_abstention=drop['abstain'],lost_to_wrong=drop['wrong'],lost_to_invalid=drop['invalid'],newly_correct=len(gains),both_right=p['both'],same_choice=p['unchanged'],both_reversed=p['inverted'],pair_invalid=p['invalid']))
        if tag!='combined':
            for x in base:
                if x['hit']=='0':results.append(dict(**x,direct=direct(x)['prediction'],lost=direct(x)['hit']))
    csvout('failure_modes',out);csvout('event_errors',results)
if __name__=='__main__':run()
