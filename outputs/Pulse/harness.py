"""Frozen, offline, label-free harness. No questions, labels or family IDs."""
from learner import *
def compress(d,k,weight=None):
    n=len(d)
    if k>=n:return list(range(n))
    if k<2:raise ValueError(k)
    z=np.arange(n)
    scale=max(.01,float(np.percentile(d,75)))
    cost=d/scale+.25*np.abs(z[:,None]-z[None,:])*(k-1)/(n-1)
    if weight is not None:cost*=weight[None,:]
    pref=np.c_[np.zeros(n),np.cumsum(cost,axis=1)]
    i,j=np.indices(d.shape);mid=(i+j)//2+1
    gap=pref[i,mid]-pref[i,i]+pref[j,j+1]-pref[j,mid]
    gap[i>=j]=np.inf
    v=np.full(n,np.inf);v[0]=0;prev=[]
    for _ in range(k-1):
        a=v[:,None]+gap;prev.append(a.argmin(0));v=a.min(0)
    ids=[n-1]
    for back in reversed(prev):ids.append(int(back[ids[-1]]))
    return ids[::-1]
def distances(x):
    t=np.array([cv.resize(f,(36,24),interpolation=cv.INTER_AREA) for f in x],'f')
    return np.array([np.abs(t-a).mean((1,2,3))for a in t])
def normalized(v):
    lo,hi=np.percentile(v,[15,90])
    return np.clip((v-lo)/max(.0001,hi-lo),0,1)
def top(x):
    return np.sort(x,axis=1)[:,-4:].mean(1)
@torch.inference_mode()
def signals(net,example):
    b=tensors(example);y=forward(net,b);err=errors(y,b)
    metrics={}
    for task in TASKS:
        mask=b['ok_'+task]
        metrics[task]=[float(err[task][mask].sum()),int(mask.sum())]
    identity=y['identity'].argmax(-1)==b['identity']
    ok=b['ok_identity']
    metrics['match']=[int(identity[ok].sum()),int(ok.sum())]
    # The future patch corresponding to a tracked point is one of the candidates.
    # The actual residual and track supervision are used only for offline compression.
    benefit=y['memory'].max(2).values.numpy()
    signals={}
    for task in TASKS:
        # A useful earlier reference should remain in memory. Other signals point to
        # the hidden instant or a surprising later outcome. Include failed tracks.
        if task=='memory':v=top(benefit);offset=0
        else:
            v=top(err[task].numpy())
            offset={'permanence':12,'physics':9,'temporal':6,'identity':12}[task]
        score=normalized(v)
        if task!='memory':score=.8*score+.2*(1-example['ok_'+task].mean(1))
        signals[task]=np.pad(score,(offset,12-offset),constant_values=.5)
    return signals,metrics,y['memory'].argmax(2).numpy()
def solve(d,s,k,drop=None):
    # Same gain, pooling, timing and optimization for every video.
    w=np.mean([a for name,a in s.items() if name!=drop],axis=0)
    return compress(d,k,np.exp(3*(w-.5)))
def inspect(x,ids,n,nets,k=12):
    p,d,g=trace(x);example=examples(p,d,g)
    dist=distances(x)
    picks={'uniform':np.linspace(0,n-1,k).round().astype(int).tolist(),'raw':ids[compress(dist,k)].tolist()}
    log={'metrics':{},'signals':{},'omit':{},'candidates':ids.tolist()}
    for name,net in nets.items():
        s,m,links=signals(net,example)
        picks[name]=ids[solve(dist,s,k)].tolist()
        log['metrics'][name]=m
        log['signals'][name]={a:v.round(5).tolist()for a,v in s.items()}
        if name=='learned':
            log['omit']={t:ids[solve(dist,s,k,t)].tolist()for t in TASKS}
            log['links']=links.tolist()
    assert all(len(a)==k and a==sorted(set(a)) and a[0]==0 and a[-1]==n-1 for a in picks.values())
    return picks,log,(p,d,g)
def models():return {m:loadnet(f)for m,f in [('initial','initial.pt'),('learned','learned.pt')]}
def build(path,nets,k=12,save=None):
    x,ids,n,fps=decode(path)
    picks,log,(p,d,g)=inspect(x,ids,n,nets,k)
    if save:
        np.savez_compressed(save,places=p.astype('f'),visible=g,frames=ids,links=np.array(log['links'],np.uint8))
    return dict(n=n,fps=fps,sha=digest(path),picks=picks,trace=log)
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('video');a.add_argument('--out',default='record');a.add_argument('--k',type=int,default=12)
    args=a.parse_args()
    rec=build(args.video,models(),args.k,args.out+'.npz')
    Path(args.out+'.json').write_text(json.dumps(rec))
    print(rec['picks'])

