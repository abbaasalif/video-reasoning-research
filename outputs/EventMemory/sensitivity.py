"""Separate sensitivity run. Compare answer limits on the same 288 Claude prompts."""
from score import *
def run():
    ext=records(Path('extended/claude.jsonl'))
    assert len(ext)==288
    main={(r['id'],r['arm']):r for r in records(Path('runs/claude.jsonl'))}
    idx={(r['id'],r['arm']):r for r in csv.DictReader(Path('decisions.csv').open(encoding='utf-8-sig')) if r['model']=='claude'}
    records2=[];summary=[]
    for r in ext:
        k=r['id'],r['arm'];old=main[k];ref=idx[k]
        assert r['prompt']==old['prompt'] and r['hashes']==old['hashes']
        for n,z in [(128,old),(512,r)]:
            pred=parse(z['output']);hit=int(pred==ref['target'])
            records2.append(dict(id=k[0],arm=k[1],limit=n,subset='probes' if k[0].startswith('P') else 'events',prediction=pred,target=ref['target'],hit=hit,stop=z['stop'],invalid=int(pred not in r['valid'])))
    assert len(set((r['id'],r['arm']) for r in ext))==288
    for group in ('events','probes'):
        for n in (128,512):
            for a in ('direct','memory','focus','reverse'):
                sel=[r for r in records2 if r['limit']==n and r['arm']==a and r['subset']==group]
                pairs=Counter(z['id'].split('-')[0] for z in sel if z['hit'])
                summary.append(dict(subset=group,limit=n,arm=a,n=len(sel),correct=sum(z['hit'] for z in sel),invalid=sum(z['invalid'] for z in sel),cutoff=sum(z['stop']=='max_tokens' for z in sel),both=sum(v==2 for v in pairs.values()) if group=='probes' else ''))
    csvout('sensitivity',summary);csvout('extended/details',records2)
    csvout('extended/usage',[dict(model='claude',**cost('claude',ext))])
if __name__=='__main__':run()
