"""Exploratory control after observing perfect direct accuracy in three hosted models."""
from policy import *
from concurrent.futures import ThreadPoolExecutor
import cv2 as cv,numpy as np
from vision import jpeg
def make():
    Path('controls').mkdir(exist_ok=True)
    bank=json.loads(Path('cases.json').read_text())
    jobs=[]
    for k,r in bank.items():
        job=inspect(r,'direct',4)
        sheet=cv.imdecode(np.frombuffer(read_media(job)[0],np.uint8),cv.IMREAD_COLOR)
        h,w=sheet.shape[:2];assert (h,w)==(585,1056)
        for arm in ['endpoints','masked']:
            bare=np.full_like(sheet,(34,28,25))
            if arm=='endpoints':
                bare[:h//3,:w//4]=sheet[:h//3,:w//4];bare[-h//3:,-w//4:]=sheet[-h//3:,-w//4:]
            data=jpeg(bare);digest=hashlib.sha256(data).hexdigest()
            Path('controls',digest+'.jpg').write_bytes(data)
            jobs.append((dict(**{**job,'hashes':[digest],'arm':arm}),[data]))
    return jobs
def run(t,jobs):
    import hosted
    f=Path('controls',t+'.jsonl');done={(v['id'],v['arm'])for v in records(f)}
    todo=[(r,im)for r,im in jobs if (r['id'],r['arm'])not in done]
    hosted.execute(t,f,todo,extended='retry'if t=='neon'else True)
    print(t,len(records(f)),flush=True)
if __name__=='__main__':
    jobs=make()
    with ThreadPoolExecutor(3)as pool:list(pool.map(lambda t:run(t,jobs),['astra','sonnet','neon']))
