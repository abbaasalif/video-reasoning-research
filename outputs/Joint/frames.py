from pathlib import Path
import cv2 as cv,numpy as np,hashlib,json,zipfile,sys
cv.setNumThreads(2)
base=Path('../../work/joint')
def H(x):return hashlib.sha256(x).hexdigest()
def load(f):return json.loads(Path(f).read_bytes())
def dump(f,d):Path(f).write_text(json.dumps(d,indent=1),encoding='utf8')
def read(path,count):
    c=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    n=int(c.get(7));fps=c.get(5);assert n>=count and fps>0,(path,n)
    ids=np.rint(np.linspace(0,n-1,count)).astype(int).tolist()
    frames=[]
    for i in range(n):
        ok=c.grab()
        if i in ids:
            ok,x=c.retrieve();assert ok,(path,i)
            scale=min(192/x.shape[1],128/x.shape[0])
            x=cv.resize(x,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA)
            frame=np.zeros((128,192,3),np.uint8)
            a,b=(128-len(x))//2,(192-x.shape[1])//2
            frame[a:a+len(x),b:b+x.shape[1]]=x;frames.append(frame)
    c.release()
    img=np.vstack([np.hstack(frames[i:i+4])for i in range(0,count,4)])
    blob=cv.imencode('.jpg',img,[cv.IMWRITE_JPEG_QUALITY,92])[1].tobytes()
    return dict(n=n,fps=fps,frames=ids,h=H(blob),sha=H(path.read_bytes())),blob
if __name__=='__main__':
    rows=[];split=load('../Vision/split.json')
    with zipfile.ZipFile(base/'learn.zip','w')as z:
        for i,r in enumerate(split):
            info,b=read(Path(r['path']),40)
            assert info['sha']==r['sha']
            rows.append(dict(**info,split=r['split'],source=r['source']))
            z.writestr(info['h']+'.jpg',b)
            if i%10==0:print(i,flush=True)
        assert len(set(x['sha']for x in rows))==196
        dump('learn.json',rows);z.write('learn.json')
    print('done',len(rows))
