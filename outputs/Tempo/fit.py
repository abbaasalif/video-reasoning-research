"""Self-supervised temporal denoising and past/future latent prediction."""
from temporal import *
torch.set_num_threads(3)
seed=40711
def sources():
    d={}
    for p in sorted(Path('features').glob('*.npz')):
        with np.load(p)as a:x=a['features']
        if x.ndim==3:x=x[None]
        d[p.stem]=project(x).transpose(0,2,1,3)
    return d
def examples(d,keys,count,rng):
    x=[]
    for name in rng.choice(keys,count):
        a=d[name];z=a[rng.integers(len(a)),rng.integers(7)]
        size=rng.integers(32,len(z)+1);lo=rng.integers(len(z)-size+1)
        u=np.rint(np.linspace(0,size-1,32)).astype(int)+lo
        if rng.random()<.5:u=u[::-1]
        x.append(z[u])
    return center(torch.tensor(np.stack(x)))
def loss(m,x):
    mask=torch.rand(len(x),32,1)<.115
    mask=nn.functional.max_pool1d(mask.transpose(1,2).float(),3,1,1).transpose(1,2)
    z=(x+.08*torch.randn_like(x))*(1-mask)
    _,(now,past,future)=m(z,mask)
    a=((now-x).square().mean(-1)*mask.squeeze(-1)).sum()/mask.sum().clamp(min=1)
    b=((past[:,4:]-x[:,:-4]).square().mean()+(future[:,:-4]-x[:,4:]).square().mean())/2
    return a+.5*b,a,b
def fit(d,keys,shuffle):
    torch.manual_seed(seed);rng=np.random.default_rng(seed);perm=np.random.default_rng(11004)
    model=Temporal()
    optimizer=torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=.01)
    losses=[]
    for i in range(1400):
        x=examples(d,keys,48,rng)
        if shuffle:
            order=perm.permuted(np.tile(np.arange(32),(len(x),1)),axis=1)
            x=x[torch.arange(len(x))[:,None],torch.tensor(order)]
        total,a,b=loss(model,x)
        optimizer.zero_grad();total.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
        optimizer.step()
        if i%100==0 or i==1399:
            losses.append([i,float(a.detach()),float(b.detach())]);print(shuffle,losses[-1],flush=True)
    name='permuted'if shuffle else'adapter'
    torch.save(model.state_dict(),name+'.pt')
    return losses
@torch.no_grad()
def evaluate(d,keys,m):
    res=[]
    for key in keys:
        rng=np.random.default_rng(980+int(key[1:]))
        x=examples(d,[key],64,rng)
        torch.manual_seed(801);_,a,b=loss(m,x)
        res.append(dict(source=key,masked=float(a),forecast_both_directions=float(b)))
    return res
if __name__=='__main__':
    assert not Path('training.json').exists()
    d=sources();assert len(d)==208
    tr=[k for k in d if int(k[1:])<(48 if k[0]=='p'else 40)]
    val=sorted(set(d)-set(tr))
    meta=dict(seed=seed,train=tr,validation=val,parameters=sum(p.numel()for p in Temporal().parameters()),losses={},diagnostic={})
    for k in ('adapter','permuted'):
        meta['losses'][k]=fit(d,tr,k=='permuted')
        meta['diagnostic'][k]=evaluate(d,val,restore(k))
    files=['temporal.py','fit.py','adapter.pt','permuted.pt','head_simulation.npz','history.py']+[p.as_posix()for p in Path('features').glob('*.npz')]
    meta['files']={p:sha(p)for p in files}
    Path('training.json').write_text(json.dumps(meta,indent=1))
    print(meta['parameters'],len(tr),len(val),flush=True)
