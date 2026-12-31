"""Index JPEG/mask pairs without extracting the archive. Select from masks only."""
import io,csv,tarfile,time,itertools,threading,concurrent.futures,sys
from PIL import Image
from collections import Counter,defaultdict
from history import *
cache=ROOT/'motion'
tar=cache/'train.tar'
idx=cache/'index.json'
seed=52891
def rank(*parts):
    return digest(('/'.join(map(str,[seed,*parts]))).encode())
def write_table(name,rows,keys=None):
    with open(name,'w',newline='',encoding='utf-8')as f:
        w=csv.DictWriter(f,fieldnames=keys or list(rows[0]))
        w.writeheader();w.writerows(rows)
def main_index():
    info=load('source.json')
    assert tar.stat().st_size==info['bytes']
    index=defaultdict(lambda:defaultdict(dict));extras={}
    with tarfile.open(tar,'r:') as f:
        for member in f:
            if not member.isfile():continue
            parts=member.name.strip('/').split('/')
            if len(parts)==4 and parts[0]=='train' and parts[1] in ['JPEGImages','Annotations']:
                _,folder,key,name=parts
                ext='jpg' if folder=='JPEGImages' else 'png'
                if name.endswith('.'+ext):
                    t=str(int(name.rsplit('.',1)[0]))
                    assert ext not in index[key][t]
                    index[key][t][ext]=[member.offset_data,member.size]
            elif len(parts)==2 and parts[-1].endswith('.json'):
                meta=json.loads(f.extractfile(member).read())
                extra=meta.get('videos',{})
                extras[parts[-1]]=dict(videos=len(extra),objects=sum(len(x['objects'])for x in extra.values()))
    records={}
    modes=Counter()
    for seq,frames in index.items():
        ids=sorted(int(j) for j,v in frames.items()if len(v)==2)
        modes.update('both' if len(v)==2 else next(iter(v)) for v in frames.values())
        records[seq]=[dict(t=j,**frames[str(j)])for j in ids]
    summary=dict(videos=len(index),frames=dict(modes),metadata=extras,
                 at_least_15=sum(len(rows)>=15 for rows in records.values()),archive_sha256=info['sha256'])
    dump('dataset.json',summary)
    print(summary,flush=True)
    idx.write_text(json.dumps(records,separators=(',',':')),encoding='utf-8')

handles=threading.local()
def blob(pt):
    if not hasattr(handles,'file'):handles.file=tar.open('rb')
    f=handles.file;f.seek(pt[0]);b=f.read(pt[1]);assert len(b)==pt[1]
    return b
def pick(records):
    assert len(records)>=15
    indices=np.rint(np.arange(15,dtype=np.int64)*(len(records)-1)/14).astype(int)
    return [records[j]for j in indices]
def mask(frame):
    with Image.open(io.BytesIO(blob(frame['png']))) as image:
        assert image.mode in ('P','L')
        return np.asarray(image)
def rgb(frame):
    img=cv.imdecode(np.frombuffer(blob(frame['jpg']),'uint8'),1)
    assert img is not None
    return img
def canvas(h,w):
    scale=min(192/w,128/h)
    W,H=round(w*scale),round(h*scale)
    return W,H,(192-W)//2,(128-H)//2
def center(m,k):
    z=cv.moments((m==k).astype('uint8'),binaryImage=True)
    if z['m00']==0:return None
    return z['m10']/z['m00'],z['m01']/z['m00'],int(z['m00'])
def present(frame,threshold):
    with Image.open(io.BytesIO(blob(frame['png']))) as im:
        assert im.mode in ('P','L')
        n=im.width*im.height
        ids={k for k,count in enumerate(im.histogram())if 0<k<255 and count>=threshold*n}
        return ids,im.size
def examine(item):
    seq,rr=item
    r=dict(source=seq,frames=len(rr),status='',primary='',pairs='',target_count=0)
    if len(rr)<15:
        r['status']='short';return r
    span=pick(rr)
    found=None
    for j in [0,14,7]:
        ids,(w,h)=present(span[j],.002)
        found=ids if found is None else found&ids
        if not found:
            r['status']='endpoint or middle visibility';return r
    W,H,ox,oy=canvas(h,w)
    a,b=mask(span[0]),mask(span[14])
    assert a.shape==b.shape==(h,w)
    ds={k:(np.array(center(b,k)[:2])-center(a,k)[:2])*np.array([W/w,H/h]) for k in sorted(found)}
    ds={k:v for k,v in ds.items()if max(abs(v))>=9.6}
    if not ds:
        r['status']='small displacement';return r
    def options(ds):
        good=[str(k) for k,v in ds.items()if min(abs(v))>=9.6]
        opp=[f'{j}-{k}-{u}' for j,k in itertools.combinations(ds,2)for u in (0,1)
             if min(abs(ds[j][u]),abs(ds[k][u]))>=9.6 and ds[j][u]*ds[k][u]<0]
        good.sort(key=lambda x:rank('target',seq,x))
        opp.sort(key=lambda x:rank('pair',seq,x))
        return good,opp
    if not any(options(ds)):
        r['status']='no qualifying axis combination';return r
    for t in range(1,14):
        if t==7:continue
        ids,shape=present(span[t],.0005)
        assert shape==(w,h)
        ds={k:v for k,v in ds.items()if k in ids}
        if not ds:break
    good,opp=options(ds)
    r.update(status='eligible'if good or opp else 'interior visibility',primary=' '.join(good),
             pairs=' '.join(opp),target_count=len(ds))
    return r
def select():
    records=load(idx)
    rows=[]
    with concurrent.futures.ThreadPoolExecutor(3)as pool:
        for i,r in enumerate(pool.map(examine,sorted(records.items()))):
            rows.append(r)
            if i%250==0:print('mask inventory',i,flush=True)
    write_table('eligibility.csv',rows)
    print(Counter(r['status']for r in rows),'both axes',sum(bool(r['primary'])for r in rows),'pairs',sum(bool(r['pairs'])for r in rows))
if __name__=='__main__':
    if not idx.exists():main_index()
    select()
