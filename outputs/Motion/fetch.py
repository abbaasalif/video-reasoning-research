"""Download only the train archive of JPEG frames and indexed masks, with range and hash checks."""
from pathlib import Path
import concurrent.futures,requests,json,hashlib,time,os,threading,sys
root=Path('../../work/motion')
root.mkdir(parents=True,exist_ok=True)
repo='yinloonga/YouTube_VOS_2019'
revision='7a0eb80c729b0dbbceaea15950e86ed606ab21ed'
url=f'https://huggingface.co/datasets/{repo}/resolve/{revision}/train.tar'
file=root/'train.tar'
part=root/'download.part'
state=root/'chunks.json'
chunk=32*1024*1024
size=9258444800
lock=threading.Lock()
def h(b):return hashlib.sha256(b).hexdigest()
def log(msg):
    print(msg,flush=True)
def fetch(k):
    a=k*chunk
    b=min(size,a+chunk)-1
    if str(k) in complete:return
    for attempt in range(8):
        try:
            with requests.get(url,headers={'Range':f'bytes={a}-{b}'},stream=True,timeout=(25,85))as r:
                if r.status_code!=206 or r.headers.get('Content-Range')!=f'bytes {a}-{b}/{size}':
                    raise RuntimeError(str(r.status_code))
                data=r.content
                assert len(data)==b-a+1
            code=h(data)
            with lock:
                with part.open('r+b')as f:
                    f.seek(a)
                    f.write(data)
                complete[str(k)]=code
                tmp=state.with_suffix('.tmp')
                tmp.write_text(json.dumps(complete))
                tmp.replace(state)
                if len(complete)%10==0 or len(complete)==1:
                    log(f'{len(complete)}/{n} chunks in {time.monotonic()-start:.1f}s')
            return
        except Exception as e:
            log(f'chunk {k} {type(e).__name__} '+(str(e) if type(e)==RuntimeError else '')+f', retry {attempt+1}')
            time.sleep(min(30,2**attempt))
    raise RuntimeError(f'chunk {k} unavailable')
if __name__=='__main__':
    meta=requests.get(f'https://huggingface.co/api/datasets/{repo}/tree/{revision}',timeout=30)
    log(f'metadata {meta.status_code} {revision}')
    meta.raise_for_status()
    info=next(x for x in meta.json() if x['path']=='train.tar')
    assert info['size']==size
    sha=info['lfs']['oid']
    log('train.tar SHA256 '+sha)
    n=(size+chunk-1)//chunk
    start=time.monotonic()
    if not file.exists():
        if not part.exists():
            with part.open('wb')as f:f.truncate(size)
            complete={}
        else:
            assert part.stat().st_size==size
            complete=json.loads(state.read_bytes()) if state.exists() else {}
        if not complete:
            for k in [n-1,0]:fetch(k)
        with concurrent.futures.ThreadPoolExecutor(5) as pool:
            list(pool.map(fetch,range(n)))
        assert len(complete)==n
    sha256=hashlib.sha256()
    with (file if file.exists() else part).open('rb')as f:
        while block:=f.read(8*1024**2):sha256.update(block)
    assert sha256.hexdigest()==sha
    if not file.exists():part.replace(file)
    Path('source.json').write_text(json.dumps(dict(repository=repo,revision=revision,url=url,bytes=size,sha256=sha),indent=2))
    log('Download verified.')
