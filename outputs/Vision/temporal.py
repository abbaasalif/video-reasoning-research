"""Frozen at inference. Each independent spatial stream shares a temporal encoder."""
from pathlib import Path
import torch, numpy as np
from torch import nn
import hashlib,json
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def project(x):
    # A fixed random projection shared by all training and control arms.
    w=np.random.default_rng(80431).standard_normal((384,96)).astype('f')/np.float32(np.sqrt(96))
    return x.astype('f')@w
def center(x):
    z=x-x.mean(-2,keepdim=True)
    return z/z.square().mean((-1,-2),keepdim=True).sqrt().clamp(min=.0001)
class Block(nn.Module):
    def __init__(self,d):
        super().__init__()
        self.norm=nn.LayerNorm(64)
        self.conv=nn.Conv1d(64,64,3,dilation=d,padding=d)
    def forward(self,x):
        return x+torch.nn.functional.gelu(self.conv(self.norm(x).transpose(1,2)).transpose(1,2))
class Temporal(nn.Module):
    def __init__(self):
        super().__init__()
        self.input=nn.Linear(97,64)
        self.blocks=nn.Sequential(*[Block(d)for d in (1,2,4,8,4,2,1)],nn.LayerNorm(64))
        self.pred=nn.Linear(64,96*3)
    def forward(self,x,mask=None):
        if mask is None:mask=torch.zeros_like(x[:,:,:1])
        state=self.blocks(self.input(torch.cat([x,mask],-1)))
        return state,self.pred(state).chunk(3,-1)
def restore(key):
    m=Temporal()
    m.load_state_dict(torch.load(key+'.pt',map_location='cpu',weights_only=True))
    return m.eval()
@torch.no_grad()
def encode(x,nets):
    t=center(torch.tensor(project(x).transpose(1,0,2)))
    return dict(raw=t.numpy(),**{k:m(t)[0].numpy()for k,m in nets.items()})
def scores(states):
    # Minimize residual coverage loss for each stratum given one existing anchor.
    z=states-states.mean(1,keepdims=True)
    z=z/np.maximum(np.sqrt((z*z).mean()),1e-6)
    y=z.transpose(1,0,2).reshape(8,16,-1)
    gram=(y@y.transpose(0,2,1))/y.shape[-1]
    diag=np.diagonal(gram,axis1=1,axis2=2)
    d=np.maximum(diag[:,:,None]+diag[:,None,:]-2*gram,0.)
    d=d+0.35*((np.arange(16)[:,None]-np.arange(16)[None,:])/8.)**2
    s=np.maximum(d[:,4:5,:]-d,0).mean(-1)
    s[:,4]=-100.
    return s
