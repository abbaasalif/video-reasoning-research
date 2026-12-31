"""Descriptive robustness checks for repeated prompts and a duplicated distractor."""
from score import *
keys=load('keys.json');pred={r['id']:r for r in lines('predictions.jsonl') if r['arm']=='adapter'}
foil={r['id']:r for r in lines('other_video.jsonl')}
rows=[]
labels={'All':list(keys),
   'Distinct options':[k for k,r in keys.items()if len(set(r['original']['options']))==3],
   'Camera motion prompt':[k for k,r in keys.items()if r['original']['question']=='Is the camera moving or static?'],
   'Excluding camera motion prompt':[k for k,r in keys.items()if r['original']['question']!='Is the camera moving or static?'],
   'Sequencing':[k for k,r in keys.items()if 'sequencing' in r['original']['tag']]}
assert set(keys)-set(labels['Distinct options'])=={'v59x'}
for subset,ids in labels.items():
    row=dict(subset=subset,n=len(ids))
    for m in models:
        correct=[pred[k][m]==keys[k]['answer']for k in ids]
        wrong_video=[foil[k][m]==keys[k]['answer']for k in ids]
        row[m]=sum(correct)
        row[m+'_wrong_video']=sum(wrong_video)
        row[m+'_changed_video']=sum(pred[k][m]!=foil[k][m]for k in ids)
    rows.append(row)
save('sensitivity',rows)
print(Path('sensitivity.csv').read_text())
