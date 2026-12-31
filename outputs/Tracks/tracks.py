"""Frozen Qwen3-VL plus a trainable persistent motion layer between vision merger and language model."""
import os,sys,json,time,math,hashlib,random,zipfile,io
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false',HF_HUB_DISABLE_PROGRESS_BARS='1')
import numpy as np,torch,transformers as tr
from torch import nn
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from PIL import Image
seed=61543
rng=random.Random(seed)
torch.manual_seed(seed)
torch.set_float32_matmul_precision('high')
device='cuda'
dtype=torch.bfloat16
name,rev='Qwen/Qwen3-VL-2B-Instruct','89644892e4d85e24eaac8bacfd4f463576704203'
def H(b):return hashlib.sha256(b).hexdigest()
def load(k):return json.loads(Path(k).read_bytes())
def dump(k,v):Path(k).write_text(json.dumps(v,indent=1))
def pack(path,files):
    with zipfile.ZipFile(path+'.tmp','w',8)as f:
        for k in files:f.write(k)
    Path(path+'.tmp').replace(path)
def tiles(r):
    b=Path(r['h']+'.jpg').read_bytes()
    assert H(b)==r['h']
    a=Image.open(io.BytesIO(b)).convert('RGB')
    assert a.size==(768,128*(len(r['frames'])//4))
    return [a.crop((x,y,x+192,y+128))for y in range(0,a.height,128)for x in range(0,768,192)]
@torch.no_grad()
def embed(rows):
    out=[]
    for i,r in enumerate(rows):
        batch=proc.image_processor(images=tiles(r),do_resize=False,return_tensors='pt')
        grid=batch['image_grid_thw'].to(device)
        assert (grid==torch.tensor([1,8,12],device=device)).all()
        z=vision(batch['pixel_values'].to(device,dtype=dtype),grid_thw=grid,return_dict=True)
        out.append(z.pooler_output.view(len(grid),24,2048))
        if i%32==0:print('encoded',i)
    return torch.stack(out)
class Tracks(nn.Module):
    """One immutable anchor per middle-frame patch, two tied recurrent tracking passes."""
    def __init__(self,mu,scale):
        super().__init__()
        self.register_buffer('mu',mu)
        self.register_buffer('scale',scale)
        self.register_buffer('grid',torch.tensor([[x-2.5,y-1.5]for y in range(4)for x in range(6)],dtype=torch.float32))
        self.key=nn.Sequential(nn.Linear(2048,128),nn.LayerNorm(128))
        self.input=nn.Linear(128,96)
        self.state=nn.GRUCell(128+128+2+2+1,96)
        self.offset=nn.Linear(96,2)
        self.conf=nn.Linear(96,1)
        self.cue=nn.Linear(96,128)
        self.out=nn.Sequential(nn.Linear(96+2,256),nn.GELU(),nn.Linear(256,2048,bias=False))
        self.read=nn.Linear(2048,2,bias=False)
    def forward(self,z):
        b,t,p,d=z.shape
        assert (t,p,d)==(15,24,2048)
        x=(z.float()-self.mu)/self.scale
        k=self.key(x)
        a=k[:,7]
        # Process forward and backward together. Reversing time exchanges these two states.
        a=a.repeat(2,1,1)
        frames=torch.cat([k[:,8:],k[:,:7].flip(1)])
        g=self.grid.expand(2*b,-1,-1)
        h=self.input(a)
        shift=torch.zeros_like(g)
        memory=a;track=[];confs=[];aff=[]
        for v in frames.unbind(1):
            query=F.normalize(.6*a+.4*memory+.15*self.cue(h),dim=-1)
            near=g+shift
            rel=g[:,None]-near[:,:,None]
            logits=6*(query@F.normalize(v,dim=-1).transpose(1,2))-.7*rel.square().sum(-1)
            w=logits.softmax(-1)
            matched=w@v
            disp=w@g-g
            h=self.state(torch.cat([a,matched-a,disp,shift,w.max(-1,keepdim=True).values],-1).flatten(0,1),h.flatten(0,1)).reshape(2*b,24,-1)
            score=self.conf(h)
            alpha=.25*score.sigmoid()
            memory=memory*(1-alpha)+matched*alpha
            shift=disp+.7*torch.tanh(self.offset(h))
            track.append(shift);confs.append(score.squeeze(-1));aff.append(logits)
        states=torch.cat([h,shift],-1)
        motion=self.out(states[:b])-self.out(states[b:])
        delta=self.read(motion)
        def packdir(seq):
            s=torch.stack(seq,2)
            return torch.cat([s[b:].flip(2),s[:b]],2)
        return motion,delta,packdir(track),packdir(confs),packdir(aff)
    def inject(self,z,out):
        # Limit the energy of this signed residual on each central patch.
        r=out[0]*self.scale
        ref=z[:,7].float()
        mag=ref.norm(dim=-1,keepdim=True)
        y=z.clone()
        y[:,7]=(ref+r*(.25*mag/r.norm(dim=-1,keepdim=True).clamp_min(1e-6)).clamp_max(1)).to(z.dtype)
        return y
def objective(net,z,targets):
    m,dx,tr,conf,logits=net(z)
    gt=targets[...,:2]/32
    valid=targets[...,2]
    w=valid*(1+3*gt.norm(dim=-1).clamp_max(1))
    def avg(x,v):return (x*v).sum()/v.sum().clamp_min(1)
    loc=avg(F.smooth_l1_loss(tr,gt,beta=.18,reduction='none').sum(-1),w)
    vis=F.binary_cross_entropy_with_logits(conf,valid)
    coords=net.grid[None,:,None]+gt
    dist=(coords[:,:,:,None]-net.grid).square().sum(-1)
    attn=avg(-((-dist*2).softmax(-1)*logits.log_softmax(-1)).sum(-1),w)
    ends=valid[:,:,0]*valid[:,:,-1]
    y=gt[:,:,-1]-gt[:,:,0]
    # Time reversal negates both the predicted vector and the targets identically.
    signed=avg(F.softplus(-4*dx*y.sign()),ends[...,None]*(y.abs()>.10))
    delta=avg(F.smooth_l1_loss(dx,y,beta=.25,reduction='none').sum(-1),ends*(1+2*y.norm(dim=-1).clamp_max(1)))
    f=(z.float()-net.mu)/net.scale
    target=((-dist[:,:,-1]*2).softmax(-1)@f[:,-1])-((-dist[:,:,0]*2).softmax(-1)@f[:,0])
    appearance=avg((m-target).square().mean(-1),ends)
    return loc+.22*attn+.18*vis+.45*signed+.45*delta+.3*appearance+.02*m.square().mean()
def datasets():
    rows=load('learn.json');archive=np.load('paths.npz')
    p=torch.tensor(archive['paths'],device=device)[:,:,[j for j in range(15)if j!=7]]
    idx=torch.tensor(archive['index'],device=device)
    assert len(p)==1176 and len({r['sha']for r in rows})==196
    assert all(set(r)=={'sha','h','frames','source','fps','n','split'} for r in rows)
    assert all(r['split']==('train' if i<160 else 'validation')for i,r in enumerate(rows))
    return embed(rows),idx,p
def data(feats,ind,paths,rows):
    ids=ind[rows]
    return feats[ids[:,:1],ids[:,1:]],paths[rows]
def extract(z,net,out):
    updated=net.inject(z,out)
    norm=lambda x:(x.float()-net.mu)/net.scale
    return {'raw':norm(z[:,7]),'adapted':norm(updated[:,7]),'difference':norm(z[:,-1])-norm(z[:,0]),'residual':out[0]}
@torch.no_grad()
def ridge(net,feats,ind,paths):
    # Fixed ridge penalty. Fit on the first 120 training clips only, without DAVIS labels.
    net.eval();a={};b={}
    for i in range(0,720,12):
        z,t=data(feats,ind,paths,slice(i,i+12));out=net(z)
        y=(t[:,:,-1,:2]-t[:,:,0,:2])/32
        keep=(t[:,:,-1,2]*t[:,:,0,2]>0)&(y.norm(dim=-1)>.08)
        for key,x in extract(z,net,out).items():
            u=x[keep]
            a[key]=a.get(key,0)+u.T@u
            b[key]=b.get(key,0)+u.T@y[keep]
    return {k:torch.linalg.solve(v+torch.eye(2048,device=device)*(v.trace()/2048*.5+1),b[k]) for k,v in a.items()}
@torch.no_grad()
def diagnose(net,probes,feat,idx,paths):
    result=[]
    for i in range(960,1176,12):
        z,t=data(feat,idx,paths,slice(i,i+12));out=net(z);back=net(z.flip(1))
        assert (back[1]+out[1]).abs().max()<.001
        y=(t[:,:,-1,:2]-t[:,:,0,:2])/32
        ok=(t[:,:,-1,2]*t[:,:,0,2]>0)[...,None]&(y.abs()>.1)
        choices={k:v@probes[k]for k,v in extract(z,net,out).items()}
        choices['head']=out[1];choices['trajectory']=out[2][:,:,-1]-out[2][:,:,0]
        for j in range(12):
            row=dict(clip=(i+j)//6,window=j%6,n=int(ok[j].sum()))
            for k,v in choices.items():row[k]=int(((v[j]*y[j]>0)&ok[j]).sum())
            result.append(row)
    dump('validation.json',result)
    print('validation',{k:sum(x[k]for x in result)for k in result[0]})
def fit():
    assert not Path('movies.json').exists()
    feats,idx,paths=datasets()
    train=feats[:160]
    net=Tracks(train.float().mean((0,1,2)),train.float().std((0,1,2)).clamp_min(.001)).to(device)
    params=sum(p.numel()for p in net.parameters())
    print('params',params)
    assert all(not p.requires_grad for p in model.parameters())
    opt=torch.optim.AdamW(net.parameters(),lr=.00045,weight_decay=.01)
    total=800;t0=time.time();net.train()
    with open('steps.jsonl','w') as f:
        for i in range(total):
            ids=torch.randint(0,960,(12,),device=device)
            z,t=data(feats,idx,paths,ids)
            if i%2:z=z.flip(1);t=t.flip(2)
            lr=.00045*min(1,(i+1)/30)*(.55+.45*math.cos(math.pi*i/total));opt.param_groups[0]['lr']=lr
            opt.zero_grad(set_to_none=True);loss=objective(net,z,t)
            loss.backward()
            norm=nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
            print(json.dumps(dict(step=i+1,loss=float(loss.detach()),norm=float(norm),lr=lr)),file=f)
            if i%100==0:print(i,float(loss.detach()),round(time.time()-t0,2))
    elapsed=time.time()-t0
    probes=ridge(net,feats,idx,paths)
    diagnose(net,probes,feats,idx,paths)
    save_file(net.state_dict(),'tracks.safetensors');save_file({k:v.contiguous()for k,v in probes.items()},'probes.safetensors')
    info=dict(model=name,revision=rev,torch=torch.__version__,transformers=tr.__version__,gpu=torch.cuda.get_device_name(),seed=seed,params=params,steps=total,seconds=elapsed,frozen=True,hashes={k:H(Path(k).read_bytes()) for k in ['tracks.safetensors','probes.safetensors','paths.npz','tracks.py']})
    dump('hardware.json',info)
    pack('fit.zip',['steps.jsonl','hardware.json','validation.json','tracks.safetensors','probes.safetensors'])
    print('FINISHED fit',info)

def get_frames(r):
    b=Path(r['h']+'.jpg').read_bytes();assert H(b)==r['h']
    im=Image.open(io.BytesIO(b)).convert('RGB');assert im.size==(960,384)
    return [im.crop((x,y,x+192,y+128))for y in range(0,384,128)for x in range(0,960,192)]
def anchor_weights(pt):
    x,y=pt
    v=torch.tensor([[max(0.,1-abs(x/32-.5-u))*max(0.,1-abs(y/32-.5-v)) for v in range(4) for u in range(6)]],device=device,dtype=torch.float32)
    return v/v.sum()
@torch.no_grad()
def evaluate():
    meta=load('hardware.json')
    for k in ['tracks.safetensors','probes.safetensors']:assert H(Path(k).read_bytes())==meta['hashes'][k]
    state=load_file('tracks.safetensors',device=device)
    net=Tracks(state['mu'],state['scale']).to(device);net.load_state_dict(state);net.eval()
    probes=load_file('probes.safetensors',device=device)
    movies=load('movies.json');assert all(set(r)=={'id','h','anchor','q'}for r in movies)
    ids=[proc.tokenizer.encode(l,add_special_tokens=False)for l in 'AB']
    assert all(len(x)==1 for x in ids)
    choice=torch.tensor(ids,device=device).flatten()
    t=time.time();print('objects',len(movies))
    def answer(batch):return model(**batch,use_cache=False,logits_to_keep=1).logits[:,-1].index_select(-1,choice).float()
    def observe(m,args,out):
        raw=out.pooler_output
        z=raw.reshape(-1,15,24,2048)
        o=net(z)
        feat=extract(z,net,o)
        changed=net.inject(z,o)
        assert torch.equal(changed[:,:7],z[:,:7])and torch.equal(changed[:,8:],z[:,8:])
        assert not torch.equal(changed[:,7],z[:,7])
        assert (o[1][0]+o[1][1]).abs().max()<.01
        for j in [0,1]:
            item={}
            for k,u in feat.items():item[k]=((w@u[j])@probes[k]*32).flatten().tolist()
            item['head']=(w@o[1][j]*32).flatten().tolist()
            item['path']=(torch.einsum('p,ptc->tc',w[0],o[2][j])*32).tolist()
            item['visibility']=(w@o[3][j].sigmoid()).flatten().tolist()
            item['ratio']=float((changed[j,7]-z[j,7]).float().norm()/z[j,7].float().norm())
            metrics.append(item)
        out.pooler_output=changed.reshape_as(raw)
        return out
    def process(use_images,numbers):
        ims=[];prompts=[]
        for r in rows:
            desc='The target is the object marked by a magenta dot in the middle frame. Use image coordinates, including any camera movement. '
            if numbers:
                x,y=metrics[int(r['rev'])]['head']
                desc+=f'Estimated change of the object center from first to last in pixels. Horizontal {x:+.3f}, vertical {y:+.3f}. Positive horizontal means right. Positive vertical means down. '
            text=desc+r['text']+'\nReply with only A or B.'
            content=[dict(type='text',text=text)]
            if use_images:
                ims.extend(frames[::-1 if r['rev']else 1])
                content=[dict(type='image')for _ in range(15)]+[dict(type='text',text='These 15 frames are in playback order. '+text)]
            prompts.append(proc.apply_chat_template([dict(role='user',content=content)],tokenize=False,add_generation_prompt=True))
        batch=proc(text=prompts,images=ims or None,padding=True,return_tensors='pt',do_resize=False).to(device,dtype=dtype)
        assert ((batch.input_ids==model.config.image_token_id).sum(1)==(360 if use_images else 0)).all()
        return batch,prompts
    with open('predictions.jsonl','w')as f,open('features.jsonl','w')as g:
        for i,movie in enumerate(movies):
            metrics=[];rows=movie['q'];frames=get_frames(movie)
            assert len(rows)==6 and [r['rev']for r in rows]==[False,True]*3
            w=anchor_weights(movie['anchor'])
            b,prompt=process(True,False)
            ans={'original':answer(b)}
            handle=vision.register_forward_hook(observe)
            try:ans['tracks']=answer(b)
            finally:handle.remove()
            if i==0:assert torch.equal(ans['original'],answer(b)) and len(metrics)==2
            both,expl=process(True,True);text,only=process(False,True)
            ans['with_vector']=answer(both);ans['text']=answer(text)
            print(json.dumps(dict(id=movie['id'],h=movie['h'],metrics=metrics)),file=g,flush=True)
            for j,r in enumerate(rows):
                d=dict(**r,id=movie['id'],h=movie['h'],prompt=prompt[j],expl=expl[j],only=only[j])
                for arm,x in ans.items():
                    assert x[j].isfinite().all()
                    d[arm]='AB'[int(x[j].argmax())];d[arm+'_scores']=x[j].tolist()
                print(json.dumps(d),file=f)
            f.flush()
            if i%10==0:print('scored',i,len(movies),round(time.time()-t,1))
    pack('test.zip',['features.jsonl','predictions.jsonl'])
    print('FINISHED test',time.time()-t)

if __name__=='__main__':
    device_name=torch.cuda.get_device_name();print(device_name,torch.__version__,tr.__version__)
    assert any(k in device_name for k in ['A100','H100','L4','RTX PRO 6000','RTX Pro 6000'])
    proc=tr.AutoProcessor.from_pretrained(name,revision=rev,local_files_only=True)
    proc.tokenizer.padding_side='left'
    model=tr.AutoModelForImageTextToText.from_pretrained(name,revision=rev,local_files_only=True,dtype=dtype,device_map={'':'cuda:0'},attn_implementation='sdpa').eval()
    model.requires_grad_(False)
    vision=model.model.visual
    if Path('movies.json').exists():evaluate()
    else:fit()
