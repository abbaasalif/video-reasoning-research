from trial import *
import requests, concurrent.futures as cf
Path('videos').mkdir(exist_ok=True)
lst=json.loads(Path('labels.json').read_text())
def fetch(k):
    f=Path('videos',k+'.mp4')
    if f.exists():return
    for i in range(4):
        try:
            r=requests.get('https://huggingface.co/datasets/nyu-visionx/vstat/resolve/main/'+lst[k]['source'],timeout=110)
            if r.ok and b'ftyp' in r.content[:35]:
                f.write_bytes(r.content)
                print(k,len(r.content),flush=True);return
            print(k,r.status_code,flush=True)
        except Exception as e:print(type(e).__name__,flush=True)
        time.sleep(2**i)
    raise RuntimeError(k)
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(fetch,lst))
