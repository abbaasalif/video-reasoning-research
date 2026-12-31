"""Offline validation of the frozen corpus, runs, and scoring."""
from score import *
from dataset import new_tasks
from tracking import window,advance,crop,gray,run_track
import zipfile,cv2 as cv
def validate():
    t,l,r=new_tasks()
    assert t==load('tasks')[40:] and l==load('labels')[40:] and r==load('paired_refs')
    for subset,n in [('original',40),('pairs',64),('balanced',72)]:
        a=subsets([dict(x,changed_pixels=False) for x in truth.values()])[subset]
        assert len(a)==n and sum(x['relation']=='before' for x in a)==(4 if subset=='original' else n//2)
    for d in ['before','after']:
        a=[r['target'] for r in l if r['relation']==d]
        assert Counter(a)==Counter(dict.fromkeys('ABCD',8))
    assert not ({r['key'] for r in t}&{r['key'] for r in load('original')})
    for status in ['absent','partial','visible','boundary']:
        for c in range(128):
            ix0=window(c,status)
            assert len(ix0)==16 and ix0==sorted(set(ix0)) and 0<=min(ix0)<=max(ix0)<128
            if status=='visible':assert c in ix0
    rng=np.random.default_rng(932)
    a=rng.integers(20,230,(180,320,3),dtype=np.uint8)
    imgs={i:gray(np.roll(a,shift=(i,i*2),axis=(0,1))) for i in range(-3,4)}
    tr=run_track(imgs,0,dict(x=500,y=500,width=200,height=200,visible=True),-3,3)
    assert all(r['box'] and r['box'][0]==128+2*r['index'] and r['box'][1]==72+r['index'] for r in tr)
    assert not advance(imgs[0],np.zeros_like(imgs[0]),(128,72,64,36))[0]
    assert crop([])==(0,0,320,180)
    traces={r['key']:r for r in load('trace')}
    for g,x in tracks.items():
        src=traces[x['key']]
        assert abs(x['length']-src['length']/src['fps'])<1e-6
        assert x['seconds']==[src['slots'][j]['seconds'] for j in x['indices']]
        assert all(0<=l<=320-w and 0<=top<=180-h and w*9==h*16 for l,top,w,h in x['crops'])
        assert x['zoomed']==sum(w<320 for l,top,w,h in x['crops'])
    for archive,arm,folder in [('Actor-inputs','requests','cache'),('Actor-video','native','video')]:
        with zipfile.ZipFile('../'+archive+'.zip') as z:
            assert z.testzip() is None
            hs={h for x in load(arm) for h in x['hashes']}
            assert len(z.namelist())==len(hs)+3
            for name in z.namelist():
                if name.endswith('.jpg'):assert hashlib.sha256(z.read(name)).hexdigest()==Path(name).stem
                else:assert z.read(name)==Path(name).read_bytes()
        for x in load(arm):assert set(x)==set(['id','key','arm','hashes','prompt','valid'])
    rows=list(csv.DictReader(Path('decisions.csv').open(encoding='utf-8-sig')))
    tags={x['model'] for x in rows}
    assert len(rows)==sum(104 if t=='native' else 352 for t in tags)
    assert len({(x['model'],x['id'],x['arm']) for x in rows})==len(rows)
    for row in rows:
        assert int(row['hit'])==int(row['pred']==truth[row['id']]['target'])
    for s in csv.DictReader(Path('scores.csv').open(encoding='utf-8-sig')):
        if s['subset'] not in ('original','pairs','balanced'):continue
        a=[x for x in rows if (x['model']==s['model'] or s['model']=='pool' and x['model']!='native') and x['arm']==s['arm']]
        b=subsets(a)[s['subset']]
        assert len(b)==int(s['n']) and sum(int(x['hit']) for x in b)==int(s['correct'])
    print('Validated',len(rows),'decisions and',len(req),'input specifications')
if __name__=='__main__':validate()
