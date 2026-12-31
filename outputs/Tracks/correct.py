"""Geometry-only correction before scoring. Keep all objects and every choice unchanged."""
from tracker import *
def correct():
    clips={c['seq']:c for c in load('clips.json')}
    movies=load('movies.json');labels=load('labels.json');changes={}
    out=base/'correction';out.mkdir(exist_ok=True)
    with zipfile.ZipFile(base/'DAVIS.zip')as src,zipfile.ZipFile('patch.zip','w')as z:
        for r in movies:
            k=r['id'];l=labels[k];clip=clips[l['seq']];W,h,ox,oy=clip['canvas'];a,b=r['anchor']
            mask=np.load('masks/'+k+'.npz')['m'][7]
            if 0<=a-ox<W and 0<=b-oy<h and mask[b-oy,a-ox]:continue
            d=cv.distanceTransform(np.pad(mask,1),cv.DIST_L2,5)[1:-1,1:-1]
            y,x=np.unravel_index(d.argmax(),mask.shape)
            assert mask[y,x]
            marker=[int(x)+ox,int(y)+oy]
            frames=[]
            for t,j in enumerate(clip['frames']):
                name='DAVIS/JPEGImages/480p/'+l['seq']+'/%05d.jpg'%j
                raw=src.read(name);assert H(raw)==clip['files'][t]
                im=np.zeros((128,192,3),np.uint8)
                im[oy:oy+h,ox:ox+W]=cv.resize(cv.imdecode(np.frombuffer(raw,np.uint8),1),(W,h),interpolation=cv.INTER_AREA)
                frames.append(im)
            cv.circle(frames[7],marker,4,(0,0,0),-1);cv.circle(frames[7],marker,3,(255,0,255),-1)
            data=cv.imencode('.jpg',np.vstack([np.hstack(frames[j:j+5])for j in range(0,15,5)]),[cv.IMWRITE_JPEG_QUALITY,93])[1].tobytes()
            changes[k]=dict(old=r['anchor'],new=marker,old_hash=r['h'],new_hash=H(data))
            r.update(anchor=marker,h=H(data))
            z.writestr(H(data)+'.jpg',data)
        assert len(changes)==10
        z.writestr('movies.json',json.dumps([r for r in movies if r['id']in changes]))
    dump('corrections.json',changes)
    print('Corrected',len(changes))
if __name__=='__main__':correct()
