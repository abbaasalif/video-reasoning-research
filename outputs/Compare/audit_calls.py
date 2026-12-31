"""Count actual successful model responses, including superseded calls. No estimates of prices."""
from score import *
def counts():
    totals=[]
    for t in tags:
        rows=records(Path('runs',t+'.jsonl'))
        if len(rows)!=132:continue
        repair_rows=[r for r in records(Path('corrected',t+'.jsonl')) if r.get('source')!='first pass']
        standalone=[r for r in records(Path('audit',t+'.jsonl')) if not r.get('reused')]
        retry=records(Path('retries',t+'.jsonl'))
        allrows=rows+repair_rows+standalone+retry
        def tokens(r):
            u=r.get('usage',r)
            return (u.get('input_tokens',u.get('promptTokenCount',0)),u.get('output_tokens',u.get('candidatesTokenCount',0)),u.get('thoughtsTokenCount',0))
        toks=np.array([tokens(r) for r in allrows],int)
        totals.append(dict(model=t,checkpoint=rows[0]['model'],revision=rows[0].get('revision',''),mode=rows[0].get('quant','API'),hardware=rows[0].get('device','hosted'),test_final=48,test_actions=72,dev_actions=12,parser_replay=len(repair_rows),standalone_letter_replay=len(standalone),empty_retry=len(retry),total_outputs=len(allrows),reported_input=toks[:,0].sum(),reported_output_or_candidates=toks[:,1].sum(),gemini_thoughts=toks[:,2].sum()))
    dump('usage',totals)
    print('Calls',sum(r['total_outputs'] for r in totals))
def alternate():
    gold=json.loads(Path('gold.json').read_text())
    rows=[]
    for t in ['claude','gemini','neon']:
        old=records(Path('runs',t+'.jsonl'))
        for name,src in [('first_pass',old),('terminal_replay',records(Path('corrected',t+'.jsonl'))),('standalone_replay',records(Path('audit',t+'.jsonl'))),('output_retry',records(Path('retries',t+'.jsonl')))]:
            if not src:continue
            index={key(r):r for r in old} if name=='output_retry' else {}
            index.update({key(r):r for r in src})
            for a in arms:
                sub=[r for r in index.values() if r['phase']==3 and r['arm']==a]
                assert len(sub)==12
                rows.append(dict(model=t,version=name,arm=a,n=len(sub),invalid=sum(not explicit(r) for r in sub),correct=sum(explicit(r)==gold[r['id']]['answer'] for r in sub)))
    dump('replays',rows)
if __name__=='__main__':counts();alternate()
