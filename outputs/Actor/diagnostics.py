"""Diagnostic summaries, including example-based localization proxies."""
from score import *
def readcsv(f):return list(csv.DictReader(Path(f+'.csv').open(encoding='utf-8-sig')))
rows=readcsv('decisions')
ixrows={(r['model'],r['id'],r['arm']):r for r in rows}
slots={x['key']:list(map(int,x['example_slots'].split())) for x in csv.DictReader(Path('annotations.psv').read_text('utf-8-sig').splitlines(),delimiter='|')}
loc=[]
for k,(lo,pivot,hi) in slots.items():
    t=tracks['P'+k]
    pos=8*(pivot-.5)
    def dist(j):return abs(j+.5-pos)/8
    loc.append(dict(key=k,earlier=lo,reference=pivot,later=hi,candidate=t['candidate'],verified=t['center'],offset_slots=dist(t['center']),initial_offset=dist(t['candidate']),near=int(dist(t['center'])<=1),covers_reference=int(any(dist(j)<=.5 for j in t['indices'])),other_example=int(any(abs(j+.5-(e-.5)*8)<=4 for j in t['indices'] for e in [lo,hi]))))
csvout('localization',loc)
cases=[]
for r in rows:
    if r['arm']!='tracked':continue
    i=r['id'];tag=r['model']
    alt=lambda a:ixrows.get((tag,i,a),{})
    def change(a):
        q=alt(a)
        return ('gain' if r['hit']=='1' else 'loss') if q and q['hit']!=r['hit'] else ('stable' if q else '')
    cases.append(dict(model=tag,id=i,source=r['source'],origin=r['origin'],direction=r['relation'],group=r['group'],key=r['key'],target=r['target'],global32=alt('global32')['pred'],phrase=alt('phrase').get('pred',''),actor=alt('actor')['pred'],tracked=r['pred'],vs_wide=change('global32'),vs_actor=change('actor'),zoomed=r['zoomed'],question=tasks[i]['question'],options=tasks[i]['options']))
csvout('cases',cases)
fail=[]
for tag in sorted({r['model'] for r in rows}):
    for arm in ['global32','actor','tracked','native']:
        p=[r for r in readcsv('pairs') if r['model']==tag and r['arm']==arm]
        if not p:continue
        a=[x for x in rows if x['origin']=='authored' and x['model']==tag and x['arm']==arm]
        def num(rel):return sum(int(x['hit']) for x in a if x['relation']==rel)
        opp=sum(x['pred']==truth[x['group']+('-before' if x['relation']=='after' else '-after')]['target'] for x in a)
        fail.append(dict(model=tag,arm=arm,before=num('before'),after=num('after'),both=sum(int(x['both']) for x in p),same=sum(int(x['same']) for x in p),reversed=sum(int(x['reversed']) for x in p),opposite_choice=opp,foil=sum(x['result']=='miss' for x in a)-opp,abstain=sum(x['result']=='abstain' for x in a),invalid=sum(x['result']=='invalid' for x in a)))
csvout('direction',fail)
comparisons=[]
for before,after in [('gpt','astra'),('claude','sonnet'),('gemini','neon'),('qwen3','qwen35'),('qwen35','qwen4')]:
    if not all(any(x['model']==k for x in rows) for k in [before,after]):continue
    for arm in ['global32','actor','tracked']:
        a=[dict(x,model='compare',hit=int(x['hit']),arm=x['model']) for x in rows if x['model'] in (before,after) and x['arm']==arm]
        for sub,arr in subsets(a).items():
            if sub in ('original','balanced','pairs'):comparisons.append(contrast(arr,before,after,sub,arm))
csvout('versions',comparisons)
print('localization',sum(t['near'] for t in loc),sum(t['covers_reference'] for t in loc),'target',sum(t['other_example'] for t in loc))
print('M034',[(x['model'],x['global32'],x['phrase'],x['actor'],x['tracked']) for x in cases if x['key']=='M034'])
