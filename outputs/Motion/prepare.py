"""Screen and lock the E35 test. Run 'screen', inspect the contact sheets, then 'lock'."""
from corpus import *
import re
preview=cache/'screen'
def readcsv(p):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def candidates(group):
    field='primary' if group=='main' else 'pairs'
    return sorted([r for r in readcsv('eligibility.csv')if r[field]],key=lambda r:rank(group,r['source']))
def thumbs(item):
    pos,key,rr=item
    strip=np.zeros((98,438,3),np.uint8)
    for i,t in enumerate((0,7,14)):
        im=rgb(rr[t]);h,w=im.shape[:2];s=min(144/w,80/h)
        a=cv.resize(im,(round(w*s),round(h*s)),interpolation=cv.INTER_AREA)
        y=17+(80-len(a))//2;x=i*146+(144-a.shape[1])//2
        strip[y:y+len(a),x:x+a.shape[1]]=a
    cv.putText(strip,f'{pos:03d}  {key}',(2,13),cv.FONT_HERSHEY_SIMPLEX,.42,(200,240,220),1,cv.LINE_AA)
    return strip
def screen(count=184,opposite=80):
    data=load(idx)
    preview.mkdir(exist_ok=True)
    seen=set();rows=[]
    for group,num in [('main',count),('opposite',opposite)]:
        for j,item in enumerate(candidates(group)[:num]):
            key=item['source']
            if key in seen:continue
            rows.append(dict(position=len(rows)+1,source=key,group=group,rank=j+1))
            seen.add(key)
    write_table(preview/'candidates.csv',rows)
    inputs=[(r['position'],r['source'],pick(data[r['source']]))for r in rows]
    with concurrent.futures.ThreadPoolExecutor(3)as pool:
        strips=list(pool.map(thumbs,inputs))
    for j in range(0,len(strips),36):
        part=strips[j:j+36]
        part+=[np.zeros_like(strips[0])]*(-len(part)%3)
        a=np.vstack([np.hstack(part[k:k+3])for k in range(0,len(part),3)])
        assert cv.imwrite(str(preview/f'{j//36+1:02d}.jpg'),a,[cv.IMWRITE_JPEG_QUALITY,93])
    print('Review images',len(seen),'under',preview)
def review():
    # Observations are indexed by source ID so later screens can add reserves.
    reason=load('review.json')
    screen=readcsv(preview/'candidates.csv')
    assert set(reason['exclude']).issubset({r['source']for r in screen})
    assert len(screen)==reason['reviewed'] and digest((preview/'candidates.csv').read_bytes())==reason['manifest_hash']
    for r in screen:r['review']=reason['exclude'].get(r['source'],'pass')
    write_table('review.csv',screen)
    return {r['source']:r['review']for r in screen}
def choose(records):
    inspection=review()
    with np.load('historical.npz')as archive:
        hist=archive['fp'];names=list(archive['keys']);raw=set(archive['davis'])
    assert not load('history.json')['failed']
    selected={};checks=[];cross=[];fingerprints=[]
    for group,goal in [('main',160),('opposite',64)]:
        n=0
        for j,item in enumerate(candidates(group)):
            key=item['source']
            if key in selected:
                checks.append(dict(source=key,group=group,rank=j+1,status='already selected',compared='',nearest='',distance='',exact_hash='',selection=''));continue
            if key not in inspection:raise ValueError('Review more reserves for '+group+' at '+key)
            rr=pick(records[key])
            hashes={digest(blob(frame['jpg']))for frame in rr}
            code=five([rgb(rr[t])for t in (0,4,7,10,14)])
            dist=np.minimum(np.sum(hist!=code,axis=(1,2)),np.sum(hist!=code[::-1],axis=(1,2)))/code.size
            near=int(np.argmin(dist))
            hit=bool(hashes&raw)
            manual=inspection[key]
            outcome='kept'
            if manual!='pass':outcome=manual
            elif hit:outcome='overlapping frame hash'
            elif dist[near]<=.18:outcome='near duplicate'
            entry=dict(source=key,group=group,rank=j+1,status=outcome,compared=len(names),
                       nearest=str(names[near]),distance=float(dist[near]),exact_hash=hit,selection='')
            checks.append(entry)
            if outcome!='kept':continue
            n+=1
            if group=='main':
                objects=[int(item['primary'].split()[0])];axes=[0,1]
            else:
                left,right,u=map(int,item['pairs'].split()[0].split('-'));objects=[left,right];axes=[u]
            sign=('M' if group=='main'else 'S')+f'{n:03d}'
            selected[key]=dict(group=group,objects=objects,axes=axes,video=sign)
            entry['selection']=sign
            raw.update(hashes);hist=np.concatenate([hist,code[None]]);names.append('current-'+key)
            fingerprints.append(code);cross.append(key)
            if n==goal:break
        print(group,n,'selected from',len(candidates(group)),flush=True)
    write_table('screening.csv',checks)
    np.savez_compressed('selected.npz',fp=np.stack(fingerprints),keys=np.array(cross))
    dump('selection.json',selected)
    return selected
