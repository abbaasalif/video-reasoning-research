"""Class-agnostic, two-stage association. No question, scene or task metadata."""
from metric import *
from tracker import camera,transform,iou,proposals,linear_sum_assignment,cv
from encoder import desc,unit

def regions(frame,prev,M,detections):
    # Preserve objectness proposals, then fill from generic edge and motion sources.
    pool=[]
    for l,t,r,b,q in detections:
        if r-l>=4 and b-t>=4:pool.append(([(l+r)/2,(t+b)/2,r-l,b-t],q))
    for j,box in enumerate(proposals(frame,prev,M)):
        pool.append((box,.42-.01*j))
    keep=[];scores=[]
    for box,w in pool:
        if keep and iou(box,keep).max()>.60:continue
        keep.append(box);scores.append(w)
        if len(keep)==26:break
    return np.array(keep,'f').reshape(-1,4),np.array(scores,'f')

def stream(x,toks,det):
    prev=None;out=[]
    for im,tok,boxes in zip(x,toks,det):
        g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        M=camera(prev,g) if prev is not None else np.eye(2,3,dtype='f')
        b,q=regions(im,prev,M,boxes)
        out.append((b,desc(tok,im,b),M,q))
        prev=g
    return out

class Tracks:
    def __init__(self,mode):
        self.w=metric(mode)
        self.states=[];self.tracks=[];self.events=[]
    def append(self,s,b,t,f):
        self.tracks[s['id']].append([int(f),round(float(t),6),*[round(float(x),4)for x in b]])
    def step(self,j,f,t,r):
        b,d,M,q=r
        # No single-hit timeout shorter than a sparse annotation interval.
        self.states=[s for s in self.states if t-s['t']<=4.0]
        states=self.states
        found=set();taken=set();movement=[];novelty=[];recon=0
        if states:
            field=lambda a:np.asarray([s[a]for s in states],'f')
            pos=transform(field('p'),M)
            vel=field('v')@M[:,:2].T
            sz=field('size')*np.sqrt(abs(np.linalg.det(M[:,:2])))
            for i,s in enumerate(states):s.update(p=pos[i],v=vel[i],size=sz[i])
        if states and len(b):
            dt=np.maximum(.001,t-field('t'));proto=field('proto');last=field('last')
            pred=pos+vel*np.minimum(dt[:,None],.28)
            # Pairwise neural appearance distances via matrix products save memory.
            diff=b[None,:,:2]-pos[:,None];base=(7+24*np.minimum(dt,1.8))[:,None]
            residual=diff-vel[:,None,:]*np.minimum(dt,.35)[:,None,None]
            a=np.minimum(4,np.linalg.norm(diff,axis=-1)/base)
            c=np.minimum(4,np.linalg.norm(residual,axis=-1)/base)
            energy=a*self.w[0]+c*self.w[1]
            vis=np.zeros_like(energy)
            for off,z in [(2,last),(4,proto)]:
                color=np.abs(z[:,None,384:]-d[None,:,384:]).mean(-1)
                vis+=np.minimum(4,6*color)*self.w[off]
                if self.w[off+1]>0:
                    vis+=np.clip(3*(1-z[:,:384]@d[:,:384].T),0,4)*self.w[off+1]
            energy+=vis
            ratio=np.abs(np.log(b[None,:,2:]/sz[:,None].clip(1))).mean(-1)
            prior=np.c_[pos,sz];forward=np.c_[pred,sz]
            overlap=np.maximum(iou(prior[:,None],b[None]),iou(forward[:,None],b[None]))
            miss=j-field('step')-1
            # Prefer recent observations. Dormant IDs compete only for remaining boxes.
            cost=.53*energy+.62*(1-overlap)+.50*ratio+.07*np.minimum(dt[:,None],3)
            cost[(ratio>1.25)|((overlap<.03)&(a>2.6))]=10
            for fresh,high,limit in [(True,True,1.28),(True,False,1.13),(False,True,.97),(False,False,.79)]:
                ix=[i for i in range(len(states))if i not in found and (miss[i]==0)==fresh]
                jx=[k for k in range(len(b))if k not in taken and (q[k]>=.32)==high]
                if not ix or not jx:continue
                edge=cost[np.ix_(ix,jx)]
                ii,jj=linear_sum_assignment(np.c_[edge,np.full((len(ix),len(ix)),limit)])
                for l,h in zip(ii,jj):
                    if h>=len(jx)or edge[l,h]>=limit:continue
                    i,k=ix[l],jx[h];taken.add(k);found.add(i);s=states[i]
                    if not fresh:
                        recon+=1
                        self.events.append(dict(id=s['id'],at=int(f),previous=self.tracks[s['id']][-1][0],seconds=round(float(t),6),gap=round(float(t-s['t']),6),skipped=int(miss[i]),cost=round(float(cost[i,k]),6)))
                    v=diff[i,k]/dt[i];alpha=1-np.exp(-dt[i]/.26)
                    movement.append(float(np.linalg.norm(residual[i,k])/(4+24*dt[i])))
                    novelty.append(float(vis[i,k]))
                    u=.86*proto[i]+.14*d[k];u[:384]=unit(u[:384])
                    s.update(p=b[k,:2],v=((1-alpha)*vel[i]+alpha*v).clip(-150,150),size=b[k,2:],last=d[k],proto=u,t=t,step=j)
                    self.append(s,b[k],t,f)
        for k,box in enumerate(b):
            if k in taken:continue
            s=dict(id=len(self.tracks),p=box[:2],v=np.zeros(2,'f'),size=box[2:],last=d[k],proto=d[k],t=t,step=j)
            self.tracks.append([]);states.append(s);self.append(s,box,t,f)
        top=lambda z:float(np.mean(sorted(z)[-4:]))if z else 0.
        return [top(movement),top(novelty),(len(b)-len(taken))/max(3,len(b)),recon/max(3,len(b))]
def norm(x):
    a,b=np.percentile(x,[10,93]);return np.clip((x-a)/max(1e-6,b-a),0,1)
def link(sequence,ids,t,mode):
    tr=Tracks(mode)
    sig=np.array([tr.step(i,f,float(u),r)for i,(f,u,r)in enumerate(zip(ids,t,sequence))])
    w=np.stack([norm(x)for x in sig.T],1)@np.array([.33,.39,.18,.10])
    return dict(tracks=tr.tracks,events=tr.events,signals=sig.round(6).tolist(),weights=w.round(6).tolist(),frame=ids.tolist(),seconds=t.round(6).tolist())

