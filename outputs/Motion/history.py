"""Make a fingerprint bank of project videos used before E35. No reference frames are copied."""
from pathlib import Path
import concurrent.futures,hashlib,json,csv,zipfile
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
ROOT=Path('../../work')
def load(p):
    return json.loads(Path(p).read_bytes())
def dump(p,obj):
    Path(p).write_text(json.dumps(obj,indent=1,ensure_ascii=False),encoding='utf-8')
def digest(blob):
    return hashlib.sha256(blob).hexdigest()
def fp(frame):
    if frame.ndim==3:frame=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
    v=cv.dct(cv.resize(frame,(32,24),interpolation=cv.INTER_AREA).astype('f'))[1:10,1:10]
    return (v>np.median(v)).reshape(-1)
def five(frames):
    return np.stack([fp(frames[t]) for t in np.rint(np.linspace(0,len(frames)-1,5)).astype(int)])
def movie(item):
    k,p=item
    try:
        cap=cv.VideoCapture(str(p),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
        n=int(cap.get(cv.CAP_PROP_FRAME_COUNT))
        if n<1:raise ValueError(n)
        indices=np.rint(np.linspace(0,n-1,5)).astype(int)
        bank={}
        for idx in range(n):
            if not cap.grab():break
            if idx in indices:
                ok,im=cap.retrieve()
                if ok:bank[idx]=fp(im)
        cap.release()
        return np.stack([bank[t]for t in indices]),k
    except Exception as e:
        print('No frames',k,type(e).__name__);return None,k
def build():
    byhash={}
    for p,h in load('../Vision/boundary.json')['earlier'].items():
        if Path(p).exists():byhash[h]=Path(p)
    for r in csv.DictReader(Path('../Vision/sources.csv').open(encoding='utf-8-sig')):
        byhash[r['sha256']]=Path('../Vision/videos')/(r['clip']+'.mp4')
    for r in load('../Joint/test.json'):
        byhash[r['sha']]=ROOT/'joint'/('test'+r['video']+'.mp4')
    hashes=set(load('../Joint/previous.json'))|{r['sha']for r in load('../Joint/test.json')}
    print('Prior movies',len(byhash),'recorded',len(hashes),flush=True)
    assert set(byhash)==hashes
    bank=[];names=[];failed=[]
    def add(k,block):
        names.append(k);bank.append(block)
    with concurrent.futures.ThreadPoolExecutor(3)as pool:
        for i,(block,key) in enumerate(pool.map(movie,sorted(byhash.items()))):
            if block is None:failed.append(key)
            else:add('movie-'+key,block)
            if i%100==0:print('Historical MP4',i,flush=True)
    # Additional comparison to the actual training sheets, including letterboxing.
    with zipfile.ZipFile(ROOT/'joint'/'learn.zip') as z:
        for row in load('../Joint/learn.json'):
            b=z.read(row['h']+'.jpg')
            assert digest(b)==row['h']
            img=cv.imdecode(np.frombuffer(b,'uint8'),0)
            frames=img.reshape(-1,128,4,192).transpose(0,2,1,3).reshape(-1,128,192)
            add('train-sheet-'+row['source'],five(frames))
    raw_hashes=set()
    with zipfile.ZipFile(ROOT/'tracks'/'DAVIS.zip')as z:
        for row in load('../Tracks/clips.json'):
            raw_hashes.update(row['files'])
            times=[row['frames'][k] for k in (0,4,7,10,14)]
            ims=[cv.imdecode(np.frombuffer(z.read('DAVIS/JPEGImages/480p/%s/%05d.jpg'%(row['seq'],j)),'uint8'),0) for j in times]
            add('DAVIS-'+row['seq'],five(ims))
    for p in sorted((ROOT/'events').glob('*/local.jpg')):
        grid=cv.imread(str(p),0)
        frames=grid.reshape(4,144,4,224).transpose(0,2,1,3).reshape(16,144,224)[:,18:]
        add('event-'+p.parent.name,five(frames))
    for p in sorted((ROOT/'pov_cache'/'dense').glob('*')):
        if not p.is_dir():continue
        frames=[cv.imread(str(q),0)for q in sorted(p.glob('local*.jpg'),key=lambda k:int(k.stem[5:]))]
        if frames:add('pov-'+p.name,five(frames))
    assert len(set(names))==len(names)
    np.savez_compressed('historical.npz',fp=np.stack(bank),keys=np.asarray(names),davis=np.asarray(sorted(raw_hashes)))
    data=dict(past_files=len(hashes),failed=failed,bank=len(bank),sources={s:sum(x.startswith(s)for x in names)for s in ['movie-','train-sheet-','DAVIS-','event-','pov-']})
    print(data);dump('history.json',data)
if __name__=='__main__':build()
