"""Paired Qwen3-VL visual feature fine-tuning. No QA answer key in the runtime."""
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
vision=model.model.visual
target_names=['model.visual.blocks.%d.attn.proj'%(len(vision.blocks)-1),'model.visual.merger.linear_fc2']
params={n:p for n,p in model.named_parameters() if n.rsplit('.',1)[0] in target_names}
print('dense training',[(n,list(p.shape))for n,p in params.items()])
assert len(params)==4 and all(n.startswith('model.visual.') for n in params)
original={k:p.detach().clone() for k,p in params.items()}
@torch.no_grad()
def swap(weights):
    for k,p in params.items():p.copy_(weights[k])
def zipout(name,files):
    with zipfile.ZipFile(name+'.tmp','w',8)as z:
        for f in files:z.write(f)
    Path(name+'.tmp').replace(name)
def encode(batch):
    crops=[]
    for r in batch:
        b=Path(r['hash']+'.jpg').read_bytes();assert H(b)==r['hash']
        img=Image.open(io.BytesIO(b)).convert('RGB');assert img.size==(576,256)
        for y in [0,128]:
            for x in [0,192,384]:crops.append(img.crop((x,y,x+192,y+128)))
    b=proc.image_processor(images=crops,return_tensors='pt',do_resize=False)
    grid=b['image_grid_thw'].to('cuda')
    assert (grid==torch.tensor([1,8,12],device='cuda')).all()
    return vision(b['pixel_values'].to('cuda',dtype=dtype),grid_thw=grid,return_dict=True).pooler_output.view(len(batch),6,24,-1)
F=nn.functional
def rank_views(z,batch):
    # Cosine similarity averaged over local visual tokens and a global image descriptor.
    z=z.float()
    z=F.normalize(torch.cat([z,z.mean(2,keepdim=True)],dim=2),dim=-1)
    targets=[];queries=[]
    for i,r in enumerate(batch):
        f=r['frames'];x=z[i];task=r['task']
        if task=='near':q=x[2];t=f[2]
        if task=='gap':q=(x[1]+x[2])*.5;t=(f[1]+f[2])*.5
        if task=='direction':q=x[2]+.5*(x[2]-x[1]);t=2*f[2]-f[1]
        targets.append(min(range(3),key=lambda j:abs(f[3+j]-t)))
        queries.append(q)
    query=F.normalize(torch.stack(queries),dim=-1)
    s=(query[:,None]*z[:,3:]).sum(-1)
    scores=(s[:,:,:24].mean(2)+s[:,:,24])*.5
    return scores,torch.tensor(targets,device='cuda')
@torch.no_grad()
def check(val,weights):
    out=[]
    for i in range(0,len(val),12):
        batch=val[i:i+12];swap(original);base=encode(batch);swap(weights);new=encode(batch)
        before,y=rank_views(base,batch);after,_=rank_views(new,batch)
        # The scorer must be equivariant to a cyclic candidate permutation.
        rot=new[:,[0,1,2,4,5,3]]
        rotated,_=rank_views(rot,batch)
        assert torch.allclose(rotated,after[:,[1,2,0]],atol=1e-5)
        align=F.cosine_similarity(base.float(),new.float(),dim=-1).mean((1,2))
        for j,r in enumerate(batch):
            out.append(dict(**r,target=int(y[j]),original=int(before[j].argmax()),tuned=int(after[j].argmax()),scores0=before[j].tolist(),scores1=after[j].tolist(),alignment=float(align[j])))
    Path('validation.jsonl').write_text(''.join(json.dumps(x)+'\n'for x in out))
    print('visual matching',len(out),[sum(r[m]==r['target']for r in out)for m in ['original','tuned']])
