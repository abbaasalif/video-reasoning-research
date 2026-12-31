"""Joint assignment with missed observations, multiple paths and independent reverse initialization."""
from vision import *
src=Path('../VSTAT')
import itertools
PERM=np.array(list(itertools.permutations(range(3))))
def table(n):
    return np.array([p for p in itertools.product(range(n+1),repeat=3) if len(set(p)-{n})==3-p.count(n)])
def sweep(d,R,beam=8,velocity=None):
    # Each hypothesis is the joint state of all three identities. Proposal n is a null observation.
    n=d.shape[1];perms=table(n)
    coords=d[:,:,:2]
    scores=d[:,:,2]
    init=coords[0,:3].copy()
    if R:
        init=np.array([[120.,150],[207,150],[298,150]])
    init=init[init[:,0].argsort()]
    x=init[None];v=np.zeros_like(x);missing=np.zeros((1,3));cost=np.zeros(1)
    prev=[];trace=[];misslog=[]
    speed=velocity or (14 if R else 6.5)
    penalty=np.maximum(0.,(.92 if R else .91)-scores)*(6 if R else 6)
    if not R:
        penalty+=np.maximum(0,((coords[:,:,0]-80)/72)**2+((coords[:,:,1]-79)/58)**2-1)*6
    for i in range(1,len(d)):
        obs=coords[i];prediction=x+v
        diff=prediction[:,:,None,:]-obs
        err=np.sqrt((diff**2).sum(-1))
        c=(err/speed)**1.6/(1+missing[:,:,None]*.45)+penalty[i]
        null=(3.3 if R else 2.7)+np.minimum(missing*.23,3.)
        c=np.concatenate((c,null[:,:,None]),2)
        p=perms
        joint=c[:,0,p[:,0]]+c[:,1,p[:,1]]+c[:,2,p[:,2]]+cost[:,None]
        # Keep distinct assignments, retaining predictions when temporarily hidden.
        best=joint.min(0)
        sel=best.argsort()[:beam]
        parent=joint[:,sel].argmin(0)
        a=p[sel];visible=a<n
        pos=np.where(visible[:,:,None],obs[np.minimum(a,n-1)],prediction[parent])
        old=x[parent]
        missed=(missing[parent]+1)*(~visible)
        delta=pos-old
        vel=.35*v[parent]+.65*delta
        vel=np.where(visible[:,:,None],vel,vel*.73)
        vel=np.clip(vel,-28,28)
        x,v,missing,cost=pos,vel,missed,best[sel]
        prev.append(parent);trace.append(pos);misslog.append(~visible)
    js=np.arange(len(cost));paths=[];holes=[]
    for parents,pts,h in zip(prev[::-1],trace[::-1],misslog[::-1]):
        paths.append(pts[js]);holes.append(h[js]);js=parents[js]
    paths.append(np.broadcast_to(init,(len(cost),3,2)))
    holes.append(np.zeros_like(holes[0]))
    return np.stack(paths[::-1],1),np.stack(holes[::-1],1),cost
def match(a,b):
    return np.argmin(((a[None]-b[PERM])**2).sum((1,2)))
def order(p):
    return np.argsort(p[:,0])
def swaps(path):
    seq=[];o=[0,1,2]
    for i,pt in enumerate(path):
        new=sorted(o,key=lambda k:pt[k,0])
        for j,k in enumerate(new):
            a=o.index(k)
            while a>j:
                seq.append([i,a-1])
                o[a],o[a-1]=o[a-1],o[a];a-=1
    return seq
def pathscore(pts,holes,R):
    # symmetric reranking by acceleration, missing observations and object separation
    step=np.diff(pts,axis=1)
    acc=np.linalg.norm(np.diff(step,axis=1),axis=-1)
    sep=np.linalg.norm(pts-np.roll(pts,1,axis=2),axis=-1)
    return np.minimum(acc,40).sum((1,2))+holes.sum((1,2))*4+np.maximum(0,(25 if R else 20)-sep).sum((1,2))*1.2
