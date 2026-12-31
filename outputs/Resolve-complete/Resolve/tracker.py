"""Object-like region proposals, camera stabilization and a timestamped identity journal."""
from association import *
from scipy.optimize import linear_sum_assignment
def iou(a,b):
    a=np.asarray(a);b=np.asarray(b)
    lo=np.maximum(a[...,:2]-a[...,2:]/2,b[...,:2]-b[...,2:]/2)
    hi=np.minimum(a[...,:2]+a[...,2:]/2,b[...,:2]+b[...,2:]/2)
    common=np.maximum(0,hi-lo).prod(-1)
    return common/np.maximum(1,a[...,2:].prod(-1)+b[...,2:].prod(-1)-common)
def proposals(im,old,m):
    # No labels, prompts or scene-specific colors. Regions can merge or represent parts.
    g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
    edge=cv.Canny(cv.GaussianBlur(g,(3,3),0),45,105)
    delta=np.zeros_like(g) if old is None else cv.absdiff(g,cv.warpAffine(old,m,(192,128),borderMode=cv.BORDER_REPLICATE))
    delta=cv.blur(delta,(5,5));moving=np.uint8(delta>max(16,2*np.median(delta)+6))*255
    areas=[]
    for a,t in [(moving,1),(edge,.45)]:
        z=cv.morphologyEx(a,cv.MORPH_CLOSE,np.ones((5,5),np.uint8))
        contours,_=cv.findContours(z,cv.RETR_LIST,cv.CHAIN_APPROX_SIMPLE)
        for c in contours:
            x,y,w,h=cv.boundingRect(c)
            if min(w,h)<6 or max(w,h)>135 or not 80<=w*h<=9200 or max(w/h,h/w)>5:continue
            score=(t+.02*delta[y:y+h,x:x+w].mean())*(min(w*h,1100)/1100)**.25
            areas.append((score,[x+w/2,y+h/2,w,h]))
    picked=[]
    for val,b in sorted(areas,reverse=True)[:60]:
        if picked and iou(b,picked).max()>.45:continue
        picked.append(b)
        if len(picked)>=20:break
    return np.array(picked,'f').reshape(-1,4)
def register(frames):
    old=None;stream=[]
    for x in frames:
        g=cv.cvtColor(x,cv.COLOR_BGR2GRAY)
        m=camera(old,g) if old is not None else np.eye(2,3,dtype='f')
        boxes=proposals(x,old,m);desc=appearance(x,boxes)
        stream.append((boxes,desc,m))
        old=g
    return stream
class Journal:
    def __init__(self,net,mode='persistent'):
        self.net=net;self.mode=mode;self.states=[];self.tracks=[];self.events=[]
    def update(self,i,frame,t,obs):
        boxes,desc,m=obs
        if self.mode=='uncorrected':m=np.eye(2,3,dtype='f')
        stamp=i*.12 if self.mode=='clockless' else t
        active=[]
        for s in self.states:
            gap=stamp-s['last']
            if gap>8. or (self.mode=='reset' and s['step']!=i-1):continue
            s['p']=transform(s['p'],m);s['v']=m[:,:2]@s['v']
            if len(self.tracks[s['id']])==1 and gap>.6:continue
            active.append(s)
        self.states=active
        used=set();events=[];change=[]
        if active and len(boxes):
            def field(key):return np.asarray([s[key]for s in active],'f')
            gap=stamp-field('last');age=field('last')-field('start')
            if self.mode=='reset':age=age*0
            p=field('p');v=field('v')
            proto=field('prototype') if self.mode!='reset' else field('d')
            feats=pair_features(p[:,None],v[:,None],boxes[None,:,:2],field('d')[:,None],proto[:,None],desc[None],gap[:,None],age[:,None])
            logits=self.net(feats)
            ratio=np.abs(np.log(boxes[None,:,2:]/np.maximum(1,field('size')[:,None]))).mean(-1)
            dist=np.linalg.norm(p[:,None]-boxes[None,:,:2],axis=-1)
            penalty=.95*ratio+.33*np.log1p(gap[:,None])+dist/(24+40*gap[:,None])
            merit=logits-penalty
            merit[(dist>25+85*gap[:,None])|(ratio>1.25)]=-1000
            # Explicit null assignments allow an old identity to stay dormant.
            ix,jx=linear_sum_assignment(-np.c_[merit,np.full((len(active),len(active)),-2.)])
            for a,j in zip(ix,jx):
                if j>=len(boxes)or merit[a,j]<=-2:continue
                used.add(j);s=active[a];b=boxes[j];d=desc[j]
                missing=i-s['step']-1
                innovation=np.linalg.norm(b[:2]-s['p']-s['v']*min(float(gap[a]),.5))
                delta=np.abs(s['d']-d).mean()
                change.append(float(min(2,innovation/16)+2*delta))
                if missing:
                    events.append(dict(id=s['id'],at=int(frame),previous=self.tracks[s['id']][-1][0],seconds=round(float(t),5),gap=round(float(t-self.tracks[s['id']][-1][1]),4),skipped=missing,score=round(float(merit[a,j]),4)))
                dt=max(gap[a],.001)
                velocity=(b[:2]-s['p'])/dt
                mix=1-np.exp(-dt/.22)
                s['v']=((1-mix)*s['v']+mix*velocity).clip(-180,180) if self.mode!='reset' else np.zeros(2,'f')
                s['prototype']=.84*s['prototype']+.16*d if self.mode!='reset' else d
                s.update(p=b[:2].copy(),d=d,size=b[2:],last=stamp,step=i)
                self.append(s['id'],frame,t,b)
        births=len(boxes)-len(used)
        for j,b in enumerate(boxes):
            if j in used:continue
            idx=len(self.tracks);self.tracks.append([])
            active.append(dict(id=idx,p=b[:2].copy(),size=b[2:],v=np.zeros(2,'f'),prototype=desc[j],d=desc[j],start=stamp,last=stamp,step=i))
            self.append(idx,frame,t,b)
        self.events.extend(events)
        # The duration of a confirmed observation sequence is measured in seconds.
        persistence=sum(min(1.,stamp-s['start']) for s in active if s['step']==i and self.mode!='reset')
        salience=np.mean(sorted(change)[-4:]) if change else 0.
        return [float(salience),births/max(len(boxes),3),sum(np.log1p(e['gap'])for e in events),persistence/max(3,len(boxes))]
    def append(self,idx,frame,t,b):
        self.tracks[idx].append([int(frame),round(float(t),5),*[round(float(x),3)for x in b]])
def follow(stream,ids,times,net,mode):
    tracker=Journal(net,mode)
    scores=np.array([tracker.update(i,int(f),float(t),v) for i,(f,t,v)in enumerate(zip(ids,times,stream))])
    return tracker,scores
def priority(signal,ids,times,journal,mode):
    def norm(v):
        lo,hi=np.percentile(v,[10,90])
        return np.clip((v-lo)/max(.001,hi-lo),0,1)
    change,birth,recall,duration=signal.T
    support=np.zeros(len(ids))
    # Revisit the last observation before a return, preserving both sides.
    for e in journal.events:
        j=np.searchsorted(ids,e['previous'])
        support[j]+=min(e['gap'],2.)
    s=.44*norm(change)+.22*norm(birth)+.15*norm(recall)+.12*norm(support)+.07*norm(duration)
    return s

