from score import *
import re
ks=load('keys.json');sc=load('screen.json')
items=lines('predictions.jsonl') if Path('predictions.jsonl').exists()else lines('interim.log')
def result(r,m):return ks[r['id']]['options'][ord(r[m])-65]
def line(r):
    k=ks[r['id']]
    return [r['id'],r['video'],k['dim'],r['question'].splitlines()[0],k['options'][ord(k['answer'])-65],result(r,'original'),result(r,'joint'),result(r,'static')]
main=[r for r in items if sc[r['video']]=='footage' and ks[r['id']]['kind']=='published']
print('published',len(main),[sum(r[m]==ks[r['id']]['answer']for r in main)for m in models])
for r in main:
    k=ks[r['id']]
    if (r['original']==k['answer'])!=(r['joint']==k['answer'])or(k['dim']=='order'and re.search(r'\b(before|after)\b',r['question'].splitlines()[0],re.I)):print(*line(r),sep=' | ')
if len(items)==1526:
    print('Reversal cases')
    pp=[r for r in items if sc[r['video']]=='footage' and ks[r['id']]['kind']=='paired']
    seen=set()
    for a,b in zip(pp[::2],pp[1::2]):
        y=ks[a['id']]['answer']+ks[b['id']]['answer']
        z=[a[m]+b[m] for m in models]
        if (z[0]==y)!=(z[1]==y) or (z[1][0]==z[1][1] and a['video'] not in seen and len(seen)<6):
            print(a['id'],a['video'],a['question'].replace('\n',' / '),y,*z)
            seen.add(a['video'])
