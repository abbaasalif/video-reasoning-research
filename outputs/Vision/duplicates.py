"""Flag similar opening images for a multi-time comparison. Never changes the sample."""
from pathlib import Path
import numpy as np,json,cv2 as cv,time
cv.setNumThreads(1)
def load(p):return json.loads(Path(p).read_bytes())
def fp(p,full=False):
 c=cv.VideoCapture(str(p),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1]) if hasattr(cv,'CAP_PROP_N_THREADS') else cv.VideoCapture(str(p))
 n=c.get(7);a=[]
 for t in ([0,.23,.49,.74,.94]if full else [0]):
    if t:c.set(1,round((n-1)*t))
    ok,im=c.read();assert ok,p
    gray=cv.cvtColor(cv.resize(im,(64,36),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
    f=cv.dct(gray.astype('f'))[:9,:12].reshape(-1)[1:];a.append(f>np.median(f))
 c.release()
 return np.array(a)
old={r['source']:Path('../'+s+'/videos/'+k+'.mp4') for s in 'Pulse Chronicle Inquiry Resolve Branch Tempo Reader'.split()for k,r in load('../'+s+'/labels.json').items()}
new={r['source']:Path('videos/'+k+'.mp4') for k,r in load('labels.json').items()}
assert len(old)==324 and len(new)==64 and not (old.keys()&new.keys())
allpaths={**new,**old};frames={}
for i,(k,p)in enumerate(allpaths.items()):
 frames[k]=fp(p)
 if i%50==0:print(i,flush=True)
pairs=[]
for k in new:
 for l in allpaths:
    if l==k or (l in new and k>l):continue
    pairs.append((float(np.mean(frames[k]!=frames[l])),k,l))
flags=[];cache={}
for distance,k,l in sorted(pairs):
 if distance>.26 and len(flags)>=5:break
 for u in [k,l]:
    if u not in cache:cache[u]=fp(allpaths[u],True)
 flags.append(dict(a=k,b=l,opening=distance,five_frames=float(np.mean(cache[k]!=cache[l]))))
out=dict(new=len(new),old=len(old),pair_count=len(pairs),checked=flags)
Path('duplicates.json').write_text(json.dumps(out,indent=1))
print(len(flags),sorted(flags,key=lambda r:r['five_frames'])[:4])