def scene_flow(ims):
    gray=[cv.cvtColor(frame,cv.COLOR_BGR2GRAY)for frame in ims]
    values=[]
    for a,b in zip(gray,gray[1:]):
        p=cv.goodFeaturesToTrack(a,300,.006,3.8,blockSize=5)
        if p is None:return None
        q,st,e=cv.calcOpticalFlowPyrLK(a,b,p,None,winSize=(19,19),maxLevel=3)
        r,bt,_=cv.calcOpticalFlowPyrLK(b,a,q,None,winSize=(19,19),maxLevel=3)
        good=(st.ravel()>0)&(bt.ravel()>0)&(e.ravel()<26)&(np.linalg.norm(p[:,0]-r[:,0],axis=1)<1.5)
        if good.sum()<4:return None
        values.append(np.median((q-p)[good,0],axis=0))
    # Displacement relative to the central frame.
    xy=np.vstack([np.zeros(2),np.cumsum(values,axis=0)])
    return (xy-xy[7]).tolist()
def bank(frames,full_color=True):
    sheet=np.vstack([np.hstack(frames[i:i+5])for i in range(0,15,5)])
    params=[cv.IMWRITE_JPEG_QUALITY,93]
    if full_color:params+=[cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444]
    ok,b=cv.imencode('.jpg',sheet,params)
    assert ok
    return b.tobytes()
def steps(rr):
    annotated=[mask(f)for f in rr]
    h,w=annotated[0].shape
    W,H,ox,oy=canvas(h,w)
    images=np.zeros((15,128,192,3),'uint8')
    masks=np.zeros((15,128,192),'uint8')
    for t,f in enumerate(rr):
        im=rgb(f)
        assert annotated[t].shape==(h,w)==im.shape[:2]
        images[t,oy:oy+H,ox:ox+W]=cv.resize(im,(W,H),interpolation=cv.INTER_AREA)
        masks[t,oy:oy+H,ox:ox+W]=cv.resize(annotated[t],(W,H),interpolation=cv.INTER_NEAREST)
    return images,masks,annotated
def measure(annotated,k):
    h,w=annotated[0].shape;W,H,ox,oy=canvas(h,w)
    centers=[];area=[];mass=[]
    gy=((2*np.arange(h)+1)*H+2*h*oy)//(64*h)
    gx=((2*np.arange(w)+1)*W+2*w*ox)//(64*w)
    cell=gy[:,None]*6+gx
    for t,m in enumerate(annotated):
        x,y,n=center(m,k)
        centers.append([(x+.5)*W/w+ox-.5,(y+.5)*H/h+oy-.5])
        assert n>=h*w*(.002 if t in (0,7,14)else .0005)
        area.append(n)
        mass.append((np.bincount(cell[m==k],minlength=24)/n).tolist())
    assert np.allclose(np.sum(mass,axis=1),1)
    exact=(np.subtract(centers[-1],centers[0])).tolist()
    return exact,centers,area,mass
def generate(selection,records):
    Path('images').mkdir(exist_ok=True);Path('masks').mkdir(exist_ok=True)
    movies=[];diagnostic={};labels={};clips={};all_hashes=set()
    for j,(seq,r) in enumerate(selection.items()):
        rr=pick(records[seq]);vid=r['video'];axes=r['axes']
        images,masks,annotated=steps(rr)
        h,w=annotated[0].shape
        clips[vid]=dict(source=seq,group=r['group'],frames=[p['t']for p in rr],available=len(records[seq]),
                        dimensions=[w,h],canvas=canvas(h,w),files=[digest(blob(p['jpg']))for p in rr],
                        annotations=[digest(blob(p['png']))for p in rr],scene_path=scene_flow(images))
        np.savez_compressed('masks/'+vid+'.npz',m=masks)
        directions=[]
        for ix,k in enumerate(r['objects']):
            code=vid+('ab'[ix]if len(r['objects'])>1 else '')
            exact,centers,area,mass=measure(annotated,k)
            assert all(abs(exact[u])>=9.6 for u in axes)
            directions.append(np.sign(exact[axes[0]]))
            target=(masks[7]==k).astype('uint8')
            d=cv.distanceTransform(np.pad(target,1),cv.DIST_L2,5)[1:-1,1:-1]
            y,x=np.unravel_index(d.argmax(),d.shape)
            assert target[y,x];anchor=[int(x),int(y)]
            marked=images.copy();cv.circle(marked[7],anchor,4,(0,0,0),-1);cv.circle(marked[7],anchor,3,(255,0,255),-1)
            b=bank(marked);sha=digest(b);assert sha not in all_hashes;all_hashes.add(sha)
            Path('images/'+code+'.jpg').write_bytes(b)
            movies.append(dict(id=code,h=sha,anchor=anchor,axes=axes))
            diagnostic[code]=dict(exact=exact,mass=mass)
            labels[code]=dict(video=vid,source=seq,object=k,area=area,centers=centers,axes=axes,
                              displacement=exact,anchor_radius=float(d[y,x]))
        if len(directions)==2:assert sum(directions)==0
        if j%25==0:print('Rendered',j,flush=True)
    for file_name,value in [('movies',movies),('diagnostic',diagnostic),('labels',labels),('clips',clips)]:
        dump(file_name+'.json',value)
    print('Locked',len(clips),'videos',len(movies),'targets',sum(len(m['axes'])for m in movies),'axes')
def lock():
    records=load(idx);selection=choose(records)
    generate(selection,records)
if __name__=='__main__':
    if sys.argv[1]=='screen':screen(*map(int,sys.argv[2:]))
    elif sys.argv[1]=='lock':lock()
    else:raise ValueError('Expected screen or lock')
