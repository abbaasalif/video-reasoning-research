from tracker import *
from collections import Counter
def fp(frames):
    a=[]
    for i in np.linspace(0,len(frames)-1,5).round().astype(int):
        f=cv.dct(cv.resize(frames[i],(32,24),interpolation=cv.INTER_AREA).astype('f'))[1:10,1:10]
        a.append(f>np.median(f))
    return np.array(a)
def clip(b,w):
    a=cv.imdecode(np.frombuffer(b,np.uint8),0)
    return a.reshape(-1,128,w,192).transpose(0,2,1,3).reshape(-1,128,192).copy()
def check():
    path=base if (base/'exam.zip').is_file()else Path('.')
    sets=[]
    for k,n,m in [('learn','learn.json',4),('exam','movies.json',5)]:
        with zipfile.ZipFile(path/(k+'.zip'))as z:
            rows=load(n)
            assert rows==json.loads(z.read(n))
            expected={n}|{r['h']+'.jpg'for r in rows}
            if k=='learn':
                expected.add('paths.npz')
                assert z.read('paths.npz')==Path('paths.npz').read_bytes()
            assert set(z.namelist())==expected
            bank=[]
            for r in rows:
                b=z.read(r['h']+'.jpg');assert H(b)==r['h']
                if k=='exam':assert b==Path('images/'+r['id']+'.jpg').read_bytes()
                bank.append(fp(clip(b,m)))
            sets.append(np.stack(bank))
    old,new=sets
    if (Path('../Joint/test.json').exists()):
        previous=[fp(clip(Path('../Joint/images/'+r['video']+'.jpg').read_bytes(),4))for r in load('../Joint/test.json')]
        old=np.concatenate([old,np.stack(previous)])
    sim=np.minimum((old[:,None]!=new[None]).mean((2,3,4)),(old[:,None]!=new[None,:,::-1]).mean((2,3,4)))
    labels=load('labels.json');count=Counter(r.get('excluded','kept') for r in labels.values())
    assert len(labels)==205 and len(rows)==134 and len({r['h']for r in rows})==134
    clips={x['seq']:x for x in load('clips.json')}
    assert len(clips)==90
    diag=dict(counts=count,sources=len(old),pairs=int(sim.size),minimum=float(sim.min()),splits={})
    p=np.load('paths.npz')['paths']
    for key,arr in [('train',p[:960]),('validation',p[960:])]:
        end=arr[:,:,0,2]*arr[:,:,-1,2]
        diag['splits'][key]=dict(anchors=int(end.size),both=int(end.sum()),moving=int(np.sum(np.linalg.norm(arr[:,:,-1,:2]-arr[:,:,0,:2],axis=-1)*end>3)))
    print(diag,flush=True)
    if len(old)==400:dump('audit.json',diag)
    lk={}
    for r in rows:
        k=r['id']
        ims=clip(Path('images/'+k+'.jpg').read_bytes(),5)
        lk[k]=follow(ims,np.float32([r['anchor']]))[0].tolist()
    dump('opencv.json',lk)
    print('LK complete',len(lk))
if __name__=='__main__':check()
