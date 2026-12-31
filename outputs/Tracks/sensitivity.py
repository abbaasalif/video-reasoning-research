from score import *
changes=load('corrections.json')
d=lines('predictions.jsonl')
first={r['j']:r for r in lines('initial_predictions.jsonl')}
ans=load('answers.json')
report=[]
for scope in ['corrected','initial','unaffected']:
    rows=[first.get(x['j'],x) if scope=='initial'else x for x in d if ans[x['j']]['task']=='direction'and (scope!='unaffected'or x['id']not in changes)]
    for k in arms:
        ok=[r[k]==ans[r['j']]['truth']for r in rows]
        report.append(dict(scope=scope,model=k,n=len(rows),correct=sum(ok),both=sum(a and b for a,b in zip(ok[::2],ok[1::2]))))
save('sensitivity',report)
print(Path('sensitivity.csv').read_text())
