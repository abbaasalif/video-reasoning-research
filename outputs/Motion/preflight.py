"""Independently recompute the gold motion from raw mask coordinates before any inference."""
from prepare import *
from prompts import conditions,ARMS,stimulus
def check_duplicates():
    old=np.load('historical.npz')
    records=np.load('selected.npz')
    assert len(records['keys'])==len(set(records['keys']))
    assert len(records['keys'])==len(load('selection.json'))
    bank=old['fp'];all_dist=[];hashes=set(old['davis'])
    clips=load('clips.json')
    for clip in clips.values():
        assert not hashes.intersection(clip['files'])
        hashes.update(clip['files'])
    for key,v in zip(records['keys'],records['fp']):
        bank_diff=np.count_nonzero(np.logical_xor(bank,v),axis=(1,2))
        bank_diff=np.minimum(bank_diff,np.count_nonzero(np.logical_xor(bank,v[::-1]),axis=(1,2)))
        all_dist.append(float(np.min(bank_diff)/v.size))
        bank=np.concatenate([bank,v[None]])
    assert min(all_dist)>.18
    assert [q['source']for q in clips.values()]==list(records['keys'])
    return dict(min_fingerprint_distance=min(all_dist),historical_banks=len(old['keys']),
                exact_prior_frame_hashes=len(old['davis']))
def independent_reference(raw,target,canvas_info):
    W,H,x0,y0=canvas_info
    h,w=raw.shape
    yy,xx=np.where(raw==target)
    x=(xx+.5)*(W/w)+x0
    y=(yy+.5)*(H/h)+y0
    # Numerical calculations on pixel locations, independent of cv.moments and block bincount.
    count=np.histogram2d(y.round(10),x.round(10),bins=(np.arange(0,129,32),np.arange(0,193,32)))[0]
    return [x.mean()-.5,y.mean()-.5],count.reshape(-1)/len(x),len(x)
def verify():
    assert not Path('predictions.jsonl').exists(),'Preflight is before scoring. Use audit.py after scoring.'
    from paired_pixels import audit
    assert audit()==0
    db=load(idx);labels=load('labels.json');clips=load('clips.json');movies=load('movies.json')
    diagnostic=load('diagnostic.json')
    assert len(labels)==len(movies)==len(diagnostic)
    assert set(labels)==set(diagnostic)=={m['id']for m in movies}
    total=0;main=0;stress=0
    history=check_duplicates()
    h={}
    n_axes=0;points=0;signs=Counter();margin=1e9;maxerr=0
    for j,(video,clip) in enumerate(clips.items()):
        source=clip['source'];seq=db[source]
        sel=[seq[round(i*(len(seq)-1)/14)]for i in range(15)]
        assert [f['t']for f in sel]==clip['frames']
        assert len(set(clip['frames']))==15
        assert [digest(blob(f['jpg']))for f in sel]==clip['files']
        assert [digest(blob(f['png']))for f in sel]==clip['annotations']
        original=[mask(f)for f in sel]
        views=np.load('masks/'+video+'.npz')['m']
        rows=[m for m in movies if labels[m['id']]['video']==video]
        if clip['group']=='main':
            main+=1;assert len(rows)==1 and rows[0]['axes']==[0,1]
        else:
            stress+=1;assert len(rows)==2 and rows[0]['axes']==rows[1]['axes'] and len(rows[0]['axes'])==1
            assert rows[0]['anchor']!=rows[1]['anchor']
        marked=[];sg=[]
        for m in rows:
            key=m['id'];g=labels[key];k=g['object'];d=diagnostic[key]
            assert g['source']==source and g['axes']==m['axes']
            b=Path('images/'+key+'.jpg').read_bytes();assert digest(b)==m['h']
            sheet=cv.imdecode(np.frombuffer(b,np.uint8),1)
            assert sheet.shape==(384,960,3)
            images=sheet.reshape(3,128,5,192,3).transpose(0,2,1,3,4).reshape(15,128,192,3)
            marked.append(images)
            x,y=m['anchor']
            assert views[7,y,x]==k
            B,G,R=map(int,images[7,y,x])
            assert min(B,R)-G>60
            centers=[]
            for t,a in enumerate(original):
                c,mass,n=independent_reference(a,k,clip['canvas'])
                assert n==g['area'][t] and np.isclose(mass.sum(),1.)
                assert n>=a.size*(.002 if t in (0,7,14)else .0005)
                assert np.isclose(c,g['centers'][t],atol=1e-7,rtol=0).all()
                assert np.isclose(mass,d['mass'][t],atol=1e-8,rtol=0).all()
                centers.append(c);points+=1
            delta=np.subtract(centers[-1],centers[0])
            maxerr=max(maxerr,float(np.max(np.abs(delta-d['exact']))))
            assert np.allclose(delta,d['exact'],atol=1e-7,rtol=0)and d['exact']==g['displacement']
            sg.append(np.sign(delta[m['axes'][0]]))
            for u in m['axes']:
                margin=min(float(abs(delta[u])),margin)
                signs[(clip['group'],'xy'[u],int(np.sign(delta[u])))]+=1
                n_axes+=1
            for row in conditions(m['axes']):
                total+=1
                if row['arm']!='exact':continue
                forward=stimulus(row,d)
                reverse=stimulus({**row,'arm':'wrong','rev':1-row['rev']},d)
                assert forward==reverse
        if len(rows)==2:
            assert sum(sg)==0
            assert np.array_equal(np.delete(marked[0],7,axis=0),np.delete(marked[1],7,axis=0))
            assert not np.array_equal(marked[0][7],marked[1][7])
        if j%25==0:print('Independent frame checks',j,flush=True)
    assert margin>=9.6 and total==n_axes*8*len(ARMS)
    for p in ['protocol.md','prompts.py','reader.py','guided.py','movies.json','diagnostic.json','labels.json','clips.json','selected.npz','paired_pixels.csv',
              'historical.npz','review.json','review.csv','screening.csv','eligibility.csv','selection.json','source.json','dataset.json',
              '../Tracks/tracks.py','../Tracks/tracks.safetensors','../Tracks/tracker.py']:
        h[p]=digest(Path(p).read_bytes())
    report=dict(passed=True,main=main,stress=stress,objects=len(movies),axis_cases=n_axes,expected_predictions=total,
              checked_masks=points,smallest_abs_axis=margin,max_displacement_error_px=maxerr,duplicate_check=history,
              sign_balance={' '.join(map(str,k)):v for k,v in signs.items()},hashes=h)
    dump('preflight.json',report)
    print({k:v for k,v in report.items()if k!='hashes'})
if __name__=='__main__':verify()
