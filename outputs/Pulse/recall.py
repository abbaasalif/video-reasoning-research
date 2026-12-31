"""Time and region retrieval over the immutable track ledger. No network or benchmark imports."""
import argparse,json,hashlib,cv2 as cv
import numpy as np
from pathlib import Path
from vision import grid,jpeg,sha
class Memory:
    def __init__(self,video,record,mode='dino'):
        self.video=Path(video);self.record=Path(record);r=json.loads(self.record.read_bytes())
        self.mode=mode;self.tracks=r['modes'][mode]['tracks'];self.returns=r['modes'][mode]['events']
        self.ids=np.array(r['frame']);self.seconds=np.array(r['seconds'])
        self.hash=sha(self.video.read_bytes());self.trace_hash=sha(self.record.read_bytes())
        if r.get('source_hash') and self.hash!=r['source_hash']:raise ValueError('Video does not match the memory')
    def find(self,t,xy=None):
        # Retrieve nearby tracks, rank by normalized distance in time and position.
        hits=[]
        for idx,q in enumerate(self.tracks):
            a=np.array(q)
            cost=abs(a[:,1]-t)
            if xy is not None:cost+=np.linalg.norm(a[:,2:4]/[192,128]-xy,axis=1)*2
            j=int(cost.argmin())
            hits.append((float(cost[j]),idx,q[j][0],q[j][1]))
        return sorted(hits)[:5]
    def summary(self,idx):
        q=self.tracks[idx]
        return dict(id=idx,start=q[0][1],end=q[-1][1],observations=len(q),gaps=[r for r in self.returns if r['id']==idx])
    def retrieve(self,idx,budget=8):
        q=self.tracks[idx];wanted=set(np.linspace(0,len(q)-1,min(len(q),budget)).round().astype(int))
        gaps=sorted([(b[1]-a[1],j)for j,(a,b)in enumerate(zip(q,q[1:]))],reverse=True)
        if len(q)>budget and budget>=5:
            chosen={0,len(q)-1}
            for _,j in gaps[:min(2,(budget-2)//2)]:chosen.update([j,j+1])
            while len(chosen)<budget:
                chosen.add(max(wanted-chosen,key=lambda x:min(abs(q[x][1]-q[i][1])for i in chosen)))
            wanted=chosen
        return [q[i] for i in sorted(wanted)]
    def write(self,idx,directory):
        items=self.retrieve(idx);tiles=[]
        cap=cv.VideoCapture(str(self.video))
        for f,t,x,y,w,h in items:
            cap.set(1,f);ok,im=cap.read()
            if not ok:raise ValueError(f)
            b,a=im.shape[:2];cx,cy=x*a/192,y*b/128
            crop=cv.getRectSubPix(im,(max(10,int(1.7*w*a/192)),max(10,int(1.7*h*b/128))),(cx,cy))
            tiles.extend([(f'F{f}  {t:.2f}s',im),(f'Track {idx} / F{f}',crop)])
        cap.release()
        dest=Path(directory);dest.mkdir(exist_ok=True,parents=True)
        blob=jpeg(grid(tiles,4,240,160));h=sha(blob)
        (dest/(h+'.jpg')).write_bytes(blob)
        with (dest/'history.jsonl').open('a')as out:
            print(json.dumps(dict(source=self.hash,mode=self.mode,record=self.trace_hash,track=idx,observations=items,sheet=h)),file=out)
        return h
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('video');p.add_argument('record');p.add_argument('--at',type=float,default=0.);p.add_argument('--xy',nargs=2,type=float);p.add_argument('--id',type=int);p.add_argument('--out',default='review')
    args=p.parse_args();m=Memory(args.video,args.record)
    hits=m.find(args.at,args.xy)
    if not hits:raise ValueError('No regions detected')
    key=args.id if args.id is not None else hits[0][1]
    print(json.dumps(dict(nearby=hits,summary=m.summary(key),sheet=m.write(key,args.out))))

