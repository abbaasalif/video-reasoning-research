from score import *
rows=list(csv.DictReader(open('decisions.csv',encoding='utf-8-sig')))
ixrows={(r['model'],r['id'],r['arm']):r for r in rows}
res=[];summary=[]
for tag in MODELS[:6]:
    rr=load('repeat/'+tag)
    ids={x['id'] for x in rows if x['model']==tag and x['arm']=='global32' and x['result']=='abstain'}
    assert ids=={x['id'] for x in rr} and len(ids)==len(rr)
    for x in rr:
        i=x['id']
        assert all(x[k]==v for k,v in req[i,'global32'].items())
        out=dec(tag,x,False)
        res.append(dict(out,arm='repeat'))
        for a in ['actor','tracked']:
            y=ixrows[tag,i,a];res.append(dict(y,hit=int(y['hit'])))
csvout('retry_control',res)
for sub,arr in subsets(res).items():
    if sub not in ('original','pairs','all'):continue
    for a in ['actor','tracked']:
        d=contrast(arr,'repeat',a,sub,'hosted')
        summary.append(dict(**d,repeat=sum(x['hit'] for x in arr if x['arm']=='repeat'),correct=sum(x['hit'] for x in arr if x['arm']==a),invalid=sum(x['result']=='invalid' for x in arr if x['arm']=='repeat')))
csvout('retry_effects',summary)
