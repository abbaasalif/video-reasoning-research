"""Local invariants, offline smoke tests and optional byte checks against decoded frames."""
from build import *
from routing import *
import subprocess
def check(bundle,cache=None):
    for d in ['before','after']:
        for c in range(128):
            for status in ['partial','visible','absent']:
                ix=choose(c,d,status)
                assert ix==sorted(set(ix)) and len(ix)==32 and 0<=ix[0]<=ix[-1]<128
                if status=='visible':assert c in ix
                if status=='partial':assert min(abs(c-i) for i in ix)<=1
                if status=='absent':assert ix==UNIFORM
    assert choose(-1,'after','boundary')==list(range(32))
    assert choose(128,'before','boundary')==list(range(96,128))
    assert route('B','D','F')=='B' and route('F','D','F')=='D' and route('?','B','F')=='?'
    parsed=lambda f:records(Path(f+'.jsonl'))
    indexed=lambda f:{x['id']:x for x in parsed(f)}
    tr={x['key']:x for x in parsed('dense_trace')}
    assert len(tr)==36 and all(len(t['slots'])==128 for t in tr.values())
    tasks=indexed('tasks');sel=indexed('selection')
    find=indexed('find');verify=indexed('verify');old=indexed('direct')
    req={(r['id'],r['arm']):r for r in parsed('requests')}
    assert len(req)==len(parsed('requests'))==320
    with zipfile.ZipFile(bundle) as z:
        imgs={h for r in req.values() for h in r['hashes']}
        assert set(z.namelist())=={f'cache/{h}.jpg' for h in imgs}|{'open_vl.py','trial.py','requests.jsonl'}
        assert z.testzip() is None
        for f in ['open_vl.py','trial.py','requests.jsonl']:assert z.read(f)==Path(f).read_bytes()
        for h in imgs:
            buf=z.read('cache/'+h+'.jpg')
            assert h==sha(buf) and cv.imdecode(np.frombuffer(buf,np.uint8),1).shape==(576,896,3)
        for i,t in tasks.items():
            k=t['key'];s=select_window(t,tr[k],find.get(i),verify.get(i))
            assert sel[i]==s and req[i,'direct']==old[i] and req[i,'direct']['hashes']==[next(x['local'] for x in parsed('source_clips') if x['key']==k)]
            for arm in ARMS[1:]:
                typ=arm.replace('forced_','')
                r=req[i,arm]
                assert answer(t,arm,r['hashes'],s['hint'] if typ=='guide' else '')==r
                mode='adaptive' if typ=='guide' else typ
                assert r['hashes']==req[i,mode]['hashes']
                if typ in ('uniform','proposal','adaptive'):
                    base='forced_uniform' if arm.startswith('forced_') else 'uniform'
                    assert r['prompt']==req[i,base]['prompt']
            if cache:
                a=np.load(cache/k/'frames.npy')
                assert sha(a.tobytes())==tr[k]['frames_hash']
                for arm,ix in s['indices'].items():
                    assert req[i,arm]['hashes']==[sha(board(a,ix[p:p+16],p+1)) for p in [0,16]]
                if i in find:
                    for phase,log in [('find',find[i]),('verify',verify[i])]:
                        job,_=request(t,a,phase,cache/'search',find[i])
                        assert all(log[w]==v for w,v in job.items())
    print('PASS all sampling rules, 320 requests, 40 selection traces, routing and',len(imgs),'boards')
    with tempfile.TemporaryDirectory(dir='.') as td:
        td=Path(td);video=td/'test.mp4';out=td/'decoded'
        v=cv.VideoWriter(str(video),cv.VideoWriter_fourcc(*'mp4v'),24,(160,96))
        assert v.isOpened()
        for j in range(192):v.write(np.full((96,160,3),40+j,np.uint8))
        v.release()
        subprocess.run([sys.executable,'harness.py',str(video),'--out',str(out)],check=True)
        views=records(out/'views.jsonl')
        assert [x['index'] for x in views]==UNIFORM
        assert all(x['seconds']<y['seconds'] for x,y in zip(views,views[1:]))
        print('PASS standalone MP4 pipeline')
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else '../Adaptive-inputs.zip',Path(sys.argv[2]) if len(sys.argv)>2 else None)
