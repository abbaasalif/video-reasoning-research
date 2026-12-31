"""Audit near copies independently of protocol and answers. No effect on sampling."""
import numpy as np,cv2 as cv
import json,hashlib
from pathlib import Path
cv.setNumThreads(1)
def fingerprint(p):
    c=cv.VideoCapture(str(p))
    n=int(c.get(7));arr=[]
    if n>0:
        for t in [.08,.29,.5,.71,.92]:
            c.set(cv.CAP_PROP_POS_FRAMES,round((n-1)*t))
            ok,im=c.read()
            if not ok:break
            gray=cv.cvtColor(cv.resize(im,(64,36),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
            arr.append(cv.dct(gray.astype('f'))[:9,:12].reshape(-1)[1:])
    c.release()
    if len(arr)==5:
        x=np.stack(arr)
        return x>np.median(x,axis=1,keepdims=True)
if __name__=='__main__':
    old=json.loads(Path('boundary.json').read_bytes())['earlier']
    thumb={};missing=[]
    for name,h in old.items():
        if h in thumb:continue
        p=Path(name)
        f=fingerprint(p)
        if f is None:missing.append(name);continue
        thumb[h]=(name,f)
    new={p.stem:fingerprint(p) for p in sorted(Path('videos').glob('*.mp4'))}
    near={}
    for k,x in new.items():
        previous={v:float(np.mean(x!=z)) for v,z in thumb.values()}
        current={v:float(np.mean(x!=z)) for v,z in new.items()if v!=k}
        nearest=lambda d:min(d.items(),key=lambda i:i[1])
        near[k]={'prior':nearest(previous),'panel':nearest(current)}
    data=dict(unique=len(set(old.values())),tested=len(thumb),missing=missing,nearest=near)
    Path('overlap.json').write_text(json.dumps(data,indent=1))
    print(len(thumb),len(missing),*[min(v[t][1]for v in near.values())for t in ['prior','panel']])
