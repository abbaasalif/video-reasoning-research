"""Frozen Qwen scoring, no training. Designed to run in the unpacked Colab exam directory."""
import os,sys,hashlib,json,time,platform,contextlib,zipfile
from pathlib import Path
from unittest.mock import patch
from tracks import Tracks,torch,dtype,device,name,rev,tr,H,get_frames,load,dump,pack,load_file
from prompts import conditions,stimulus,ARMS
from guided import observe
import PIL
BATCH=int(os.environ.get('E35_BATCH','16'))
FULL=os.environ.get('E35_FULL','0')=='1'
assert BATCH>0 and BATCH%2==0
def reduce_batch(x,index):
    """Select the order for each item. Raw features and every deep visual layer keep their alignment."""
    if torch.is_tensor(x):
        assert len(x)%2==0
        shape=x.shape[1:]
        return x.reshape(2,-1,*shape).index_select(0,index.to(x.device)).reshape(-1,*shape)
    if isinstance(x,(tuple,list)):return type(x)(reduce_batch(t,index)for t in x)
    if x is None:return None
    raise TypeError(type(x))
def make_out(original,index):
    return type(original)(**{k:reduce_batch(v,index)for k,v in original.items()})
def pack_results(done=False):
    # A JSONL line is an object, so interruption cannot leave a seemingly complete single condition.
    paths=sorted(Path('records').glob('*.json'))
    with open('features.jsonl','w')as f,open('predictions.jsonl','w')as g:
        for p in paths:
            record=load(p)
            print(json.dumps(record['features'],separators=(',',':')),file=f)
            for row in record['predictions']:print(json.dumps(row,separators=(',',':')),file=g)
    runtime.update(objects=len(paths),complete=done,elapsed_s=time.time()-start,
            peak_allocated_gb=torch.cuda.max_memory_allocated()/1e9)
    dump('runtime.json',runtime)
    pack('motion35.zip',['features.jsonl','predictions.jsonl','runtime.json'])
