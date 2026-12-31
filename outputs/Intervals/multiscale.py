"""Secondary tracking experiment after observing false matches. Never consumes answer choices or annotations."""
from persistent import *
def recover(grey,seed):
    h,w=seed.shape
    if seed.std()<7:return None
    # Evaluate a scale pyramid and require strong support from the original crop.
    top=(.90,None)
    for factor in [.85,.925,1,1.075,1.15]:
        tw,th=round(w*factor),round(h*factor)
        if th>grey.shape[0] or tw>grey.shape[1]:continue
        temp=cv.resize(seed,(tw,th))
        response=cv.matchTemplate(grey,temp,cv.TM_CCOEFF_NORMED)
        _,score,_,(u,v)=cv.minMaxLoc(response)
        if score<=top[0]:continue
        response[max(0,v-th//3):v+th//3+1,max(0,u-tw//3):u+tw//3+1]=-1
        if score-response.max()>=.06:top=(score,(u,v,tw,th))
    return top[1]
def confirmed(a,c,seed,rad=36):
    # Reacquire from a scale pyramid only after optical flow is lost.
    start=init(seed)
    if not start:return {}
    anchor=patch(gray(a[c]),start)
    out={c:start}
    for step in [-1,1]:
        box=start
        for j in range(1,rad+1):
            i=c+j*step
            if i<0 or i>=len(a):break
            cur=gray(a[i])
            if box:box=advance(gray(a[i-step]),cur,box)[0]
            if not box:box=recover(cur,anchor)
            if box:out[i]=box
    return out
if __name__=='__main__':
    from occlusion import scene,overlap
    from metrics import csvout
    rows=[]
    for n in range(60,120):
        for flag in [False,True]:
            a,y,t=scene(n,flag)
            b=dict(visible=True,x=62/.32,y=62/.18,width=48/.32,height=40/.18)
            for name,tr in [('persistent',{x['i']:x['box'] for x in track(a,0,b)}),('multiscale',confirmed(a,0,b))]:
                hit=[i for i in range(t,21) if overlap(tr.get(i),y[i][0])>=.5]
                bad=[i for i in range(t,21) if tr.get(i) and i not in hit]
                rows.append(dict(seed=n,method=name,returns=int(flag),recovered=int(bool(hit)),false_track=int(bool(bad)),frames_tracked=len(hit),total=21-t))
    csvout('occlusion_holdout',rows)
    for name in ['persistent','multiscale']:
        print(name,sum(x['recovered'] for x in rows if x['method']==name),sum(x['false_track'] for x in rows if x['method']==name and not x['returns']))
