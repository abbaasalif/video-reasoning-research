"""Portable visual memory with audited edits. The evaluation uses unedited summaries only."""
import argparse
from harness import *
from vision import fit,grid,jpeg,sha
class Memory:
    def __init__(self,video,root,k=12,mode='learned'):
        if mode not in ('raw','learned','uniform','initial'):raise ValueError('Unknown mode')
        self.root=Path(root); self.root.mkdir(exist_ok=True,parents=True)
        self.video=Path(video)
        self.x,self.ids,self.n,self.fps=decode(self.video)
        self.nets=models()
        self.src=digest(video);self.hash=digest('learned.pt')+digest('initial.pt')+digest('harness.py')
        self.log=self.root/'journal.jsonl'
        self.history=[json.loads(s) for s in self.log.read_text().splitlines()] if self.log.is_file()else[]
        self.mode=mode
        if not self.history:
            self.write('initial',[[i,0.,0.,1.,1.]for i in inspect(self.x,self.ids,self.n,self.nets,k)[0][mode]])
        else:
            for j,r in enumerate(self.history):
                if (self.src,self.hash,self.mode,j)!=(r['source'],r['weights'],r['mode'],r['version']):raise ValueError('Source, weights, version or policy differs')
                if r['sheet']!=digest(self.root/('%03d.jpg'%j)):raise ValueError('Sheet modified')
    def write(self,reason,slots):
        tiles=[];cap=cv.VideoCapture(str(self.video))
        try:
            for i,a,b,c,d in slots:
                if not(0<=i<self.n and 0<=a<c<=1 and 0<=b<d<=1):raise ValueError('Bad frame or box')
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
    @torch.inference_mode()
    def find(self,query,limit=5,exclude=0):
        if not 0<=query<self.n or limit<1:raise ValueError(query)
        # For visual search only, pool the patch representation in fixed spatial cells.
        q=int(abs(self.ids-query).argmin())
        pos=np.float32([[x,y]for y in range(8,H,16)for x in range(8,W,16)])
        a=np.array([describe(im,pos)for im in self.x])
        scores=np.abs(a-a[q]).mean((1,2))
        if self.mode in self.nets:
            h=F.normalize(self.nets[self.mode].visual(torch.from_numpy(a)),dim=-1)
            scores=(1-(h*h[q]).sum(-1)).mean(-1).numpy()
        result=[];taken=[int(self.ids[q])]
        for j in np.argsort(scores):
            i=int(self.ids[j])
            if min(abs(i-v)for v in taken)<=max(exclude,round(self.fps*.15)):continue
            taken.append(i);result.append(dict(query=taken[0],frame=i,seconds=round(i/self.fps,4),distance=float(scores[j])))
            if len(result)==limit:break
        return result
    def window(self,start,end,k):
        if not 0<=start<end<self.n or not 2<=k<=end-start+1:raise ValueError('Invalid span or budget')
        n=end-start+1;ids=np.linspace(0,n-1,min(120,n)).round().astype(int);c=cv.VideoCapture(str(self.video))
        c.set(cv.CAP_PROP_POS_FRAMES,start)
        keep=set(ids);x=[]
        for j in range(n):
            assert c.grab()
            if j in keep:x.append(cv.resize(c.retrieve()[1],(W,H),interpolation=cv.INTER_AREA))
        c.release()
        if n<14:result=np.linspace(0,n-1,k).round().astype(int).tolist()
        else:result=inspect(np.stack(x),ids,n,self.nets,k)[0][self.mode]
        return [start+i for i in result]
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('video');p.add_argument('directory')
    p.add_argument('--mode',choices=['uniform','raw','initial','learned'],default='learned')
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

