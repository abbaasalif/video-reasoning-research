"""Bidirectional optical flow, appearance memory, lost state and re-entry. No access to any evaluation intervals."""
from tracking import *
from engine import window
def patch(f,box):
    x,y,w,h=box
    return f[y:y+h,x:x+w]
def hist(f,box):
    p=patch(f,box)
    z=cv.calcHist([p],[0,1],None,[16,8],[0,180,0,256])
    return cv.normalize(z,None,1,0,cv.NORM_L1)
def track(a,c,seed,rad=36):
    box=init(seed)
    if not box:return []
    lo=max(0,c-rad);hi=min(len(a),c+rad+1)
    gs={i:gray(a[i]) for i in range(lo,hi)}
    hsv={i:cv.cvtColor(a[i],cv.COLOR_BGR2HSV) for i in gs}
    h0=hist(hsv[c],box)
    result=[dict(i=c,box=box,state='seed',score=1.)]
    for step,end in [(-1,lo-1),(1,hi)]:
        gallery=[patch(gs[c],box)]
        last=box;missing=0
        for i in range(c+step,end,step):
            g=gs[i];pick=None;score=0.;state='lost'
            if not missing:
                b,_,n,cc=advance(gs[i-step],g,last)
                if b and cv.compareHist(h0,hist(hsv[i],b),cv.HISTCMP_BHATTACHARYYA)<.63:
                    pick=b;state='flow';score=cc
                    if cc>.84 and n>=6 and cv.compareHist(h0,hist(hsv[i],b),cv.HISTCMP_BHATTACHARYYA)<.32:
                        gallery=gallery[:1]+[patch(g,b)]
            if not pick:
                # Expand search after gaps. Do not hallucinate boxes from motion alone.
                x,y,w,h=last;pad=32+missing*18
                x1=max(0,x-pad);y1=max(0,y-pad)
                region=g[y1:y+h+pad,x1:x+w+pad]
                for tmpl in gallery:
                    if tmpl.std()<7:continue
                    res=cv.matchTemplate(region,tmpl,cv.TM_CCOEFF_NORMED)
                    _,peak,_,(u,v)=cv.minMaxLoc(res)
                    if peak<(.67 if missing<4 else .79):continue
                    # Suppress competing spatially distinct peaks.
                    res[max(0,v-h//3):v+h//3+1,max(0,u-w//3):u+w//3+1]=-1
                    if peak-res.max()<.038:continue
                    b=(x1+u,y1+v,w,h)
                    d=cv.compareHist(h0,hist(hsv[i],b),cv.HISTCMP_BHATTACHARYYA)
                    if d<.45 and peak-.32*d>score:
                        pick=b;score=peak-.32*d;state='reentry' if missing else 'template'
            if pick:last=pick;missing=0
            else:missing+=1
            result.append(dict(i=i,box=pick,state=state,score=round(float(score),4)))
    return sorted(result,key=lambda t:t['i'])
def locate(a,c,start=False):
    if start:return [0,0]
    # Estimate contiguous visual extent on each side of the semantic seed.
    # Robust L1 distance after downsampling. Bound extension on static backgrounds.
    small=np.stack([cv.resize(f,(24,14),interpolation=cv.INTER_AREA) for f in a]).astype('float32')
    delta=np.abs(np.diff(small,axis=0)).mean((1,2,3))
    tol=float(np.clip(np.median(delta)*2.1,10,27))
    out=[]
    for sign in [-1,1]:
        j=c
        while abs(j-c)<8 and 0<=j+sign<len(a):
            k=j+sign
            if delta[min(j,k)]>tol or np.abs(small[k]-small[c]).mean()>tol*1.22:break
            j=k
        out.append(j)
    return out
def select(span,rel):
    return window(span[0] if rel=='before' else span[1],rel)
def render(a,ix,tracks):
    out={};states=[]
    for j in ix:
        visible=[(name,z['box']) for name,seq in tracks.items() for z in seq if z['i']==j and z['box']]
        f=a[j].copy()
        for name,(x,y,w,h) in visible:
            color=(25,220,250) if name=='actor' else (250,205,30)
            cv.rectangle(f,(x,y),(x+w-1,y+h-1),color,2)
        out[j]=f;states.append([k for k,b in visible])
    return board(out,ix,17),states
