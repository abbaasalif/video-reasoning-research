"""Video-only proxy tasks. Never read benchmark questions, choices or answers."""
from pathlib import Path
import json,hashlib,random,cv2 as cv,numpy as np,zipfile
cv.setNumThreads(1)
def H(b):return hashlib.sha256(b).hexdigest()
def rank(k):return H(('q3-train-v1/'+k).encode())
def load(p):return json.loads(Path(p).read_bytes())
def build():
 sources={}
 for d in 'Resolve Branch Inquiry Pulse Chronicle'.split():
    for k,r in load('../'+d+'/labels.json').items():
        p=Path('../'+d+'/videos/'+k+'.mp4')
        assert p.is_file() and r['source'] not in sources
        sources[r['source']]=p
 assert len(sources)==196
 rng=random.Random(13109)
 base=Path('../../work/reader')
 rows=[];audit=[];rejected=0
 for ix,s in enumerate(sorted(sources,key=rank)):
    p=sources[s];split='train' if ix<160 else 'validation'
    c=cv.VideoCapture(str(p));n=int(c.get(7))
    ids=np.rint(np.linspace(0,n-1,min(n,100))).astype(int)
    tiles=[]
    for i in range(n):
        assert c.grab()
        if i not in ids:continue
        ok,x=c.retrieve();assert ok
        fac=min(192/x.shape[1],128/x.shape[0])
        x=cv.resize(x,None,fx=fac,fy=fac,interpolation=cv.INTER_AREA)
        y=np.zeros((128,192,3),np.uint8)
        a,b=(128-len(x))//2,(192-x.shape[1])//2
        y[a:a+len(x),b:b+x.shape[1]]=x;tiles.append(y)
    c.release()
    feat=np.array([cv.resize(t,(24,16),interpolation=cv.INTER_AREA)for t in tiles],dtype='f')
    audit.append(dict(source=s,path=p.as_posix(),sha=H(p.read_bytes()),split=split))
    def emit(kind,ctx,opts,target,prompt):
        rng.shuffle(opts)
        label='ABC'[opts.index(target)]
        data=np.vstack([np.hstack([tiles[i] for i in ctx]),np.hstack([tiles[i] for i in opts])])
        blob=cv.imencode('.jpg',data,[cv.IMWRITE_JPEG_QUALITY,88])[1].tobytes()
        h=H(blob);(base/(h+'.jpg')).write_bytes(blob)
        rows.append(dict(kind=kind,source=s,split=split,hashes=[h],answer=label,frames=ids[ctx+opts].tolist(),prompt='Silent video. Read each row from left to right. The bottom row shows options A, B and C. '+prompt+'\nReply with exactly one uppercase letter A, B or C. No other text.'))
    for kind in ['gap','near','direction']:
        done=0
        for attempt in range(100):
            if done>=2:break
            d=rng.randint(1,max(1,(len(tiles)-1)//8))
            start=rng.randrange(len(tiles)-8*d)
            seq=list(range(start,start+8*d+1,d))
            if rng.randrange(2):seq.reverse()
            a,b,c0,e,f,g,j,k,l=seq
            if kind=='gap':ctx=[c0,e,g];opts=[a,f,l];target=f
            elif kind=='near':ctx=[c0,e,f];opts=[a,g,l];target=g
            else:ctx=[e,f,g];opts=[c0,j,l];target=j
            used=ctx+opts
            if min(float(np.abs(feat[u]-feat[v]).mean())for u in opts for v in used if u!=v)<2.5:
                rejected+=1;continue
            if kind=='direction':
                for context,t in [(ctx,j),(ctx[::-1],c0)]:
                    emit(kind,context,opts.copy(),t,'The top row shows three successive views at equal time intervals, possibly in reverse. Which option comes next at the same interval?')
                done+=2
            else:
                emit(kind,ctx,opts,target,'Which option belongs between the second and third views in the top row?' if kind=='gap' else 'Which option is closest in time to the last view in the top row?')
                done+=1
    if ix%16==0:print(ix,len(rows),flush=True)
 assert len({r['sha'] for r in audit})==196
 Path('split.json').write_text(json.dumps(audit,indent=1))
 Path('ssl.json').write_text(json.dumps(rows))
 print(len(rows),rejected,flush=True)
 with zipfile.ZipFile(base/'train.zip','w',8) as z:
    for h in sorted({r['hashes'][0] for r in rows}):z.write(base/(h+'.jpg'),h+'.jpg')
    z.write('ssl.json')
if __name__=='__main__':build()