def stitch(f,b,fh,bh,R):
    # Build segment boundaries only at frames where both sweeps see the same three separate objects.
    n=len(f)
    err=np.linalg.norm(f[:,None]-b[:,PERM],axis=3)
    mapping=err.sum(2).argmin(1)
    delta=err[np.arange(n),mapping].max(1)
    sep=np.linalg.norm(f-np.roll(f,1,axis=1),axis=2).min(1)
    anchors=[0]
    for t in range(1,n-1):
        if t-anchors[-1]<(10 if R else 14) or n-1-t<6:continue
        if delta[t]<(10 if R else 6) and not (fh[t].any() or bh[t].any()) and sep[t]>(38 if R else 30):anchors.append(t)
    anchors.append(n-1)
    paths=np.stack([f,b]);holes=np.stack([fh,bh])
    final=[];prior=np.arange(3);diag=[]
    for a,z in zip(anchors,anchors[1:]):
        # At a trusted checkpoint, align both track sets to the identities entering the segment.
        back=PERM[mapping[a]][prior] if a else order(b[0])
        forward=f[a:z+1][:,prior]
        backward=b[a:z+1][:,back]
        if z==n-1:
            disagree=list(order(forward[-1]))!=list(order(backward[-1]))
        else:disagree=not np.array_equal(back,PERM[mapping[z]][prior])
        sc=pathscore(paths[:,a:z+1],holes[:,a:z+1],R)
        if final:
            for u,trial in enumerate([forward,backward]):
                sc[u]+=np.linalg.norm(trial[0]-last,axis=1).sum()
        j=int(np.argmin(sc));segment=[forward,backward][j]
        if j and z<n-1:prior=np.argsort(PERM[mapping[z]])[back]
        final.append(segment[:-1]);last=segment[-1]
        diag.append([int(a),int(z),bool(disagree),j,*sc.round(2).tolist()])
    return np.concatenate(final+[last[None]]),diag,int((mapping!=0).sum())
def combine(k,d):
    rim=json.loads(Path('../Shell/rim',k+'.json').read_text())
    earlier=json.loads((src/'measure'/(k+'.json')).read_text())
    frames=[]
    for new,v,(scores,old) in zip(rim,d[::2],earlier):
        # Exclude the bottom image border, favor bright arcs, downweight top edges with a base immediately beneath.
        good=[(x,y,s) for x,y,s in new if 105<=y<211 and s>.4]
        white=[(x,y,.88) for x,y,s in v if s==.42 and y<211]
        peaks=good+white
        for x,y,s in old:
            if not 107<y<211:continue
            if any(abs(a-x)<18 and 25<=b-y<=44 for a,b,_ in good+white):continue
            peaks.append((x,y,max(0,min(.77,(s-.36)*2.45))))
        chosen=[]
        for x,y,s in sorted(peaks,key=lambda t:-t[2]):
            if all((a-x)**2+(b-y)**2>24**2 for a,b,_ in chosen):chosen.append((x,y,s))
            if len(chosen)==6:break
        frames.append((chosen+[(0,0,-4)]*6)[:6])
    return np.array(frames,dtype=float)


def real_observations(k):
    m=json.loads(Path('../Shell/measure',k+'.json').read_text())
    new=json.loads(Path('../Shell/base',k+'.json').read_text())
    old=combine(k,np.array(m['det']))
    frames=[]
    for i,n in enumerate(new):
        pos=[(x,y,s) for x,y,s in n if 104<y<209 and s>.26]
        for x,y,s in old[i//2]:
            if s<.41 or any(abs(x-a)<18 and 26<b-y<44 for a,b,_ in pos if _>.6):continue
            pos.append((x,y,.85*s))
        chosen=[]
        for x,y,s in sorted(pos,key=lambda t:-t[2]):
            if all((a-x)**2+(b-y)**2>25**2 for a,b,_ in chosen):chosen.append((x,y,s))
            if len(chosen)==6:break
        frames.append((chosen+[(0,0,-4)]*6)[:6])
    return np.array(frames,dtype=float)

