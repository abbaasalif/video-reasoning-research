"""Batched greedy generation for E39. Share only identical prompt tokens before the question."""
from pathlib import Path
import os,sys,json,hashlib,zipfile,time,io,platform,struct,copy
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false',HF_HUB_DISABLE_PROGRESS_BARS='1')
import torch,transformers as tr,PIL
from PIL import Image
from questions import build,CAP,material
from collections import defaultdict
MODELS={'qwen':('Qwen/Qwen3-VL-2B-Instruct','89644892e4d85e24eaac8bacfd4f463576704203'),
        'smol':('HuggingFaceTB/SmolVLM2-2.2B-Instruct','be92141c8d0ceb98596a923c308ac2bbb4a7c466')}
DTYPE=torch.bfloat16
BATCH=48
torch.manual_seed(390630)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(f):return json.loads(Path(f).read_bytes())
def put(name,obj):
    p=Path(name);temp=p.with_suffix('.tmp')
    temp.write_bytes((json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    temp.replace(p)
def frames(h):
    if h is None:return []
    b=Path(h+'.jpg').read_bytes();assert sha(b)==h
    im=Image.open(io.BytesIO(b)).convert('RGB');assert im.size==(960,384)
    return [im.crop((x,y,x+192,y+128))for y in range(0,384,128)for x in range(0,960,192)]
def start(tag):
    gpu=torch.cuda.get_device_name()
    assert any(k in gpu.lower() for k in ('l4','a100','h100','rtx pro 6000'))
    name,revision=MODELS[tag]
    kw=dict(revision=revision,local_files_only=True,trust_remote_code=False)
    proc=tr.AutoProcessor.from_pretrained(name,**kw)
    proc.tokenizer.padding_side='left'
    if tag=='smol':
        proc.image_processor.do_image_splitting=False
        proc.image_processor.size={'longest_edge':384}
    model=tr.AutoModelForImageTextToText.from_pretrained(name,**kw,dtype=DTYPE,device_map={'':'cuda:0'},attn_implementation='sdpa').eval().requires_grad_(False)
    eos=model.generation_config.eos_token_id
    stop=sorted(set([eos]if isinstance(eos,int)else eos))
    assert proc.tokenizer.eos_token_id in stop
    info=dict(tag=tag,model=name,revision=revision,seed=390630,transformers=tr.__version__,torch=str(torch.__version__),dtype=str(model.dtype),
       gpu=gpu,python=platform.python_version(),pillow=PIL.__version__,frozen=not any(p.requires_grad for p in model.parameters()),training=model.training,
       cap=CAP,stop_ids=stop,pad=proc.tokenizer.pad_token_id,attention='sdpa',batch_limit=BATCH,shared='common causal prefix only',decoding='greedy, all vocabulary')
    assert info['frozen']and not info['training']
    print('Reader',info,flush=True)
    return proc,model,info
def tokenize(proc,tag,text,images):
    if images:
        extra={'do_resize':False}if tag=='qwen'else {}
        b=proc(text=[text],images=images if tag=='qwen'else [images],padding=False,return_tensors='pt',**extra)
    else:
        b=proc.tokenizer([text],return_tensors='pt',add_special_tokens=False,padding=False)
    return {k:t.to(device='cuda',dtype=DTYPE if t.is_floating_point()else t.dtype)for k,t in b.items()if k!='token_type_ids'}
def encode(proc,tag,usermsg,prefix,n):
    parts=[dict(type='image')for _ in range(n)]+[dict(type='text',text=usermsg)]
    return proc.apply_chat_template([dict(role='user',content=parts)],tokenize=False,add_generation_prompt=True)+prefix
def idhash(tokens):return sha(struct.pack('<%di'%len(tokens),*tokens))
def shared_prefix(proc,model,tag,texts,images,check):
    raw=proc.tokenizer(texts,add_special_tokens=False,padding=False)['input_ids']
    common=0
    for row in zip(*raw):
        if len(set(row))!=1:break
        common+=1
    # Retain at least one nonshared token in every query.
    common=min(common,min(map(len,raw))-1)
    assert common>=1
    tail=[x[common:]for x in raw]
    true=tokenize(proc,tag,texts[0],images)
    ids=true['input_ids'][0].tolist()
    cut=len(ids)-len(tail[0])
    assert cut>0 and ids[cut:]==tail[0] and int(true['attention_mask'].sum())==len(ids)
    first=ids[:cut]
    if check:
        for j in [len(texts)//2,len(texts)-1]:
            alt=tokenize(proc,tag,texts[j],images)
            assert alt['input_ids'][0].tolist()==first+tail[j]
            if images:assert torch.equal(alt['pixel_values'],true['pixel_values'])
    count=(ids.count(model.config.image_token_id) if images else 0)
    if images:
        assert len(images)==15 and count>0 and count%15==0 and first.count(model.config.image_token_id)==count
        if tag=='qwen':
            assert count==360 and true['image_grid_thw'].tolist()==[[1,8,12]]*15
        else:assert true['pixel_values'].shape[:2]==(1,15)and count==15*proc.image_seq_len
    tensors={k:(v[:,:cut]if k in ('input_ids','attention_mask','mm_token_type_ids')else v)for k,v in true.items()}
    pre=model(**tensors,use_cache=True,logits_to_keep=1)
    kv=pre.cache
    assert kv.get_seq_length()==cut
    shift=0
    if tag=='qwen' and images:
        shift=int(model.model.rope_deltas.item())
        assert shift==15*(6-24)
    return first,tail,kv,shift,count
def branch(kv,b):
    # These checkpoints have full, non-sliding attention layers. Updating a branch concatenates
    # new tensors. Batch expansion never overwrites the immutable shared K/V.
    new=copy.copy(kv);new.layers=[]
    for layer in kv.layers:
        assert type(layer).__name__=='DynamicLayer' and layer.keys.shape[0]==1
        v=copy.copy(layer);v.keys=layer.keys.expand(b,-1,-1,-1);v.values=layer.values.expand(b,-1,-1,-1)
        new.layers.append(v)
    return new
def decode_block(proc,model,info,kv,delta,prefix_len,tails,vocab,spot=None):
    tag=info['tag']
    n=len(tails);width=max(map(len,tails))
    pad=info['pad'] if info['pad']is not None else info['stop_ids'][0]
    ids=torch.tensor([[pad]*(width-len(v))+v for v in tails],device='cuda')
    mask=torch.tensor([[1]*prefix_len+[0]*(width-len(v))+[1]*len(v)for v in tails],device='cuda')
    position=(mask.cumsum(1)-1)[:,-width:]+delta
    cache=branch(kv,n);assert cache.get_seq_length()==prefix_len
    stop=torch.tensor(info['stop_ids'],device='cuda')
    done=torch.zeros(n,dtype=torch.bool,device='cuda')
    history=[];traces=[];checks=[]
    ix=torch.tensor(list(vocab.values()),device='cuda')if vocab else None
    first_scores=None
    for step in range(CAP):
        pos=position[None].expand(3,-1,-1)if tag=='qwen'else position
        logits=model(input_ids=ids,attention_mask=mask,position_ids=pos,cache=cache,use_cache=True,logits_to_keep=1).logits[:,-1]
        if step==0 and ix is not None:first_scores=logits.index_select(1,ix).float().tolist()
        high,best=logits.max(-1)
        if spot is not None and step<2:
            # Compare against an independent, uncached single-sequence pass on the same prefix.
            b={k:v for k,v in spot.items()}
            if step:
                b['input_ids']=torch.cat([b['input_ids'],history[0][:1,None]],dim=1)
                b['attention_mask']=torch.ones_like(b['input_ids'])
                if 'mm_token_type_ids'in b:b['mm_token_type_ids']=torch.cat([b['mm_token_type_ids'],torch.zeros_like(b['mm_token_type_ids'][:,:1])],dim=1)
            ref=model(**b,logits_to_keep=1,use_cache=False).logits[0,-1].float()
            x=logits[0].float()
            assert torch.isfinite(x).all()and torch.isfinite(ref).all()
            gap=(x-ref).abs()
            cosine=torch.nn.functional.cosine_similarity(x,ref,dim=0).item()
            loss=float(ref.max()-ref[best[0]])
            checks.append(dict(step=step,top=int(best[0]),full_top=int(ref.argmax()),mean_abs=float(gap.mean()),max_abs=float(gap.max()),cosine=cosine,regret=loss))
            assert cosine>.98 and loss<1.5,checks
        history.append(best);traces.append(high.float())
        done=done | (best[:,None]==stop[None]).any(-1)
        if bool(done.all()):break
        ids=best[:,None]
        mask=torch.cat([mask,torch.ones((n,1),dtype=mask.dtype,device='cuda')],1)
        position=position[:,-1:]+1
    assert kv.get_seq_length()==prefix_len
    token=torch.stack(history,1).tolist();hi=torch.stack(traces,1);assert torch.isfinite(hi).all()
    rows=[]
    for i,(seq,values)in enumerate(zip(token,hi.tolist())):
        end=next((j for j,v in enumerate(seq)if v in info['stop_ids']),None)
        if end is not None:seq=seq[:end+1]
        text=proc.tokenizer.decode(seq if end is None else seq[:-1],skip_special_tokens=False,clean_up_tokenization_spaces=False)
        rows.append(dict(reply=text,generated=seq,values=values[:len(seq)],stop='cap'if end is None else 'eos',
                     first_logits=dict(zip(vocab,first_scores[i]))if vocab else {}))
    return rows,checks
def group(proc,model,info,r,items,spot_check):
    tag=info['tag'];media,play=items[0][1][:2]
    h=material(r,media);images=frames(h)
    if play=='reverse':images.reverse()
    texts=[];rows=[];vocab={}
    for ix,args in items:
        assert args[:2]==(media,play)
        body,pfx,opts=build(r,args)
        text=encode(proc,tag,body,pfx,len(images))
        texts.append(text)
        rows.append(dict(slot=ix,key=args,prompt=body,prefix=pfx,chat_sha=sha(text.encode()),media_sha=h,options=opts))
        for word in opts:
            tokens=proc.tokenizer.encode(word,add_special_tokens=False)
            assert len(tokens)==1
            vocab[word]=tokens[0]
    first,tail,kv,delta,count=shared_prefix(proc,model,tag,texts,images,spot_check)
    logs=[]
    order=sorted(range(len(items)),key=lambda j:len(tail[j]))
    for off in range(0,len(order),BATCH):
        chunk=order[off:off+BATCH]
        spot=tokenize(proc,tag,texts[chunk[0]],images)if spot_check and off==0 else None
        if spot is not None:assert spot['input_ids'][0].tolist()==first+tail[chunk[0]]
        answers,checks=decode_block(proc,model,info,kv,delta,len(first),[tail[i]for i in chunk],vocab,spot)
        for j,a in zip(chunk,answers,strict=True):
            logits=a.pop('first_logits')
            rows[j].update(**a,scores=[logits[w] for w in rows[j]['options']],tokens=len(first)+len(tail[j]),input_sha=idhash(first+tail[j]),batch=len(chunk))
        logs.extend(dict(slot=rows[chunk[0]]['slot'],**c)for c in checks)
    return rows,dict(visual_tokens=count,prefix=len(first),prefix_hash=idhash(first),delta=delta,vocab=vocab,checks=logs,generated=len(items))
