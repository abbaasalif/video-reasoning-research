from score import *
import shutil
val=lines('validation.jsonl')
for label in ['gap','near','direction']:
    r=next(r for r in val if r['kind']==label)
    print(label,r['prompt'],r['answer'],r['original'],r['tuned'],r['frames'])
    shutil.copy('../../work/reader/'+r['hashes'][0]+'.jpg',label+'.jpg')
dr=[r for r in val if r['kind']=='direction']
for m in models:
    def pick(r,key):return r['frames'][3+'ABC'.index(r[key])]
    print(m,'both',sum(x[m]==x['answer']and y[m]==y['answer'] for x,y in zip(dr[::2],dr[1::2])),'same_frame',sum(pick(x,m)==pick(y,m)for x,y in zip(dr[::2],dr[1::2])))
print('fixed',sum(r['original']!=r['answer']==r['tuned'] for r in val),'lost',sum(r['original']==r['answer']!=r['tuned']for r in val))
print('training sources excluded',set(r['source']for r in load('split.json'))-set(r['source']for r in load('ssl.json')))
print('accuracy in thirds',[(sum(x['correct']for x in g),sum(x['n']for x in g))for g in np.array_split(lines('steps.jsonl'),3)])
