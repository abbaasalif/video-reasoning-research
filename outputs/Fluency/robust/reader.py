"""E39. Run the locked schedule for a split and reader, with resumable checkpoints."""
from engine import *
from questions import plan,expected,batch_key
BLOCK=8
def snapshot(meta,n,order):
    base=Path(meta['tag']);start=((n-1)//BLOCK)*BLOCK
    name=f'block{start//BLOCK:02d}.zip';file=base/name
    with zipfile.ZipFile(str(file)+'.tmp','w',zipfile.ZIP_DEFLATED,compresslevel=3)as z:
        for video in order[start:n]:z.write(base/(video+'.json'),video+'.json')
    Path(str(file)+'.tmp').replace(file)
    meta['blocks'][name]=dict(sha=sha(file.read_bytes()),through=n,bytes=file.stat().st_size)
    meta.update(videos=n,requests=n*meta['per_video'],elapsed=time.time()-meta['start_unix'],peak_gb=torch.cuda.max_memory_allocated()/1e9,complete=(n==len(order)))
    put(base/'runtime.json',meta)
    print('CHECKPOINT',meta['tag'],n,'/',len(order),meta['requests'],'responses',round(meta['elapsed'],2),'sec',round(meta['peak_gb'],2),'GB',flush=True)
@torch.inference_mode()
def main(tag,split):
    start_time=time.time();src=read(split+'.json')
    assert split in ('dev','test') and len(src)==(16 if split=='dev'else 160)
    style=read('selection.json')['chosen'][tag]if split=='test' else None
    paths=['questions.py','legacy.py','engine.py','reader.py',split+'.json','protocol.md']
    if split=='test':paths+=['selection.json','preflight.json']
    hashes={k:sha(Path(k).read_bytes())for k in paths}
    order=[r['id']for r in src];assert len(set(order))==len(src)
    assert all(k==('D'if split=='dev'else'F')+f'{n:03}' for n,k in enumerate(order,1))
    home=Path(tag);home.mkdir(exist_ok=True)
    todo=list(plan(tag,split,style));assert len(todo)==len(set(todo))==expected(tag,split)
    groups=defaultdict(list)
    for ix,args in enumerate(todo):groups[batch_key(args)].append((ix,args))
    old=sorted(home.glob(('D'if split=='dev'else'F')+'*.json'))
    assert len(old)<=len(src)
    for i,file in enumerate(old):
        a=read(file);assert a['id']==file.stem==order[i]and a['hashes']==hashes and a['tag']==tag and len(a['rows'])==len(todo)
    if len(old)==len(src)and (home/'runtime.json').exists()and read(home/'runtime.json')['complete']:
        print('Already complete',tag,split,flush=True);return
    proc,model,info=start(tag)
    meta=dict(**info,split=split,style=style,hashes=hashes,start_unix=start_time,per_video=len(todo),expected=len(todo)*len(src),blocks={},block_size=BLOCK,resumed=len(old))
    for n in range(BLOCK,len(old)+1,BLOCK):snapshot(meta,n,order)
    if len(old)==len(src):return
    for i,r in enumerate(src):
        if i<len(old):continue
        t=time.time();answers=[None]*len(todo);logs=[]
        for group_id,items in groups.items():
            spot=i in ((0,1,7,15) if split=='dev'else (0,31,63,95,127,159))
            rows,info2=group(proc,model,info,r,items,spot)
            logs.append(dict(key=group_id,**info2))
            for row in rows:
                j=row['slot']
                assert answers[j]is None and todo[j]==row['key']
                answers[j]=row
        assert all(answers)
        a=dict(id=r['id'],tag=tag,hashes=hashes,sheet=r['sheet'],other=r['other'],rows=answers,groups=logs,seconds=time.time()-t,done_unix=time.time())
        put(home/(r['id']+'.json'),a)
        print('Scored',tag,split,r['id'],len(answers),'seconds',round(a['seconds'],2),flush=True)
        n=i+1
        if n==len(old)+1 or n%4==0 or n==len(src):snapshot(meta,n,order)
    print('FINISHED',tag,split,flush=True)
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