def fit():
    rows=load('ssl.json')
    assert all(set(x)=={'frames','source','split','hash','task'} for x in rows)
    train=[x for x in rows if x['split']=='train'];val=[x for x in rows if x['split']=='validation']
    assert {r['source']for r in train}.isdisjoint(r['source']for r in val)
    assert len(train)==943 and len(val)==216
    # Adam operates on full-precision copies of the two dense maps, which are written back after each step.
    master={k:nn.Parameter(p.detach().float().clone()) for k,p in params.items()}
    for p in params.values():p.requires_grad_(True)
    assert {k for k,p in model.named_parameters() if p.requires_grad}==set(params)
    opt=torch.optim.AdamW(list(master.values()),weight_decay=0.)
    bs=12;epochs=2;total=epochs*math.ceil(len(train)/bs)
    step=0;t=time.time()
    with open('steps.jsonl','w')as fp:
        for epoch in range(epochs):
            rng.shuffle(train)
            for j in range(0,len(train),bs):
                group=train[j:j+bs]
                opt.zero_grad(set_to_none=True);model.zero_grad(set_to_none=True)
                lr=4e-5*min(1,(step+1)/10)*(.55+.45*math.cos(math.pi*step/total))
                opt.param_groups[0]['lr']=lr
                with torch.no_grad():
                    swap(original);anchor=encode(group);swap(master)
                z=encode(group)
                logits,y=rank_views(z,group)
                contrast=F.cross_entropy(logits/.055,y)
                drift=1-F.cosine_similarity(z.float(),anchor.float(),dim=-1).mean()
                loss=contrast+1.0*drift
                loss.backward()
                for k,p in params.items():master[k].grad=p.grad.float()
                norms={k:float(p.grad.norm())for k,p in master.items()}
                norm=torch.nn.utils.clip_grad_norm_(list(master.values()),1.,error_if_nonfinite=True)
                opt.step();step+=1
                line=dict(step=step,epoch=epoch+1,n=len(group),loss=float(loss.detach()),drift=float(drift.detach()),lr=lr,grad=float(norm),grad_by_layer=norms,correct=int((logits.argmax(1)==y).sum()),elapsed=round(time.time()-t,2))
                print(json.dumps(line),file=fp,flush=True)
                if step%10==0 or step in [1,total]:print(step,total,line['loss'],line['drift'],line['elapsed'])
    elapsed=time.time()-t
    swap(master)
    learned={k:p.detach().clone()for k,p in params.items()}
    changes={k:dict(changed=int((p!=original[k]).sum()),numel=p.numel(),relative=float((p.float()-original[k].float()).norm()/original[k].float().norm()))for k,p in learned.items()}
    print(changes);assert all(x['changed']>0 for x in changes.values())
    save_file({k:p.cpu().contiguous()for k,p in learned.items()},'visual.safetensors')
    info=dict(model=name,revision=rev,seed=seed,torch=str(torch.__version__),transformers=tr.__version__,device=device,dtype=str(dtype),params=sum(p.numel()for p in params.values()),changes=changes,steps=step,epochs=epochs,train=len(train),validation=len(val),training_seconds=elapsed,peak_bytes=torch.cuda.max_memory_allocated(),weights=H(Path('visual.safetensors').read_bytes()))
    dump('hardware.json',info)
    check(val,learned)
    zipout('fit.zip',['validation.jsonl','steps.jsonl','hardware.json'])
    raw=Path('visual.safetensors').read_bytes()
    for i in range(0,len(raw),7000000):Path('weight%d.bin'%(i//7000000)).write_bytes(raw[i:i+7000000])
if not Path('visual.safetensors').exists():
    assert not Path('requests.json').exists()
    fit();print('FINISHED training');sys.exit()
assert H(Path('visual.safetensors').read_bytes())==load('hardware.json')['weights']
learned=load_file('visual.safetensors',device='cuda:0')
assert set(learned)==set(params)
def active(flag):swap(learned if flag else original)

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
if Path('requests.json').exists():
    rows=load('requests.json')
    main=[r for r in rows if r['arm']=='adapter' and r['id'][-1] in 'xy']
    assert len(main)==128
    others=[r for r in rows if r not in main]
    paired(main+others,'predictions.jsonl')
    paired(load('controls.json'),'timelines.jsonl')
    paired(load('rotations.json'),'rotations.jsonl')
    pack('test.zip',['predictions.jsonl','timelines.jsonl','rotations.jsonl'])
    # Same batching as the first 128 rows, changing just one of the learned maps.
    with torch.no_grad(),open('components.jsonl','w')as f:
        for j in range(0,len(main),4):
            group=main[j:j+4];b=process(group)
            partial=[dict(r,ntokens=int(b.attention_mask[i].sum()),visual=int((b.input_ids[i]==model.config.image_token_id).sum())) for i,r in enumerate(group)]
            for component,tag in [('vision','.blocks.'),('projection','.merger.')]:
                swap({k:learned[k] if tag in k else original[k]for k in params})
                x=scores(b);assert x.isfinite().all()
                for r,l in zip(partial,x.tolist()):
                    r[component+'_logits']=l;r[component]='ABC'[l.index(max(l))]
            for r in partial:print(json.dumps(r),file=f)
            if j%32==0:print('components',j)
    # Negative control: a fixed one-to-one reassignment to an unrelated recording.
    byclip={r['id'][:3]:r['hashes']for r in main}
    mismatched=[]
    for r in main:
        foil='v%02d'%((int(r['id'][1:3])+31)%64)
        mismatched.append(dict(r,hashes=byclip[foil],foil=foil))
    paired(mismatched,'other_video.jsonl')
    pack('test.zip',['predictions.jsonl','timelines.jsonl','rotations.jsonl','components.jsonl','other_video.jsonl'])
# The following independent check uses images only. Remove the printed timestamps completely.
    import numpy as np
    with torch.no_grad(),open('motion.jsonl','w') as f:
        uniform={r['id'][:-1]:r['hashes'] for r in rows if r['arm']=='uniform'}
        assert len(uniform)==64
        for clip,hs in sorted(uniform.items()):
            images=[]
            for h in hs:
                im=Image.open(h+'.jpg').convert('RGB')
                assert im.size==(832,310)
                for top in [0,155]:
                    for left in range(0,832,208):
                        images.append(im.crop((left,top,left+208,top+126)).resize((192,128),Image.Resampling.BILINEAR))
            data=proc.image_processor(images=images,return_tensors='pt',do_resize=False)
            z={}
            for k,w in [('original',original),('tuned',learned)]:
                swap(w)
                z[k]=vision(data['pixel_values'].to('cuda',dtype=dtype),grid_thw=data['image_grid_thw'].to('cuda'),return_dict=True).pooler_output.reshape(16,24,-1)
            rgb=torch.tensor(np.stack([np.asarray(i) for i in images]),device='cuda',dtype=torch.float32).flatten(1)
            for stride,centers in [(1,[4,8,11]),(2,[6,9])]:
                for i in centers:
                    candidates=[i-2*stride,i+2*stride,i+(3 if (i+stride)%2 else -3)*stride]
                    rng.shuffle(candidates)
                    for sign in [1,-1]:
                        ix=[i-sign*stride,i,i+sign*stride]+candidates
                        row=dict(clip=clip,stride=stride,center=i,sign=sign,frames=ix,task='direction')
                        for k in z:
                            s,y=rank_views(z[k][ix].unsqueeze(0),[row])
                            row[k]=int(s.argmax());row['target']=int(y.item());row[k+'_scores']=s[0].tolist()
                        x=rgb[ix];q=x[2]+.5*(x[2]-x[1])
                        row['pixels']=int((x[3:]-q).square().mean(1).argmin())
                        print(json.dumps(row),file=f)
    pack('test.zip',['predictions.jsonl','timelines.jsonl','rotations.jsonl','components.jsonl','other_video.jsonl','motion.jsonl'])

print('FINISHED evaluation',time.time()-start)
