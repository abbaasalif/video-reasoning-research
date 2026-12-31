"""Self-supervision by expected entropy reduction about unobserved visual states."""
from uncertainty import features
from retrieval import *
from weights import root,sha
from pathlib import Path
import torch,json
from torch import nn
seed=705140
def entropy(p):
    p=np.clip(p,1e-12,1-1e-12)
    return -(p*np.log2(p)+(1-p)*np.log2(1-p))
def teacher(d,ts,mem,lo,hi,ids,hid,rng):
    # Seven possible timings with common endpoints, all monotonic in real time.
    t=ts[lo:hi+1];t=(t-t[0])/(t[-1]-t[0])
    w=np.linspace(-.94,.94,7)
    u=t[:,None]+np.sin(t[:,None]*np.pi)*w/np.pi
    states=lo+np.abs(u[:,:,None]-t[None,None,:]).argmin(2)
    temp=max(.008,.27*float(d[lo:hi+1,lo:hi+1].mean()))
    retained=mem[(mem>lo)&(mem<hi)]
    logp=-d[retained[:,None],states[retained-lo]].sum(0).astype(float)/temp
    pi=np.exp(logp-logp.max());pi/=pi.sum()
    # A hidden binary question asks which of two visual references is closer.
    x=states[hid-lo]
    y=(d[x,x[:,0,None]]<d[x,x[:,-1,None]]).astype(float)
    # Possible noisy readings o of the observation at each candidate time.
    q=states[ids-lo]
    channel=np.exp(-d[q[:,:,None],q[:,None,:]].astype(float)/temp)
    channel/=channel.sum(-1,keepdims=True)
    marginal=pi@channel
    joint=np.einsum('hk,cko,k->cho',y,channel,pi)
    post=joint/np.maximum(marginal[:,None,:],1e-30)
    info=entropy(y@pi)[None,:]-(entropy(post)*marginal[:,None,:]).sum(2)
    assert info.min()>-1e-7 and info.max()<=1.000001
    return info.mean(1).clip(0,1).astype('f')
def examples(p):
    rng=np.random.default_rng(seed^int(sha(p)[:8],16))
    z=np.load(root/'pretrain'/(p.stem+'.npz'))
    assert z['key'].item()==sha(p)+sha('pretrain.py')+sha('encoder.py')
    tok=z['t'].astype('f');samples=[]
    for k in range(5):
        l,r=rng.uniform(0,.45,2)
        rect=None if k==0 else (l,r,l+rng.uniform(.35,.55),r+rng.uniform(.35,.55))
        d=distance(tok,rect)
        for _ in range(50):
            length=int(rng.integers(18,81));lo=int(rng.integers(0,81-length));hi=lo+length-1
            ts=np.cumsum(rng.uniform(.35,1.65,len(tok)))
            support=rng.choice(np.arange(lo+1,hi),int(rng.integers(0,5)),replace=False)
            mem=np.unique(np.r_[lo,hi,support,rng.choice(80,3,replace=False)])
            order=rng.permutation(np.setdiff1d(np.arange(lo+1,hi),mem))
            ids,hid=order[:8],order[8:]
            assert len(hid)>0 and not set(ids)&set(hid)
            samples.append((features(d,ts,ids,mem,lo,hi),teacher(d,ts,mem,lo,hi,ids,hid,rng)))
    return np.stack([r[0]for r in samples]),np.stack([r[1]for r in samples])
def fit():
    torch.manual_seed(seed);torch.set_num_threads(2)
    files=sorted(Path('train').glob('*.mp4'),key=sha)
    assert len(files)==48
    parts=[]
    for fs in [files[8:],files[:8]]:
        samples=[examples(p)for p in fs]
        x,y=map(np.concatenate,zip(*samples));parts.append((torch.tensor(x),torch.tensor(y)))
        print(len(fs),x.shape,flush=True)
    x,y=parts[0];mean=x.mean((0,1));std=x.std((0,1)).clamp(min=1e-5)
    prep=lambda a:((a-mean)/std).clip(-6,6)
    model=nn.Sequential(nn.Linear(x.shape[2],32),nn.ReLU(),nn.Linear(32,1))
    opt=torch.optim.AdamW(model.parameters(),lr=.003)
    history=[]
    for _ in range(20):
        losses=[]
        for idx in torch.randperm(len(x)).split(192):
            pred=model(prep(x[idx])).squeeze(-1)
            loss=((pred-y[idx])**2).mean()+.5*((pred-pred.mean(1,keepdims=True)-y[idx]+y[idx].mean(1,keepdims=True))**2).mean()
            opt.zero_grad();loss.backward();opt.step();losses.append(loss.item())
        history.append(float(np.mean(losses)))
    with torch.inference_mode():
        u,v=parts[1];pred=model(prep(u)).squeeze(-1)
        gain=lambda i:float(v[torch.arange(len(v)),i].mean())
        old=score(u[:,:,:12].numpy(),readnet()).reshape(v.shape)
        indices=dict(time_farthest=u[:,:,3].argmax(1),novelty=u[:,:,0].argmax(1),coverage=old.argmax(1),learned=pred.argmax(1),oracle=v.argmax(1))
        evaluation=dict(heldout_sets=len(u),mean_candidate=v.mean().item(),**{k:gain(i)for k,i in indices.items()})
        per_file={p.stem:{k:float(v[torch.arange(len(v)),i][250*j:250*(j+1)].mean())for k,i in indices.items()}for j,p in enumerate(files[:8])}
        np.savez('gain.npz',mean=mean.numpy(),std=std.numpy(),w=model[0].weight.numpy().T,b=model[0].bias.numpy(),v=model[2].weight.numpy().T,a=model[2].bias.numpy())
        assert np.allclose(pred.numpy().ravel(),score(u.numpy(),dict(np.load('gain.npz'))),atol=1e-5)
    s=dict(seed=seed,files={f.as_posix():sha(f)for f in files},holdout=[f.as_posix()for f in files[:8]],sets=len(x),parameters=sum(p.numel()for p in model.parameters()),history=history,evaluation=evaluation,holdout_results=per_file,sha={p:sha(p)for p in ['weights.py','encoder.py','pretrain.py','fit_gain.py','uncertainty.py','retrieval.py','selector.npz','gain.npz']})
    Path('gain_training.json').write_text(json.dumps(s,indent=1));print(s['parameters'],history[0],history[-1],evaluation)
if __name__=='__main__':fit()
