"""Precompute the permitted visual branches. No scoring or gold fields in exported data."""
from vision import *
from sampling import Coach,scan_images,select,novelty,DEFAULT
from trial import records
import tempfile,concurrent.futures as cf
ASSET=ROOT.parent/'VSTAT'
dev=['shell_game_rotate-0001','shell_game-0002']
panel=sorted({q['id'] for q in records(ROOT.parent/'Shell'/'requests.jsonl') if q['arm']=='direct'})
assert len(panel)==12
def save(im):
    b=jpeg(im);h=sha(b)
    (ROOT/'cache'/(h+'.jpg')).write_bytes(b);return h
def sheet(pairs):
    return save(grid(pairs,4,236,164))
def prepare(key):
    p=ASSET/'videos'/(key+'.mp4')
    f=Film(p);f.cap.release()
    f.w=min(f.w,480);f.h=round(f.info['height']*f.w/f.info['width'])
    frames=np.empty((f.n,f.h,f.w,3),np.uint8)
    cap=cv.VideoCapture(str(p))
    for i in range(f.n):
        ok,img=cap.read();assert ok
        frames[i]=cv.resize(img,(f.w,f.h),interpolation=cv.INTER_AREA)
    cap.release();f.at=lambda i:frames[f.frame(int(i))]
    x=scan_images(frames)
    np.savez_compressed(ROOT/'scan'/(key+'.npz'),**x)
    data=dict(key=key,info=f.info,proxy=[f.w,f.h],actions={},dense={})
    def tiles(ids):return sheet([(f'F{i}',f.at(i)) for i in ids])
    data['uniform']=tiles(np.linspace(0,f.n-1,12).round().astype(int))
    data['adaptive']=tiles(select(x['sig'],12,DEFAULT,novelty(x['thumb'])))
    with tempfile.TemporaryDirectory() as t:
        for j,letter in enumerate('DEF'):
            a,b=(j*f.n)//3,((j+1)*f.n)//3-1
            ids=np.linspace(a,b,12).round().astype(int).tolist()
            w=Workspace(f,t,letter)
            cards=[w.act(dict(tool='remember',frame=i,label='window',note=letter))[0]['result'] for i in (a,ids[6],b)]
            recall=w.act(dict(tool='recall',label='window',near=a))[0]['result']['cards']
            data['dense'][letter]=dict(hash=tiles(ids),frames=ids,memory=recall,summary='12 ordered frames F%d to F%d'%(a,b))
            w.close()
        for step in [1,2]:
            start,end=(0,f.n-1) if step==1 else (f.n-1,0)
            for j,letter in enumerate('ABC'):
                center=[.25,.5,.75][j]
                box=[center-.105,.315,center+.105,.71]
                name=str(step)+letter;w=Workspace(f,t,name)
                first=w.act(dict(tool='remember',frame=start,box=box,label='candidate',status='hypothesis'))[0]['result']
                cur=first;trail=[];hops=[];lost=False
                while cur['frame']!=end:
                    target=cur['frame']+int(np.clip(end-cur['frame'],-180,180))
                    try:r,tr=w.flow(dict(card=cur['card'],end=target))
                    except ValueError:
                        lost=True;break
                    hops.append({k:r[k] for k in ('initial_points','last','check','lost_at','cycle_error_px')})
                    trail+=tr if not trail else tr[1:]
                    if r['last']['frame']!=cur['frame']:
                        cur=w.act(dict(tool='edit',fork=True,expected=cur['rev'],card=cur['card'],label='candidate',frame=r['last']['frame'],box=r['last']['box'],note=r['check']))[0]['result']
                    if r['lost_at'] is not None:lost=True;break
                ids=sorted(set(np.linspace(0,len(trail)-1,min(12,len(trail))).round().astype(int))) if trail else []
                pairs=[(f"F{trail[i]['frame']}  n={trail[i]['points']}",w.render(dict(trail[i],style='outline'))) for i in ids]
                if not pairs:pairs=[(f'F{start} lost',w.render(first))]
                recall=w.act(dict(tool='recall',label='candidate',near=start,limit=12))[0]['result']['cards']
                check='lost' if lost else 'review' if any(h['check']!='consistent' for h in hops) else 'cycle consistent'
                last=cur['frame']
                data['actions'][name]=dict(hash=sheet(pairs),summary=f'Optical flow F{start} to F{last}, {check}. Yellow box is a candidate only. n = surviving points.',frames=[trail[i]['frame'] for i in ids] or [start],hops=hops,memory=recall,lost=lost,flag=check)
                w.close()
    keyfile=ROOT/'branches'/(key+'.json')
    keyfile.write_text(compact(data))
    print('ready',key,flush=True)
def loadscan(key):
    with np.load(ROOT/'scan'/(key+'.npz'),allow_pickle=False) as s:return dict(s)
def finish():
    c=Coach('coach')
    if not c.history():
        # Import the pre-model calibration state only. No exposed model episodes.
        state=json.loads((ROOT.parent/'Workbench'/'policies.json').read_text())[7]
        c.commit(c.current(),dict(reason='synthetic calibration v8',prior=state['prior'],skills=[]))
        for k in dev:c.propose(loadscan(k),12,dict(key=k),True)
    assert c.current()['id']==3
    questions={x['id']:x['question'] for x in json.loads((ASSET/'questions.json').read_text())}
    result={}
    for k in dev+panel:
        r=json.loads(Path('branches',k+'.json').read_text())
        x=loadscan(k)
        ix,report=c.propose(x,12,dict(key=k))
        r['selection']=report
        r['indices']=dict(uniform=np.linspace(0,r['info']['frames']-1,12).round().astype(int).tolist(),adaptive=select(x['sig'],12,DEFAULT,novelty(x['thumb'])),evolve=ix)
        f=Film(ASSET/'videos'/(k+'.mp4'))
        def small(i):return cv.resize(f.at(i),tuple(r['proxy']),interpolation=cv.INTER_AREA)
        r['evolve']=sheet([(f'F{i}',small(i)) for i in ix])
        # Materialize all possible memory retrievals. These are accessible only after both choices.
        r['recall']={}
        for step in (1,2):
            for letter in 'ABCDEF':
                action=r['actions'].get(str(step)+letter,r['dense'].get(letter))
                cards=action['memory']
                r['recall'][str(step)+letter]=[dict(frame=m['frame'],box=m['box'],rev=m['rev']) for m in [cards[0],cards[len(cards)//2],cards[-1]]]
        frames={i:small(i) for i in sorted({m['frame'] for rows in r['recall'].values() for m in rows})}
        r['visual']={}
        for a in 'ABCDEF':
            for b in 'ABCDEF':
                pairs=[]
                for s in ['1'+a,'2'+b]:
                    for m in r['recall'][s]:
                        i=m['frame'];im=frames[i].copy()
                        x1,y1,x2,y2=np.round(np.array(m['box'])*([im.shape[1],im.shape[0]]*2)).astype(int)
                        cv.rectangle(im,(x1,y1),(x2-1,y2-1),(75,224,255),2)
                        pairs.append((s+'  F'+str(i),im))
                r['visual'][a+b]=save(grid(pairs,3,224,148))
        r.update(split='development' if k in dev else 'test',question=questions[k])
        result[k]=r
        f.close()
    Path('cases.json').write_text(compact(result))
    Path('calibration.json').write_text(json.dumps(c.history(),indent=2));c.close()
if __name__=='__main__':
    for d in ['cache','scan','branches','runs','events','errors']:Path(d).mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(2) as pool:list(pool.map(prepare,[k for k in dev+panel if not Path('branches',k+'.json').exists()]))
    finish()


