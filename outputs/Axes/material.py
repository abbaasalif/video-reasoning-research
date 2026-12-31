"""Select and render the frozen E36 panel. Read no model outputs."""
from panel import *
def prior_bank(data):
    prior=np.load(MOTION/'historical.npz')
    old=readcsv(MOTION/'review.csv')
    ids=list(prior['keys']); codes=list(prior['fp']);exact=set(prior['davis'])
    assert len(ids)==1425 and not load(MOTION/'history.json')['failed']
    for r in old:
        s=r['source'];frames=pick(data[s])
        ids.append('E35screen-'+s)
        codes.append(five([rgb(frames[j])for j in (0,4,7,10,14)]))
        exact.update(digest(blob(frame['jpg']))for frame in frames)
    assert len(ids)==1677
    meta=load(MOTION/'clips.json')
    assert all(set(v['files'])<=exact for v in meta.values())
    np.savez_compressed('prior.npz',names=np.array(ids),codes=np.stack(codes),exact=np.array(sorted(exact)))
    print('Screen against',len(ids),'prior banks',len(exact),'frame hashes',flush=True)
def render():
    assert not any(Path(f).exists()for f in ['preflight.json','predictions.jsonl','runtime.json'])
    decisions=load('review.json')
    assert decisions['candidates_sha256']==digest(Path('candidates.csv').read_bytes())
    rows=readcsv('candidates.csv');data=load(idx)
    assert len(rows)==len({r['source']for r in rows})==208
    assert set(decisions['exclude'])<={r['position'] for r in rows}
    if not Path('prior.npz').exists():prior_bank(data)
    past=np.load('prior.npz')
    ids=list(past['names']);codes=past['codes'];hashes=set(past['exact'])
    seen={r['source']for r in readcsv(MOTION/'review.csv')}
    assert not seen.intersection(r['source']for r in rows)
    Path('sheets').mkdir(exist_ok=True);Path('masks').mkdir(exist_ok=True)
    locked=[];shots=[];meta={};checked=[];counts=Counter();prints=[];source=[]
    for r in rows:
        key=r['source'];q=r['cell'];t=int(r['target']);idxs=pick(data[key])
        choice=decisions['exclude'].get(r['position'],'')
        cid=''
        details=dict(source=key,position=r['position'],cell=q,compared=len(ids))
        hashes_now=[digest(blob(j['jpg']))for j in idxs]
        fpq=five([rgb(idxs[i])for i in (0,4,7,10,14)])
        dist=np.minimum(np.count_nonzero(codes!=fpq,axis=(1,2)),np.count_nonzero(codes!=fpq[::-1],axis=(1,2)))/fpq.size
        near=int(dist.argmin())
        details.update(nearest=ids[near],distance=float(dist[near]),shared_hash=bool(set(hashes_now)&hashes))
        m=mask(idxs[7])
        H,W=m.shape;w,h,ox,oy=canvas(H,W)
        ground=np.zeros((128,192),np.uint8)
        ground[oy:oy+h,ox:ox+w]=cv.resize(m,(w,h),interpolation=cv.INTER_NEAREST)
        target=(ground==t).astype('uint8')
        d=cv.distanceTransform(np.pad(target,1),cv.DIST_L2,5)[1:-1,1:-1]
        y,x=map(int,np.unravel_index(d.argmax(),d.shape))
        dot=np.zeros_like(target);cv.circle(dot,(x,y),4,1,-1)
        details.update(marker_inside=bool(target[y,x]),dot_inside=bool(np.all(target[dot.astype(bool)])))
        if not choice and (details['shared_hash']or dist[near]<=.18):choice='duplicate'
        if not choice and not details['dot_inside']:choice='marker beyond object'
        if not choice and len({format(abs(float(r[f])),'.3f')for f in ('dx','dy')})!=2:choice='rounded magnitudes equal'
        if not choice and counts[q]>=20:choice='reserve'
        if not choice:
            images,masks,annot=steps(idxs)
            assert (masks[7]==ground).all()
            vec,c,area,_=measure(annot,t)
            assert classify(vec)==q[:2]and abs(vec['xy'.index(q[2])])==max(map(abs,vec))
            assert all(abs(v)>=9.6 for v in vec)
            assert max(abs(a-float(r[k]))for a,k in zip(vec,('dx','dy')))<1e-9
            counts[q]+=1
            cid='A%03d'%(len(locked)+1)
            cv.circle(images[7],(x,y),4,(0,0,0),-1)
            cv.circle(images[7],(x,y),3,(255,0,255),-1)
            b=bank(images)
            hsh=digest(b);(Path('sheets')/(cid+'.jpg')).write_bytes(b)
            np.savez_compressed('masks/'+cid+'.npz',ids=masks)
            meta[cid]=dict(source=key,target=t,position=int(r['position']),cell=q,anchor=[x,y],
                frames=[p['t']for p in idxs],dimensions=[W,H],canvas=[w,h,ox,oy],centers=c,areas=area,
                delta=vec,hashes=hashes_now,masks=[digest(blob(p['png']))for p in idxs],sheet=hsh)
            locked.append(dict(id=cid,sheet=hsh,ends=[c[0],c[-1]]))
            shots.append(dict(id=cid,source=key,cell=q,target=t,dx=vec[0],dy=vec[1],start=idxs[0]['t'],end=idxs[-1]['t'],
                length=len(data[key]),sha256=hsh))
            prints.append(fpq);source.append(key);hashes.update(hashes_now)
            ids.append('E36-'+key);codes=np.concatenate((codes,fpq[None]))
            if len(locked)%25==0:print('Selected',len(locked),flush=True)
        checked.append(dict(**details,status=choice or'kept',id=cid))
    write_table('screening.csv',checked)
    print(counts,'decisions',Counter(r['status']for r in checked),flush=True)
    assert len(locked)==160 and set(counts.values())=={20}
    assert len(set(r['sheet']for r in locked))==len(locked)
    dump('inputs.json',locked)
    dump('labels.json',meta)
    np.savez_compressed('selected.npz',fp=np.stack(prints),names=np.array(source))
    write_table('sources.csv',shots)
    print('Closest',min(r['distance']for r in checked if r['id']))
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='prior':prior_bank(load(idx))
    else:render()
