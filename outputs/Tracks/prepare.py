from tracker import *
import shutil
from PIL import Image
from io import BytesIO
from collections import Counter
root='DAVIS/'
def unpack(raw):
    mask=np.asarray(Image.open(BytesIO(raw)))
    assert mask.ndim==2
    return mask
def center(m,k):
    y,x=np.nonzero(m==k)
    return [float(x.mean()),float(y.mean()),int(len(x))] if len(x) else None
def build():
    clips=[];labels={};answers={};queries=[]
    history=set(load('../Joint/previous.json'))|{x['sha'] for x in load('../Joint/test.json')}
    old=set(x['h'] for x in load('../Joint/learn.json')+load('../Joint/test.json'))
    src=base/'DAVIS.zip'
    with zipfile.ZipFile(src)as z:
        names=z.namelist()
        sequences=sorted(set(k.split('/')[-2]for k in names if 'JPEGImages/480p/'in k and k.endswith('.jpg')))
        assert len(sequences)==90,(len(sequences),names[:2])
        with zipfile.ZipFile(base/'exam.zip','w')as out:
            Path('images').mkdir(exist_ok=True)
            Path('masks').mkdir(exist_ok=True)
            for i,seq in enumerate(sequences):
                paths=sorted(k for k in names if '/JPEGImages/480p/'+seq+'/'in k and k.endswith('.jpg'))
                ids=np.rint(np.linspace(0,len(paths)-1,15)).astype(int).tolist()
                assert len(set(ids))==15
                files=[z.read(paths[j])for j in ids]
                masks=[z.read(paths[j].replace('JPEGImages','Annotations').replace('.jpg','.png'))for j in ids]
                ms=list(map(unpack,masks))
                h,w=ms[7].shape;s=min(192/w,128/h);W,Ht=round(w*s),round(h*s);ox=(192-W)//2;oy=(128-Ht)//2
                raw=np.zeros((15,128,192,3),'uint8')
                for t,f in enumerate(files):raw[t,oy:oy+Ht,ox:ox+W]=cv.resize(cv.imdecode(np.frombuffer(f,'uint8'),1),(W,Ht),interpolation=cv.INTER_AREA)
                clips.append(dict(seq=seq,frames=ids,total=len(paths),shape=[w,h],canvas=[W,Ht,ox,oy],files=[H(b)for b in files],masks=[H(b)for b in masks]))
                if i%10==0:print('sequence',i,flush=True)
                for k in range(1,int(min(254,max(int(m[m!=255].max()) for m in ms)))+1):
                    truth=[center(m,k)for m in ms]
                    key=seq+'_'+str(k)
                    r=dict(seq=seq,object=k,truth=truth)
                    labels[key]=r
                    if any(truth[t]is None or truth[t][2]<w*h*.002 for t in (0,7,14)):
                        r['excluded']='visibility';continue
                    delta=(np.array(truth[-1][:2])-truth[0][:2])*np.array([W/w,Ht/h])
                    if max(abs(delta))<9.6:
                        r['excluded']='small movement';continue
                    dim=int(abs(delta[1])>abs(delta[0]))
                    # Place a marker inside the target using only its middle-frame mask.
                    mask=(ms[7]==k).astype('uint8')
                    y,x=np.unravel_index(cv.distanceTransform(mask,cv.DIST_L2,5).argmax(),mask.shape)
                    anchor=[int(round(x*W/w))+ox,int(round(y*Ht/h))+oy]
                    r.update(delta=delta.tolist(),axis=dim,anchor=anchor)
                    rendered=raw.copy();cv.circle(rendered[7],anchor,4,(0,0,0),-1);cv.circle(rendered[7],anchor,3,(255,0,255),-1)
                    def encode(a):return cv.imencode('.jpg',np.vstack([np.hstack(a[j:j+5])for j in range(0,15,5)]),[cv.IMWRITE_JPEG_QUALITY,93])[1].tobytes()
                    sheet=encode(rendered);hs=H(sheet);assert hs not in old|history
                    r['h']=hs;Path('images/'+key+'.jpg').write_bytes(sheet);out.writestr(hs+'.jpg',sheet)
                    np.savez_compressed('masks/'+key+'.npz',m=np.stack([cv.resize((m==k).astype('uint8'),(W,Ht),interpolation=cv.INTER_NEAREST)for m in ms]))
                    movie=dict(id=key,anchor=anchor,h=hs)
                    # The only nonvisual query information for the learned probe is the location of the visible dot.
                    movie['q']=[]
                    for task in ['direction','swapped','endpoint']:
                        opts=['left','right']if dim==0 else ['up','down']
                        axis=['horizontal','vertical'][dim]
                        if task=='endpoint':
                            side=['rightmost','lowest'][dim]
                            stem=f'In which frame is its visible center {side} in the image? Compare the first and last frames only.'
                            opts=['first frame','last frame']
                        else:stem=f'From the first frame to the last, which way does its visible center move on the {axis} image axis?'
                        order=int(H(('switch846/'+key).encode())[:4],16)%2
                        if task=='swapped':order=1-order
                        if task=='endpoint':order=int(H(('endpoint444/'+key).encode())[:4],16)%2
                        if order:opts=opts[::-1]
                        for rev in [False,True]:
                            j='r%04d'%len(answers)
                            sign=int((delta[dim]>0)!=rev)
                            answers[j]=dict(id=key,task=task,rev=rev,axis=dim,truth='AB'[sign^order],positive='AB'[1^order],opts=opts)
                            movie['q'].append(dict(j=j,rev=rev,text=stem+'\nA. '+opts[0]+'\nB. '+opts[1]))
                    queries.append(movie)
            dump('movies.json',queries);out.write('movies.json')
    dump('clips.json',clips);dump('labels.json',labels);dump('answers.json',answers)
    print('objects',len(labels),'reasons',Counter(r.get('excluded','eligible')for r in labels.values()),'seqs',len({r['seq']for r in labels.values()if 'axis'in r}),Counter(r['axis']for r in labels.values()if 'axis'in r))
if __name__=='__main__':build()
