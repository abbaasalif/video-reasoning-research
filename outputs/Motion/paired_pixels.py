"""Pixel integrity for all 64 comparisons. Keep the initial failed check as a diagnostic."""
from corpus import *
def tiles(v):
    return v.reshape(3,128,5,192,3).transpose(0,2,1,3,4).reshape(15,128,192,3)
def audit():
    movies=load('movies.json')
    rows=[]
    for a,b in zip(movies[160::2],movies[161::2]):
        assert a['id'][:-1]==b['id'][:-1] and a['id'][-1]+b['id'][-1]=='ab'
        x,y=[Path('images/'+r['id']+'.jpg').read_bytes()for r in [a,b]]
        assert digest(x)==a['h']and digest(y)==b['h']
        item=dict(video=a['id'][:-1],sha_a=a['h'],sha_b=b['h'])
        for key,decoder in [('opencv',lambda c:cv.imdecode(np.frombuffer(c,'uint8'),1)),
                            ('pillow',lambda c:np.asarray(Image.open(io.BytesIO(c)).convert('RGB')))]:
            d=np.abs(tiles(decoder(x)).astype('int16')-tiles(decoder(y))).max(-1)
            assert d[7].max()>0;d[7]=0
            item[key+'_pixels']=int((d>0).sum())
            item[key+'_max']=int(d.max())
            item[key+'_frames']=' '.join(str(i+1)for i in np.flatnonzero(d.max((1,2))))
        rows.append(item)
    assert len(rows)==64
    bad=sum(max(r['opencv_pixels'],r['pillow_pixels'])>0 for r in rows)
    print('Different unmarked pixels in',bad,'pairs across both decoders')
    if bad:
        assert not Path('predictions.jsonl').exists()and not Path('initial_pixels.csv').exists()
        write_table('initial_pixels.csv',rows)
        dump('initial_hashes.json',{m['id']:m['h']for m in movies})
    else:
        write_table('paired_pixels.csv',rows)
    return bad
if __name__=='__main__':audit()
