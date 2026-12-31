"""Frozen Qwen3-VL plus a trainable spatiotemporal residual between vision merger and language model."""
import os,sys,json,time,math,hashlib,random,zipfile,io
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false',HF_HUB_DISABLE_PROGRESS_BARS='1')
import numpy as np,torch,transformers as tr
from torch import nn
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from PIL import Image
seed=541217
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
class Joint(nn.Module):
    def __init__(self,mu,sigma):
        super().__init__()
        self.register_buffer('mu',mu)
        self.register_buffer('sigma',sigma)
        h=128
        self.project=nn.Linear(2048,h)
        self.delta=nn.Linear(2048,h,bias=False)
        self.loc=nn.Parameter(.02*torch.randn(1,1,24,h))
        self.time=nn.Parameter(.02*torch.randn(1,16,1,h))
        self.conv=nn.Sequential(nn.Conv3d(h,h,3,padding=1,groups=h),nn.GELU(),nn.Conv3d(h,h,1))
        self.blocks=nn.ModuleList([nn.TransformerEncoderLayer(h,4,256,dropout=0.,activation='gelu',batch_first=True,norm_first=True)for _ in range(2)])
        self.norm=nn.LayerNorm(h)
        self.out=nn.Linear(h,2048)
        nn.init.zeros_(self.out.weight);nn.init.zeros_(self.out.bias)
        self.order=nn.Sequential(nn.Linear(h,64),nn.GELU(),nn.Linear(64,1))
    def scale(self,x):return (x.float()-self.mu)/self.sigma
    def forward(self,x):
        # x [B,16,24,2048]. The local control runs on repeated copies of one frame in a separate pass.
        b,t,p,d=x.shape
        assert (t,p,d)==(16,24,2048)
        h=self.project(x)+self.delta(x-x.mean(1,keepdim=True))+self.loc+self.time
        v=h.reshape(b,t,4,6,128).permute(0,4,1,2,3)
        h=h+self.conv(v).permute(0,2,3,4,1).reshape(b,t,p,128)
        h=h.flatten(1,2)
        for block in self.blocks:h=block(h)
        h=self.norm(h.view(b,t,p,128))
        return x+self.out(h),self.order(h.mean(2)).squeeze(-1)
    def adapt(self,x):
        u=self.scale(x);z,_=self(u)
        return (x.float()+(z-u)*self.sigma).to(x.dtype)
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
def sample(data,n,gen):
    draw=lambda m:torch.randint(m,(n,),generator=gen)
    start=draw(11)
    stop=29+draw(11)
    pos=(start[:,None]+torch.linspace(0,1,16)[None,:]*(stop-start)[:,None]).round().long()
    pos=torch.where((draw(2)>0)[:,None],pos,pos.flip(1))
    return data[draw(len(data))[:,None],pos]
def corrupt(x,gen):
    b,t,p,d=x.shape
    rand=lambda *a:torch.rand(*a,device=device,generator=gen)
    # A mixture of contiguous time holes, small region holes and swaps.
    idx=torch.arange(16,device=device)[None,:].repeat(b,1)
    ab=rand(b,16).argsort(1)[:,:2]
    idx.scatter_(1,ab,ab.flip(1))
    jump=idx!=torch.arange(16,device=device)
    mixed=x[torch.arange(b,device=device)[:,None],idx]
    hole=(rand(b,t,p,1)<.14)|(rand(b,t,1,1)<.10)
    # Replacement uses only positions that remain visible in the mixed sequence.
    avg=(mixed*(~hole)).sum(1,keepdim=True)/(~hole).sum(1,keepdim=True).clamp_min(1)
    inp=torch.where(hole,avg,mixed)
    return inp,hole.squeeze(-1),jump
def objective(net,x,g):
    x=net.scale(x)
    u,hole,jump=corrupt(x,g)
    z,logits=net(u)
    err=(z-x).square().mean(-1)
    miss=hole|jump.unsqueeze(-1)
    rec=(err*(1+4*miss.float())).mean()
    # Predict the uncorrupted time by matching each hidden token against all times at the same location.
    q=F.normalize(z-z.mean(1,keepdim=True),dim=-1)
    k=F.normalize(x-x.mean(1,keepdim=True),dim=-1)
    sim=(q.transpose(1,2)@k.transpose(1,2).transpose(-1,-2))/.12
    target=torch.arange(16,device=device).view(1,1,16).expand(sim.shape[:-1])
    mask=hole.transpose(1,2)
    ce=F.cross_entropy(sim.flatten(0,2),target.flatten(),reduction='none').reshape_as(mask)
    retrieval=(ce*mask).sum()/mask.sum().clamp_min(1)
    swap=F.binary_cross_entropy_with_logits(logits,jump.float(),pos_weight=x.new_tensor(7.))
    return rec+.12*retrieval+.12*swap
