"""Post-freeze cadence diagnostic only. Same anchor pixels and identical checkpoint."""
from harness import *
from score import bank,labels,dump
def follow(x,centers):
    g=[cv.cvtColor(a,cv.COLOR_BGR2GRAY) for a in x]
    path=np.repeat(centers[:,None,:],13,axis=1)
    ok=np.ones(path.shape[:2],bool)
    opts=dict(winSize=(15,15),maxLevel=2,criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,12,.03))
    for direction,stop in [(1,12),(-1,3)]:
        for i in range(6,stop,direction):
            j=i+direction
            src=path[:,i].copy()
            z,f,_=cv.calcOpticalFlowPyrLK(g[i],g[j],src,None,**opts)
            back,l,_=cv.calcOpticalFlowPyrLK(g[j],g[i],z,None,**opts)
            v=(f&l).ravel().astype(bool)&(np.linalg.norm(src-back,axis=1)<1.6)
            v&=((z>=3)&(z<[W-3,H-3])).all(-1)
            z[~v]=src[~v];path[:,j]=z;ok[:,j]=ok[:,i]&v
    return path,ok
@torch.inference_mode()
def check():
    net=loadnet('learned.pt');out=[]
    for key,l in labels.items():
        b=bank[key];cand=np.array(b['trace']['candidates'])
        mid=np.round(np.linspace(6,len(cand)-7,16)).astype(int)
        picks={'sparse':cand[mid[:,None]+np.arange(-6,7)],'native':cand[mid,None]+np.arange(-6,7)}
        seek=set(np.concatenate(list(picks.values())).ravel())
        frames={};c=cv.VideoCapture(b['file'])
        for j in range(b['n']):
            assert c.grab()
            if j in seek:frames[j]=cv.resize(c.retrieve()[1],(W,H),interpolation=cv.INTER_AREA)
        c.release()
        centers=np.load('records/'+key+'.npz')['places'][mid-6,:,6]
        results={}
        for name,ids in picks.items():
            x=[[frames[i] for i in sample] for sample in ids]
            tr=[follow(z,m)for z,m in zip(x,centers)]
            p=np.stack([a for a,b in tr]);ok=np.stack([b for a,b in tr])
            desc=lambda j:np.stack([describe(z[j],q[:,j])for z,q in zip(x,p)])
            h=np.concatenate([desc(6),*[(np.diff(p[:,:,3:7],axis=2)[:,:,j]/16).clip(-4,4)for j in [2,1,0]],desc(4).reshape(len(x),K,9,3).mean(-2)],-1)
            pred=16*net.next(net.context(torch.from_numpy(h))).numpy()
            results[name]=(p,ok,pred)
        for lag in (3,6):
            shared=np.ones((len(mid),K),bool)
            for p,ok,pred in results.values():shared&=ok[:,:,3]&ok[:,:,6+lag]
            for name,(p,ok,pred)in results.items():
                target=p[:,:,6+lag]-p[:,:,6]
                err=lambda v:np.linalg.norm(target-v,axis=2)[shared].mean()
                out.append(dict(clip=key,family=l['family'],cadence=name,lag=lag,n=int(shared.sum()),seconds=np.mean(picks[name][:,6+lag]-picks[name][:,6])/b['fps'],stationary=err(0),velocity=err((p[:,:,6]-p[:,:,3])*lag/3),learned=err(pred[:,:,2:]if lag==3 else pred[:,:,:2])))
        print(key,flush=True)
    dump('stride',out)
    summary=[]
    for name in ['native','sparse']:
        for lag in (3,6):
            sub=[v for v in out if v['cadence']==name and v['lag']==lag]
            assert min(v['n']for v in sub)>0
            summary.append(dict(cadence=name,lag=lag,n=sum(v['n']for v in sub),**{i:round(float(np.mean([v[i] for v in sub])),4)for i in ['seconds','stationary','velocity','learned']}))
    dump('stride_summary',summary)
if __name__=='__main__':check()
