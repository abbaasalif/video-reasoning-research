"""Masked-frame self-supervision with a simulation-only development split."""
import torch
from torch import nn
from retrieval import *
from weights import root,sha
from pathlib import Path
import json
seed=882014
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
            mem=sorted(set([lo,hi]+rng.choice(len(tok),int(rng.integers(1,12)),replace=False).tolist()))
            free=np.array([x for x in range(lo+1,hi)if x not in mem])
            if len(free)<11:continue
            order=rng.permutation(free)
            ids=order[:8];hidden=order[8:]
            # Each hidden point is approximated by the most similar retained observation.
            # Hidden frames never serve as selectable candidates or as memory here.
            before=d[np.ix_(hidden,mem)].min(1)
            gain=(before[:,None]-d[np.ix_(hidden,ids)]).clip(min=0).mean(0)
            y=gain/max(.00001,before.mean())
            x=stats(d,ts,ids,np.array(mem),lo,hi)
            samples.append((x,y))
    return np.stack([r[0]for r in samples]),np.stack([r[1]for r in samples])
def fit():
    torch.manual_seed(seed);torch.set_num_threads(2)
    files=sorted(Path('train').glob('*.mp4'),key=lambda p:sha(p))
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
            loss=((pred-y[idx])**2).mean()
            opt.zero_grad();loss.backward();opt.step();losses.append(loss.item())
        history.append(float(np.mean(losses)))
    with torch.inference_mode():
        u,v=parts[1];pred=model(prep(u)).squeeze(-1)
        gain=lambda i:float(v[torch.arange(len(v)),i].mean())
        evaluation=dict(heldout_sets=len(u),mean_candidate=v.mean().item(),time_farthest=gain(u[:,:,3].argmax(1)),novelty=gain(u[:,:,0].argmax(1)),learned=gain(pred.argmax(1)),oracle=gain(v.argmax(1)))
        np.savez('selector.npz',mean=mean.numpy(),std=std.numpy(),w=model[0].weight.numpy().T,b=model[0].bias.numpy(),v=model[2].weight.numpy().T,a=model[2].bias.numpy())
        assert np.allclose(pred.numpy().ravel(),score(u.numpy(),readnet()),atol=1e-5)
    s=dict(seed=seed,files={f.as_posix():sha(f)for f in files},holdout=[f.as_posix()for f in files[:8]],sets=len(x),parameters=sum(p.numel()for p in model.parameters()),history=history,evaluation=evaluation,sha={p:sha(p)for p in ['weights.py','encoder.py','pretrain.py','learn.py','retrieval.py','selector.npz']})
    Path('training.json').write_text(json.dumps(s,indent=1));print(s['parameters'],history[0],history[-1],evaluation)
if __name__=='__main__':fit()
