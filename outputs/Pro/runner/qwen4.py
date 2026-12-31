"""Native-video and board inference using the official FP8 checkpoint."""
from trial import *
import io
import numpy as np
from PIL import Image
name='Qwen/Qwen4-35B-A3B-FP8'
rev='96ea0a8503cae69ab63ba4710bce595e50d2998e'
processor='huggingface/Qwen4-35B-A3B-processor'
pr='97188f0b9395837c8d11643d09670291a9634dea'
def run():
    import torch,transformers as tr
    torch.set_grad_enabled(False)
    torch.manual_seed(932)
    proc=tr.AutoProcessor.from_pretrained(processor,revision=pr,trust_remote_code=False)
    proc.tokenizer.padding_side='left'
    print('processor',type(proc).__name__,tr.__version__,flush=True)
    model=tr.AutoModelForMultimodalLM.from_pretrained(name,revision=rev,device_map={'':'cuda:0'},dtype=torch.bfloat16,trust_remote_code=False).eval()
    print('model',type(model).__name__,torch.cuda.mem_get_info(),flush=True)
    cap=8
    meta=dict(model=name,revision=rev,processor=processor,processor_rev=pr,device=torch.cuda.get_device_name(),torch=str(torch.__version__),transformers=tr.__version__,dtype='torch.bfloat16',quant='fp8',cap=cap,reasoning_effort='off')
    def batch(rows,video):
        texts=[];ims=[];vid=[]
        for r in rows:
            a=[]
            for h in r['hashes']:
                b=(Path('video' if video else 'cache')/(h+'.jpg')).read_bytes()
                assert hashlib.sha256(b).hexdigest()==h
                a.append(Image.open(io.BytesIO(b)).convert('RGB'))
            if video:
                vid.append(np.stack([np.asarray(im) for im in a]))
                parts=[dict(type='video')]
            else:
                ims.extend(a);parts=[dict(type='image') for _ in a]
            parts.append(dict(type='text',text=r['prompt']))
            texts.append(proc.apply_chat_template([dict(role='user',content=parts)],reasoning_effort='off',tokenize=False,add_generation_prompt=True))
        start=time.monotonic()
        kwargs=dict(images=ims) if ims else dict(videos=vid,do_sample_frames=False,video_metadata=[dict(total_num_frames=32,fps=2.0,duration=16.,frames_indices=list(range(32))) for v in vid])
        b=proc(text=texts,padding=True,return_tensors='pt',**kwargs).to('cuda',dtype=torch.bfloat16)
        grid=b['video_grid_thw' if video else 'image_grid_thw'].tolist()
        if video:assert len(grid)==len(rows) and all(g[0]==16 for g in grid),grid
        ids=model.generate(**b,do_sample=False,max_new_tokens=cap)
        results=[]
        for i,r in enumerate(rows):
            gen=ids[i,b.input_ids.shape[1]:].tolist()
            eos=model.generation_config.eos_token_id
            end=set(eos if isinstance(eos,list) else [eos])
            length=next((k+1 for k,x in enumerate(gen) if x in end),len(gen))
            out=proc.tokenizer.decode(gen[:length],skip_special_tokens=True)
            results.append(dict(**r,**meta,output=out,grid=grid[i] if video else grid[2*i:2*i+2],utc=utc(),seconds=round(time.monotonic()-start,3),batch=len(rows),input_tokens=int(b.attention_mask[i].sum()),output_tokens=length,stop='limit' if length==cap and gen[length-1] not in end else 'stop'))
        return results
    for tag in sys.argv[1:] or ['native','qwen4']:
        video=tag=='native'
        path=Path('runs',tag+'.jsonl')
        done={(r['id'],r['arm']) for r in records(path)}
        jobs=sorted([r for r in records(Path('native.jsonl' if video else 'requests.jsonl')) if (r['id'],r['arm']) not in done],key=lambda row:len(row['prompt']))
        bs=int(os.environ.get('BATCH','4'));j=0
        while j<len(jobs):
            try:arr=batch(jobs[j:j+bs],video)
            except torch.OutOfMemoryError:
                if bs==1:raise
                bs=max(1,bs//2);torch.cuda.empty_cache();continue
            for result in arr:append(path,result)
            if not j or (j+len(arr))%16==0:print(utc(),tag,j+len(arr),arr[0]['grid'],[x['output'][:15] for x in arr],flush=True)
            j+=len(arr)
        print('Finished',tag,flush=True)
if __name__=='__main__':run()