@torch.no_grad()
def diagnose(net,data):
    net.eval();g=torch.Generator(device=device).manual_seed(91237)
    stats=[]
    for j in range(4):
        idx=torch.linspace(j,39-j,16).round().long()
        if j%2:idx=idx.flip(0)
        for i in range(0,len(data),6):
            x=net.scale(data[i:i+6,idx]);u,hole,jump=corrupt(x,g)
            z,logits=net(u)
            clean,_=net(x)
            base=(x-u).square().mean(-1)
            loss=(x-z).square().mean(-1)
            cos=F.cosine_similarity(clean*net.sigma+net.mu,x*net.sigma+net.mu,dim=-1).mean((1,2))
            detect=logits.topk(2,1).indices
            hits=jump.gather(1,detect).sum(1)
            for a in range(len(x)):
                stats.append(dict(index=i+a,window=j,base=float(base[a][hole[a]].mean()),joint=float(loss[a][hole[a]].mean()),swap_hits=int(hits[a]),alignment=float(cos[a])))
    return stats
def fit():
    assert not Path('questions.json').exists()
    rows=load('learn.json')
    assert all(set(r)=={'n','h','sha','frames','fps','source','split'}for r in rows)
    assert len({r['sha'] for r in rows})==len(rows)==196
    train=embed([r for r in rows if r['split']=='train'])
    valid=embed([r for r in rows if r['split']=='validation'])
    assert len(train)==160 and len(valid)==36
    mu=train.float().mean((0,1,2))
    sigma=train.float().std((0,1,2)).clamp_min(.001)
    net=Joint(mu,sigma).to(device)
    print('params',sum(p.numel() for p in net.parameters()))
    frozen=all(not p.requires_grad for p in model.parameters());assert frozen
    opt=torch.optim.AdamW(net.parameters(),lr=.0006,weight_decay=.01)
    nav=torch.Generator().manual_seed(seed);g=torch.Generator(device=device).manual_seed(seed)
    total=600
    prev=diagnose(net,valid)
    t=time.time();net.train()
    with open('steps.jsonl','w')as f:
        for i in range(total):
            x=sample(train,8,nav)
            opt.zero_grad(set_to_none=True)
            lr=.0006*min(1,(i+1)/30)*(.55+.45*math.cos(math.pi*i/total));opt.param_groups[0]['lr']=lr
            loss=objective(net,x,g)
            loss.backward()
            norm=nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
            print(json.dumps(dict(step=i+1,loss=float(loss.detach()),norm=float(norm),lr=lr)),file=f)
            if i%50==0:print('step',i,float(loss.detach()),round(time.time()-t,1))
    elapsed=time.time()-t
    post=diagnose(net,valid)
    assert all(a['base']==b['base']for a,b in zip(prev,post))
    dump('validation.json',post)
    save_file(net.state_dict(),'joint.safetensors')
    info=dict(model=name,revision=rev,device=torch.cuda.get_device_name(),torch=torch.__version__,transformers=tr.__version__,seed=seed,steps=total,batch=8,train=len(train),validation=len(valid),frozen=frozen,params=sum(p.numel()for p in net.parameters()),seconds=elapsed,weights=H(Path('joint.safetensors').read_bytes()),code=H(Path('joint.py').read_bytes()))
    dump('hardware.json',info)
    pack('fit.zip',['steps.jsonl','validation.json','joint.safetensors','hardware.json'])
    print('FINISHED fit',info)

def check_context(net,z):
    # Compare a true joint pass with a control in which each frame sees only copies of itself.
    independent=net.adapt(z[0,:,None].expand(16,16,24,2048))
    diag=torch.arange(16,device=device)
    local=independent[diag,diag].unsqueeze(0)
    joint=net.adapt(z)
    perm=torch.tensor([4,7,15,6,2,13,9,10,14,0,3,11,12,8,5,1],device=device)
    untimed=net.adapt(z[:,perm])[:,perm.argsort()]
    def size(x):return float((x.float().norm()/z.float().norm()))
    return dict(change=size(joint-z),context=size(joint-local),order=size(joint-untimed))
