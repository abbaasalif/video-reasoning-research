from pretrain import *
from metric import features
from association import transform
import json,sys
def examples(p,i):
    path=root/'pretrain'/(p.stem+'.npz')
    cache=np.load(path);assert cache['key'].item()==sha(p)+sha('pretrain.py')+sha('encoder.py')
    x=cache['x'];tokens=cache['t'].astype('f');m=cache['m']
    gray=[cv.cvtColor(im,cv.COLOR_BGR2GRAY)for im in x]
    rng=np.random.default_rng(seed+i+119);out=[];stats=[]
    for start in [0,13,26,39,52,65]:
        pts=cv.goodFeaturesToTrack(gray[start],52,.001,10)
        if pts is None or len(pts)<4:continue
        poses=[pts[:,0]];good=[np.ones(len(pts),bool)]
        for j in range(start+1,len(x)):
            a=np.ascontiguousarray(poses[-1])
            b,o,_=cv.calcOpticalFlowPyrLK(gray[j-1],gray[j],a,None,winSize=(17,17),maxLevel=2)
            q,u,_=cv.calcOpticalFlowPyrLK(gray[j],gray[j-1],b,None,winSize=(17,17),maxLevel=2)
            ok=good[-1]&(o*u).ravel().astype(bool)&(np.linalg.norm(a-q,axis=1)<1.4)&((b>=5)&(b<[187,123])).all(1)
            b[~ok]=a[~ok];good.append(ok);poses.append(b)
        poses=np.array(poses);good=np.array(good)
        for gap in (1,2,4,8,16,32,48):
            for rate in (.5,1,2):
                if len(poses)-gap<3:continue
                end=int(rng.integers(2,len(poses)-gap));target=end+gap
                before=int(rng.integers(0,end));k=np.flatnonzero(good[target])
                if len(k)<3:continue
                k=rng.choice(k,min(18,len(k)),replace=False);a=poses[:,k]
                dt=gap/(25*rate)
                def repr_at(t):
                    width=rng.uniform(11,32,(len(k),2))
                    return desc(tokens[t+start],x[t+start],np.c_[a[t]+rng.normal(0,1.2,(len(k),2)),width])
                old=repr_at(before);last=repr_at(end);future=repr_at(target)
                proto=last*.6+old*.4;proto[:,:384]=unit(proto[:,:384])
                def place(t):
                    mat=np.vstack([m[target+start],[0,0,1]])@np.linalg.inv(np.vstack([m[t+start],[0,0,1]]))
                    return transform(a[t],mat[:2])
                pos=place(end)
                v=((pos-place(max(end-3,0)))/(min(3,end)/(25*rate))).clip(-180,180)
                pos+=rng.normal(0,1.7+min(dt,2),pos.shape)
                dest=a[target]+rng.normal(0,1.5,pos.shape)
                dist=np.linalg.norm(dest[:,None]-dest[None,:],axis=-1)
                same=np.arange(len(k));close=(dist+np.eye(len(k))*999).argmin(1)
                far=np.roll(same,1);far=np.where(far==close,np.roll(same,-1),far)
                idx=np.column_stack([same,close,far])
                out.append(features(pos[:,None],v[:,None],dest[idx],last[:,None],proto[:,None],future[idx],dt))
                stats.extend([(dt,(end-before)/(25*rate),i%4)]*len(k))
    return np.concatenate(out),np.array(stats)
def fit(x,mask):
    torch.manual_seed(seed);torch.set_num_threads(2)
    w=torch.zeros(6,requires_grad=True);opt=torch.optim.Adam([w],lr=.04)
    loss=[];x=torch.from_numpy(x);mask=torch.tensor(mask,dtype=torch.float32)
    for _ in range(12):
        vals=[]
        for ix in torch.randperm(len(x)).split(768):
            b=x[ix];coef=torch.nn.functional.softplus(w)*mask
            y=-(b@coef)
            err=-torch.log_softmax(y,dim=1)[:,0].mean()+.001*(coef**2).sum()
            opt.zero_grad();err.backward();opt.step();vals.append(err.item())
        loss.append(float(np.mean(vals)))
    a=(torch.nn.functional.softplus(w)*mask).detach().numpy()
    return a/a.sum(),loss
if __name__=='__main__':
    items=[];files={};counts={}
    for i,p in enumerate(sorted(Path('train').glob('*.mp4'))):
        assert i<48
        files[p.as_posix()]=sha(p)
        sub=examples(p,i);items.append(sub);counts[p.stem]=len(sub[0]);print(p.stem,len(sub[0]),flush=True)
    assert len(files)==48
    x,s=[np.concatenate(a)for a in zip(*items)]
    d,dl=fit(x,[1]*6);c,cl=fit(x,[1,1,1,0,1,0])
    np.savez('matcher.npz',dino=d,motion=c)
    info=dict(files=files,seed=seed,counts=counts,triplets=len(s),modes={a:int((s[:,2]==i).sum())for i,a in enumerate(types)},delay=[s[:,0].min(),s[:,0].max()],history=[s[:,1].min(),s[:,1].max()],dino=d.tolist(),motion=c.tolist(),loss=dict(dino=dl,motion=cl),backbone=model,revision=rev,timm=timm.__version__,torch=torch.__version__,sha={p:sha(p)for p in ['pretrain.py','encoder.py','weights.py','metric.py','train.py','matcher.npz']})
    Path('training.json').write_text(json.dumps(info,indent=1));print(len(x),dl[0],dl[-1],d,c)

