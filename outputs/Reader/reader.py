"""Paired Qwen3-VL rank-8 query/value LoRA. No QA answer key in the runtime."""
import os,time,hashlib,random,json,math,sys,zipfile
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_PROGRESS_BARS='1',TOKENIZERS_PARALLELISM='false')
import torch,transformers as tr
from torch import nn
from PIL import Image
from safetensors.torch import save_file,load_file
import io
def H(b):return hashlib.sha256(b).hexdigest()
def dump(f,x):Path(f).write_text(json.dumps(x,indent=1))
def load(f):return json.loads(Path(f).read_bytes())
seed=21574
torch.manual_seed(seed)
rng=random.Random(seed)
start=time.time()
name,rev='Qwen/Qwen3-VL-2B-Instruct','89644892e4d85e24eaac8bacfd4f463576704203'
dtype=torch.bfloat16
device=torch.cuda.get_device_name()
assert any(x in device for x in ['L4','A100','H100','RTX PRO 6000','RTX Pro 6000']),device
print(device,torch.__version__,tr.__version__)
proc=tr.AutoProcessor.from_pretrained(name,revision=rev,local_files_only=True)
proc.tokenizer.padding_side='left'
model=tr.AutoModelForImageTextToText.from_pretrained(name,revision=rev,local_files_only=True,dtype=dtype,device_map={'':'cuda:0'},attn_implementation='sdpa').eval()
model.requires_grad_(False)
class LowRank(nn.Module):
    def __init__(self,base):
        super().__init__()
        self.base=base
        self.A=nn.Parameter(torch.empty(8,base.in_features,device='cuda',dtype=torch.float32))
        self.B=nn.Parameter(torch.zeros(base.out_features,8,device='cuda',dtype=torch.float32))
        nn.init.kaiming_uniform_(self.A,a=math.sqrt(5))
        self.active=False
    def forward(self,x):
        y=self.base(x)
        if not self.active:return y
        z=nn.functional.linear(x,self.A.to(x.dtype))
        return y+2*nn.functional.linear(z,self.B.to(x.dtype))
mods={}
for path,m in list(model.named_modules()):
    if '.language_model.layers.' in path and path.endswith(('.self_attn.q_proj','.self_attn.v_proj')):
        mods[path]=LowRank(m)
        model.set_submodule(path,mods[path])
assert len(mods)==2*model.config.text_config.num_hidden_layers and len(mods)>0
params={k:p for k,p in model.named_parameters() if p.requires_grad}
assert all(k.endswith(('.A','.B')) for k in params)
def active(v):
    for m in mods.values():m.active=v
abc=[proc.tokenizer.encode(l,add_special_tokens=False)for l in 'ABC']
assert all(len(v)==1 for v in abc)
tokens=torch.tensor(abc,device='cuda').flatten()
def process(batch):
    imgs=[];prompts=[]
    for r in batch:
        for h in r['hashes']:
            b=Path(h+'.jpg').read_bytes();assert H(b)==h
            imgs.append(Image.open(io.BytesIO(b)).convert('RGB'))
        content=[dict(type='image') for _ in r['hashes']]+[dict(type='text',text=r['prompt'])]
        prompts.append(proc.apply_chat_template([dict(role='user',content=content)],tokenize=False,add_generation_prompt=True))
    return proc(text=prompts,images=imgs or None,padding=True,return_tensors='pt').to('cuda',dtype=dtype)
def scores(b):
    return model(**b,use_cache=False,logits_to_keep=1).logits[:,-1].index_select(-1,tokens).float()
@torch.no_grad()
def paired(rows,file,bs=4):
    t=time.time()
    with open(file+'.tmp','w')as f:
        for j in range(0,len(rows),bs):
            group=rows[j:j+bs];b=process(group);out=[]
            for flag in [False,True]:
                active(flag)
                x=scores(b);assert x.isfinite().all()
                out.append(x.cpu().tolist())
            for i,r in enumerate(group):
                d=dict(r,ntokens=int(b.attention_mask[i].sum()),visual=int((b.input_ids[i]==model.config.image_token_id).sum()))
                for k,val in zip(['original','tuned'],out):
                    d[k]='ABC'[val[i].index(max(val[i]))];d[k+'_logits']=val[i]
                print(json.dumps(d),file=f)
            f.flush()
            if j%48==0:print(file,j,len(rows),round(time.time()-t,2))
    Path(file+'.tmp').replace(file)
    print('complete',file,len(rows),round(time.time()-t,2))
def pack(name,files):
    with zipfile.ZipFile(name+'.tmp','w',8) as z:
        for f in files:z.write(f)
    Path(name+'.tmp').replace(name)
metadata=dict(model=name,revision=rev,seed=seed,torch=str(torch.__version__),transformers=tr.__version__,device=device,dtype=str(dtype),params=sum(p.numel()for p in params.values()),modules=list(mods),rank=8,alpha=16)
print('params',metadata['params'])
if not Path('lora.safetensors').exists():
    rows=load('ssl.json')
    train=[r for r in rows if r['split']=='train']
    val=[r for r in rows if r['split']=='validation']
    assert set(x['source'] for x in train).isdisjoint(x['source'] for x in val)
    rng.shuffle(train)
    opt=torch.optim.AdamW(list(params.values()),lr=8e-5,weight_decay=.01)
    bs=8;steps=math.ceil(len(train)/bs);active(True)
    t=time.time()
    with open('steps.jsonl','w')as log:
        for step in range(steps):
            chunk=train[step*bs:step*bs+bs]
            lr=8e-5*min(1.,(step+1)/10)*(.55+.45*math.cos(math.pi*step/steps))
            opt.param_groups[0]['lr']=lr
            opt.zero_grad(set_to_none=True)
            x=scores(process(chunk))
            y=torch.tensor(['ABC'.index(r['answer']) for r in chunk],device='cuda')
            loss=nn.functional.cross_entropy(x,y)
            loss.backward()
            grad=torch.nn.utils.clip_grad_norm_(list(params.values()),1.,error_if_nonfinite=True)
            opt.step()
            row=dict(step=step,n=len(chunk),lr=lr,loss=loss.item(),grad=grad.item(),correct=int((x.argmax(1)==y).sum()),elapsed=time.time()-t)
            print(json.dumps(row),file=log,flush=True)
            if step%10==0:print(row)
    metadata.update(train=len(train),validation=len(val),training_seconds=time.time()-t,peak_bytes=torch.cuda.max_memory_allocated(),steps=steps)
    save_file({k:p.detach().cpu().contiguous() for k,p in params.items()},'lora.tmp')
    Path('lora.tmp').replace('lora.safetensors')
    metadata['weights']=H(Path('lora.safetensors').read_bytes())
    dump('hardware.json',metadata)
    paired(val,'validation.jsonl',8)
    pack('fit.zip',['validation.jsonl','steps.jsonl','hardware.json','lora.safetensors'])
else:
    assert load('hardware.json')['weights']==H(Path('lora.safetensors').read_bytes())
    state=load_file('lora.safetensors');assert set(state)==set(params)
    with torch.no_grad():
        for k,p in params.items():p.copy_(state[k])
if Path('requests.json').exists():
    paired(load('requests.json'),'predictions.jsonl')
    pack('test.zip',['predictions.jsonl'])
    paired(load('controls.json'),'timelines.jsonl')
    pack('test.zip',['predictions.jsonl','timelines.jsonl'])
    paired(load('rotations.json'),'rotations.jsonl')
    pack('test.zip',['predictions.jsonl','timelines.jsonl','rotations.jsonl'])
print('FINISHED',time.time()-start)
