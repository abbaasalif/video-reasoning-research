"""Independent motion schedules, two encodings and time-reversed controls."""
import itertools, random, hashlib, json
from pathlib import Path
import cv2 as cv
import numpy as np
P={'R':(38,44,246),'G':(63,222,35),'B':(250,88,37),'Y':(26,222,250)}
def make(r,a,b,i):
    anchor=r.choice([8,9,10,11])
    timeline=sorted(r.sample(range(1,anchor),5))+sorted(r.sample(range(anchor+1,19),5))
    def fill(plan):
        if len(plan)==10:return plan if set(plan)==set(P) else None
        opts=[a] if len(plan)==3 else [b] if len(plan)==6 else r.sample(list(P),4)
        for k in opts:
            if any(y==k and timeline[len(plan)]-timeline[j]<3 for j,y in enumerate(plan)):continue
            result=fill(plan+[k])
            if result:return result
    tokens=fill([])
    events=list(zip(timeline,tokens))
    gate=[80+round(20*np.sin((t+i)*.46)+5*np.cos(t*.57-i)) for t in range(20)]
    yy=[37,66,95,124];r.shuffle(yy);dirs=[r.choice([-1,1]) for _ in yy]
    xx={}
    for j,k in enumerate(P):
        ts=[t for t,c in events if k==c]
        speed=r.randint(12,21)
        xx[k]=[gate[t]+dirs[j]*(-1)**sum(q<t for q in ts)*min(43,speed*min(abs(t-q) for q in ts)) for t in range(20)]
    images=[]
    for t in range(20):
        f=np.full((144,160,3),(31,25,23),np.uint8)
        for y in range(22,144,29):cv.line(f,(0,y),(159,y),(58,52,49))
        cv.line(f,(gate[t],22),(gate[t],143),(190,190,190),3)
        cv.rectangle(f,(4,1),(22,19),(255,255,255) if t in [2,anchor,17] else (58,52,49),-1)
        for j,k in enumerate(P):
            cv.circle(f,(xx[k][t],yy[j]),10,P[k],-1)
        for j in range(2):
            cv.circle(f,((t*(j+3)*7+i*11)%160,10+133*j),5,(150,123,140),-1)
        images.append(f)
    return np.stack(images),events,anchor
def masked(images,i):
    rng=np.random.default_rng(82713+i)
    style=['tiles','vertical','horizontal'][i%3]
    prob=[0.55,0.72,0.72,0.55][i//3]
    h,w={'tiles':(24,20),'vertical':(1,40),'horizontal':(36,1)}[style]
    masks=rng.random((20,h,w))<prob
    out=images.copy()
    out[masks.repeat(144//h,1).repeat(160//w,2)]=0
    # The same narrow patch is always visible, including non-flash frames.
    out[:,:21,9:15]=images[:,:21,9:15]
    return out,style,prob
def verify(x,e,s):
    hits=[]
    for t,f in enumerate(x):
        for k,c in P.items():
            ys,xs=np.where(np.all(f==c,axis=-1))
            if round(xs.mean())==round(np.where(np.all(f==190,axis=-1))[1].mean()):hits.append((t,k))
    assert hits==e
    assert np.where(x[:,:21,:23,0].max(axis=(1,2))==255)[0].tolist()==[2,s,17]
def digest(x):return hashlib.sha256(x.tobytes()).hexdigest()
def avi(p,x):
    out=cv.VideoWriter(str(p),cv.VideoWriter_fourcc(*'FFV1'),2,(160,144))
    for f in x:out.write(f)
    out.release()
    cap=cv.VideoCapture(str(p));back=[]
    while True:
        ok,f=cap.read()
        if not ok:break
        back.append(f)
    cap.release()
    assert np.array_equal(x,np.array(back))
def main():
    r=random.Random(89208)
    pairs=list(itertools.permutations(P,2));r.shuffle(pairs)
    ids=['V%02d'%j for j in range(1,25)];r.shuffle(ids)
    dest=Path('clips');dest.mkdir(exist_ok=True)
    gold=[]
    for i,(a,b) in enumerate(pairs):
        x,e,s=make(r,a,b,i)
        y,sty,prob=masked(x,i)
        for rev in [False,True]:
            uid=ids.pop()
            xx=x[::-1].copy() if rev else x
            yy=y[::-1].copy() if rev else y
            seq=[(19-t,c) for t,c in reversed(e)] if rev else e
            anchor=19-s if rev else s
            verify(xx,seq,anchor)
            target=[c for t,c in seq if t<anchor][-2]+[c for t,c in seq if t>anchor][1]
            assert target==(b+a if rev else a+b)
            np.savez_compressed(dest/(uid+'.npz'),clean=xx,mask=yy)
            for n,z in [('clean',xx),('mask',yy)]:avi(dest/(uid+'_'+n+'.avi'),z)
            gold.append(dict(id=uid,scene=i+1,reverse=rev,pattern=sty,hidden=prob,actual_mask=round(float((yy[...,0]==0).mean()),5),target=target,anchor=anchor,events=seq,clean=digest(xx),mask=digest(yy)))
    Path('keys.jsonl').write_text(''.join(json.dumps(g)+'\n' for g in gold))
    print('Verified',len(gold),'items')
if __name__=='__main__':main()

