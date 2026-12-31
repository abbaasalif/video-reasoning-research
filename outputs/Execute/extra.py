"""Secondary validation on new motion schedules. No endpoint calls."""
from tracker import detect
import legacy_motion as prior
from motion import make,masked,P
from engine import gate
import itertools,random,numpy as np
from trial import *
from metrics import csvout
import cv2 as cv
cv.setNumThreads(1)
def profile(x,moving):
    answer,t,ev=detect(x,moving)
    return dict(enhanced=answer,reference=t,events=json.dumps(ev))
def generate():
    r=random.Random(751147)
    pairs=list(itertools.permutations(P,2))
    out=[]
    for cycle in range(10):
        r.shuffle(pairs)
        for i,(a,b) in enumerate(pairs):
            j=cycle*12+i
            images,_,_=make(r,a,b,j+57)
            # Independent masks, same mask size and occlusion distribution as the development test.
            rng=np.random.default_rng(9103471+j)
            style=['tiles','vertical','horizontal'][i%3]
            prob=[.55,.72,.72,.55][i//3]
            h,w={'tiles':(24,20),'vertical':(1,40),'horizontal':(36,1)}[style]
            mask=(rng.random((20,h,w))<prob).repeat(144//h,1).repeat(160//w,2)
            mask[:,:21,9:15]=False
            images[mask]=0
            for rev in (False,True):
                x=images[::-1].copy() if rev else images
                memo=prior.track(x,prior.restore(x))
                res=profile(x,True)
                out.append(dict(scene=j,style=style,hidden=prob,reverse=rev,baseline=gate(memo,True),**res,target=b+a if rev else a+b))
    return out
if __name__=='__main__':
    if Path('../Order/Challenge/clips').exists():
        dev=[]
        for s in records(Path('synthetic.jsonl')):
            moving=s['tier']=='moving'
            p=Path('../Order/Challenge' if moving else '../Order','clips',s['uid']+'.npz')
            with np.load(p,allow_pickle=False) as z:dev.append(dict(id=s['id'],**profile(z['mask'],moving)))
        csvout('interpolation',dev)
    out=generate()
    csvout('additional',out)
    for k in ('baseline','enhanced'):
        print(k,sum(r[k]==r['target'] for r in out),sum(x[k]==x['target'] and y[k]==y['target'] for x,y in zip(out[::2],out[1::2])))
