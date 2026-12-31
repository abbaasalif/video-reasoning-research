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
    path=Path('final',tag+'.jsonl')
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
    cap=24
    meta=dict(model=name,revision=rev,device=torch.cuda.get_device_name(),torch=str(torch.__version__),transformers=tr.__version__,dtype=str(dtype),quant='nf4' if 'quantization_config' in conf else 'none',cap=cap)
    print(meta,flush=True)

    cache=Path('cache')
    done={(r['id'],r['arm']) for r in records(path)}
    from evaluate import run_batches,media
    def batch(tasks,a,msgs,code):
        cap=2
        video=a in 'AB'
        inputs=[];clips=[];md=[];prompts=[]
        for uid,msg in zip(tasks,msgs):
            imgs=media(uid,a)
            content=[{'type':'video'}] if video else [{'type':'image'} for f in imgs]
            content.append(dict(type='text',text=msg))
            txt=proc.apply_chat_template([dict(role='user',content=content)],tokenize=False,add_generation_prompt=True,**({'reasoning_effort':'low'} if tag=='muse' else {'enable_thinking':False} if tag=='qwen35' else {}))
            if tag=='muse':txt+=' to=user<|message|>'
            prompts.append(txt)
            if video:
                clips.append(np.ascontiguousarray(imgs[:,:,:,::-1]))
                md.append(dict(fps=2,total_num_frames=20,duration=10.,frames_indices=np.arange(20)))
            else:inputs.append([Image.fromarray(im[:,:,::-1]) for im in imgs])
        args=dict(videos=clips,video_metadata=md,do_sample_frames=False) if video else dict(images=inputs if tag=='smol' else [im for arr in inputs for im in arr])
        start=time.monotonic()
        b=proc(text=prompts,return_tensors='pt',padding=True,**args).to('cuda',dtype=dtype)
        ids=model.generate(**b,do_sample=False,min_new_tokens=2,max_new_tokens=2,prefix_allowed_tokens_fn=lambda i,prefix:allowed)
        ans=[]
        for i,msg in enumerate(msgs):
            gen=ids[i,b.input_ids.shape[1]:].tolist()
            eos=model.generation_config.eos_token_id
            end=set(eos if isinstance(eos,list) else [eos])
            length=next((k+1 for k,x in enumerate(gen) if x in end),len(gen))
            out=proc.tokenizer.decode(gen[:length],skip_special_tokens=True)
            ans.append(dict(**{**meta,'cap':cap},prompt=msg,code=code,output=out,utc=utc(),seconds=round(time.monotonic()-start,3),batch=len(tasks),input_tokens=int(b.attention_mask[i].sum()),output_tokens=length,stop='forced_pair'))
        return ans
    import numpy as np
    from protocol import formatting,digest
    tokens=[proc.tokenizer.encode(c,add_special_tokens=False) for c in 'RGBY']
    assert all(len(x)==1 for x in tokens)
    allowed=[x[0] for x in tokens]
    path=Path('forced',tag+'.jsonl')
    raw=records(Path('final',tag+'.jsonl'))
    assert len(raw)==216
    done={(r['id'],r['arm']) for r in records(path)}
    for arm in 'YDEG':
        items=[x for x in raw if x['arm']==arm and (x['id'],arm) not in done]
        for j in range(0,len(items),4):
            group=items[j:j+4]
            uids=[r['id'] for r in group]
            msgs=[r['calls'][-1]['prompt'].replace(formatting,'Give your best guess even if uncertain. Reply with exactly two letters from R G B Y, first BEFORE then AFTER.') for r in group]
            assert all('best guess' in m for m in msgs)
            for uid,row,answer in zip(uids,group,batch(uids,arm,msgs,False)):
                assert row['hash']==digest(media(uid,arm))
                assert len(answer['output'].strip())==2
                append(path,dict(id=uid,arm=arm,hash=row['hash'],tokens=allowed,**answer))
        print(tag,arm,len(records(path)),flush=True)
if __name__=='__main__':run(sys.argv[1])
