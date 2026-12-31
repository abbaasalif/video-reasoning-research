"""Export compact spatial descriptors for paired and historical training inputs."""
from encoder import Encoder,torch,np,sha
from pathlib import Path
import time,json
scratch=Path('../../work/branch')
def compact(tok):
    # Retain grid-level descriptors with stable positions. No object labels.
    x=tok.astype('f')
    a=np.stack([a.mean((1,2))for row in np.array_split(x,2,axis=1)for a in np.array_split(row,3,axis=2)],1)
    a=np.concatenate([a,x.mean((1,2))[:,None,:]],axis=1)
    return a/np.linalg.norm(a,axis=-1,keepdims=True).clip(1e-7)
def prior():
    assets=Path('features');assets.mkdir(exist_ok=True)
    for j,(d,w)in enumerate([('Resolve','resolve'),('Inquiry','inquiry')]):
        for i in range(32 if not j else 16):
            v=f'v{i:02d}';file=assets/f'r{j*32+i:02d}.npz'
            if file.exists():continue
            with np.load(f'../../work/{w}/encoded/{v}.npz')as z:
                info=json.loads(z['meta'].item())
                assert info['sha']==sha(f'../{d}/videos/{v}.mp4')
                np.savez(file,features=compact(z['tokens']).astype('e'),source=info['sha'])
    for i,p in enumerate(sorted(Path('train').glob('*.mp4'))):
        file=assets/f's{i:02d}.npz'
        if file.exists():continue
        with np.load('../../work/pulse/pretrain/'+p.stem+'.npz')as z:
            assert z['key'].item()==sha(p)+sha('pretrain.py')+sha('encoder.py')
            np.savez(file,features=compact(z['t']).astype('e'),source=sha(p))
def pairs():
    torch.set_num_threads(3)
    net=Encoder()
    for i in range(64):
        p=Path(f'pairs/p{i:02d}.npz');file=Path(f'features/p{i:02d}.npz')
        if file.exists():continue
        while not p.is_file():time.sleep(4)
        t=time.time()
        with np.load(p)as z:rgb=z['rgb']
        assert rgb.shape==(2,40,128,192,3)
        tok,_=net(rgb.reshape(80,128,192,3)[:,:,:,::-1])
        np.savez(file,features=compact(tok).reshape(2,40,7,-1).astype('e'),source=sha(p))
        print(i,round(time.time()-t,1),flush=True)
if __name__=='__main__':prior();pairs()
