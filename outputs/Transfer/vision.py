"""Local, source-scoped visual memory. No benchmark labels or task-specific detectors."""
from pathlib import Path
import sqlite3, hashlib, json, time, re, math, functools, uuid, threading
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
ROOT=Path(__file__).resolve().parent
def check(ok,why):
    if not ok: raise ValueError(why)
def num(x,low,high):
    check(type(x) in (int,float) and low<=x<=high,'Number outside [%s, %s]'%(low,high))
    return float(x)
def integer(x,low,high):
    check(type(x)==int and low<=x<=high,'Integer outside [%s, %s]'%(low,high))
    return x
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def jpeg(im):return cv.imencode('.jpg',im,[cv.IMWRITE_JPEG_QUALITY,92])[1].tobytes()
def fit(im,w,h):
    f=min(w/im.shape[1],h/im.shape[0])
    return cv.resize(im,(max(1,round(f*im.shape[1])),max(1,round(f*im.shape[0]))),interpolation=cv.INTER_AREA if f<1 else cv.INTER_LINEAR)
def grid(tiles,cols=3,w=324,h=214):
    cols=min(cols,len(tiles));out=np.full((math.ceil(len(tiles)/cols)*(h+29),cols*w,3),(34,28,25),np.uint8)
    for i,(tag,im) in enumerate(tiles):
        y=i//cols*(h+29);x=i%cols*w
        u=fit(im,w-6,h-4)
        a=y+(h-u.shape[0])//2;b=x+(w-u.shape[1])//2
        out[a:a+u.shape[0],b:b+u.shape[1]]=u
        cv.putText(out,str(tag)[:max(12,w//9)],(x+8,y+h+17),cv.FONT_HERSHEY_SIMPLEX,.46,(212,236,220),1,cv.LINE_AA)
    return out
def embedding(im):
    # Preserve both spatial layout and color distribution. Normalized dot product.
    thumb=cv.resize(im,(12,12),interpolation=cv.INTER_AREA)
    lab=cv.cvtColor(thumb,cv.COLOR_BGR2LAB).astype(np.float32)
    hist=cv.calcHist([thumb],[0,1,2],None,[6,6,6],[0,256]*3).flatten()
    edge=cv.Sobel(lab[:,:,0],cv.CV_32F,1,0)
    norm=lambda a:a.flatten()/max(1,np.linalg.norm(a))
    return np.concatenate([.65*norm(lab-128),.6*norm(np.sqrt(hist)),.46*norm(edge)])
def similarity(a,b):
    return round(float(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)+1e-9)),5)
FULL=[0,0,1,1]
class Film:
    def __init__(self,file):
        self.path=Path(file).resolve()
        with self.path.open('rb') as f:
            h=hashlib.sha256()
            for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
        self.hash=h.hexdigest()
        self.cap=cv.VideoCapture(str(file))
        self.lock=threading.RLock()
        self.w,self.h,self.fps,self.n=[self.cap.get(k) for k in (3,4,5,7)]
        self.w,self.h,self.n=int(self.w),int(self.h),int(self.n)
        check(self.cap.isOpened() and min(self.n,self.w,self.h)>0 and self.fps>0,'Unreadable or unindexed video')
        self.info=dict(frames=self.n,width=self.w,height=self.h,fps=round(self.fps,5),sha256=self.hash)
        self.at=functools.lru_cache(14)(self._read)
    def frame(self,i):return integer(i,0,self.n-1)
    def _read(self,i):
        with self.lock:
            self.frame(i)
            pos=int(self.cap.get(1))
            if pos>i or i-pos>16:self.cap.set(1,i)
            else:
                for j in range(pos,i):check(self.cap.grab(),'Cannot seek video')
            ok,f=self.cap.read();check(ok,'Cannot decode frame')
            f.setflags(write=False)
            return f
    def close(self):self.cap.release();self.at.cache_clear()
    def box(self,box):
        check(isinstance(box,list) and len(box)==4,'Use normalized [left,top,right,bottom]')
        a,b,c,d=[num(x,0,1) for x in box]
        x,y,X,Y=round(a*self.w),round(b*self.h),round(c*self.w),round(d*self.h)
        check(X-x>=4 and Y-y>=4,'Select a region at least four pixels wide and tall')
        return x,y,X,Y
    def patch(self,i,box):
        x,y,X,Y=self.box(box)
        return self.at(self.frame(i))[y:Y,x:X].copy()

class Workspace:
    def __init__(self,film,folder,session='desk'):
        self.f=film
        check(isinstance(session,str) and re.fullmatch('[A-Za-z0-9_-]{1,60}',session),'Invalid session name')
        self.dir=Path(folder)/film.hash/session
        self.dir.mkdir(parents=True,exist_ok=True)
        self.session=session
        self.db=sqlite3.connect(self.dir/'memory.sqlite',timeout=15,check_same_thread=False)
        self.db.row_factory=sqlite3.Row;self.lock=threading.RLock()
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS revisions(
          id INTEGER PRIMARY KEY, card INTEGER, parent INTEGER, stamp REAL, data TEXT, vector BLOB);
        CREATE INDEX IF NOT EXISTS revs ON revisions(card,id);
        CREATE TABLE IF NOT EXISTS calls(
          id INTEGER PRIMARY KEY, stamp REAL, request TEXT, response TEXT, image TEXT);
        """)
    def close(self):self.db.close()
    def all(self):
        return [self.unpack(x) for x in self.db.execute('select * from revisions where id in (select max(id) from revisions group by card) order by id desc')]
    def unpack(self,x):
        check(x is not None,'No such revision in this session')
        return dict(json.loads(x['data']),card=x['card'],rev=x['id'],parent=x['parent'])
    def rev(self,i):
        return self.unpack(self.db.execute('select * from revisions where id=?',(integer(i,1,2**31),)).fetchone())
    def head(self,c):
        return self.unpack(self.db.execute('select * from revisions where card=? order by id desc limit 1',(integer(c,1,2**31),)).fetchone())
    def history(self,c):
        self.head(c)
        return [self.unpack(x) for x in self.db.execute('select * from revisions where card=? order by id desc',(c,))]
    def image(self,call):
        row=self.db.execute('select image from calls where id=?',(integer(call,1,2**31),)).fetchone()
        check(row and row[0],'Image unavailable')
        b=(self.dir/(row[0]+'.jpg')).read_bytes()
        check(sha(b)==row[0],'Artifact checksum mismatch')
        return b
    def record(self,q):
        op=q['tool']
        fields={'frame','box','start','end','label','note','status','confidence','evidence','style'}
        check(not (set(q)-fields-{'tool','card','expected','revision','fork'}),'Unknown card field')
        if op=='remember':
            check('frame' in q and 'label' in q,'Supply frame and label')
            c=None;parent=None
            data=dict(start=q['frame'],end=q['frame'],box=FULL,label='',note='',confidence=.5,status='observation',evidence=None,style='outline')
        else:
            old=self.head(q['card'])
            check(old['rev']==q['expected'],'Stale edit. Recall current version first.')
            c=old['card'];parent=old['rev']
            if op=='restore':
                restored=self.rev(q['revision'])
                check(restored['card']==c,'Restore a revision of this same card')
                data={k:restored[k] for k in fields};data['restored_from']=q['revision']
            else:
                data={k:old[k] for k in fields}
                if q.get('fork'):c=None;data['status']='hypothesis'
                if 'frame' in q and old['start']==old['end']:
                    data['start']=data['end']=q['frame']
        if op!='restore':data.update({k:v for k,v in q.items() if k in fields})
        a,i,b=[self.f.frame(data[k]) for k in ('start','frame','end')]
        check(a<=i<=b,'Interval must contain the anchor frame')
        self.f.box(data['box'])
        check(isinstance(data['label'],str) and 0<len(data['label'].strip())<=70 and isinstance(data['note'],str) and len(data['note'])<=800,'Label 1-70 characters, note up to 800')
        check(data['status'] in ('observation','hypothesis','rejected','confirmed'),'Bad evidence status')
        check(data['style'] in ('outline','mask','focus'),'Unknown overlay style')
        num(data['confidence'],0,1)
        if data['evidence'] is not None:self.image(data['evidence'])
        vec=embedding(self.f.patch(i,data['box'])).astype('float32').tobytes()
        rid=self.db.execute('insert into revisions(card,parent,stamp,data,vector) values(?,?,?,?,?)',(c,parent,time.time(),compact(data),vec)).lastrowid
        if c is None:self.db.execute('update revisions set card=? where id=?',(rid,rid))
        return self.rev(rid)
    def render(self,r):
        f=self.f.at(r['frame']).copy();x,y,X,Y=self.f.box(r['box'])
        if r['style']=='mask':f[y:Y,x:X]=18
        if r['style']=='focus':
            area=f[y:Y,x:X].copy();f=cv.convertScaleAbs(f,alpha=.27);f[y:Y,x:X]=area
        cv.rectangle(f,(x,y),(X-1,Y-1),(75,224,255),max(2,self.f.w//350))
        return f
    def recall(self,q):
        rows=self.all()
        if 'card' in q:rows=[self.head(q['card'])]
        if 'revision' in q:rows=[self.rev(q['revision'])]
        if 'label' in q:rows=[r for r in rows if q['label'].casefold()==r['label'].casefold()]
        if 'status' in q:rows=[r for r in rows if r['status']==q['status']]
        elif not ('revision' in q or 'card' in q):rows=[r for r in rows if r['status']!='rejected']
        lo=self.f.frame(q.get('start',0));hi=self.f.frame(q.get('end',self.f.n-1))
        check(lo<=hi,'Invalid range')
        before=self.f.frame(q['before']) if 'before' in q else None
        after=self.f.frame(q['after']) if 'after' in q else None
        near=self.f.frame(q['near']) if 'near' in q else None
        terms=re.findall(r'\w+',q.get('query','').casefold())
        query=embedding(self.f.patch(q['frame'],q.get('box',FULL))) if 'frame' in q else None
        ranked=[]
        for r in rows:
            if r['end']<lo or r['start']>hi:continue
            if before is not None and r['end']>=before:continue
            if after is not None and r['start']<=after:continue
            corpus=(r['label']+' '+r['note']).casefold()
            if not all(t in corpus for t in terms):continue
            rank=0
            if query is not None:
                buf=self.db.execute('select vector from revisions where id=?',(r['rev'],)).fetchone()[0]
                r['similarity']=similarity(query,np.frombuffer(buf,dtype=np.float32));rank+=r['similarity']
            if near is not None:rank+=1/(1+max(0,r['start']-near,near-r['end'])/self.f.fps)
            if terms:rank+=.15*sum(t in r['label'].casefold() for t in terms)
            ranked.append((rank,r))
        ranked.sort(key=lambda p:(p[0],p[1]['end'] if before is not None else -p[1]['start'] if after is not None else p[1]['rev']),reverse=True)
        return [r for _,r in ranked[:integer(q.get('limit',6),1,12)]]
    def template(self,q):
        f=self.f
        if 'card' in q:
            r=self.head(q['card']);i=r['frame'];box=r['box']
        else:i=q['frame'];box=q['box']
        patch=f.patch(i,box)
        check(patch.std(axis=(0,1)).max()>3,'Flat template. Select a textured region.')
        a=f.frame(q.get('start',0));b=f.frame(q.get('end',f.n-1))
        check(a<=b,'Invalid range')
        indices=np.unique(np.linspace(a,b,integer(q.get('samples',24),1,64)).round().astype(int))
        x,y,X,Y=f.box(box);s=min(1,640/f.w)
        W,H=round(f.w*s),round(f.h*s);w,h=round((X-x)*s),round((Y-y)*s)
        check(min(w,h)>=4,'Choose a larger template')
        patch=cv.resize(patch,(w,h),interpolation=cv.INTER_AREA)
        candidates=[]
        for j in indices.tolist():
            if j==i and a!=b:continue
            image=cv.resize(f.at(j),(W,H),interpolation=cv.INTER_AREA)
            _,v,_,(l,t)=cv.minMaxLoc(cv.matchTemplate(image,patch,cv.TM_CCOEFF_NORMED))
            candidates.append(dict(frame=j,box=[round(c,6) for c in [l/W,t/H,(l+w)/W,(t+h)/H]],correlation=round(v,4)))
        top=[]
        for c in sorted(candidates,key=lambda x:-x['correlation']):
            if all(abs(d['frame']-c['frame'])>=max(1,(b-a)//18) for d in top):top.append(c)
            if len(top)==6:break
        return top
    def flow(self,q):
        f=self.f
        if 'card' in q:
            r=self.head(q['card']);start=r['frame'];box=r['box']
        else:start=f.frame(q['frame']);box=q['box']
        end=f.frame(q['end']);check(0<abs(end-start)<=180,'Track 1-180 frames per call')
        x,y,X,Y=f.box(box)
        scale=min(1.,800/f.w);W,H=round(f.w*scale),round(f.h*scale)
        def gray(j):return cv.cvtColor(cv.resize(f.at(j),(W,H)),cv.COLOR_BGR2GRAY)
        u,v,U,V=map(lambda p:int(p*scale),(x,y,X,Y))
        mask=np.zeros((H,W),np.uint8);mask[v:V,u:U]=255
        g=gray(start)
        pts=cv.goodFeaturesToTrack(g,90,.008,4,mask=mask,blockSize=5)
        check(pts is not None and len(pts)>=3,'Need at least three corners. Enlarge the region.')
        opts=dict(winSize=(21,21),maxLevel=3)
        sign=1 if end>start else -1
        init=pts.copy();total=len(pts);local=[]
        trail=[dict(frame=start,box=box,points=total)]
        loss=None
        for j in range(start+sign,end+sign,sign):
            nxt=gray(j)
            dest,ok,_=cv.calcOpticalFlowPyrLK(g,nxt,pts,None,**opts)
            back,ok2,_=cv.calcOpticalFlowPyrLK(nxt,g,dest,None,**opts)
            err=np.linalg.norm((back-pts)[:,0],axis=1)
            good=(ok[:,0]==1)&(ok2[:,0]==1)&np.isfinite(err)&(err<2)
            if good.sum()<3:loss=j;break
            delta=(dest-pts)[:,0]
            good&=np.linalg.norm(delta-np.median(delta[good],axis=0),axis=1)<5
            if good.sum()<3:loss=j;break
            init=init[good];pts=dest[good];g=nxt
            dx,dy=np.median((pts-init)[:,0],axis=0)/[W,H]
            new=np.clip(np.array(box)+[dx,dy,dx,dy],0,1).round(6).tolist()
            try:f.box(new)
            except ValueError:loss=j;break
            trail.append(dict(frame=j,box=new,points=len(pts)));local.append(float(np.median(err[good])))
        result=trail[-1]
        # Re-seed features at the endpoint for an independent reverse check.
        cycle=None
        if 'reverse' not in q and loss is None:
            try:
                rev=self.flow(dict(frame=end,box=result['box'],end=start,reverse=True))[0]
                if rev['lost_at'] is None:
                    c=np.reshape(np.array(rev['last']['box'])-box,(2,2)).mean(0)
                    cycle=round(float(np.linalg.norm(c*[f.w,f.h])),2)
            except (cv.error,ValueError):pass
        sample=[trail[z] for z in np.unique(np.linspace(0,len(trail)-1,6).round().astype(int))]
        return dict(last=result,lost_at=loss,cycle_error_px=cycle,initial_points=total,check='incomplete' if cycle is None else 'review' if cycle>max(3,.07*min(X-x,Y-y)) or result['points']<.25*total else 'consistent',samples=sample),trail
    def pipeline(self,q):
        im=self.f.patch(q['frame'],q.get('box',FULL))
        ops=q['ops'];check(isinstance(ops,list) and 1<=len(ops)<=8,'Use 1-8 operations')
        tiles=[('Source',im)];measure={}
        for args in ops:
            name=args[0];arg=args[1:]
            gray=lambda:im if im.ndim==2 else cv.cvtColor(im,cv.COLOR_BGR2GRAY)
            if name=='gray':im=gray()
            elif name=='equalize':im=cv.equalizeHist(gray())
            elif name=='blur':
                size=integer(arg[0],1,31);check(size%2,'Use an odd kernel');im=cv.GaussianBlur(im,(size,size),0)
            elif name=='edges':im=cv.Canny(gray(),num(arg[0],0,500),num(arg[1],0,500))
            elif name=='threshold':im=cv.threshold(gray(),num(arg[0],0,255),255,cv.THRESH_BINARY)[1]
            elif name=='range':
                check(im.ndim==3 and len(arg)==2 and all(len(t)==3 for t in arg),'Two HSV triples on color image required')
                lo,hi=[np.array([integer(z,0,255) for z in t],np.uint8) for t in arg]
                im=cv.inRange(cv.cvtColor(im,cv.COLOR_BGR2HSV),lo,hi)
            elif name in ('open','close','dilate','erode'):
                k=integer(arg[0],1,25)
                im=cv.morphologyEx(im,getattr(cv,'MORPH_'+name.upper()),np.ones((k,k),np.uint8))
            elif name=='contours':
                contours=cv.findContours(gray(),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]
                best=sorted(contours,key=cv.contourArea,reverse=True)[:12]
                measure['bounds_in_patch_px']=[list(cv.boundingRect(c)) for c in best]
                im=cv.cvtColor(gray(),cv.COLOR_GRAY2BGR);cv.drawContours(im,best,-1,(0,210,255),2)
            else:raise ValueError('Unknown operation')
            tiles.append((name,im if im.ndim==3 else cv.cvtColor(im,cv.COLOR_GRAY2BGR)))
        measure.update(mean=round(float(im.mean()),3),nonzero_fraction=round(float(np.mean(im!=0)),4))
        return measure,grid(tiles,min(3,len(tiles)),360,260)
    def dispatch(self,q):
        t=q['tool'];f=self.f
        if t=='sample':
            from sampling import tool
            return tool(self,q)
        if t=='frames':
            ids=q.get('frames')
            if ids is None:
                a=f.frame(q.get('start',0));b=f.frame(q.get('end',f.n-1))
                ids=list(dict.fromkeys(np.linspace(a,b,integer(q.get('count',9),1,12)).round().astype(int).tolist()))
            check(isinstance(ids,list) and 1<=len(ids)<=12,'Supply 1-12 frame numbers')
            tiles=[(f'F{i}   {i/f.fps:.2f}s',f.patch(i,q.get('box',FULL))) for i in ids]
            return {'frames':ids}, grid(tiles) if len(ids)>1 else fit(tiles[0][1],1120,840)
        if t=='diff':
            a,b=q['frames'];box=q.get('box',FULL)
            A,B=(f.patch(i,box) for i in (a,b))
            d=cv.cvtColor(cv.absdiff(A,B),cv.COLOR_BGR2GRAY)
            return dict(mean_abs=round(float(d.mean()),3),fraction_over_25=round(float((d>25).mean()),4)),grid([(f'F{a}',A),(f'F{b}',B),('Difference x3',cv.applyColorMap(cv.convertScaleAbs(d,alpha=3),cv.COLORMAP_INFERNO))],3,360,300)
        if t=='cv':return self.pipeline(q)
        if t=='flow':
            check('reverse' not in q,'Reverse is automatic')
            summary,path=self.flow(q)
            return summary,grid([(f"F{r['frame']}   {r['points']} points",self.render(dict(r,style='outline'))) for r in summary['samples']])
        if t=='match':
            hits=self.template(q)
            return {'hits':hits},grid([(f"F{r['frame']}   {r['correlation']:.3f}",self.render(dict(r,style='outline'))) for r in hits]) if hits else None
        if t in ('remember','edit','restore'):
            r=self.record(q)
            return r,grid([('Original',f.at(r['frame'])),('Overlay',self.render(r)),('Source crop',f.patch(r['frame'],r['box']))])
        if t in ('history','recall'):
            rr=self.recall(q) if t=='recall' else self.history(q['card'])[:12]
            return dict(cards=rr),grid([(f"#{r['card']} v{r['rev']}  F{r['frame']}  "+r['label'],self.render(r)) for r in rr]) if rr else None
        if t=='artifact':
            b=self.image(q['call'])
            return dict(replayed=q['call']),cv.imdecode(np.frombuffer(b,np.uint8),cv.IMREAD_COLOR)
        raise ValueError('Unknown tool')
    def act(self,q):
        check(isinstance(q,dict) and len(compact(q))<=8000,'Supply a compact single action')
        with self.lock,self.db:
            self.db.execute('begin immediate')
            out,im=self.dispatch(q)
            b=jpeg(im) if im is not None else None
            h=sha(b) if b else None
            if h:
                path=self.dir/(h+'.jpg')
                if not path.exists():path.write_bytes(b)
            call=self.db.execute('insert into calls(stamp,request,response,image) values(?,?,?,?)',(time.time(),compact(q),compact(out),h)).lastrowid
            return dict(call=call,tool=q['tool'],result=out,image_sha256=h),b
    def audit(self):
        return [dict(call=x['id'],request=json.loads(x['request']),result=json.loads(x['response']),image_sha256=x['image']) for x in self.db.execute('select * from calls order by id desc limit 100')]




