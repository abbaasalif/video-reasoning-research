"""Bind the question after visual extraction and create balanced, identically worded trial requests."""
from policy import *
from freeze import sha,verify
from memory import timeline,firsts
from vision import grid,jpeg,fit,cv
from world import load,COLORS
import numpy as np,zipfile,collections
def make_sheet(path):
    cap=cv.VideoCapture(str(path));n=int(cap.get(cv.CAP_PROP_FRAME_COUNT));fps=cap.get(cv.CAP_PROP_FPS)
    ids=np.linspace(0,n-1,12).round().astype(int).tolist();tiles=[]
    for i in range(n):
        ok,im=cap.read();assert ok
        if i in ids:tiles.append((f'F{i}  {i/fps:.3f}s',fit(im,384,384)))
    cap.release()
    b=jpeg(grid(tiles,4,264,166));h=hashlib.sha256(b).hexdigest()
    (Path('cache')/(h+'.jpg')).write_bytes(b)
    return h,n/fps
def main():
    verify();labels=load('labels.json');assert len(labels)==24
    tr=load('frozen/training.json');Path('cache').mkdir(exist_ok=True)
    requests=[]
    for k,w in labels.items():
        video=Path('videos',k+'.mp4')
        m=load('memory/'+k+'.json')
        assert m['digest']==sha(video) and m['digest']not in tr['inputs'].values()
        assert m['weights']==tr['weights']==sha('frozen/weights.pt')
        h,duration=make_sheet(video)
        truth=load('truth/'+k+'.json')
        obs=sorted((t,i,j)for(i,j),t in np.ndenumerate(np.array(truth['crossings'])))
        reference=timeline([dict(time=t,color=COLORS[i],line=j)for t,i,j in obs])
        for arm in arms:
            if arm=='direct':pre=f'Silent video, duration {duration:.2f} seconds. Each sheet reads across rows from top left. F denotes source frame.'
            elif arm=='oracle':pre=reference
            else:pre=timeline(firsts(m[arm]))
            prompt=pre+'\n'+w['question']+'\nGive only the single correct option letter A, B, C or D.'
            requests.append(dict(id=k,arm=arm,phase=4,hashes=[h]if arm=='direct'else[],prompt=prompt,allowed='ABCD'))
    assert len(requests)==96
    Path('requests.json').write_text(json.dumps(requests))
    for q in requests:read_media(q)
    for typ in ['before','after','duration']:
        assert collections.Counter(v['answer']for v in labels.values()if v['query']==typ)==collections.Counter('ABCDABCD')
    sources='policy.py trial.py requests.json open_vl.py gguf.py run8.py pro.py prepare_gguf.py'.split()
    base=Path('../../work/ssl');base.mkdir(exist_ok=True,parents=True)
    archive=base/'selfsup-input.zip'
    with zipfile.ZipFile(archive,'w',8)as z:
        for p in sources:z.write(p)
        for r in requests:
            if r['hashes']:z.write('cache/'+r['hashes'][0]+'.jpg')
    parts=[Path('boot.py')]
    with archive.open('rb')as f:
        i=0
        while b:=f.read(9*1024*1024):
            p=base/f'part-{i:02d}.bin';p.write_bytes(b);parts.append(p);i+=1
    (base/'parts.json').write_text(json.dumps({p.name:sha(p)for p in parts}))
    files=sources+['boot.py','hosted.py','transport.py','stage.py']+['memory/'+k+'.json' for k in labels]
    Path('inference.json').write_text(json.dumps(dict(utc=utc(),files={p:sha(p)for p in files},calls=96,archive=sha(archive)),indent=1))
    print('Requests',len(requests),'staged bytes',archive.stat().st_size)
if __name__=='__main__':main()
