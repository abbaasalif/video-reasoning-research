"""Audit the rendered video, then stage inference packets without the labels."""
from simulate import *
from prepare import derive,store,fit
from sampling import DEFAULT
from collections import Counter,defaultdict
def read(f):return json.loads(Path(f).read_text(encoding='utf-8-sig'))
def stage(item):
    k,v=item
    path=Path('videos',k+'.mp4')
    derive(k,path,DEFAULT)
    r=read('maps/'+k+'.json')
    assert r['n']==N and r['fps']==FPS
    states=read('truth/'+k+'.json')
    # Recover lamp transitions from decoded colors instead of reading generator events.
    frames=[]; runs=[];prev=None; seen={}; total=0
    cap=cv.VideoCapture(str(path));last=None
    for i,s in enumerate(states):
        ok,im=cap.read();assert ok and im.shape==(H,W,3)
        centers=np.array(s['xy'])
        if last is not None:
            dist=np.linalg.norm(last[:,None]-centers[None],axis=2)
            assert (np.argmin(dist,axis=1)==np.arange(4)).all()
        last=centers
        b,g,red=cv.split(im)
        redmask=(red>180)&(g<110)&(b<110)
        bluemask=(b>195)&(red<85)&(g<180)
        lit=None
        if redmask.sum()>1000:
            y,x=np.nonzero(redmask)
            d=np.linalg.norm(centers-[x.mean(),y.mean()],axis=1)
            assert d.min()<3 and not bluemask.any()
            lit=int(np.argmin(d))+1
        elif bluemask.sum()>1000:lit=0
        if lit!=prev:
            if prev is not None:runs[-1]['end']=i-1
            if lit is not None:runs.append(dict(start=i,pod=lit or None,lamp='red'if lit else 'blue'))
        prev=lit
        frames.append(im)
    cap.release()
    assert runs==v['events'] and len(runs)==6
    blue=next(i for i,e in enumerate(runs)if e['lamp']=='blue')
    if v['query']=='repeat':
        c=Counter(x['pod']for x in runs if x['pod'])
        assert sorted(c.values())==[1,1,1,2]
        expected=c.most_common()[0][0]
    else:expected=runs[blue+({'before':-1,'after':1}[v['query']])]['pod']
    assert v['choices']['ABCD'.index(v['answer'])]==expected
    ids=sorted([0]+[(e['start']+e['end'])//2 for e in runs]+[(a['end']+b['start'])//2 for a,b in zip(runs,runs[1:])])
    assert len(set(ids))==12
    for arm in ['event','identity']:
        tiles=[]
        for i in ids:
            im=frames[i].copy()
            if arm=='identity' and i>=14:
                s=states[i]
                for pod,(x,y) in enumerate(s['xy'],1):
                    cv.putText(im,str(pod),(x-16,y+19),cv.FONT_HERSHEY_DUPLEX,1.60,(255,255,255)if pod==s['lit']else (31,27,22),4,cv.LINE_AA)
            tiles.append((f'F{i}  {i/FPS:.2f}s',fit(im,384,384)))
        r[arm]=dict(h=store(tiles),ids=ids)
    r['timeline']='Complete chronological sensor observations. Inclusive source frames.\n'+'\n'.join(f"F{e['start']}–F{e['end']}  |  "+('central signal  |  blue' if not e['pod'] else 'pod '+str(e['pod'])+'  |  red') for e in runs)
    r['question']=v['question']
    # Remove unused maps and learning-only fields.
    r.pop('evolve')
    return k,r
if __name__=='__main__':
    labels=read('labels.json');pairs=defaultdict(list)
    for k,v in labels.items():pairs[v['pair']].append(k)
    assert len(pairs)==12
    for a,b in pairs.values():
        x,y=labels[a],labels[b]
        assert x['question']==y['question'] and x['answer']!=y['answer'] and x['steps']==y['steps']
        assert sum(p!=q for p,q in zip(x['events'],y['events']))==1
        assert all(p['xy']==q['xy'] and p['blue']==q['blue'] for p,q in zip(read('truth/'+a+'.json'),read('truth/'+b+'.json')))
    for typ in ['before','after','repeat']:
        assert Counter(v['answer']for v in labels.values() if v['query']==typ)==Counter('ABCDABCD')
    with cf.ThreadPoolExecutor(2)as pool:cases=dict(pool.map(stage,labels.items()))
    put('cases.json',cases);print('Verified',len(cases)*N,'frames,',len(cases)*6,'lamp intervals and',len(pairs),'matched pairs')
