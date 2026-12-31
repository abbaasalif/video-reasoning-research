"""Build an indexed 128-view cache. No questions or labels needed to restore a clip."""
from integrate import *
from trial import *
import zipfile,tempfile,concurrent.futures as cf
def put(name,items):
    Path(name).write_text(''.join(json.dumps(x)+'\n' for x in items),'utf8')
def sha(b):return hashlib.sha256(b).hexdigest()
def tile(im,w,h):
    a=np.zeros((h,w,3),np.uint8)
    H,W=im.shape[:2];k=min(w/W,h/H);neww,newh=round(W*k),round(H*k)
    x=(w-neww)//2;y=(h-newh)//2
    a[y:y+newh,x:x+neww]=cv.resize(im,(neww,newh),interpolation=cv.INTER_AREA)
    return a
def board(im,idx,number=1,large=False):
    w,h=(320,180) if large else (224,126)
    assert len(idx)==16
    grid=np.zeros((4*(h+18),4*w,3),np.uint8)
    for j,i in enumerate(idx):
        x=(j%4)*w;y=(j//4)*(h+18)
        grid[y+18:y+18+h,x:x+w]=tile(im[i],w,h)
        cv.putText(grid,f'{j+number:02d}',(x+5,y+14),cv.FONT_HERSHEY_SIMPLEX,.48,(255,255,255),1,cv.LINE_AA)
    return encode(grid)
def decode(video,path):
    c=cv.VideoCapture(str(video))
    try:
        n=int(c.get(cv.CAP_PROP_FRAME_COUNT));fps=c.get(cv.CAP_PROP_FPS)
        if fps<=0 or n<128:raise ValueError('Need a decodable video of at least 128 frames')
        half=min(12,max(1,round(fps*.24)))
        centers=np.floor((np.arange(128)+.5)*n/128).astype(int)
        pos=0;slots=[];ims=[];buf={}
        for t in centers.tolist():
            buf={i:im for i,im in buf.items() if i>=t-half}
            while pos<=min(t+half,n-1):
                if not c.grab():raise IOError('Incomplete video')
                if pos>=t-half:
                    ok,f=c.retrieve()
                    if not ok:raise IOError('Decode')
                    buf[pos]=f
                pos+=1
            f,x=restore(list(buf.values()),list(buf),t)
            x.update(seconds=round(t/fps,4),index=len(slots));slots.append(x)
            ims.append(tile(f,320,180))
        a=np.stack(ims)
        np.save(path/'frames.npy',a)
        return dict(fps=fps,length=n,half=half,frames_hash=sha(a.tobytes()),slots=slots)
    finally:c.release()
def process(job):
    x,source,cache=job
    k=x['key'];folder=cache/k;folder.mkdir(exist_ok=True)
    if not (folder/'trace.json').exists():
        with zipfile.ZipFile(source) as z,tempfile.TemporaryDirectory(dir=folder) as tmp:
            b=z.read(x['member']);assert sha(b)==x['sha']
            mp=Path(tmp)/'clip.mp4';mp.write_bytes(b)
            trace=decode(mp,folder);trace.update(key=k,member=x['member'],sha=x['sha'])
            assert trace['length']==x['length'] and trace['fps']==x['fps']
        (folder/'trace.json').write_text(json.dumps(trace))
        print(k,'ready',flush=True)
    return json.loads((folder/'trace.json').read_text())
if __name__=='__main__':
    src=Path(sys.argv[1]);cache=Path(sys.argv[2]);cache.mkdir(parents=True,exist_ok=True)
    names=list(json.loads(Path('sources.json').read_text()))
    jobs=[(x,src/names[3 if x['key'][0]=='M' else 2],cache) for x in records(Path('source_clips.jsonl'))]
    with cf.ThreadPoolExecutor(4) as pool:put('dense_trace.jsonl',list(pool.map(process,jobs)))
