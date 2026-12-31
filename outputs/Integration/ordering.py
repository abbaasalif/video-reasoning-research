"""Reference-view ordering on real videos. Reference images come from another mask configuration."""
from trial import *
import concurrent.futures as cf
import numpy as np,cv2 as cv
prompt=('The first two images are reference A and reference B. The next eight images are the test sequence, in the exact order to evaluate. Which reference scene appears earlier in that sequence? Match the visual content, ignoring black strip occlusions. The sequence can run backwards. Reply only A or B.')
def indices(i):
    # Fixed without examining images, always two distinct interior anchors.
    rng=random.Random('ref-1-'+i)
    return rng.sample([rng.randrange(1,4),rng.randrange(4,7)],2)
def order_job(cache,i,arm,rev):
    idx=indices(i)
    ref=[(cache/'fps8'/i/f'local{j}.jpg').read_bytes() for j in idx]
    seq=[(cache/'s256'/i/f'{arm}{j}.jpg').read_bytes() for j in range(8)]
    bs=ref+(seq[::-1] if rev else seq)
    return dict(id=i,variant='s256',arm=arm,rev=rev,prompt=prompt,hashes=[hashlib.sha256(x).hexdigest() for x in bs]),bs
def schedule(cache,path,invoke):
    ids=[t['id'] for t in records(cache/'tasks.jsonl')]
    done={(x['id'],x['arm'],x['rev']) for x in records(path)}
    jobs=[(i,a,b) for i in ids for a in ('raw','local') for b in (0,1) if (i,a,b) not in done]
    random.Random(551).shuffle(jobs)
    with cf.ThreadPoolExecutor(6) as pool:
        for j,_ in enumerate(pool.map(lambda x:invoke(order_job(cache,*x)),jobs)):
            if j%50==49:print('ordering',j+1,flush=True)
def locate(images):
    # No clock, file, variant or question metadata enters this operation.
    def desc(buf):
        x=cv.imdecode(np.frombuffer(buf,np.uint8),cv.IMREAD_COLOR)
        return cv.resize(x,(32,24),interpolation=cv.INTER_AREA).astype(np.float32)
    f=np.array(list(map(desc,images)))
    f=(f-f.mean(axis=(1,2),keepdims=True))/(f.std(axis=(1,2),keepdims=True)+1.)
    dist=np.abs(f[:2,None]-f[None,2:]).mean(axis=(2,3,4))
    a,b=dist.argmin(1).tolist()
    return ('?' if a==b else 'A' if a<b else 'B'),a+1,b+1
if __name__=='__main__':
    from score import parse,csvout,cost
    cache=Path(sys.argv[1])
    answers=[];summary=[];usage=[]
    for p in sorted(Path('order').glob('*.jsonl')):
        rows=records(p)
        usage.append(dict(model=p.stem,phase='ordering',**cost(p.stem,rows)))
        assert len(rows)==len({(x['id'],x['arm'],x['rev']) for x in rows})==200
        for x in rows:
            i=x['id'];a=x['arm'];rev=x['rev']
            q,bs=order_job(cache,i,a,rev)
            assert all(x[k]==v for k,v in q.items())
            first,second=indices(i)
            gt='A' if (first<second)!=bool(rev) else 'B'
            tool,u,v=locate(bs)
            for name,ans in [(p.stem,parse(x['output'])),('OpenCV',tool)]:
                answers.append(dict(model=name,id=i,arm=a,rev=rev,ref_a=first+1,ref_b=second+1,target=gt,pred=ans,hit=int(gt==ans),located_a=u if name=='OpenCV' else '',located_b=v if name=='OpenCV' else ''))
    from grounded import prepare
    for p in Path('positions').glob('*.jsonl'):
        rows=records(p)
        assert len(rows)==len({(r['id'],r['rev']) for r in rows})==100
        usage.append(dict(model=p.stem,phase='positions',**cost(p.stem,rows)))
        for r in rows:
            i=r['id'];rev=r['rev']
            expected,_=prepare(cache,i,rev)
            assert all(r[k]==v for k,v in expected.items())
            first,second=indices(i)
            gt='A' if (first<second)!=bool(rev) else 'B'
            ans=parse(r['output'])
            answers.append(dict(model=p.stem,id=i,arm='positions',rev=rev,ref_a=first+1,ref_b=second+1,target=gt,pred=ans,hit=int(gt==ans),located_a=r['located_a'],located_b=r['located_b']))
    for m in sorted({x['model'] for x in answers}):
        for a in ('raw','local','positions'):
            g=[r for r in answers if r['model']==m and r['arm']==a]
            if not g:continue
            assert len(g)==100
            both=sum(sum(r['hit'] for r in g if r['id']==i)==2 for i in set(r['id'] for r in g))
            summary.append(dict(model=m,arm=a,hits=sum(r['hit'] for r in g),n=len(g),both=both,pairs=50,invalid=sum(r['pred'] not in ('A','B') for r in g)))
    csvout('order/predictions',answers);csvout('order/summary',summary);csvout('order/usage',usage)
    print(summary)
