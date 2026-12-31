"""Train identical small readers on competing visual-history tasks. No benchmark supervision."""
from history import *
from pathlib import Path
from hashlib import sha256
import torch
from torch import nn
import csv,json
seed=317551
heads=['simulation','shuffle','legacy','real']
def getpair(name,i,rng):
    f=Path('features',name+'%02d.npz'%i)
    x=normalize(np.load(f)['features'].astype('f'))
    if name!='p':return window(x,rng)
    # Stratified times, irregular sampling, arbitrary region subsets, shared nuisance variation.
    order=np.rint(np.linspace(0,39,16)+rng.uniform(-1,1,16)).astype(int).clip(0,39)
    order[0]=0;order[-1]=39
    return x[:,order]  # shared time sampling
def cases(name,i,n):
    file=Path('features',name+'%02d.npz'%i)
    x=normalize(np.load(file)['features'].astype('f'))
    rng=np.random.default_rng(seed+i)
    for _ in range(n):
        if name=='p':
            order=np.rint(np.linspace(0,39,16)+rng.uniform(-1,1,16)).astype(int).clip(0,39)
            order[0]=0;order[-1]=39
            pair=x[:,order]
        else:pair=window(x,rng)
        if rng.random()<.5:pair=pair[:,::-1]
        if rng.random()<.65:
            use=rng.choice(6,6,replace=True)
            pair=pair[:,:,np.r_[use,6]]
        # Only one history is visible to the scorer. The second supplies a target.
        yield features(pair[int(rng.integers(2))]),observable(pair)
def data(key,files,n):
    return tuple(np.stack(z)for z in zip(*(e for i in files for e in cases(key,i,n))))
def fit(x,y,name):
    torch.manual_seed(seed)
    x=np.delete(x,4,axis=1);y=np.delete(y,4,axis=1)
    if name=='shuffle':y=np.random.default_rng(seed).permuted(y,axis=1)
    x=torch.tensor(x);y=torch.tensor(y)
    mean=x.mean((0,1));std=x.std((0,1)).clamp(min=1e-5);x=((x-mean)/std).clip(-5,5)
    net=nn.Sequential(nn.Linear(x.shape[-1],32),nn.ReLU(),nn.Linear(32,1))
    opt=torch.optim.AdamW(net.parameters(),lr=.003)
    losses=[]
    for _ in range(22):
        ls=[]
        for idx in torch.randperm(len(x)).split(96):
            error=net(x[idx]).squeeze(-1)-y[idx]
            loss=error.square().mean()+.5*(error-error.mean(1,keepdim=True)).square().mean()
            opt.zero_grad();loss.backward();opt.step();ls.append(float(loss.detach()))
        losses.append(float(np.mean(ls)))
    np.savez('head_'+name+'.npz',mean=mean.numpy(),std=std.numpy(),w=net[0].weight.detach().numpy().T,b=net[0].bias.detach().numpy(),v=net[2].weight.detach().numpy().T,c=net[2].bias.detach().numpy())
    return dict(sets=len(x),parameters=sum(w.numel()for w in net.parameters()),loss=losses)
def evaluate(x,y):
    metrics={}
    for key in ['average','uniform','novelty']+heads+['oracle']:
        if key=='average':v=np.delete(y,4,axis=1).mean(1)
        elif key=='uniform':v=y[:,12]
        else:
            s=(x[:,:,16]*6+x[:,:,0])/7 if key=='novelty'else y.copy()if key=='oracle'else predictions(x,getnet(key))
            s[:,4]=-1e4
            v=y[np.arange(len(x)),s.argmax(1)]
        metrics[key]=float(v.mean())
    return metrics
def main():
    torch.set_num_threads(2)
    result=dict(seed=seed,models={},test={})
    for key,name in [('s','legacy'),('r','real'),('p','simulation')]:
        x,y=data(key,range(48),64)
        result['models'][name]=fit(x,y,name)
        if key=='p':result['models']['shuffle']=fit(x,y,'shuffle')
        print('trained',name,flush=True)
    for i in range(48,64):
        result['test'][str(i)]=evaluate(*data('p',[i],48))
    for title,indices in [('matched',range(48,56)),('unseen_motion',range(56,64)),('all',range(48,64))]:
        result[title]={k:float(np.mean([result['test'][str(i)][k]for i in indices]))for k in result['test']['48']}
        print(title,result[title],flush=True)
    sha=lambda p:sha256(p.read_bytes()).hexdigest()
    files=[Path(f)for f in ['simulate.py','embed.py','encoder.py','history.py','learn.py','pretrain.py','weights.py']]+list(Path('features').glob('*.npz'))+list(Path('pairs').glob('p??.npz'))+list(Path('.').glob('head_*.npz'))
    result['files']={p.as_posix():sha(p)for p in files}
    Path('training.json').write_text(json.dumps(result,indent=1))
if __name__=='__main__':main()
