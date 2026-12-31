"""Video sampling policies and a bounded, label-free improvement loop."""
from pathlib import Path
import cv2 as cv
import numpy as np
import math,json,sqlite3,time,hashlib,os,uuid
from vision import ROOT,integer,check,compact,grid,sha,FULL
DEFAULT=dict(context=.55,local=.25,gap=.5,bracket=0,transient=0)
POLICIES=['fps1','uniform','adaptive','learned','evolve']
def inspect_video(f,folder):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    file=folder/(f.hash+'.npz')
    if file.is_file():
        with np.load(file,allow_pickle=False) as z:return {k:z[k] for k in z.files}
    cap=cv.VideoCapture(str(f.path))
    def decode():
        for i in range(f.n):
            ok,img=cap.read();check(ok,'Frame count mismatch during scan')
            yield img
    try:result=scan_images(decode())
    finally:cap.release()
    tmp=folder/(uuid.uuid4().hex+'.npz')
    np.savez_compressed(tmp,**result);os.replace(tmp,file)
    return result
def scan_images(images):
    thumb=[];sig=[];prev=None
    for img in images:
        a=cv.resize(img,(96,54),interpolation=cv.INTER_AREA)
        thumb.append(cv.resize(a,(20,12),interpolation=cv.INTER_AREA))
        if prev is None:prev=a
        diff=cv.absdiff(a,prev).max(2)
        tiles=diff.reshape(9,6,16,6).mean((1,3)).flatten()
        # Local residual over the frame median suppresses camera-wide changes.
        global_move=diff.mean()
        local=max(0,np.sort(tiles)[-3:].mean()-np.median(tiles))
        sharp=cv.Laplacian(cv.cvtColor(a,cv.COLOR_BGR2GRAY),cv.CV_32F).var()
        sig.append((global_move,local,float(sharp)));prev=a
    return dict(thumb=np.array(thumb),sig=np.array(sig,dtype='float32'))
def scale(s):
    med=float(np.median(s));high=float(np.percentile(s,95))
    return np.minimum(5,np.maximum(0,(s-med)/max(.8,high-med)))
def novelty(thumb):
    # Pixels that differ from both neighboring states. Penalize changes where those two states also differ.
    n=len(thumb);idx=np.arange(n)
    signal=np.zeros(n)
    for lag in (2,5,10):
        for j in range(0,n,250):
            b=idx[j:j+250];a=thumb[np.maximum(0,b-lag)].astype('float32')
            c=thumb[np.minimum(n-1,b+lag)].astype('float32')
            d=thumb[b].astype('float32')
            res=(np.abs(d-a)+np.abs(d-c)-np.abs(a-c)).mean(3)*.5
            val=np.sort(res.reshape(len(b),-1),axis=1)[:,-4:].mean(1)
            signal[b]=np.maximum(signal[b],val)
    return signal
def select(sig,k,policy,trans=None):
    n=len(sig);k=min(k,n)
    if k<=2:return np.linspace(0,n-1,k).round().astype(int).tolist()
    g,l,sharp=sig.T
    energy=(1-policy['local'])*scale(g)+policy['local']*scale(l)
    # Rank both sides of a transition. Favor the sharpest view.
    scores=np.maximum(energy,np.r_[energy[1:],0]*.82)*(.9+.1*scale(sharp))
    if trans is not None:scores=scores+policy.get("transient",0)*scale(trans)
    picked=set(np.linspace(0,n-1,max(2,round(k*policy['context']))).round().astype(int).tolist())
    idx=np.arange(n)
    while len(picked)<k:
        dist=np.abs(idx[:,None]-sorted(picked)).min(1)
        far=np.minimum(1,dist/max(1,n/k*policy['gap']))
        merit=(scores+.15)*far+.1*dist/(n/k)
        j=int(np.argmax(merit));picked.add(j)
        if policy['bracket'] and scores[j]>.5 and len(picked)<k:
            other=j-1 if energy[j]>=scores[j]*.75 else j+1
            if 0<=other<n:picked.add(other)
    return sorted(picked)
def coverage(thumb,ids):
    # Independent low-res appearance reconstruction, local worst residual and temporal coverage.
    # Measures visual coverage only. No questions, answers or event labels are accepted.
    n=len(thumb);ix=np.arange(n)
    left=np.maximum(0,np.searchsorted(ids,ix)-1);right=np.minimum(len(ids)-1,np.searchsorted(ids,ix))
    selected=np.array(ids)
    prev=selected[left];nxt=selected[right]
    d=np.minimum(abs(ix-prev),abs(ix-nxt))/max(1,n/len(ids))
    best=np.full(n,1e5)
    for which in (prev,nxt):
        for a in range(0,n,250):
            b=slice(a,a+250)
            res=np.abs(thumb[b].astype('float32')-thumb[which[b]]).mean(3)
            # Peak patch error can expose a small object absent in both sampled neighbors.
            zones=res.reshape(len(res),6,2,10,2).mean((2,4))
            best[b]=np.minimum(best[b],.4*res.mean((1,2))+.6*zones.max((1,2)))
    tail=np.sort(best)[-max(1,round(n*.08)):].mean()
    loss=.5*best.mean()+.5*tail+4*d.mean()+1.3*d.max()
    return dict(loss=round(float(loss),5),worst_gap=int(max(np.diff(ids),default=n)),tail=round(float(tail),4))
