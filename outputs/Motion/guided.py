"""Counterfactual patch assignment for the original frozen E34 motion network."""
import torch
from torch.nn import functional as F
from tracks import anchor_weights
def replay(net,z,mass=None):
    """Mirror Tracks.forward. A non-null mass replaces only the softmax weights."""
    b,t,p,d=z.shape
    assert (t,p,d)==(15,24,2048)
    x=(z.float()-net.mu)/net.scale
    k=net.key(x)
    a=k[:,7].repeat(2,1,1)
    frames=torch.cat([k[:,8:],k[:,:7].flip(1)])
    g=net.grid.expand(2*b,-1,-1)
    h=net.input(a)
    shift=torch.zeros_like(g)
    memory=a
    track=[];confs=[];aff=[]
    if mass is not None:
        assert mass.shape==(b,15,24) and torch.allclose(mass.sum(-1),torch.ones_like(mass[:,:,0]))
        known=torch.cat([mass[:,8:],mass[:,:7].flip(1)])
    for i,v in enumerate(frames.unbind(1)):
        query=F.normalize(.6*a+.4*memory+.15*net.cue(h),dim=-1)
        near=g+shift
        rel=g[:,None]-near[:,:,None]
        logits=6*(query@F.normalize(v,dim=-1).transpose(1,2))-.7*rel.square().sum(-1)
        w=logits.softmax(-1) if mass is None else known[:,i,None,:].expand(-1,24,-1)
        matched=w@v
        disp=w@g-g
        h=net.state(torch.cat([a,matched-a,disp,shift,w.max(-1,keepdim=True).values],-1).flatten(0,1),h.flatten(0,1)).reshape(2*b,24,-1)
        score=net.conf(h)
        alpha=.25*score.sigmoid()
        memory=memory*(1-alpha)+matched*alpha
        shift=disp+.7*torch.tanh(net.offset(h))
        track.append(shift);confs.append(score.squeeze(-1));aff.append(logits)
    states=torch.cat([h,shift],-1)
    motion=net.out(states[:b])-net.out(states[b:])
    delta=net.read(motion)
    def packdir(seq):
        s=torch.stack(seq,2)
        return torch.cat([s[b:].flip(2),s[:b]],2)
    return motion,delta,packdir(track),packdir(confs),packdir(aff)
def observe(net,z,anchor,diagnostic):
    assert z.shape==(2,15,24,2048)
    # Free tracking is finished before any diagnostic input is accessed.
    original=net(z)
    check=replay(net,z)
    assert all(torch.equal(a,b)for a,b in zip(original,check)), 'Unmodified replay mismatch'
    w=anchor_weights(anchor)
    def collect(o):
        directions=[]
        for j in range(2):
            shift=torch.einsum('p,ptc->tc',w[0],o[2][j])*32
            path=torch.cat([shift[:7],torch.zeros_like(shift[:1]),shift[7:]])
            directions.append(dict(vector=(w@o[1][j]*32).flatten().tolist(),path=path.tolist(),
                                   confidence=(w@o[3][j].sigmoid()).flatten().tolist()))
        a,b=directions
        gap=max(abs(x+y)for x,y in zip(a['vector'],b['vector']))
        assert gap<.01, ('reversal mismatch in pixels',gap)
        return dict(forward=a,reverse=b,max_gap=gap)
    result=dict(estimate=collect(original))
    m=torch.tensor(diagnostic['mass'],device=z.device,dtype=torch.float32)
    guided=replay(net,z,torch.stack([m,m.flip(0)]))
    result['guided']=collect(guided)
    return result