def evaluate():
    meta=load('hardware.json')
    assert H(Path('joint.safetensors').read_bytes())==meta['weights']
    state=load_file('joint.safetensors',device=device)
    net=Joint(state['mu'],state['sigma']).to(device)
    net.load_state_dict(state,strict=True);net.eval()
    q=load('questions.json')
    assert all(set(r)=={'id','video','question','rev','n'} for r in q)
    exam={r['video']:r for r in load('test.json')}
    print('questions',len(q),'clips',len(exam))
    ids=[proc.tokenizer.encode(l,add_special_tokens=False) for l in 'ABCD']
    assert all(len(x)==1 for x in ids)
    idx=torch.tensor(ids,device=device).flatten()
    def prompt(r):
        text='These 16 silent video frames are in playback order at equal time intervals. '+r['question']+'\nGive only the letter of the correct option.'
        content=[dict(type='image') for i in range(16)]+[dict(type='text',text=text)]
        return proc.apply_chat_template([{'role':'user','content':content}],tokenize=False,add_generation_prompt=True)
    def adapt(m,args,out):
        raw=out.pooler_output
        assert raw.shape==(len(group)*384,2048)
        z=raw.reshape(len(group),16,24,2048)
        if mode=='joint':
            for i,r in enumerate(group):
                if r['video']not in checks and not r['rev']:
                    checks[r['video']]=check_context(net,z[i:i+1])
            out.pooler_output=net.adapt(z).reshape_as(raw)
        elif mode=='static':
            temp=[]
            for i,r in enumerate(group):
                k=r['video'],r['rev']
                if k not in cache:
                    repeated=z[i,:,None].expand(16,16,24,2048)
                    a=torch.arange(16,device=device)
                    cache[k]=net.adapt(repeated)[a,a]
                temp.append(cache[k])
            out.pooler_output=torch.stack(temp).reshape_as(raw)
        assert not torch.equal(raw,out.pooler_output)
        return out
    checks={};cache={};t=time.time()
    images={v:tiles(r)for v,r in exam.items()}
    def logits(b):
        return model(**b,use_cache=False,logits_to_keep=1).logits[:,-1].index_select(-1,idx).float()
    with torch.no_grad(),open('predictions.jsonl','w')as f:
        for j in range(0,len(q),6):
            group=q[j:j+6];ims=[im for r in group for im in images[r['video']][::-1 if r['rev']else 1]]
            b=proc(text=[prompt(r)for r in group],images=ims,padding=True,return_tensors='pt',do_resize=False).to(device,dtype=dtype)
            assert (b.image_grid_thw==torch.tensor([1,8,12],device=device)).all(),b.image_grid_thw[:3]
            assert ((b.input_ids==model.config.image_token_id).sum(1)==384).all()
            answers={'original':logits(b)}
            h=vision.register_forward_hook(adapt)
            try:
                for mode in ['joint','static']:
                    answers[mode]=logits(b)
            finally:h.remove()
            if j==0:
                assert torch.equal(answers['original'],logits(b))
                assert not torch.equal(answers['original'],answers['joint'])
            for i,r in enumerate(group):
                a=dict(**r,h=exam[r['video']]['h'],prompt=prompt(r),visual=384)
                for mode,x in answers.items():
                    s=x[i,:r['n']];assert s.isfinite().all()
                    a[mode]='ABCD'[int(s.argmax())];a[mode+'_scores']=s.tolist()
                print(json.dumps(a),file=f)
            f.flush()
            if j%60==0:print('scored',j,len(q),round(time.time()-t,1))
    assert len(checks)==len(exam)
    dump('effects.json',checks)
    pack('test.zip',['effects.json','predictions.jsonl'])
    print('FINISHED test',time.time()-t)
if __name__=='__main__':
    device_name=torch.cuda.get_device_name();print(device_name,torch.__version__,tr.__version__)
    assert any(k in device_name for k in ['A100','H100','L4','RTX PRO 6000','RTX Pro 6000'])
    proc=tr.AutoProcessor.from_pretrained(name,revision=rev,local_files_only=True)
    proc.tokenizer.padding_side='left'
    model=tr.AutoModelForImageTextToText.from_pretrained(name,revision=rev,local_files_only=True,dtype=dtype,device_map={'':'cuda:0'},attn_implementation='sdpa').eval()
    model.requires_grad_(False)
    vision=model.model.visual
    if Path('questions.json').exists():evaluate()
    else:fit()
