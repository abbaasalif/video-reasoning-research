"""Exact-box stress test. A textured target disappears, then may return in the presence of a similar distractor."""
from persistent import *
from metrics import csvout
def overlap(p,g):
    if not p or not g:return 0
    x,y,w,h=p;a,b,c,d=g
    i=max(0,min(x+w,a+c)-max(x,a))*max(0,min(y+h,b+d)-max(y,b))
    return i/(w*h+c*d-i)
def scene(seed,returns):
    rng=np.random.default_rng(787161+seed)
    base=rng.integers(15,65,(180,320,3),np.uint8)
    tex=rng.integers(50,240,(10,12,3),np.uint8)
    target=cv.resize(tex,(48,40),interpolation=cv.INTER_NEAREST)
    cousin=tex.copy()
    if seed%3==0:cousin[:2]=rng.integers(50,240,cousin[:2].shape)
    elif seed%3==1:cousin[:6]=rng.integers(50,240,cousin[:6].shape)
    else:cousin[:]=rng.integers(50,240,cousin.shape)
    decoy=cv.resize(cousin,(48,40),interpolation=cv.INTER_NEAREST)
    frames=[];truth=[]
    gap=seed%5+3;reveal=gap+6
    for i in range(21):
        f=base.copy()
        u=220-i*5;v=103
        if i>=6:f[v:v+40,u:u+48]=decoy
        b=None
        if i<6 or i>=reveal and returns:
            x=38+i*6+(10 if i>=6 else 0);y=42+round(8*np.sin(i/3))
            scale=[1,.94,1.09,.86][(seed//3)%4] if i>=6 else 1.
            w,h=round(48*scale),round(40*scale)
            f[y:y+h,x:x+w]=cv.resize(target,(w,h))
            b=(x,y,w,h)
        frames.append(f);truth.append((b,(u,v,48,40) if i>=6 else None))
    return np.stack(frames),truth,reveal
def bench():
    rows=[]
    for seed in range(60):
        for exists in [False,True]:
            a,y,t=scene(seed,exists)
            b=dict(visible=True,x=62/.32,y=62/.18,width=48/.32,height=40/.18)
            old=run_track({i:gray(f) for i,f in enumerate(a)},0,b,0,20)
            new=track(a,0,b)
            for tag,lookup in [('old',{p['index']:p['box'] for p in old}),('persistent',{p['i']:p['box'] for p in new})]:
                ix=range(t,21)
                hit=[i for i in ix if overlap(lookup.get(i),y[i][0])>=.5]
                bad=[i for i in ix if lookup.get(i) and i not in hit]
                switch=[i for i in ix if overlap(lookup.get(i),y[i][1])>=.5]
                rows.append(dict(seed=seed,returns=int(exists),tracker=tag,similarity=['near','mixed','unrelated'][seed%3],reveal=t,recovered=int(bool(hit)),tracked_frames=len(hit),frames=len(ix),false_tracks=int(bool(bad)),switch=int(bool(switch)),premature=int(any(lookup.get(i) for i in range(6,t)))))
    csvout('occlusion',rows)
    for flag in [0,1]:
        for tag in ['old','persistent']:
            z=[x for x in rows if x['returns']==flag and x['tracker']==tag]
            print(flag,tag,{k:sum(x[k] for x in z) for k in ['recovered','tracked_frames','frames','false_tracks','switch','premature']})
if __name__=='__main__':bench()
