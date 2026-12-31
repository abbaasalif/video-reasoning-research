"""Post-fit evidence checks on validation and new clips. Does not update any weights."""
from temporal import *
from history import compact
from fit import examples
from score import write
torch.set_num_threads(2)
@torch.no_grad()
def diagnostic(source,x,models):
    # Match the training validation mask and noise. Interpolation uses visible values only.
    torch.manual_seed(801)
    mask=nn.functional.max_pool1d((torch.rand(len(x),32,1)<.115).float().transpose(1,2),3,1,1).transpose(1,2)
    z=(x+.08*torch.randn_like(x))*(1-mask)
    def mse(a):return float(((a-x).square().mean(-1)*mask.squeeze(-1)).sum()/mask.sum().clamp(min=1))
    row={'source':source,'zero':mse(torch.zeros_like(x))}
    v=z.numpy().copy();ids=np.arange(32)
    for i,item in enumerate(v):
        valid=ids[mask[i,:,0].numpy()==0]
        if not len(valid):continue
        lo=valid[(valid.searchsorted(ids,'right')-1).clip(min=0)]
        hi=valid[valid.searchsorted(ids).clip(max=len(valid)-1)]
        frac=((ids-lo)/np.maximum(1,hi-lo))[:,None]
        item[:]=(1-frac)*item[lo]+frac*item[hi]
    row['linear']=mse(torch.tensor(v))
    for name,m in models.items():
        _,(now,past,future)=m(z,mask)
        row[name]=mse(now)
        row[name+'_context']=float(((past[:,4:]-x[:,:-4]).square().mean()+(future[:,:-4]-x[:,4:]).square().mean())/2)
    return row

def evaluate():
    models={a:restore(a)for a in ('adapter','permuted')}
    train=load('training.json');rows=[]
    for i,k in enumerate(train['validation']+[f'v{j:02d}'for j in range(64)]):
        if k[0]=='v' and Path('audit/'+k+'.npz').exists():
            x=np.load('audit/'+k+'.npz')['features']
        elif k[0]=='v':
            with np.load('../../work/tempo/index/'+k+'.npz')as f:
                x=compact(f['tokens'])[None]
                Path('audit').mkdir(exist_ok=True)
                np.savez(Path('audit',k+'.npz'),features=x)
        else:
            x=np.load('features/'+k+'.npz')['features']
            if x.ndim==3:x=x[None]
        a=project(x).transpose(0,2,1,3)
        batch=examples({k:a},[k],64,np.random.default_rng(980+int(k[1:])))
        r=diagnostic(k,batch,models)
        if k[0]!='v':
            for m in models:assert abs(r[m]-train['diagnostic'][m][i]['masked'])<.0001
        rows.append(r)
    write('reconstruction',rows)
    summary=[]
    for group,prefixes in [('older real','rt'),('simulation','ps'),('new random','v'),('new temporal','v'),('all new','v')]:
        sub=[r for r in rows if r['source'][0] in prefixes and (group!='new random'or int(r['source'][1:])<32) and (group!='new temporal'or int(r['source'][1:])>=32)]
        rec=dict(group=group,n=len(sub),**{k:round(float(np.mean([r[k]for r in sub])),6)for k in list(sub[0])[1:]},beats_linear=sum(r['adapter']<r['linear']for r in sub),beats_permuted=sum(r['adapter']<r['permuted'] for r in sub))
        summary.append(rec);print(rec)
    write('reconstruction_summary',summary)
if __name__=='__main__':evaluate()
