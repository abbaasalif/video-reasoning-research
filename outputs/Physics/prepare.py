"""Question-blind evidence bank. No answer key, source category or per-task logic."""
from vision import *
from sampling import scan_images,select,novelty,DEFAULT,Coach,coverage
import tempfile,sys,os,concurrent.futures as cf
for d in ['cache','bank','maps','scans']:Path(d).mkdir(exist_ok=True)
def store(tiles):
    b=jpeg(grid(tiles,4,264,166));h=sha(b);Path('cache',h+'.jpg').write_bytes(b);return h
def scan(path):
    cap=cv.VideoCapture(str(path))
    rate=cap.get(cv.CAP_PROP_FPS)
    fs=[]
    while True:
        ok,f=cap.read()
        if not ok:break
        fs.append(fit(f,384,384))
    cap.release()
    return np.stack(fs),rate
def derive(k,path,prior=None):
    f,rate=scan(path)
    n,H,W=f.shape[:3];assert n>=96
    X=scan_images(f)
    np.savez_compressed('scans/'+k+'.npz',**X)
    trans=novelty(X['thumb'])
    def even(a,b,count=12):return np.linspace(int(a),int(b),count).round().astype(int).tolist()
    uni=even(0,n-1);adaptive=select(X['sig'],12,DEFAULT,trans)
    frames=even(0,n-1,96)
    if prior is None:return X
    learned=select(X['sig'],12,prior,trans)
    def page(ids,op='global'):
        tiles=[];rect=[]
        for i in ids:
            im=f[i];base=f[max(0,i-max(1,round(rate*.18)))]
            a,b,c,d=0,0,W,H
            if op=='local':
                delta=cv.absdiff(im,base).max(2)
                w,h=W//2,H//2
                peaks=cv.blur(delta,(max(w//2,1),max(h//2,1)))
                _,_,_,(x,y)=cv.minMaxLoc(peaks)
                a,b=max(0,min(W-w,x-w//2)),max(0,min(H-h,y-h//2))
                c,d=a+w,b+h
            if op=='center':a,b,c,d=W//5,H//5,W*4//5,H*4//5
            if op=='left':c=round(.58*W)
            if op=='right':a=round(.42*W)
            if op=='upper':d=round(.58*H)
            if op=='lower':b=round(.42*H)
            if op=='delta':im=cv.convertScaleAbs(cv.absdiff(im,base),alpha=2.5)
            if op=='flow':
                s,g=[cv.cvtColor(x,cv.COLOR_BGR2GRAY) for x in [base,im]]
                pts=cv.goodFeaturesToTrack(s,55,.02,max(4,min(W,H)//14))
                im=im.copy()
                if pts is not None:
                    z,ok,_=cv.calcOpticalFlowPyrLK(s,g,pts,None)
                    for u,v,flag in zip(pts[:,0],z[:,0],ok[:,0]):
                        if flag and np.linalg.norm(u-v)>2:cv.arrowedLine(im,tuple(u.astype(int)),tuple(v.astype(int)),(30,230,254),1,cv.LINE_AA,tipLength=.25)
            box=[round(u,3) for u in (a/W,b/H,c/W,d/H)]
            rect.append(box)
            tiles.append((f'F{i}  {i/rate:.3f}s',im[b:d,a:c]))
        return dict(h=store(tiles),ids=ids,box=rect,op=op)
    uniform=page(uni);dense=even(0,n-1,36)
    r=dict(k=k,n=n,fps=rate,shape=[H,W],sha=sha(path.read_bytes()),uniform=uniform,adaptive=page(adaptive),evolve=page(learned),dense=[page(dense[j:j+12])for j in [0,12,24]],ops={},frames=frames)
    for j,c in enumerate('ABC'):
        r['ops'][c]=page(even(n*j//3,n*(j+1)//3-1))
    scores=X['sig'][:,1]+.45*X['sig'][:,0]+trans
    def peaks(bucket):
        return [a+int(np.argmax(bucket[a:b]))for a,b in zip(even(0,n,13),even(0,n,13)[1:])]
    act=peaks(scores);lag=max(1,round(rate*.22))
    for letter,op in zip('DEFGHIJK',['local','delta','flow','center','left','right','upper','lower']):
        r['ops'][letter]=page(act,op)
    r['ops']['L']=page(peaks(trans))
    raw=sorted(set([max(0,min(n-1,j+offset)) for j in act for offset in [-lag,lag]]))
    r['ops']['M']=page([raw[i] for i in even(0,len(raw)-1)])
    for c,v in r['ops'].items():
        stamps=v['ids']
        # Immutable first edition plus the expanded context retrieved around each observation.
        alt=[max(0,min(n-1,j+(lag if i%2 else -lag))) for i,j in enumerate(stamps)]
        v['revision']=page(sorted(alt))
        v['salience']=round(float(np.mean(np.minimum(1,scores[stamps]/max(1,np.percentile(scores,90))))),4)
    proxy=np.stack([fit(f[i],224,224) for i in frames])
    cv.imwrite(str(Path('bank',k+'.jpg')),np.vstack(proxy),[cv.IMWRITE_JPEG_QUALITY,90])
    Path('maps',k+'.json').write_text(json.dumps(r))
    print(k,n,flush=True)
def dev():
    # Development-only clips. Test data and questions cannot change the frozen parameters.
    devs=['dice-0001','tilt_v2-0001','shell_game-0002','shell_game_rotate-0001']
    d=json.loads(Path('../VSTAT/questions.json').read_text())
    events=[];prompts={}
    with tempfile.TemporaryDirectory() as name:
        coach=Coach(name)
        for i,s in enumerate(devs):
            path=Path('../VSTAT/videos',s+'.mp4')
            k='dev'+str(i)
            a=derive(k,path)
            _,report=coach.propose(a,12,k,learn=True)
            events.append(report)
            if i<2:prompts[k]=next(r['question'] for r in d if r['id']==s)
        prior=coach.current()['prior'];coach.close()
    Path('development.json').write_text(json.dumps(dict(prior=prior,events=events,clips=devs,questions=prompts),indent=2))
    for i in (0,1):derive('dev'+str(i),Path('../VSTAT/videos',devs[i]+'.mp4'),prior)
if __name__=='__main__':
    if not Path('development.json').exists():dev()
    dd=json.loads(Path('development.json').read_text())
    questions=json.loads(Path('questions.json').read_text())
    with cf.ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda k:derive(k,Path('videos',k+'.mp4'),dd['prior']),[k for k in questions if not Path('maps',k+'.json').exists()]))
    rows={k:dict(**json.loads(Path('maps',k+'.json').read_text()),question=q) for k,q in {**dd['questions'],**questions}.items()}
    Path('cases.json').write_text(json.dumps(rows))

