"""Local bidirectional point tracking with appearance checks and explicit exits."""
from dense import *
def clipbox(rect):
    x,y,w,h=rect;w=min(320,max(14,int(w)));h=min(180,max(14,int(h)))
    return (max(0,min(320-w,int(x))),max(0,min(180-h,int(y))),w,h)
def init(b):
    if not b['visible']:return None
    w,h=b['width']*.32,b['height']*.18
    return clipbox((b['x']*.32-w/2,b['y']*.18-h/2,w,h))
def gray(im):
    return cv.GaussianBlur(cv.cvtColor(im,cv.COLOR_BGR2GRAY),(5,3),1.0)
def advance(a,b,rect):
    x,y,w,h=rect
    roi=a[y:y+h,x:x+w]
    points=cv.goodFeaturesToTrack(roi,60,.012,3,blockSize=5)
    if points is None or len(points)<4:return None,'texture',0,0.
    p=points+np.float32([x,y]);kw=dict(winSize=(17,17),maxLevel=2,criteria=(3,18,.03))
    q,ok,err=cv.calcOpticalFlowPyrLK(a,b,p,None,**kw)
    p2,ok2,_=cv.calcOpticalFlowPyrLK(b,a,q,None,**kw)
    good=(ok.ravel()>0)&(ok2.ravel()>0)&(np.linalg.norm(p-p2,axis=-1).ravel()<1.6)&(err.ravel()<30)
    delta=(q-p).reshape(-1,2)[good]
    if len(delta)<max(3,len(points)*.22):return None,'roundtrip',len(delta),0.
    motion=np.median(delta,axis=0)
    reliable=np.linalg.norm(delta-motion,axis=1)<3.5
    n=int(reliable.sum())
    if n<3 or n<.50*len(delta):return None,'inconsistent',n,0.
    dx,dy=np.median(delta[reliable],axis=0)
    if abs(dx)>60 or abs(dy)>44:return None,'jump',n,0.
    rect=clipbox((round(x+dx),round(y+dy),w,h))
    x,y,w,h=rect
    corr=float(cv.matchTemplate(b[y:y+h,x:x+w],roi,cv.TM_CCOEFF_NORMED)[0,0])
    if not np.isfinite(corr) or corr<.38:return None,'appearance',n,0.
    return rect,'tracked',n,round(corr,4)
def run_track(images,c,b,lo,hi):
    seed=init(b)
    if seed is None:return []
    rows=[dict(index=c,box=seed,state='seed',inliers=None,correlation=None)]
    for s in (-1,1):
        rect=seed
        for i in range(c+s,lo-1 if s<0 else hi+1,s):
            rect,flag,n,ncc=advance(images[i-s],images[i],rect)
            rows.append(dict(index=i,box=rect,state=flag,inliers=n,correlation=ncc))
            if not rect:break
    return sorted(rows,key=lambda x:x['index'])
def crop(boxes):
    if not boxes:return (0,0,320,180)
    x=min(r[0] for r in boxes);y=min(r[1] for r in boxes)
    w=max(r[0]+r[2] for r in boxes)-x;h=max(r[1]+r[3] for r in boxes)-y
    u=min(20,max(10,int(np.ceil(max(w/16,h/9)*1.45))))
    if u>=19:return (0,0,320,180)
    return clipbox((x+w/2-8*u,y+h/2-4.5*u,16*u,9*u))
def window(c,status):
    if status=='absent':return list(range(2,128,8))
    stride=2 if status=='partial' else 1
    start=max(0,min(c-8*stride,127-15*stride))
    if c>start+15*stride:start=c-15*stride
    return list(range(start,start+16*stride,stride))
def enrich(t,f,found,verified,seed):
    data=json.loads(seed['output']);v=json.loads(verified['output'])
    c=seed['indices'][0]
    state='boundary' if t['start'] else v['status']
    idx=window(c,state)
    grayframes={j:gray(f[j]) for j in range(min(idx),max(idx)+1)}
    tracks={w:run_track(grayframes,c,data[w],min(idx),max(idx)) if state!='absent' else [] for w in ('actor','object')}
    boxes={w:{p['index']:p['box'] for p in series if p['box']} for w,series in tracks.items()}
    windows=[];tracked={}
    for j in idx:
        visible=[m[j] for m in boxes.values() if j in m]
        # Never zoom to a lone object after losing an initially present actor.
        if boxes['actor'] and j not in boxes['actor']:visible=[]
        x,y,w,h=crop(visible);windows.append((x,y,w,h))
        tracked[j]=f[j,y:y+h,x:x+w]
    obs=json.loads(found['output'])
    trace=dict(group=t['group'],key=t['key'],reference=t['phrase'],actor=obs['actor'],object=obs['object'],candidate=found['indices'][obs['view']-1],
               center=c,status=state,check=v['evidence'],indices=idx,tracks=tracks,crops=windows,zoomed=sum(w<320 for x,y,w,h in windows))
    return trace,board(f,idx),board(tracked,idx)
