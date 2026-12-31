"""Small-sample paired test and sensitivity to bfloat16 ties."""
from score import *
from collections import Counter
keys=load('keys.json')
pred={r['id']:r for r in lines('predictions.jsonl') if r['arm']=='adapter'and r['id']in keys}
changes=Counter()
rows=[]
def tied(k,m):
    x=pred[k][m+'_logits']
    return ''.join(l for l,v in zip('ABC',x)if v==max(x))
for k,r in pred.items():
    y=keys[k]['answer']
    changes[k[:-1]]+=int(r['tuned']==y)-int(r['original']==y)
    for m in models:
        h=tied(k,m)
        if len(h)>1:rows.append(dict(id=k,model=m,top=h,truth=y))
assert len(changes)==64
ways=Counter({0:1})
for delta in changes.values():
    if delta:
        d=Counter()
        for x,n in ways.items():
            d[x+delta]+=n;d[x-delta]+=n
        ways=d
p=sum(n for x,n in ways.items() if abs(x)>=abs(sum(changes.values())))/sum(ways.values())
a=dict(exact_two_sided=p,changed_recordings=sum(v!=0 for v in changes.values()),ties=rows)
for m in models:
    a[m]=dict()
    for side in ['first','last','equal']:
        s=0
        for k in keys:
            h=tied(k,m);y=keys[k]['answer']
            s+=int(h[0]==y) if side=='first' else int(h[-1]==y) if side=='last' else int(y in h)/len(h)
        a[m][side]=s
print(a)
print('timeline',freq(r['original']for r in lines('timelines.jsonl')),freq(r['answer']for r in load('events.json').values()))
for k in ['v57','v60','v00']:print(k,load('records/'+k+'.json')['routes']['adapter']['hashes'])
Path('uncertainty.json').write_text(json.dumps(a,indent=1))
