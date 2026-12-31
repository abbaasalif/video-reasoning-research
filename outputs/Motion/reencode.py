"""Reproduce the initial JPEG check and change only chroma sampling, before inference."""
from prepare import *
def run():
    assert not Path('predictions.jsonl').exists()
    data=load(idx);clips=load('clips.json');labels=load('labels.json');movies=load('movies.json')
    original=load('initial_hashes.json')
    def encode(m):
        code=m['id'];g=labels[code];clip=clips[g['video']]
        frames=pick(data[g['source']])
        W,H,ox,oy=clip['canvas']
        views=np.zeros((15,128,192,3),'uint8')
        for i,frame in enumerate(frames):
            raw=blob(frame['jpg']);assert digest(raw)==clip['files'][i]
            pic=cv.imdecode(np.frombuffer(raw,np.uint8),1)
            views[i,oy:oy+H,ox:ox+W]=cv.resize(pic,(W,H),interpolation=cv.INTER_AREA)
        cv.circle(views[7],m['anchor'],4,(0,0,0),-1)
        cv.circle(views[7],m['anchor'],3,(255,0,255),-1)
        assert digest(bank(views,False))==original[code]
        new=bank(views)
        assert all(layer[1:3]==(1,1)for layer in Image.open(io.BytesIO(new)).layer)
        dest=Path('images/'+code+'.jpg')
        assert digest(dest.read_bytes())in [original[code],digest(new)]
        if digest(dest.read_bytes())!=digest(new):dest.write_bytes(new)
        return dict(m,h=digest(new))
    final=[]
    with concurrent.futures.ThreadPoolExecutor(3)as pool:
        for i,item in enumerate(pool.map(encode,movies)):
            final.append(item)
            if i%40==0:print('Checked and encoded',i,flush=True)
    assert len(final)==len(set(m['h']for m in final))==288
    dump('movies.json',final)
    print('Reproduced all original image hashes, all final sheets have 4:4:4 sampling')
if __name__=='__main__':run()
