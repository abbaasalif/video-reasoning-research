from common import *
from concurrent.futures import ThreadPoolExecutor
def dev(r):return int(r['id'][-4:]) in ([2,3] if r['source_task']=='shell_game' else [1,2])
def subset(r):
    others=[x for x in rows if x['source_task']==r['source_task'] and not x['agent'] and not dev(x)]
    return r['agent'] or r in others[-5:]
def task(r,arm,msg,hashes=[]):
    fmt='Give one integer.' if not r['choices'] else 'Give the option letter only.'
    return dict(id=r['id'],arm=arm,prompt=msg+'\n'+r['question']+'\n'+fmt+' Return just the final answer with no explanation.',hashes=hashes)
def make(r):
    id=r['id']; cap=cv.VideoCapture('videos/'+id+'.mp4')
    n=int(cap.get(7)); ix=np.linspace(0,n-1,60).round().astype(int).tolist()
    fs=[]
    for i in range(n):
        if not cap.grab():raise ValueError(id)
        if i in ix:
            ok,f=cap.retrieve();assert ok
            fs.append(cv.resize(f,(256,144) if f.shape[1]>f.shape[0] else (208,208),interpolation=cv.INTER_AREA))
    cap.release()
    hashes=[]
    for i in range(0,60,20):
        b=cv.imencode('.jpg',sheet(fs[i:i+20],5),[cv.IMWRITE_JPEG_QUALITY,94])[1].tobytes()
        h=hashlib.sha256(b).hexdigest()
        Path('cache',h+'.jpg').write_bytes(b);hashes.append(h)
    print(id,n,flush=True)
    return task(r,'direct','These three contact sheets contain 60 evenly spaced frames from a single video. Read sheets in order, each left to right and then top to bottom (5 columns, 4 rows). Track motion across frames and answer the question about the whole video.',hashes)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        data=list(pool.map(make,[r for r in rows if subset(r)]))
    Path('requests.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in data))