class Coach:
    """Versioned search prior and agent practices. Updates are explicit. No code execution."""
    def __init__(self,location):
        p=Path(location);p.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(p/'policies.sqlite',timeout=20)
        self.db.execute('create table if not exists events(id integer primary key, at real, data text)')
    def close(self):self.db.close()
    def history(self):return [dict(json.loads(s),id=i) for i,s in self.db.execute('select id,data from events order by id')]
    def current(self):
        row=self.db.execute('select id,data from events order by id desc limit 1').fetchone()
        return dict(json.loads(row[1]),id=row[0]) if row else dict(id=0,prior=DEFAULT,skills=[],reason='Initial settings')
    def commit(self,before,after):
        with self.db:
            self.db.execute('begin immediate')
            check(self.current()['id']==before['id'],'Policy changed. Probe again.')
            after=dict(after,parent=before['id'])
            self.db.execute('insert into events(at,data) values(?,?)',(time.time(),compact(after)))
        return self.current()
    def rollback(self,version):
        old=next((x for x in self.history() if x['id']==version),None) if version else dict(prior=DEFAULT,skills=[])
        check(old,'Unknown version')
        return self.commit(self.current(),dict(prior=old['prior'],skills=old['skills'],reason='restore',source_version=version))
    def propose(self,scan,k,source,learn=False):
        before=self.current();base=before['prior']
        # One broad and two motion-directed edits. Then compose the best tested parameter deltas.
        alternatives=[base,dict(base,context=.32,local=.85,gap=.25),dict(DEFAULT,context=.73,local=.12,gap=.8),dict(base,context=.3,bracket=1,local=.68,gap=.12),DEFAULT]
        trans=novelty(scan['thumb'])
        alternatives.extend([dict(DEFAULT,context=.24,gap=.52,transient=4.),dict(DEFAULT,context=.42,gap=.6,transient=2.)])
        probes=[]
        def probe(name,p):
            ids=select(scan['sig'],k,p,trans)
            costs=coverage(scan['thumb'],ids)
            # Score how much distinct short-lived activity can be recovered under a fixed budget.
            affinity=np.max(np.exp(-np.abs(np.arange(len(trans))[:,None]-ids)/2.5),axis=1)
            residual=scale(trans)*(1-affinity)
            costs['transient_loss']=round(float(np.sort(residual)[-max(1,len(trans)//12):].mean()),5)
            costs['visual_loss']=costs['loss']
            costs['loss']=round(costs['visual_loss']+10*costs['transient_loss'],5)
            probes.append(dict(name=name,policy=p,frames=ids,**costs))
        for i,p in enumerate(alternatives):probe('prior' if i==0 else 'edit-'+str(i),p)
        ranked=sorted(probes,key=lambda x:x['loss'])
        a,b=(r['policy'] for r in ranked[:2])
        composed={name:round((a[name]+b[name])/2,3) if name!='bracket' else a[name] for name in a}
        probe('composition',composed)
        best=min(probes,key=lambda x:x['loss']);gain=(probes[0]['loss']-best['loss'])/max(.0001,probes[0]['loss'])
        adopted=gain>=.02 and best['worst_gap']<=max(probes[0]['worst_gap']*1.4,math.ceil(2*len(scan['sig'])/k))
        chosen=best if adopted else probes[0]
        frame_info=dict(source=source,budget=k,probes=probes,adopted=bool(adopted),winner=chosen['name'],version=before['id'])
        if learn:
            state=self.commit(before,dict(prior=chosen['policy'],skills=before['skills'],reason='sampling probe',evidence=frame_info))
            frame_info['next_version']=state['id']
        return chosen['frames'],frame_info
def sample(f,folder,coach,q,learn=False):
    mode=q.get('mode','adaptive');check(mode in POLICIES,'Unknown sampling mode')
    start=f.frame(q.get('start',0));end=f.frame(q.get('end',f.n-1))
    check(start<=end,'Invalid sampling window')
    n=end-start+1
    k=min(n,integer(q.get('budget',12),1,64))
    info=dict(mode=mode,version=coach.current()['id'],start=start,end=end)
    if mode=='fps1':
        ids=[round(i*f.fps) for i in range(math.ceil(n/f.fps)) if round(i*f.fps)<n]
        ids=sorted(set(ids))
        check(len(ids)<=64,'Select a shorter window for 1 FPS')
    elif mode=='uniform':ids=np.linspace(0,n-1,k).round().astype(int).tolist()
    else:
        scan={key:x[start:end+1] for key,x in inspect_video(f,folder).items()}
        if mode=='evolve':
            ids,evidence=coach.propose(scan,k,dict(sha256=f.hash,window=[start,end]),learn)
            info.update(winner=evidence['winner'],adopted=evidence['adopted'],probe_loss={v['name']:v['loss'] for v in evidence['probes']})
        else:
            p=DEFAULT if mode=='adaptive' else coach.current()['prior']
            ids=select(scan['sig'],k,p,novelty(scan['thumb']))
    return dict(info,frames=[int(i+start) for i in ids],count=len(ids))
def tool(w,q):
    coach=Coach(w.dir.parents[1]/'coach')
    try:summary=sample(w.f,w.dir.parents[1]/'scan',coach,q)
    finally:coach.close()
    # One page per call keeps image resolution useful. Subsequent pages use identical selection.
    page=integer(q.get('page',0),0,5)
    ids=summary['frames'][page*12:page*12+12];check(ids,'No such sample page')
    summary.update(page=page,pages=math.ceil(summary['count']/12))
    return summary,grid([(f'F{i}    {i/w.f.fps:.2f}s',w.f.patch(i,q.get('box',FULL))) for i in ids],3 if len(ids)<10 else 4,300,216)

