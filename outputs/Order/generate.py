"""Independent motion schedules, two encodings and time-reversed controls."""
import itertools, random, hashlib, json
from pathlib import Path
import cv2 as cv
import numpy as np
P={'R':(38,44,246),'G':(63,222,35),'B':(250,88,37),'Y':(26,222,250)}
def make(r,a,b,i):
    anchor=r.choice([8,9,10,11])
    pre,post=[anchor-r.choice([1,2,3]),anchor+r.choice([1,2,3])]
    # Two more gate hits on each side. The same colors can return.
    left=sorted(r.sample(range(1,pre),2))
    right=sorted(r.sample(range(post+1,19),2))
    extras=[k for k in P if k not in [a,b]];r.shuffle(extras)
    schedule=left+[pre,post]+right
    allowed=[]
    for outer in itertools.permutations(extras+r.sample(list(P),2)):
        plan=list(outer[:2])+[a,b]+list(outer[2:])
        if all(schedule[v]-schedule[u]>=5 for u,v in itertools.combinations(range(6),2) if plan[u]==plan[v]):allowed.append(plan)
    tokens=r.choice(allowed) if allowed else [b,extras[0],a,b,extras[1],a]
    events=list(zip(left+[pre,post]+right,tokens))
    yy=[37,66,95,124];r.shuffle(yy);dirs=[r.choice([-1,1]) for _ in yy]
    xx={}
    for j,k in enumerate(P):
        ts=[t for t,c in events if k==c]
        speed=r.randint(10,16)
        xx[k]=[80+dirs[j]*(-1)**sum(q<t for q in ts)*min(62,speed*min(abs(t-q) for q in ts)) for t in range(20)]
    images=[]
    for t in range(20):
        f=np.full((144,160,3),(31,25,23),np.uint8)
        for y in range(22,144,29):cv.line(f,(0,y),(159,y),(58,52,49))
        cv.line(f,(80,22),(80,143),(191,170,152),2)
        cv.rectangle(f,(4,1),(22,19),(255,255,255) if t==anchor else (58,52,49),-1)
        for j,k in enumerate(P):
            cv.circle(f,(xx[k][t],yy[j]),10,P[k],-1)
        for j in range(2):
            cv.circle(f,((t*(j+3)*7+i*11)%160,10+133*j),5,(150,123,140),-1)
        images.append(f)
    return np.stack(images),events,anchor
def masked(images,i):
    rng=np.random.default_rng(7300+i)
    style=['tiles','vertical','horizontal'][i%3]
    prob=[0.40,0.60,0.60,0.40][i//3]
    h,w={'tiles':(24,20),'vertical':(1,40),'horizontal':(36,1)}[style]
    masks=rng.random((20,h,w))<prob
    out=images.copy()
    out[masks.repeat(144//h,1).repeat(160//w,2)]=0
    return out,style,prob
def verify(x,e,s):
    hits=[]
    for t,f in enumerate(x):
        for k,c in P.items():
            ys,xs=np.where(np.all(f==c,axis=-1))
            if round(xs.mean())==80:hits.append((t,k))
    assert hits==e
    assert np.where(x[:,:21,:23,0].max(axis=(1,2))==255)[0].tolist()==[s]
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
    r=random.Random(71232)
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
            target=[c for t,c in seq if t<anchor][-1]+[c for t,c in seq if t>anchor][0]
            assert target==(b+a if rev else a+b)
            np.savez_compressed(dest/(uid+'.npz'),clean=xx,mask=yy)
            for n,z in [('clean',xx),('mask',yy)]:avi(dest/(uid+'_'+n+'.avi'),z)
            gold.append(dict(id=uid,scene=i+1,reverse=rev,pattern=sty,hidden=prob,actual_mask=round(float((yy[...,0]==0).mean()),5),target=target,anchor=anchor,events=seq,clean=digest(xx),mask=digest(yy)))
    Path('keys.jsonl').write_text(''.join(json.dumps(g)+'\n' for g in gold))
    print('Verified',len(gold),'items')
if __name__=='__main__':main()
