"""Score independent Qwen choices on a Colab GPU. The scoring key never enters this module."""
import os,sys,hashlib,time,platform,json,zipfile,io
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false',HF_HUB_DISABLE_PROGRESS_BARS='1')
import torch,transformers as tr,PIL
from PIL import Image
from questions import blocks,versions,prompt
MODEL='Qwen/Qwen3-VL-2B-Instruct'
REV='89644892e4d85e24eaac8bacfd4f463576704203'
DEVICE='cuda';DTYPE=torch.bfloat16
torch.manual_seed(61543)
torch.set_float32_matmul_precision('high')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def atomic(path,data):
    f=Path(path);tmp=f.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    tmp.replace(f)
def tiles(row):
    b=Path(row['sheet']+'.jpg').read_bytes();assert sha(b)==row['sheet']
    sheet=Image.open(io.BytesIO(b)).convert('RGB')
    assert sheet.size==(960,384)
    return [sheet.crop((x,y,x+192,y+128))for y in range(0,sheet.height,128)for x in range(0,sheet.width,192)]
def checkpoint(meta,start,done=False):
    paths=sorted(Path('records').glob('A*.json'))
    elapsed=time.time()-start
    meta.update(videos=len(paths),decisions=len(paths)*592,complete=done,elapsed_seconds=elapsed,
                peak_allocated_gb=torch.cuda.max_memory_allocated()/1e9)
    # Each recording is a complete JSON list. Write the final small archive atomically.
    with zipfile.ZipFile('axes36.tmp','w',zipfile.ZIP_DEFLATED,compresslevel=3)as z:
        for path in paths:z.write(path)
        z.writestr('runtime.json',json.dumps(meta,indent=1))
    Path('axes36.tmp').replace('axes36.zip')
    atomic('runtime.json',meta)
    print('CHECKPOINT',len(paths),meta['decisions'],round(elapsed,2),'seconds',round(meta['peak_allocated_gb'],3),'GB',done,flush=True)
@torch.inference_mode()
def run():
    start=time.time()
    gpu=torch.cuda.get_device_name()
    print('Device',gpu,torch.__version__,tr.__version__,flush=True)
    assert any(k in gpu for k in ('A100','H100','L4','RTX PRO 6000','RTX Pro 6000'))
    inputs=read('inputs.json')
    assert len(inputs)==len({r['id']for r in inputs})==160
    assert all(set(r)=={'id','sheet','ends'} for r in inputs)
    plan=list(blocks())
    assert len(plan)==148 and len(set(plan))==148
    proc=tr.AutoProcessor.from_pretrained(MODEL,revision=REV,local_files_only=True)
    proc.tokenizer.padding_side='left'
    model=tr.AutoModelForImageTextToText.from_pretrained(MODEL,revision=REV,local_files_only=True,dtype=DTYPE,
                device_map={'':'cuda:0'},attn_implementation='sdpa').eval().requires_grad_(False)
    ids=[proc.tokenizer.encode(c,add_special_tokens=False)for c in 'AB']
    assert all(len(t)==1 for t in ids) and ids[0]!=ids[1]
    choice=torch.tensor(ids,device=DEVICE).flatten()
    hashes={k:sha(Path(k).read_bytes())for k in ['questions.py','reader.py','inputs.json','protocol.md']}
    meta=dict(model=MODEL,revision=REV,gpu=gpu,torch=str(torch.__version__),transformers=tr.__version__,
        python=platform.python_version(),pillow=PIL.__version__,choice_ids=ids,hashes=hashes,
        frozen=not any(p.requires_grad for p in model.parameters()),training=model.training,
        start_unix=start,batch=4,cache=False,dtype=str(model.dtype),attention='sdpa',expected=94720)
    assert meta['frozen']and not meta['training']
    Path('records').mkdir(exist_ok=True)
    saved=sorted(Path('records').glob('A*.json'))
    meta['resumed']=len(saved)
    for i,path in enumerate(saved):
        item=read(path)
        assert path.stem==item['id']==inputs[i]['id'] and item['sheet']==inputs[i]['sheet']
        assert item['hashes']==hashes and len(item['predictions'])==592
    print('Frozen',MODEL,REV,'ready',len(saved),'already complete',flush=True)
    for i,item in enumerate(inputs):
        if i<len(saved):continue
        code=item['id'];h=item['sheet'];ends=item['ends']
        frames=tiles(item)
        visual_list=[im for order,rev in versions()for im in (frames[::-1]if rev else frames)]
        assert len(visual_list)==60
        rows=[]
        for axis,task,arm in plan:
            use_images=not arm.startswith('text_')
            prompts=[]
            for order,rev in versions():
                words=prompt(ends,axis,task,arm,order,rev)
                content=[dict(type='image')for _ in range(15)]if use_images else []
                content.append(dict(type='text',text=words))
                prompts.append(proc.apply_chat_template([dict(role='user',content=content)],tokenize=False,add_generation_prompt=True))
            batch=proc(text=prompts,images=visual_list if use_images else None,padding=True,return_tensors='pt',do_resize=False).to(DEVICE,dtype=DTYPE)
            assert batch.input_ids.shape[0]==4
            assert ((batch.input_ids==model.config.image_token_id).sum(1)==(360 if use_images else 0)).all()
            if use_images:
                assert batch.image_grid_thw.shape==(60,3)
                assert bool((batch.image_grid_thw==torch.tensor([1,8,12],device=DEVICE)).all())
                if len(rows)==0:
                    pixels=batch.pixel_values.reshape(4,15,-1)
                    assert torch.equal(pixels[0],pixels[2])and torch.equal(pixels[1],pixels[3])and torch.equal(pixels[0],pixels[1].flip(0))
            scores=model(**batch,use_cache=False,logits_to_keep=1).logits[:,-1].index_select(-1,choice).float()
            assert bool(torch.isfinite(scores).all())
            counts=batch.attention_mask.sum(1).tolist()
            for (swap,rev),text,pair,n in zip(versions(),prompts,scores.tolist(),counts,strict=True):
                rows.append(dict(id=code,sheet=h,axis=axis,task=task,arm=arm,order=swap,rev=rev,
                                 prompt=text,tokens=n,scores=pair,answer='AB'[int(pair[1]>pair[0])]))
        assert len(rows)==592
        atomic(Path('records')/(code+'.json'),dict(id=code,sheet=h,hashes=hashes,predictions=rows))
        if i==len(saved)or(i+1)%2==0:
            print('Scored',i+1,'of',len(inputs),(i+1)*592,'decisions',round(time.time()-start,1),'s',flush=True)
        if i==len(saved)or(i+1)%8==0:checkpoint(meta,start)
    assert len(list(Path('records').glob('A*.json')))==len(inputs)
    checkpoint(meta,start,True)
    print('FINISHED E36',len(inputs),flush=True)
if __name__=='__main__':run()
