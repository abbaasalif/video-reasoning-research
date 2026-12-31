"""Generate a fully crossed static test and a reversal-paired order test."""
from pathlib import Path
import cv2 as cv, numpy as np, hashlib, json, random, re
cv.setNumThreads(1)
root=Path('data')
N=256
def sha(x):return hashlib.sha256(x.tobytes() if hasattr(x,'tobytes') else x).hexdigest()
def items():return json.loads((root/'manifest.json').read_text())
def frames(r):
    fs=[cv.imread(str(root/r['id']/f'{i:02}.png')) for i in range(r['n'])]
    assert [sha(x) for x in fs]==r['hashes']
    return fs
def fuse(fs):return np.maximum.reduce(fs)
def tile(fs):
    return np.vstack([np.hstack(fs[j:j+4]) for j in range(0,len(fs),4)])
def colors(im):
    b,g,r=cv.split(im.astype('int16'))
    return [(r-g>65)&(r-b>65),(b-g>65)&(b-r>65)]
def count(im):
    return ','.join(str(int(sum(cv.connectedComponentsWithStats(m.astype('uint8'),8)[2][1:,cv.CC_STAT_AREA]>80))) for m in colors(im))
def crossing(fs):
    traces=[[],[]]
    for f in fs:
        for t,m in zip(traces,colors(f)):
            x=np.where(m)[1]
            t.append(round(float(x.mean()),1) if len(x)>80 else None)
    times=[]
    for t in traces:
        if None in t:return 'No reliable crossing'
        hits=[j for j in range(1,len(t)) if (t[j]<128)!=(t[j-1]<128)]
        if len(hits)!=1:return 'No reliable crossing'
        times.append(hits[0]+1)
    return 'First center-line crossing frame (1-based) RED %d, BLUE %d.'%tuple(times)
def static(j):
    rng=random.Random(91231+j)
    im=np.full((N,N,3),(234,241,245),np.uint8)
    if j<4:
        text=''.join(rng.sample('ACDEFGHJKMNPRSTUVWXYZ',8))
        face=cv.FONT_HERSHEY_DUPLEX
        scale=1.0
        while cv.getTextSize(text,face,scale,2)[0][0]<222:scale+=.01
        w,h=cv.getTextSize(text,face,scale,2)[0]
        cv.rectangle(im,(0,75),(255,181),(74,47,27),-1)
        cv.putText(im,text,((256-w)//2,(256+h)//2),face,scale,(249,253,255),2,cv.LINE_AA)
        return im,'code',text
    a,b=[(5,4),(3,6),(6,5),(4,3)][j-4]
    pts=[(x+rng.randint(-4,4),y+rng.randint(-4,4)) for x in range(32,256,64) for y in range(32,256,64)]
    rng.shuffle(pts)
    for i,(x,y) in enumerate(pts[:a+b]):
        d=rng.randrange(17,24)
        if i<a:cv.circle(im,(x,y),d,(42,67,224),-1,cv.LINE_AA)
        else:cv.rectangle(im,(x-d,y-d),(x+d,y+d),(205,93,35),-1,cv.LINE_AA)
    assert count(im)==f'{a},{b}'
    return im,'count',f'{a},{b}'
def masks(j,n,copies):
    rng=np.random.default_rng(345678+j)
    order=rng.permutation(256).reshape(16,16)
    base=order%n
    extra=(base+1+rng.integers(0,n-1,(16,16)))%n
    masks=np.array([(base==i)|((copies==2)&(extra==i)) for i in range(n)])
    masks=masks.repeat(16,1).repeat(16,2)
    assert np.all(masks.sum(axis=0)==copies)
    return masks
def motion(j,n,switch=False):
    rng=random.Random(7810+j)
    early=2+(j%2) if n==8 else 4+(j%3)
    late=n-early
    ts=[early,late] if j%4 in [0,3] else [late,early]
    if switch:ts.reverse()
    direction=1 if j%4<2 else -1
    rows=[66,190] if j%2 else [190,66]
    fs=[]
    for i in range(n):
        im=np.full((256,256,3),(57,44,33),np.uint8)
        for y in range(0,256,16):cv.line(im,(128,y),(128,y+8),(249,249,249),2)
        for y in [32,120,226]:
            x=(j*27+y+i*9)%236+10
            cv.circle(im,(x,y),7,(28,193,226),-1,cv.LINE_AA)
        for k,t in enumerate(ts):
            u=(i-t+.5)/((t-.5) if i<t else n-t-.5)
            x=128+round(104*u*direction)
            y=rows[k]+int(13*np.sin(i*.67+j+2*k))
            cv.circle(im,(x,y),14 if not k else 16,[(43,60,232),(235,96,42)][k],-1,cv.LINE_AA)
        fs.append(im)
    return fs,ts
def build():
    manifest=[]
    def store(key,pair,kind,answer,fs,copies,extra):
        p=root/key;p.mkdir(parents=True,exist_ok=True)
        video=cv.VideoWriter(str(p/'clip.avi'),cv.VideoWriter_fourcc(*'FFV1'),4,(N,N))
        assert video.isOpened()
        for i,f in enumerate(fs):
            assert cv.imwrite(str(p/f'{i:02}.png'),f)
            video.write(f)
        video.release()
        cap=cv.VideoCapture(str(p/'clip.avi'))
        for im in fs:assert np.array_equal(cap.read()[1],im)
        assert not cap.read()[0];cap.release()
        row=dict(id=key,scene=pair,kind=kind,n=len(fs),copies=copies,answer=answer,hashes=[sha(x) for x in fs],clip_sha=sha((p/'clip.avi').read_bytes()),**extra)
        assert np.array_equal(frames(row),fs)
        manifest.append(row)
    for j in range(8):
        im,k,gt=static(j)
        for n in [8,16]:
            for c in [1,2]:
                m=masks(j,n,c)
                fs=[im*mask[...,None] for mask in m]
                assert np.array_equal(fuse(fs),im)
                store(f'S{j+1:02}-{n:02}-{c}',f'S{j+1:02}',k,gt,fs,c,dict(source=sha(im)))
    for j in range(8):
        n=8 if j<4 else 16
        fs,ts=motion(j,n)
        for rev in [0,1]:
            f=fs[::-1] if rev else fs
            times=[n-x if rev else x for x in ts]
            gt='RED' if times[0]<times[1] else 'BLUE'
            assert crossing(f)=='First center-line crossing frame (1-based) RED %d, BLUE %d.'%tuple(t+1 for t in times)
            assert np.array_equal(fuse(fs),fuse(f))
            store(f'T{j+1:02}-{rev}',f'T{j+1:02}','motion',gt,f,0,dict(reverse=bool(rev),crossings=[t+1 for t in times]))
    (root/'manifest.json').write_text(json.dumps(manifest,indent=1))
    print('Verified',len(manifest),'clips,',sum(x['n'] for x in manifest),'frames')
if __name__=='__main__':build()
