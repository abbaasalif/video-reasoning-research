"""Colab GPU runner using Transformers and pinned, public model weights."""
import os,sys,gc,traceback
os.environ['HF_HUB_DISABLE_PROGRESS_BARS']='1'
os.environ['HF_HUB_DISABLE_XET']='1'
from protocol import *
from PIL import Image
import torch,transformers as tr
torch.set_grad_enabled(False)
torch.manual_seed(932)
models={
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
    dtype=torch.bfloat16 if torch.cuda.get_device_capability()[0]>=8 else torch.float16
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
    cap=32
    meta=dict(model=name,revision=rev,device=torch.cuda.get_device_name(),torch=str(torch.__version__),transformers=tr.__version__,dtype=str(dtype),quant='nf4' if 'quantization_config' in conf else 'none',cap=cap)
    print(meta,flush=True)
    def batch(qs,mode):
        video=mode=='video'
        prompts=[];allimgs=[];clips=[];md=[]
        for msg,imgs in qs:
            content=[{'type':'video'}] if video else [{'type':'image'} for f in imgs]
            content.append(dict(type='text',text=msg))
            s=proc.apply_chat_template([dict(role='user',content=content)],tokenize=False,add_generation_prompt=True,**({'reasoning_effort':'low'} if tag=='muse' else {}))
            if tag=='muse':
                assert s.endswith('<|start|>assistant')
                s+=' to=user<|message|>'
            prompts.append(s)
            if video:
                clips.append(np.array([cv.cvtColor(f,cv.COLOR_BGR2RGB) for f in imgs]))
                md.append(dict(fps=4,total_num_frames=len(imgs),duration=len(imgs)/4,frames_indices=np.arange(len(imgs))))
            elif imgs:allimgs.append([Image.fromarray(cv.cvtColor(f,cv.COLOR_BGR2RGB)) for f in imgs])
        args={}
        if video:args=dict(videos=clips,video_metadata=md,do_sample_frames=False)
        elif allimgs:args=dict(images=allimgs if tag=='smol' else [im for group in allimgs for im in group])
        start=time.monotonic()
        b=proc(text=prompts,return_tensors='pt',padding=True,**args).to('cuda',dtype=dtype)
        ids=model.generate(**b,do_sample=False,max_new_tokens=cap)
        result=[]
        for j,(msg,imgs) in enumerate(qs):
            gen=ids[j,b.input_ids.shape[1]:].tolist()
            eos=model.generation_config.eos_token_id
            end=set(eos if isinstance(eos,list) else [eos])
            length=next((i+1 for i,x in enumerate(gen) if x in end),len(gen))
            out=proc.tokenizer.decode(gen[:length],skip_special_tokens=True)
            result.append(dict(**meta,prompt=msg,hashes=[sha(x) for x in imgs],mode=mode,functions=[],output=out,utc=utc(),seconds=round(time.monotonic()-start,3),batch=len(qs),input_tokens=int(b.attention_mask[j].sum()),output_tokens=length,stop='limit' if length==cap and gen[length-1] not in end else 'stop'))
        return result
    done={(x['id'],x['arm']) for x in read(path)}
    arms=['frames','fuse','menu','video','grid','single','guided']
    if '--twins' in sys.argv:arms=['frames','video']
    for arm in arms:
        for n in [8,16]:
            tasks=[r for r in items() if (r['id'],arm) not in done and r['n']==n]
            chunk=(2 if torch.cuda.mem_get_info()[1]<30e9 else 4) if tag=='muse' else 4 if n==16 and arm in ['frames','video','menu','guided'] else 6
            for j in range(0,len(tasks),chunk):
                rs=tasks[j:j+chunk]
                fs=[frames(r) for r in rs]
                cs=batch([first(r,arm,f) for r,f in zip(rs,fs)],arm)
                recs=[]
                groups={}
                for i,(r,c) in enumerate(zip(rs,cs)):
                    t=choose(c['output'],arm,[])
                    recs.append(dict(id=r['id'],arm=arm,tool=t,via='text' if t in ops else 'direct',output=c['output'],calls=[c]))
                    if t in ops:groups.setdefault(t,[]).append(i)
                for t,idx in groups.items():
                    for i,c in zip(idx,batch([follow(rs[i],t,fs[i]) for i in idx],'follow')):
                        recs[i]['calls'].append(c);recs[i]['output']=c['output']
                for row in recs:append(path,row)
                if not j or j+chunk>=len(tasks):print(utc(),tag,arm,n,j+len(rs),cs[0]['input_tokens'],cs[0]['stop'],flush=True)
    print('Finished',tag,flush=True)
if __name__=='__main__':
    if '--twins' in sys.argv:os.chdir('control')
    for tag in [a for a in sys.argv[1:] if a!='--twins']:
        try:run(tag)
        except Exception:traceback.print_exc()
        gc.collect();torch.cuda.empty_cache()
