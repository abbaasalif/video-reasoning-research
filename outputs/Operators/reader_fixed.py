"""E38. One frozen Qwen forward pass per decision. No cross-prompt reuse."""
from pathlib import Path
import os,sys,json,hashlib,zipfile,time,io,platform
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false',HF_HUB_DISABLE_PROGRESS_BARS='1')
import torch,transformers as tr,PIL
from PIL import Image
from questions import schedule,reverse,prompt,given_frames,prefix
MODEL='Qwen/Qwen3-VL-2B-Instruct'
REVISION='89644892e4d85e24eaac8bacfd4f463576704203'
DTYPE=torch.bfloat16
BATCH=8
BLOCK=16
torch.manual_seed(380629)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(f):return json.loads(Path(f).read_bytes())
def put(name,obj):
    p=Path(name);temp=p.with_suffix('.tmp')
    temp.write_bytes((json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    temp.replace(p)
def frames(r):
    b=Path(r['sheet']+'.jpg').read_bytes();assert sha(b)==r['sheet']
    im=Image.open(io.BytesIO(b)).convert('RGB')
    assert im.size==(960,384)
    return [im.crop((x,y,x+192,y+128))for y in range(0,384,128)for x in range(0,960,192)]
def save(meta,n,done):
    start=(n-1)//BLOCK*BLOCK
    key=f'block{start//BLOCK+1:02d}.zip'
    name=Path(key)
    with zipfile.ZipFile(key+'.tmp','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for j in range(start+1,n+1):z.write(f'records/O{j:03}.json')
    Path(key+'.tmp').replace(name)
    meta['blocks'][key]={'sha256':sha(name.read_bytes()),'last':n,'size':name.stat().st_size}
    meta.update(videos=n,decisions=720*n,elapsed=time.time()-meta['start_unix'],
                peak_gb=torch.cuda.max_memory_allocated()/1e9,complete=bool(done))
    put('runtime.json',meta)
    print('CHECKPOINT',n,meta['decisions'],round(meta['elapsed'],1),'seconds',round(meta['peak_gb'],2),'GB',done,flush=True)
@torch.inference_mode()
def main():
    t=time.time();gpu=torch.cuda.get_device_name()
    print('Device',gpu,torch.__version__,tr.__version__,flush=True)
    assert any(s in gpu.lower()for s in ('l4','a100','h100','rtx pro 6000'))
    src=read('inputs.json');assert len(src)==256 and len(set(s['sheet']for s in src))==len(src)
    assert all(set(r)=={'id','events','frames','pair','menus','sheet'}for r in src)
    plan=list(schedule());assert len(plan)==len(set(plan))==720
    proc=tr.AutoProcessor.from_pretrained(MODEL,revision=REVISION,local_files_only=True)
    proc.tokenizer.padding_side='left'
    all_options=sorted({tok for r in src for args in plan for tok in prompt(r,*args)[1]})
    ids={k:proc.tokenizer.encode(k,add_special_tokens=False)for k in all_options}
    print('Answer vocabulary',ids,flush=True)
    assert all(len(t)==1 for t in ids.values())
    for p in ('start','end','length','count','min','max'):
        for suffix_token in ((' min',' max')if p not in ('min','max')else(' start',' end',' length',' count')):
            assert proc.tokenizer.encode(p+suffix_token,add_special_tokens=False)==ids[p]+ids[suffix_token]
    vocab={k:v[0] for k,v in ids.items()};assert len(vocab)==len(set(vocab.values()))
    model=tr.AutoModelForImageTextToText.from_pretrained(MODEL,revision=REVISION,local_files_only=True,dtype=DTYPE,
                   device_map={'':'cuda:0'},attn_implementation='sdpa').eval().requires_grad_(False)
    hashes={k:sha(Path(k).read_bytes())for k in ('inputs.json','reader.py','questions.py','protocol.md','preflight.json')}
    meta=dict(model=MODEL,revision=REVISION,gpu=gpu,torch=str(torch.__version__),transformers=tr.__version__,
              python=platform.python_version(),pillow=PIL.__version__,vocab=vocab,hashes=hashes,
              frozen=not any(x.requires_grad for x in model.parameters()),training=model.training,
              batch=BATCH,cache=False,attention='sdpa',dtype=str(model.dtype),start_unix=t,expected=184320,
              blocks={},block_size=BLOCK,seed=380629)
    assert meta['frozen'] and not meta['training']
    Path('records').mkdir(exist_ok=True)
    old=sorted(Path('records').glob('O*.json'))
    for j,path in enumerate(old):
        r=read(path)
        assert r['id']==src[j]['id']==path.stem and r['hashes']==hashes and r['sheet']==src[j]['sheet']and len(r['decisions'])==720
    assert len(old)<256
    meta['resumed']=len(old)
    for n in range(BLOCK,len(old)+1,BLOCK):save(meta,n,False)
    print('Frozen',MODEL,REVISION,'resuming after',len(old),flush=True)
    for j,r in enumerate(src):
        if j<len(old):continue
        assert r['id']==f'O{j+1:03}'
        images=frames(r)
        records=[None]*len(plan)
        for hasimg in (True,False):
            queue=[(ix,args)for ix,args in enumerate(plan)if given_frames(args[1])==hasimg]
            for offset in range(0,len(queue),BATCH):
                block=queue[offset:offset+BATCH];texts=[];opts=[];all_images=[]
                for ix,args in block:
                    question,alternatives=prompt(r,*args)
                    parts=[{'type':'image'}for _ in images]if hasimg else []
                    if hasimg:all_images.extend(images[::-1]if reverse(args[0])else images)
                    parts.append({'type':'text','text':question})
                    texts.append(proc.apply_chat_template([{'role':'user','content':parts}],tokenize=False,add_generation_prompt=True)+prefix(args[-1]))
                    opts.append(alternatives)
                batch=proc(text=texts,images=all_images if hasimg else None,padding=True,return_tensors='pt',do_resize=False).to('cuda',dtype=DTYPE)
                assert batch.input_ids.shape[0]==len(block)
                assert ((batch.input_ids==model.config.image_token_id).sum(1)==(360 if hasimg else 0)).all()
                if hasimg:
                    assert batch.image_grid_thw.shape==(len(block)*15,3)and bool((batch.image_grid_thw==torch.tensor([1,8,12],device='cuda')).all())
                    px=batch.pixel_values.reshape(len(block),15,-1)
                    if offset==0:original=px[0].clone()
                    ref=torch.stack([original.flip(0)if reverse(args[0])else original for _,args in block])
                    assert torch.equal(px,ref)
                for ii,(_,args)in enumerate(block):
                    p=prefix(args[-1])
                    if p:assert int(batch.input_ids[ii,-1])==vocab[p]
                out=model(**batch,use_cache=False,logits_to_keep=1).logits[:,-1]
                indices=torch.tensor([[vocab[x]for x in al]+[vocab[al[-1]]]*(8-len(al))for al in opts],device=out.device)
                scores=out.gather(1,indices).float()
                high,best=out.max(dim=1)
                assert torch.isfinite(scores).all() and torch.isfinite(high).all()
                lengths=batch.attention_mask.sum(1).tolist()
                for (idx,args),text,valid,logits,top,tok,n in zip(block,texts,opts,scores.tolist(),high.float().tolist(),best.tolist(),lengths,strict=True):
                    vals=logits[:len(valid)]
                    records[idx]=dict(slot=idx,key=list(args),prompt=text,options=valid,logits=vals,choice=valid[vals.index(max(vals))],
                                      tokens=n,top_id=tok,top_text=proc.tokenizer.decode([tok]),top_logit=top)
        assert all(records)
        put(f"records/{r['id']}.json",dict(id=r['id'],sheet=r['sheet'],hashes=hashes,decisions=records))
        n=j+1
        print('Scored',n,'of',len(src),n*720,'decisions',round(time.time()-t,1),'seconds',flush=True)
        if n==len(old)+1 or n%4==0:save(meta,n,n==len(src))
    print('FINISHED E38',flush=True)
if __name__=='__main__':main()
