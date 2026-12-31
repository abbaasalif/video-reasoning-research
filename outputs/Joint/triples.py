"""Exploratory annotation of complete sequence + its two individual events. Added after seeing q0766."""
from score import *
rows=list(csv.DictReader(open('answers.csv',encoding='utf8')))
lookup={x['id']:x for x in rows};out=[]
for i in [164,398,404,598,616,628,649,766,772,814,850,853,910]:
    combo,a,b=[lookup['q%04d'%j] for j in range(i,i+3)]
    assert a['video']==b['video']==combo['video'] and a['screen']=='footage'
    r=dict(video=a['video'],sequence=combo['id'],first=a['id'],second=b['id'])
    for m in models:
        r[m+'_parts']=int(a[m]==a['answer']and b[m]==b['answer'])
        r[m+'_sequence']=int(combo[m]==combo['answer'])
        r[m+'_all']=r[m+'_parts']*r[m+'_sequence']
    out.append(r)
save('triples',out)
for m in models:print(m,[sum(r[m+'_'+k]for r in out)for k in ['parts','sequence','all']], [r['sequence']for r in out if r[m+'_parts']and not r[m+'_all']])