@torch.inference_mode()
def evaluate():
    global runtime
    movies=load('movies.json')
    assert all(set(row)=={'id','h','anchor','axes'}for row in movies)
    by_id={r['id']:r for r in movies}
    pair_checks=0
    for code,m in by_id.items():
        if code.startswith('S')and code.endswith('a'):
            left=get_frames(m);right=get_frames(by_id[code[:-1]+'b'])
            assert [i for i,(x,y)in enumerate(zip(left,right))if x.tobytes()!=y.tobytes()]==[7]
            pair_checks+=1
    assert pair_checks==64 and len(movies)==288
    print('Pixel-verified target pairs',pair_checks,flush=True)
    diags=load('diagnostic.json')
    meta=load('hardware.json')
    assert (meta['model'],meta['revision'])==(name,rev)
    for k in ['tracks.py','tracks.safetensors']:assert H(Path(k).read_bytes())==meta['hashes'][k]
    state=load_file('tracks.safetensors',device=device)
    net=Tracks(state['mu'],state['scale']).to(device);net.load_state_dict(state);net.eval();net.requires_grad_(False)
    assert sum(p.numel()for p in net.parameters())==meta['params']==944739
    proc=tr.AutoProcessor.from_pretrained(name,revision=rev,local_files_only=True)
    proc.tokenizer.padding_side='left'
    model=tr.AutoModelForImageTextToText.from_pretrained(name,revision=rev,local_files_only=True,dtype=dtype,device_map={'':'cuda:0'},attn_implementation='sdpa').eval().requires_grad_(False)
    vision=model.model.visual
    ids=[proc.tokenizer.encode(c,add_special_tokens=False)for c in 'AB']
    assert all(len(x)==1 for x in ids)
    choice=torch.tensor(ids,device=device).flatten()
    print('Loaded',name,rev,len(movies),'banks','batch',BATCH,'full',FULL,flush=True)
    verification=[]
    hashes={k:H(Path(k).read_bytes())for k in ['hardware.json','tracks.py','tracks.safetensors','prompts.py','guided.py','reader.py','movies.json','diagnostic.json','protocol.md']}
    previous=load('runtime.json')if Path('runtime.json').exists()else {}
    assert not previous or previous['hashes']==hashes
    runtime=dict(model=name,revision=rev,gpu=torch.cuda.get_device_name(),torch=str(torch.__version__),
        transformers=tr.__version__,python=platform.python_version(),pillow=PIL.__version__,choice_ids=ids,
        hashes=hashes,checkpoint_parameters=meta['params'],frozen=not any(p.requires_grad for p in [*net.parameters(),*model.parameters()]),
        verification=verification,batch=BATCH,cache=not FULL,arms=ARMS,start_unix=start,objects_expected=len(movies),paired_pixels_checked=pair_checks,
        previous_runs=previous.get('previous_runs',[])+([{k:previous[k] for k in ['batch','cache','objects','verification','elapsed_s']}]if previous else []))
    assert runtime['frozen']
    def answer(batch):
        logits=model(**batch,use_cache=False,logits_to_keep=1).logits[:,-1].index_select(-1,choice).float()
        assert bool(torch.isfinite(logits).all())
        return logits
    def prepare(batchrows,use_images,cache):
        images=[];prompts=[];orders=[]
        for row in batchrows:
            text=stimulus(row,values)
            content=[dict(type='text',text=text)]
            if use_images:
                content=[dict(type='image')for _ in range(15)]+content
                orders.append(row['rev']);images.extend(frames[::-1 if row['rev']else 1])
            prompts.append(proc.apply_chat_template([dict(role='user',content=content)],tokenize=False,add_generation_prompt=True))
        idx=torch.tensor(orders,dtype=torch.long)
        def image_input(*args,**kwargs):
            return type(pixels)(data={k:reduce_batch(v,idx)for k,v in pixels.items()})
        ctx=patch.object(proc.image_processor,'preprocess',new=image_input) if use_images and cache else contextlib.nullcontext()
        with ctx:
            batch=proc(text=prompts,images=images or None,padding=True,return_tensors='pt',do_resize=False).to(device,dtype=dtype)
        assert ((batch.input_ids==model.config.image_token_id).sum(1)==(360 if use_images else 0)).all()
        return batch,prompts,idx
    def evaluate_batch(rows,use_images,cache):
        batch,prompts,idx=prepare(rows,use_images,cache)
        def vision_input(*args,**kwargs):
            return make_out(encoded,idx)
        ctx=patch.object(vision,'forward',new=vision_input)if use_images and cache else contextlib.nullcontext()
        with ctx:
            scores=answer(batch)
        return scores,prompts,batch
    def check(block):
        scores,p0,b0=evaluate_batch(block,True,False)
        scores2,p1,b1=evaluate_batch(block,True,True)
        assert p0==p1 and set(b0)==set(b1)
        assert all(torch.equal(b0[k],b1[k])for k in b0), 'Processor cache mismatch'
        gap=float((scores-scores2).abs().max())
        print('uncached vs cached',code,len(block),'max gap',gap,'tokens',list(b0.input_ids.shape),flush=True)
        assert torch.equal(scores,scores2),'Cache changed logits. Use E35_FULL=1.'
        verification.append(dict(id=code,n=len(block),logit_gap=gap,processor_equal=True,orders=[r['rev']for r in block]))
    Path('records').mkdir(exist_ok=True)
    completed=0
    for i,movie in enumerate(movies):
        code=movie['id']
        dest=Path('records')/(code+'.json')
        if dest.exists():
            tmp=load(dest)
            assert tmp['features']['h']==movie['h'] and len(tmp['predictions'])==len(movie['axes'])*8*len(ARMS)
            continue
        frames=get_frames(movie)
        pixels=proc.image_processor(images=frames+frames[::-1],do_resize=False,return_tensors='pt')
        grid=pixels['image_grid_thw'].to(device)
        assert grid.shape==(30,3) and bool((grid==torch.tensor([1,8,12],device=device)).all())
        encoded=vision(pixels['pixel_values'].to(device,dtype=dtype),grid_thw=grid,return_dict=True)
        z=encoded.pooler_output.reshape(2,15,24,2048)
        # Each patch in a given frame must be same in the opposite playback.
        assert torch.equal(z[0],z[1].flip(0)),'Frame embeddings changed with order'
        metrics=observe(net,z,movie['anchor'],diags[code])
        values={k:v['forward']['vector']for k,v in metrics.items()}
        values['exact']=diags[code]['exact']
        feats=dict(id=code,h=movie['h'],replay_equal=True,vision_reversal_equal=True,**metrics)
        questions=list(conditions(movie['axes']))
        pred=[]
        for use_images in (True,False):
            rows=[r for r in questions if (not r['arm'].startswith('text_'))==use_images]
            if use_images and not FULL and (completed==0 or i%50==0 or (code.startswith('S')and not any(v['id'].startswith('S') for v in verification))):
                check([rows[1],rows[0]])
                if completed==0:check(rows[:BATCH])
            for j in range(0,len(rows),BATCH):
                block=rows[j:j+BATCH]
                scores,prompts,_=evaluate_batch(block,use_images,not FULL)
                for r,pair,prompt in zip(block,scores.tolist(),prompts):
                    pred.append(dict(id=code,h=movie['h'],**r,prompt=prompt,scores=pair,answer='AB'[int(pair[1]>pair[0])]))
        assert len(pred)==len(questions)
        temp=dest.with_suffix('.tmp')
        temp.write_text(json.dumps(dict(features=feats,predictions=pred),separators=(',',':')))
        temp.replace(dest)
        completed+=1
        if completed==1 or (i+1)%5==0:print('scored',i+1,len(movies),round(time.time()-start,1),'s',round(torch.cuda.max_memory_allocated()/1e9,2),'GB',flush=True)
        if completed==1 or (i+1)%25==0:pack_results()
    assert len(list(Path('records').glob('*.json')))==len(movies)
    pack_results(done=True)
    print('FINISHED E35',len(movies),round(time.time()-start,1),'s',flush=True)
if __name__=='__main__':
    start=time.time()
    gpu=torch.cuda.get_device_name()
    print(gpu,torch.__version__,tr.__version__,flush=True)
    assert any(k in gpu for k in ['A100','H100','L4','RTX PRO 6000','RTX Pro 6000'])
    evaluate()
