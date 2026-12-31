"""Render matched evidence and check previous evaluations. Run in outputs/Operators."""
from panel import *
import cv2 as cv,numpy as np,concurrent.futures as cf,time,itertools
cv.setNumThreads(1)
def grid(b):
    stack=np.vstack([np.hstack(b[i:i+5])for i in range(0,15,5)])
    ok,jpeg=cv.imencode('.jpg',stack,[cv.IMWRITE_JPEG_QUALITY,93,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    assert ok
    return jpeg.tobytes()
def resize(frame):
    h,w=frame.shape[:2];scale=min(192/w,128/h);nw=round(w*scale);nh=round(h*scale)
    y=(128-nh)//2;x=(192-nw)//2;out=np.zeros((128,192,3),np.uint8)
    out[y:y+nh,x:x+nw]=cv.resize(frame,(nw,nh),interpolation=cv.INTER_AREA)
    return out
def fingerprint(frame):
    gray=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
    v=cv.dct(cv.resize(gray,(32,24),interpolation=cv.INTER_AREA).astype('f'))[1:10,1:10]
    return (v>np.median(v)).reshape(-1)
def sample(n,streams):
    # Same evidence for all comparisons including ties. No preferred metric or query direction.
    ids={0,n-1}
    for v in streams:
        for lo,hi in v['spans']:ids.add((lo+hi)//2)
    while len(ids)<15:
        a,b=max(zip(sorted(ids),sorted(ids)[1:]),key=lambda ab:ab[1]-ab[0])
        assert b>a+1
        ids.add((a+b)//2)
    return sorted(ids)
def make(item):
    code,r=item
    dest=Path('sheets')/(code+'.jpg');meta=work/'decoded'/(code+'.json')
    if meta.is_file()and dest.is_file():
        old=load(meta)
        # The first preparation revision only permitted a three-frame count mismatch.
        # Its completed recordings have identical rendering and sampling parameters.
        cached=old['script']==sha(Path(__file__).read_bytes())
        if old['script']=='25768c4fda6552b47429abab13e107d2e19304ad748c9d07a9bb27c681102f52':
            cached=abs(old['n']-old['nominal'])<=3
        if cached and old['sheet']==sha(dest.read_bytes()) and old['source']==r['source']:return old
    p=work/'videos'/(code+'.mp4')
    assert p.is_file() and p.stat().st_size==r['bytes']
    filehash=sha(p.read_bytes())
    cap=cv.VideoCapture(str(p),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    assert cap.isOpened()
    n=int(cap.get(cv.CAP_PROP_FRAME_COUNT));fps=cap.get(cv.CAP_PROP_FPS)
    nominal=r['metadata']['num_frames']
    assert n>=15
    if abs(n-nominal)>3:
        timing=next(x for x in load('timing.json')if x['id']==code)
        assert timing['decoded']==timing['valid_frames']==n and timing['reported']==nominal
        assert timing['all_monotonic']and timing['max_published_rate_error_frames']<.5
        assert len(timing['winner_checks'])==16 and all(x['metadata']==x['decoded']for x in timing['winner_checks'])
    streams=[dict(title=r[k],spans=sorted([e['frame_ids']for e in r['events']if e['label']==r[k]]))for k in 'ab']
    assert all(valid(s['spans'],n)for s in streams)
    indices=sample(n,streams)
    hist=np.rint(np.linspace(0,n-1,5)).astype(int).tolist()
    check=sorted({z for s in streams for span in s['spans']for z in span})
    take=set(hist+indices+check)
    seq={};pts={};raw={}
    for j in range(n):
        assert cap.grab(),(code,j,n)
        if j not in take:continue
        ok,f=cap.retrieve();assert ok and f is not None
        pts[j]=round(cap.get(cv.CAP_PROP_POS_MSEC)/1000,6)
        if j in hist:raw[j]=fingerprint(f)
        if j in indices:seq[j]=resize(f)
    assert not cap.grab(),(code,'extra frames')
    cap.release()
    b=grid([seq[j]for j in indices]);dest.write_bytes(b)
    out=dict(id=code,source=r['source'],sha256=filehash,n=n,fps=fps,nominal=nominal,
        indices=indices,sheet=sha(b),timestamps=pts,fp=np.stack([raw[j]for j in hist]).astype(int).tolist(),
        streams=streams,script=sha(Path(__file__).read_bytes()))
    write(meta,out);return out
def similar(data):
    p=np.load('../Axes/prior.npz');s=np.load('../Axes/selected.npz')
    ids=list(p['names'])+['E36-'+str(x)for x in s['names']]
    h=np.concatenate((p['codes'],s['fp']));assert len(h)==len(ids)==1837
    prev37=load('../Relations/fingerprints.json')
    ids+=['E37-'+k for k in prev37]
    h=np.concatenate([h,np.array(list(prev37.values()),bool)])
    assert len(ids)==len(h)==1981
    codes=np.array([t['fp']for t in data],dtype=bool)
    checks=[]
    for i,row in enumerate(data):
        q=codes[i]
        def distance(a):return np.minimum((q!=a).sum((1,2)),(q[::-1]!=a).sum((1,2)))/q.size
        old=distance(h);now=distance(codes);now[i]=2
        exact='movie-'+row['sha256']in ids or row['sha256']in {r['sha256']for r in read('prior.csv')}
        checks.append(dict(id=row['id'],previous=len(ids),exact_prior=exact,previous_nearest=ids[int(old.argmin())],previous_distance=round(float(old.min()),5),panel_nearest=data[int(now.argmin())]['id'],panel_distance=round(float(now.min()),5)))
    table('overlap.csv',checks)
    print('Nearest past / within panel',min(x['previous_distance']for x in checks),min(x['panel_distance']for x in checks),flush=True)
    assert not any(x['exact_prior']for x in checks)
    print('Flags',[x for x in checks if min(x['previous_distance'],x['panel_distance'])<=.18][:10],flush=True)
    write('fingerprints.json',{x['id']:x['fp']for x in data})
def main():
    assert not Path('preflight.json').exists()
    (work/'decoded').mkdir(exist_ok=True);Path('sheets').mkdir(exist_ok=True)
    selected=load('selected.json');data=[]
    ready=[item for item in selected.items()if (work/'videos'/(item[0]+'.mp4')).is_file()]
    print('Available',len(ready),'of',N,flush=True)
    with cf.ThreadPoolExecutor(3)as pool:
        for d in pool.map(make,ready):
            data.append(d)
            if len(data)%12==0:print('Decoded',len(data),flush=True)
    if len(data)!=N:return
    down=read('downloads.csv')
    previous={r['sha256']for r in read('prior.csv')}
    assert len({x['sha256']for x in data}-previous)==N
    assert all(a['sha256']==b['sha256'] and a['source']==b['source']for a,b in zip(down,data,strict=True))
    similar(data)
    rows=[]
    for d in data:
        r=selected[d['id']]
        rows.append(dict(id=d['id'],source=r['source'],cell=r['cell'],frames=d['n'],annotation_frames=d['nominal'],sha256=d['sha256'],sheet=d['sheet'],camera_moving=r['metadata']['is_camera_moving'],credit='Google DeepMind / Perception Test',license='https://creativecommons.org/licenses/by/4.0/',url=VURL,changes='15 sampled and resized frames, no audio, new task, randomized event names'))
    table('sources.csv',rows)
    write('samples.json',{d['id']:{k:d[k]for k in ('n','indices','fps','timestamps','sheet','nominal')}for d in data})
    write('streams.json',{d['id']:d['streams']for d in data})
    print('All recordings ready',len(data))
if __name__=='__main__':main()
