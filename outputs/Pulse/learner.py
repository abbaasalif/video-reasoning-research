"""Multi-objective self-supervision. No scene files or QA annotations are read."""
from traces import *
import torch
from torch import nn
from torch.nn import functional as F
torch.set_num_threads(4)
SEED=481082
TASKS=['permanence','identity','temporal','physics','memory']
def mlp(a,b,c):
    return nn.Sequential(nn.Linear(a,b),nn.SiLU(),nn.Linear(b,b),nn.SiLU(),nn.Linear(b,c))
class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.context=mlp(36,64,48)
        self.next=mlp(48,48,4)
        self.visual=mlp(27,64,32)
        self.mid=mlp(60,96,29)
        self.query=mlp(10,32,16)
        self.utility=mlp(48,32,1)
    def forward(self,history,future,ends,cue,before):
        context=self.context(history)
        dynamics=self.next(context)
        keys=F.normalize(self.visual(future),dim=-1)
        # No future coordinates or candidate index enter the re-identification head.
        idscore=F.normalize(self.visual(history[:,:,:27]),dim=-1)@keys.transpose(1,2)*12
        n=before.shape[1];a=self.query(cue)[:,:,None].expand(-1,-1,n,-1)
        b=self.visual(before)[:,None].expand(-1,n,-1,-1)
        return dict(permanence=dynamics[:,:,:2],physics=dynamics[:,:,2:],identity=idscore,
                    temporal=self.mid(ends),memory=self.utility(torch.cat([a,b],-1)).squeeze(-1).tanh())
def forward(net,b):
    return net(**{k:b[k]for k in ('history','future','ends','cue','before')})
def errors(y,b):
    losses={}
    for k in TASKS:
        if k=='identity':
            losses[k]=-y[k].log_softmax(-1).diagonal(dim1=1,dim2=2)
        elif k=='memory':losses[k]=(y[k]-b[k]).square()
        elif k=='temporal':
            z=(y[k]-b[k]).abs()
            losses[k]=z[:,:,:2].mean(-1)+z[:,:,2:].mean(-1)
        else:losses[k]=(y[k]-b[k]).abs().mean(-1)
    return losses
def tensors(data):return {k:torch.from_numpy(v)for k,v in data.items()}
def fit():
    torch.manual_seed(SEED);np.random.seed(SEED)
    files=sorted(Path('train').glob('*.mp4'));assert len(files)==48
    inputs={};samples=[]
    for f in files:
        inputs[f.as_posix()]=digest(f)
        with np.load('scratch/'+f.stem+'.npz')as a:
            assert a['sha'].item()==inputs[f.as_posix()]
            samples.append({k:a[k]for k in a.files if k!='sha'})
    data=tensors({k:np.concatenate([a[k] for a in samples]) for k in samples[0]})
    assert all(torch.isfinite(x).all()for x in data.values())
    net=Model();torch.save(net.state_dict(),'initial.pt')
    opt=torch.optim.AdamW(net.parameters(),lr=.0025,weight_decay=.0001)
    N=len(data['history']);log=dict(seed=SEED,files=inputs,tracklets=N*K,valid={k:int(data['ok_'+k].sum())for k in TASKS},parameters=sum(p.numel()for p in net.parameters()),history=[],torch=torch.__version__,cv=cv.__version__)
    for e in range(19):
        net.train(e>0);hist=[]
        with torch.set_grad_enabled(e>0):
            for idx in torch.randperm(N).split(48):
                b={k:v[idx]for k,v in data.items()}
                losses=errors(forward(net,b),b)
                vals=torch.stack([losses[k][b['ok_'+k]].mean()for k in TASKS])
                total=vals@torch.tensor([1.,.13,1.,1.,.5])
                if e:
                    opt.zero_grad(set_to_none=True);total.backward();nn.utils.clip_grad_norm_(net.parameters(),2.);opt.step()
                hist.append(vals.detach().numpy())
        row={k:float(v) for k,v in zip(TASKS,np.mean(hist,axis=0))}
        log['history'].append(row)
        if e%6==0:print(e,row,flush=True)
    torch.save(net.state_dict(),'learned.pt')
    log['sha']={k:digest(k)for k in ['initial.pt','learned.pt','learner.py','traces.py']}
    Path('training.json').write_text(json.dumps(log,indent=1))
def loadnet(p):
    net=Model()
    net.load_state_dict(torch.load(p,weights_only=True,map_location='cpu'))
    return net.eval()
if __name__=='__main__':fit()
