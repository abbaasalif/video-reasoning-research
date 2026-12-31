"""Colab GPU runner using Transformers and pinned, public model weights."""
import os,sys,gc,traceback
os.environ['HF_HUB_DISABLE_PROGRESS_BARS']='1'
os.environ['HF_HUB_DISABLE_XET']='1'
from trial import *
import io
from PIL import Image
import torch,transformers as tr
torch.set_grad_enabled(False)
torch.manual_seed(932)
models={
 'qwen35':('Qwen/Qwen3.5-4B','851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a'),
 'qwen3':('Qwen/Qwen3-VL-2B-Instruct','89644892e4d85e24eaac8bacfd4f463576704203'),
 'qwen25':('Qwen/Qwen2.5-VL-3B-Instruct','66285546d2b821cf421d4f5eb2576359d3770cd3'),
 'smol':('HuggingFaceTB/SmolVLM2-2.2B-Instruct','be92141c8d0ceb98596a923c308ac2bbb4a7c466'),
 'muse':('meta-models/Muse-Glimmer-1.5-30B','4bc2b4050e6e7ea0d989131dbe55d7eb5b1a72aa')}
def run(tag):
    name,rev=models[tag]
    path=Path('runs',tag+'.jsonl')
    print('loading',tag,utc(),flush=True)
    kw=dict(revision=rev,trust_remote_code=False,local_files_only=True)
    proc=tr.AutoProcessor.from_pretrained(name,**kw)
    proc.tokenizer.padding_side='left'
    if tag=='smol':
        proc.image_processor.do_image_splitting=False
        proc.image_processor.size={'longest_edge':384}
    if tag=='muse':
        proc.image_processor.max_image_tokens=256
    dtype=torch.bfloat16 if tag in ('qwen35','muse') and torch.cuda.get_device_capability()[0]>=8 else torch.float16
    conf=dict(dtype=dtype,device_map={'':'cuda:0'},attn_implementation='sdpa')
    if tag=='muse' and torch.cuda.mem_get_info()[1]<66e9:
        conf['quantization_config']=tr.BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_compute_dtype=dtype,bnb_4bit_use_double_quant=True,llm_int8_skip_modules=['lm_head','patch_embedding','model.vision_tower.patch_embedder.patch_embedding'])
    model=tr.AutoModelForImageTextToText.from_pretrained(name,**kw,**conf).eval()
    if tag=='muse':
        # This projection explicitly casts pixel values to its weight dtype.
        # Retain the original BF16 weights even with older bnb exclusion matchers.
        embedder=model.model.vision_tower.patch_embedder
        if embedder.patch_embedding.weight.dtype!=dtype:
            from huggingface_hub import hf_hub_download
            from safetensors import safe_open
            key='model.vision_tower.patch_embedder.patch_embedding.weight'
            index=json.loads(Path(hf_hub_download(name,'model.safetensors.index.json',revision=rev,local_files_only=True)).read_text())['weight_map']
            path0=hf_hub_download(name,index[key],revision=rev,local_files_only=True)
            with safe_open(path0,framework='pt') as fp:
                wt=fp.get_tensor(key)
            bias=embedder.patch_embedding.bias
            proj=torch.nn.Linear(wt.shape[1],wt.shape[0],bias=bias is not None,dtype=dtype,device='cuda')
            proj.weight.copy_(wt)
            if bias is not None:proj.bias.copy_(bias)
            embedder.patch_embedding=proj.eval()
        print('image projection',embedder.patch_embedding.weight.dtype,flush=True)
    cap=8
    meta=dict(model=name,revision=rev,device=torch.cuda.get_device_name(),torch=str(torch.__version__),transformers=tr.__version__,dtype=str(dtype),quant='nf4' if 'quantization_config' in conf else 'none',cap=cap)
    print(meta,flush=True)

    cache=Path('cache')
    from policy import rounds
    for jobs in rounds(path):
        if not jobs:continue
        bs=int(os.environ.get('BATCH',6 if tag=='muse' else 8))
        groups=[]
        bs=1 if tag=='muse' else 2 if tag=='smol' else 4
        for count in sorted({r['arm'] for r in jobs}):
            rows=[r for r in jobs if r['arm']==count]
            groups.extend(rows[j:j+bs] for j in range(0,len(rows),bs))
        for n,group in enumerate(groups):
            cap=64 if group[0]['arm']=='python' else 16
            meta['cap']=cap
            j=sum(len(x) for x in groups[:n])
            inputs=[(r,__import__('policy').read_media(r)) for r in group]
            for r,files in inputs:assert r['hashes']==[hashlib.sha256(b).hexdigest() for b in files]
            prompts=[];images=[]
            for r,files in inputs:
                content=[dict(type='image') for f in files]+[dict(type='text',text=r['prompt'])]
                q=proc.apply_chat_template([dict(role='user',content=content)],tokenize=False,add_generation_prompt=True,**({'reasoning_effort':'low'} if tag=='muse' else {'enable_thinking':False} if tag=='qwen35' else {}))
                if tag=='muse':
                    assert q.endswith('<|start|>assistant')
                    q+=' to=user<|message|>'
                prompts.append(q)
                images.append([Image.open(io.BytesIO(f)).convert('RGB') for f in files])
            start=time.monotonic()
            b=proc.tokenizer(prompts,return_tensors='pt',padding=True,add_special_tokens=False).to('cuda') if not group[0]['hashes'] else proc(text=prompts,images=images if tag=='smol' else [im for arr in images for im in arr],return_tensors='pt',padding=True).to('cuda',dtype=dtype)
            kwargs={}
            if 'allowed' in group[0]:
                def token(c):
                    v=proc.tokenizer.encode(c,add_special_tokens=False)
                    assert len(v)==1 and proc.tokenizer.decode(v).strip()==c
                    return v[0]
                choices=[[token(ch) for ch in r['allowed']] for r in group]
                kwargs['prefix_allowed_tokens_fn']=lambda idx,ids: choices[idx]
                cap=meta['cap']=1
            ids=model.generate(**b,do_sample=False,max_new_tokens=cap,**kwargs)
            for i,(r,_) in enumerate(inputs):
                gen=ids[i,b.input_ids.shape[1]:].tolist()
                eos=model.generation_config.eos_token_id
                end=set(eos if isinstance(eos,list) else [eos])
                length=next((k+1 for k,x in enumerate(gen) if x in end),len(gen))
                out=proc.tokenizer.decode(gen[:length],skip_special_tokens=True)
                append(path,dict(**r,**meta,output=out,utc=utc(),seconds=round(time.monotonic()-start,3),batch=len(inputs),input_tokens=int(b.attention_mask[i].sum()),output_tokens=length,stop='fixed' if cap==1 else 'limit' if length==cap and gen[length-1] not in end else 'stop'))
            if j%20==0 or j+bs>=len(jobs):print(tag,utc(),j+len(inputs),flush=True)
    print('Finished',tag,flush=True)
if __name__=='__main__':run(sys.argv[1])





