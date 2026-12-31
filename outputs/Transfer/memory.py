"""Portable visual memory with audited edits. The evaluation uses unedited summaries only."""
import argparse
from indexer import *
from vision import fit,grid,jpeg,sha
class Memory:
    def __init__(self,video,root,weights='encoder.npz',k=12,mode='raw'):
        if mode not in ('raw','learned','uniform'):raise ValueError('Unknown mode')
        self.root=Path(root); self.root.mkdir(exist_ok=True,parents=True)
        self.video=Path(video)
        self.x,self.fps=decode(self.video)
        self.w=dict(np.load(weights))
        self.src=digest(video);self.hash=digest(weights)
        self.log=self.root/'journal.jsonl'
        self.history=[json.loads(s) for s in self.log.read_text().splitlines()] if self.log.is_file()else[]
        self.mode=mode
        if not self.history:
            self.write('initial',[[i,0.,0.,1.,1.]for i in choose(self.x,self.w,k)[mode]])
        else:
            for j,r in enumerate(self.history):
                if (self.src,self.hash,self.mode,j)!=(r['source'],r['weights'],r['mode'],r['version']):raise ValueError('Source, weights, version or policy differs')
                if r['sheet']!=digest(self.root/('%03d.jpg'%j)):raise ValueError('Sheet modified')
    def write(self,reason,slots):
        tiles=[];cap=cv.VideoCapture(str(self.video))
        try:
            for i,a,b,c,d in slots:
                if not(0<=i<len(self.x) and 0<=a<c<=1 and 0<=b<d<=1):raise ValueError('Bad frame or box')
                cap.set(cv.CAP_PROP_POS_FRAMES,i);ok,f=cap.read()
                if not ok:raise ValueError(i)
                h,w=f.shape[:2];crop=f[round(b*h):round(d*h),round(a*w):round(c*w)]
                if not crop.size:raise ValueError('Subpixel crop')
                tiles.append(('F%d  %.2fs'%(i,i/self.fps),fit(crop,384,384)))
        finally:cap.release()
        sheet=jpeg(grid(tiles,4,222,156))
        j=len(self.history);p=self.root/('%03d.jpg'%j)
        rec=dict(version=j,source=self.src,weights=self.hash,mode=self.mode,sheet=sha(sheet),reason=reason,slots=slots)
        with p.open('xb')as f:f.write(sheet)
        with self.log.open('a')as f:f.write(json.dumps(rec)+'\n')
        self.history.append(rec)
        return rec
    def edit(self,slot,frame,box=(0.,0.,1.,1.)):
        slots=self.history[-1]['slots'].copy()
        if not 0<=slot<len(slots):raise ValueError('Bad slot')
        slots[slot]=[frame,*box]
        return self.write('replace slot %d'%slot,slots)
    def restore(self,version):return self.write('restore %d'%version,self.history[version]['slots'])
    def find(self,query,limit=5,exclude=0):
        # Search the entire video from a visual example, suppressing near-duplicates in time.
        if not 0<=query<len(self.x) or limit<1:raise ValueError(query)
        t=thumb(self.x);frames=np.arange(len(t))
        raw,pred=measure(t,np.full(len(t),query),frames,self.w)
        scores=pred if self.mode=='learned' else raw
        result=[];taken=[query]
        for i in np.argsort(scores):
            if min(abs(int(i)-v)for v in taken)<=max(exclude,round(self.fps*.15)):continue
            taken.append(int(i));result.append(dict(frame=int(i),seconds=round(i/self.fps,4),distance=float(scores[i])))
            if len(result)==limit:break
        return result
    def window(self,start,end,k):
        if not 0<=start<end<len(self.x):raise ValueError('Outside video')
        return [start+i for i in choose(self.x[start:end+1],self.w,k)[self.mode]]
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('video');p.add_argument('directory')
    p.add_argument('--mode',choices=['uniform','raw','learned'],default='raw')
    p.add_argument('--k',type=int,default=12)
    action=p.add_mutually_exclusive_group()
    action.add_argument('--find',type=int);action.add_argument('--edit',type=int,nargs=2,metavar=('SLOT','FRAME'))
    action.add_argument('--restore',type=int);action.add_argument('--window',nargs=2,type=int)
    p.add_argument('--box',nargs=4,type=float,default=(0,0,1,1))
    args=p.parse_args()
    m=Memory(args.video,args.directory,k=args.k,mode=args.mode)
    if args.find is not None:result=m.find(args.find)
    elif args.edit:result=m.edit(*args.edit,args.box)
    elif args.restore is not None:result=m.restore(args.restore)
    elif args.window:result=m.window(*args.window,args.k)
    else:result=m.history[-1]
    print(json.dumps(result))

