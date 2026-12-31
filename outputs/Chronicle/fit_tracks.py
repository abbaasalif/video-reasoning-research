"""Video-only labels from forward/backward point tracks under synthetic camera views."""
from association import *
import json,hashlib,sys
SEED=942734
MODES=['fixed','pan','zoom','handheld']
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def extract(path):
    seed=int(sha(path)[:8],16)^SEED
    rng=np.random.default_rng(seed)
    c=cv.VideoCapture(str(path));fps=c.get(5);frames=[]
    while True:
        ok,x=c.read()
        if not ok:break
        frames.append(cv.resize(x,(192,128),interpolation=cv.INTER_AREA))
    c.release()
    gray=[cv.cvtColor(x,cv.COLOR_BGR2GRAY)for x in frames]
    out=[]
    for start in [0,16,32,48]:
        n=len(gray)-start
        pts=cv.goodFeaturesToTrack(gray[start],96,.0008,8)
        if pts is None:continue
        p=[pts[:,0].copy()];good=[np.ones(len(pts),bool)]
        for i in range(start+1,len(gray)):
            a=np.ascontiguousarray(p[-1])
            b,ok,_=cv.calcOpticalFlowPyrLK(gray[i-1],gray[i],a,None,winSize=(15,15),maxLevel=2)
            u,ok2,_=cv.calcOpticalFlowPyrLK(gray[i],gray[i-1],b,None,winSize=(15,15),maxLevel=2)
            valid=good[-1]&(ok&ok2).ravel().astype(bool)&(np.linalg.norm(a-u,axis=1)<1.5)&((b>=4)&(b<S-4)).all(1)
            b[~valid]=a[~valid];p.append(b);good.append(valid)
        p=np.array(p);good=np.array(good)
        for mode in MODES:
            P=[];D=[];G=[];M=[]
            theta=rng.uniform(-1,1);s=rng.choice([-1,1])
            for j,src in enumerate(frames[start:]):
                t=j/fps
                a,z,dx,dy=0,1,0,0
                if mode=='pan':dx=24*np.sin(1.4*t)*s;dy=8*np.cos(1.5*t)
                if mode=='zoom':z=1.07+.16*np.sin(1.72*t);a=4*theta*np.sin(1.35*t)
                if mode=='handheld':
                    a=theta*6*np.sin(t*2.1)+rng.normal(0,.6);z=1.08+.07*np.cos(t*3)
                    dx=15*np.sin(3*t)+rng.normal(0,1.6);dy=7*np.cos(t*2.7)+rng.normal(0,1.)
                m=cv.getRotationMatrix2D((96,64),float(a),float(z));m[:,2]+=[dx,dy]
                im=cv.warpAffine(src,m,(192,128),borderMode=cv.BORDER_REFLECT)
                xy=transform(p[j],m)
                boxes=np.column_stack([xy,np.full_like(xy,17*z)])
                D.append(appearance(im,boxes));P.append(xy);G.append(good[j]&((xy>=6)&(xy<S-6)).all(1))
                M.append(np.vstack([m,[0,0,1]]))
            D=np.array(D);P=np.array(P);G=np.array(G)
            for step in [1,2,4,8,16,32,48]:
                for rate in [.5,1.,2.]:
                    base=int(rng.integers(3,max(4,n-step)))
                    end=base+step
                    if end>=n:continue
                    ids=np.flatnonzero(G[end]&G[base]&G[base-3]&G[base-1])
                    if len(ids)<3:continue
                    ids=rng.choice(ids,min(14,len(ids)),replace=False)
                    sec=step/fps/rate
                    world=M[end]@np.linalg.inv(M[base]);world=world[:2].copy()
                    # Noise emulates imperfect registration, never uses simulator pose.
                    world[:,2]+=rng.normal(0,.6+min(sec,2),2)
                    last=transform(P[base,ids],world)
                    velocity=(p[base,ids]-p[base-3,ids])@M[end][:2,:2].T/(3/fps/rate)
                    desc=D[base,ids];proto=D[[base-3,base-1,base]][:,ids].mean(0)
                    choices=np.column_stack([ids,np.roll(ids,1),np.roll(ids,-1)])
                    nextd=D[end,choices]+rng.normal(0,.015,(len(ids),3,48))
                    q=pair_features(last[:,None],velocity[:,None],P[end,choices],desc[:,None],proto[:,None],nextd,sec,3/fps/rate)
                    out.append((q,MODES.index(mode),sec,rate))
    assert out
    return {k:np.array(v) for k,v in zip(['x','mode','seconds','rate'],zip(*[(row,m,t,r)for x,m,t,r in out for row in x]))}
def main():
    import concurrent.futures as cf
    f=Path('scratch');f.mkdir(exist_ok=True)
    def build(p):
        path=f/(p.stem+'.npz')
        data=extract(p);np.savez_compressed(path,**data,sha=sha(p));return p.stem,len(data['x'])
    with cf.ThreadPoolExecutor(4)as pool:
        for k,n in pool.map(build,sorted(Path('train').glob('*.mp4'))):print(k,n,flush=True)
def fit():
    import torch
    from torch import nn
    torch.set_num_threads(4);torch.manual_seed(SEED)
    data=[];inputs={}
    for p in sorted(Path('train').glob('*.mp4')):
        inputs[p.as_posix()]=sha(p)
        with np.load(Path('scratch',p.stem+'.npz'))as z:
            assert z['sha'].item()==sha(p);data.append(dict(z))
    assert len(data)==48
    x=np.concatenate([z['x']for z in data])
    x=torch.from_numpy(x)
    mean=x.mean((0,1));sd=x.std((0,1)).clamp(min=.01)
    x=((x-mean)/sd).clip(-6,6)
    model=nn.Sequential(nn.Linear(x.shape[-1],40),nn.ReLU(),nn.Linear(40,24),nn.ReLU(),nn.Linear(24,1))
    opt=torch.optim.AdamW(model.parameters(),lr=.002)
    history=[]
    for epoch in range(10):
        losses=[]
        for ids in torch.randperm(len(x)).split(512):
            logits=model(x[ids]).squeeze(-1)
            labels=torch.zeros_like(logits);labels[:,0]=1
            loss=nn.functional.binary_cross_entropy_with_logits(logits,labels)
            opt.zero_grad();loss.backward();opt.step();losses.append(loss.item())
        history.append(float(np.mean(losses)));print(epoch+1,history[-1],flush=True)
    params=dict(mean=mean.numpy(),sd=sd.numpy())
    for i,l in enumerate(model[::2]):
        params['a%d'%i]=l.weight.detach().numpy().T;params['b%d'%i]=l.bias.detach().numpy()
    np.savez('affinity.npz',**params)
    secs=np.concatenate([z['seconds']for z in data]);m=np.concatenate([z['mode']for z in data])
    info=dict(files=inputs,seed=SEED,mode_counts={v:int((m==i).sum()) for i,v in enumerate(MODES)},min_seconds=float(secs.min()),max_seconds=float(secs.max()),triplets=len(secs),loss=history,params=sum(p.numel()for p in model.parameters()),torch=torch.__version__,sha={p:sha(p)for p in ['affinity.npz','fit_tracks.py','association.py']})
    Path('training.json').write_text(json.dumps(info,indent=1))
if __name__=='__main__':fit()if '--fit'in sys.argv else main()
