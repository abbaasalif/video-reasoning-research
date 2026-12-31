"""Exploratory after the frozen run. Normalize camera field of view before using the same assignment code."""
from detect import *
import tracker
def wide(f):
    return np.median(f[-32:])<145 and np.median(f[:8,:,0])>125
def one(k):
    if real(k):return
    fs=read(k);a=next(fs)
    if not wide(a):return
    dest=Path('zoom',k+'.json')
    if dest.is_file():return
    import itertools
    ctx=[];d=[]
    for f in itertools.chain([a],fs):
        h,w=f.shape[:2];y,x=h//2,w//2;s=round(w*.179)
        obs,_=synth(f[y-s:y+s,x-s:x+s],ctx)
        d.append(obs)
    Path('zoommeasure',k+'.json').write_text(json.dumps(dict(det=d,start=1)))
    r=tracker.run(k,folder='zoommeasure')
    r['crop']=[x-s,y-s,s*2]
    dest.write_text(json.dumps(r))
    print(k,r['end'],flush=True)
if __name__=='__main__':
    for p in ['zoommeasure','zoom']:Path(p).mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(one,keys))
