"""Two isolated passes. No access to answer keys, tracker predictions, options or direction."""
from dense import *
def jobs():
    cache=Path('annotation_media');cache.mkdir(exist_ok=True)
    for r in records(Path('references.jsonl')):
        if r['start']:continue
        key=r['key']
        f=np.load(next(p for p in [Path('../../work',k,key,'frames.npy') for k in ('actor','adapt')] if p.exists()),allow_pickle=False)
        images=[]
        for j in range(4):
            b=board(f,list(range(1+32*j,32*j+32,2)),16*j+1)
            (cache/(sha(b)+'.jpg')).write_bytes(b)
            images.append(b)
        yield r,images
if __name__=='__main__':
    if sys.argv[1]=='prepare':
        put('references.jsonl',[{k:r[k] for k in ('key','group','phrase','start')} for n in ('original','paired') for r in records(Path('../Actor',n+'_refs.jsonl'))])
        put('blind.jsonl',[dict(id=r['group'],key=r['key'],arm='annotation',hashes=[sha(b) for b in ims],phrase=r['phrase']) for r,ims in jobs()])
    else:
        from hosted import execute
        tag=sys.argv[1]
        out=Path('annotations',tag+'.jsonl')
        done={x['id'] for x in records(out)}
        queue=[]
        for r in records(Path('blind.jsonl')):
            if r['id'] in done:continue
            media=[Path('annotation_media',h+'.jpg').read_bytes() for h in r['hashes']]
            assert list(map(sha,media))==r['hashes']
            intro='Independently annotate when this event is visible. Find its most convincing occurrence. ' if tag=='claude' else 'You are annotating intervals in a video. Select the clearest single instance matching the phrase. '
            r['prompt']=intro+'Four numbered 4x4 sheets show samples 01 to 64 in order, row by row. The reconstruction may show artifacts. Event: '+r.pop('phrase')+'. Mark the first and last sample of ONE continuous occurrence, not the whole time the subject is present. One frame is fine. Use 0 0 absent if unsupported. Reply on one line only with first last then clear, partial or absent. Example format: 15 19 clear'
            queue.append((r,media))
        execute(tag,out,queue[:int(sys.argv[2]) or None])
