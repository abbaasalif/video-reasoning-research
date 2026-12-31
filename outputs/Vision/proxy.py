"""No training. Compare timestamp retrieval against simple pixel similarity."""
from score import *
import zipfile,io
from PIL import Image
val=lines('validation.jsonl')
archive=Path('train.zip')
if not archive.exists():archive=Path('../../work/visual/train.zip')
with zipfile.ZipFile(archive)as z:
    for r in val:
        img=np.array(Image.open(io.BytesIO(z.read(r['hash']+'.jpg'))).convert('RGB'),dtype='f')
        x=img.reshape(2,128,3,192,3).transpose(0,2,1,3,4).reshape(6,-1)
        ref={'near':x[2],'gap':(x[1]+x[2])/2,'direction':x[2]*1.5-.5*x[1]}[r['task']]
        r['pixels']=int(np.square(x[3:]-ref).mean(1).argmin())
def report(kind):
    v=[r for r in val if r['task']==kind or kind=='all']
    row=dict(task=kind,n=len(v))
    for m in ['pixels','original','tuned']:row[m]=sum(r[m]==r['target']for r in v)
    row['fixed']=sum(r['original']!=r['target']==r['tuned']for r in v)
    row['lost']=sum(r['original']==r['target']!=r['tuned']for r in v)
    for i in [0,1]:
        x=np.array([r['scores'+str(i)] for r in v])/.055
        y=[r['target']for r in v]
        nll=np.log(np.exp(x).sum(1))-x[np.arange(len(x)),y]
        row['loss'+str(i)]=round(float(nll.mean()),5)
    return row
summary=[report(kind)for kind in ['all','gap','near','direction']]
print(*summary,sep='\n')
save('matching',summary)
direction=[r for r in val if r['task']=='direction']
for m in ['pixels','original','tuned']:
    print('reverse pairs',m,sum(a[m]==a['target'] and b[m]==b['target'] for a,b in zip(direction[::2],direction[1::2])))
steps=lines('steps.jsonl')
for ep in [1,2]:
    rows=[r for r in steps if r['epoch']==ep]
    print(ep,sum(r['correct']for r in rows),sum(r['n']for r in rows),np.average([r['loss']for r in rows],weights=[r['n']for r in rows]))
print('alignment',np.mean([r['alignment']for r in val]))
print('examples')
for kind in ['fixed','lost','persist']:
    d=[r for r in val if (r['original']!=r['target']==r['tuned']if kind=='fixed' else r['original']==r['target']!=r['tuned'] if kind=='lost' else r['original']!=r['target']!=r['tuned'])]
    if not d:continue
    r=d[0];print(kind,r['task'],r['source'],r['frames'],r['target'],r['original'],r['tuned'])
    with zipfile.ZipFile(archive)as z:Path(kind+'.jpg').write_bytes(z.read(r['hash']+'.jpg'))
