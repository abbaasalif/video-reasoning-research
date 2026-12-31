"""Train a single-image motion student from temporal context alone. No simulator imports."""
import argparse,hashlib,time,json,random
from pathlib import Path
import cv2 as cv, numpy as np, torch
from torch import nn
from torch.nn import functional as F
cv.setNumThreads(1);torch.set_num_threads(6)
SEED=45126
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(path):
    c=cv.VideoCapture(str(path));fps=c.get(cv.CAP_PROP_FPS);frames=[]
    while True:
        ok,f=c.read()
        if not ok:break
        frames.append(cv.resize(f,(384,240),interpolation=cv.INTER_AREA))
    c.release()
    if len(frames)<12 or fps<=0:raise ValueError('Need a video with at least 12 frames and constant fps')
    return np.stack(frames),fps
def background(x):
    # A clip median has no access to the simulation or class vocabulary.
    return np.median(x[np.round(np.linspace(0,len(x)-1,min(31,len(x)))).astype(int)],axis=0).astype('uint8')
def pseudo(frame,bg):
    d=cv.absdiff(frame,bg).max(2)
    # Otsu on a blurred change image, with a floor against codec noise.
    smooth=cv.GaussianBlur(d,(3,3),.65)
    t,_=cv.threshold(smooth,0,255,cv.THRESH_BINARY+cv.THRESH_OTSU)
    p=(smooth>max(22,t*.85)).astype('uint8')
    p=cv.morphologyEx(p,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5)))
    return cv.morphologyEx(p,cv.MORPH_OPEN,cv.getStructuringElement(cv.MORPH_ELLIPSE,(3,3)))
def block(a,b):
    return nn.Sequential(nn.Conv2d(a,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.ReLU(),nn.Conv2d(b,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.ReLU())
class Student(nn.Module):
    def __init__(self):
        super().__init__()
        self.a=block(3,8);self.b=block(8,16);self.c=block(16,24)
        self.up=block(40,16);self.mask=nn.Sequential(block(24,8),nn.Conv2d(8,1,1))
    def forward(self,x):
        a=self.a(x);b=self.b(F.avg_pool2d(a,2));c=self.c(F.avg_pool2d(b,2))
        u=self.up(torch.cat([F.interpolate(c,scale_factor=2),b],dim=1))
        return self.mask(torch.cat([F.interpolate(u,scale_factor=2),a],dim=1))
def patches(files,rng):
    batch=[]
    for f in files:
        x,_=read(f);bg=background(x)
        for i in range(0,len(x),3):
            y=pseudo(x[i],bg)
            pts=np.argwhere(y)
            for n in range(3):
                if n==0 or not len(pts):cy,cx=rng.integers([32,32],np.array(y.shape)-32)
                else:cy,cx=pts[rng.integers(len(pts))]+rng.integers(-16,17,size=2)
                a,b=np.clip([cy-32,cx-32],0,np.array(y.shape)-64)
                batch.append(np.dstack([x[i,a:a+64,b:b+64],y[a:a+64,b:b+64]]))
    return torch.from_numpy(np.stack(batch)).permute(0,3,1,2)
def train(src,out,epochs):
    files=sorted(Path(src).glob('*.mp4'));assert len(files)>=6
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    t=time.time();torch.manual_seed(SEED);rng=np.random.default_rng(SEED)
    # Validation uses whole videos. Checkpoint epoch is fixed, never selected by a race score.
    # Group visually near-identical backgrounds without reading scene or pairing metadata.
    thumbs=np.array([cv.resize(background(read(f)[0]),(128,80),interpolation=cv.INTER_AREA) for f in files],dtype=np.float32)
    distance=np.sqrt(np.mean((thumbs[:,None]-thumbs[None,:])**2,axis=(2,3,4)))
    groups=[];left=set(range(len(files)))
    while left:
        first=min(left);part={first}
        while True:
            linked={j for i in part for j in left if distance[i,j]<2.5}
            if linked<=part:break
            part.update(linked)
        groups.append(sorted(part));left-=part
    assert len(groups)>=3
    rng.shuffle(groups)
    fileorder=sum(groups,[]);n=sum(map(len,groups[:max(1,len(groups)//6)]))
    print('Background groups',len(groups),'sizes',list(map(len,groups)),flush=True)
    train=[files[i]for i in fileorder[n:]];valid=[files[i]for i in fileorder[:n]]
    meta=dict(groups=[[files[i].name for i in g]for g in groups],seed=SEED,torch=torch.__version__,inputs={f.name:digest(f)for f in files},train=[f.name for f in train],validation=[f.name for f in valid],epochs=epochs,history=[])
    x=patches(train,rng);v=patches(valid,rng)
    net=Student().to(memory_format=torch.channels_last)
    meta.update(train_patches=len(x),validation_patches=len(v),parameters=sum(p.numel()for p in net.parameters()))
    opt=torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=1e-4)
    print('Patches',len(x),len(v),meta['parameters'],'parameters',flush=True)
    def score():
        net.eval()
        with torch.inference_mode():
            tot=inter=0
            for q in v.split(48):
                pred=net(q[:,:3].float()/127.5-1)>0
                tgt=q[:,3:]>0
                tot+=(pred|tgt).sum().item();inter+=(pred&tgt).sum().item()
            return round(inter/max(1,tot),5)
    meta['initial_iou']=score()
    for e in range(epochs):
        net.train();losses=[]
        for ids in torch.randperm(len(x)).split(48):
            q=x[ids].float()
            if rng.random()<.5:q=q.flip(3)
            if rng.random()<.5:q=q.flip(2)
            # Photometric augmentation and channel permutations discourage a fixed color lookup.
            image=q[:,:3]/255.
            if rng.random()<.48:image=image[:,torch.randperm(3)]
            gain=torch.rand(len(ids),3,1,1)*.46+.78
            image=(image*gain+torch.randn(len(ids),1,1,1)*.045+torch.randn_like(image)*.013).clamp(0,1)
            target=q[:,3:]
            logits=net((image*2-1).contiguous(memory_format=torch.channels_last))
            prob=logits.sigmoid()
            loss=F.binary_cross_entropy_with_logits(logits,target,pos_weight=torch.tensor(3.0))+.6*(1-(2*(prob*target).sum()+1)/(prob.sum()+target.sum()+1))
            opt.zero_grad(set_to_none=True);loss.backward();opt.step();losses.append(float(loss.detach()))
        hist=dict(epoch=e+1,loss=round(float(np.mean(losses)),5),validation_motion_iou=score(),seconds=round(time.time()-t,2))
        print(hist,flush=True);meta['history'].append(hist)
        (out/'training.json').write_text(json.dumps(meta,indent=1))
    torch.save(net.state_dict(),out/'weights.pt')
    meta['weights']=digest(out/'weights.pt')
    (out/'training.json').write_text(json.dumps(meta,indent=1))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('--out',default='model');p.add_argument('--epochs',type=int,default=8)
    a=p.parse_args();train(a.source,a.out,a.epochs)

