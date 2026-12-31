from indexer import *
import torch
from torch import nn
from datetime import datetime,timezone
torch.set_num_threads(3)
def train():
    seed=140531;rng=np.random.default_rng(seed);torch.manual_seed(seed)
    data=[];files=sorted(Path('train').glob('*.mp4'))
    for path in files:
        x,_=decode(path)
        i,j=np.triu_indices(len(x),1);s=rng.choice(len(i),512,replace=False);i=i[s];j=j[s]
        data.append((features(thumb(x),i,j),np.log1p(loss_target(x,i,j))))
    x=torch.from_numpy(np.vstack([a for a,b in data]));y=torch.from_numpy(np.concatenate([b for a,b in data]))
    net=nn.Sequential(nn.Linear(16,32),nn.ReLU(),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,1))
    opt=torch.optim.AdamW(net.parameters(),lr=.003);history=[]
    for _ in range(24):
        for i in torch.randperm(len(x)).split(192):
            loss=((net(x[i])[:,0]-y[i])**2).mean()
            opt.zero_grad();loss.backward();opt.step()
        history.append(float(((net(x)[:,0]-y)**2).mean().detach()))
    params={}
    for j,layer in enumerate(net[::2]):
        params['w'+str(j)]=layer.weight.detach().numpy().T
        params['b'+str(j)]=layer.bias.detach().numpy()
    np.savez('encoder.npz',**params)
    log=dict(seed=seed,utc=datetime.now(timezone.utc).isoformat(),files={p.as_posix():digest(p)for p in files},training_pairs=len(y),loss=history,params=sum(v.size for v in params.values()),versions=[torch.__version__,np.__version__,cv.__version__],frozen={p:digest(p)for p in ['protocol.md','indexer.py','train.py','encoder.npz']})
    Path('freeze.json').write_text(json.dumps(log,indent=1));print(len(files),len(y),log['params'],history[0],history[-1])
if __name__=='__main__':train()
