"""Offline diagnostics only. Ground-truth regions are never used for QA evidence."""
from tracker import *
from pathlib import Path
import csv,json,sys
def load(p):return json.loads(Path(p).read_text())
def dump(p,r):
    with open(p+'.csv','w',newline='')as f:
        w=csv.DictWriter(f,list(r[0]));w.writeheader();w.writerows(r)
def gt(k,n):
    recs={}
    for r in load(Path('annotations',k+'.json')):
        for f,b in zip(r['frame_ids'],r['bounding_boxes']):
            if b is None or len(b)!=4 or None in b or f<0 or f>=n:continue
            x,y,z,w=np.clip(b,0,1)
            if x>=z or y>=w:continue
            recs.setdefault(int(f),{})[int(r['id'])]=np.float32([(x+z)*96,(y+w)*64,(z-x)*192,(w-y)*128])
    return dict(sorted(recs.items()))
def assign(t,v,mode):
    frames={}
    for idx,items in enumerate(t):
        for item in items:frames.setdefault(item[0],{})[idx]=item[2:]
    return frames
def match(g,u):
    if not u:return {}
    q=iou(np.array(list(g.values()))[:,None],np.array(list(u.values()))[None,:])
    # Maximize cardinality above threshold, then total overlap.
    row,col=linear_sum_assignment(-q-100*(q>=.5))
    return {list(g)[i]:list(u)[j]for i,j in zip(row,col) if q[i,j]>=.5}
def summarize(k,cam,mode,G,obs,ids,seconds,masked=False):
    total=matched=det=links=pairs=right=0;prev={}
    recovery=returned=0
    for i,(f,g)in enumerate(G.items()):
        j=np.argmin(abs(ids-f))
        assert abs(ids[j]-f)<=max(2,np.max(np.diff(ids)))
        u=obs.get(ids[j],{})
        total+=len(g);det+=len(u)
        hits=match(g,u);matched+=len(hits)
        for a in g:
            if a in prev:
                old,track=prev[a]
                if old==i-1:
                    links+=1
                    if a in hits and track is not None:
                        pairs+=1;right+=int(track==hits[a])
                if masked and old==i-2 and i%4==3:
                    recovery+=1;returned+=int(a in hits and hits[a]==track)
            prev[a]=i,hits.get(a)
    return dict(clip=k,camera=cam,mode=mode,boxes=total,detections=det,matches=matched,links=links,covered=pairs,same=right,gaps=recovery,recovered=returned)
def nearest_policy(stream,ids):
    prev={};frames={};count=0
    for (b,d,m),f in zip(stream,ids):
        ids2={}
        if len(b)and prev:
            pos=transform(np.array(list(prev.values()))[:,:2],m)
            row,col=linear_sum_assignment(np.linalg.norm(pos[:,None]-b[None,:,:2],axis=-1))
            ids2={j:list(prev)[i]for i,j in zip(row,col)}
        current={}
        for j,q in enumerate(b):
            if j not in ids2:count+=1;ids2[j]=count
            current[ids2[j]]=q
        frames[f]=current;prev=current
    return frames
def evaluate(k,meta,b,net):
    data=load('records/'+k+'.json');ids=np.array(data['frame']);t=np.array(data['seconds'])
    g=gt(k,b['n']);rows=[]
    for mode,r in data['modes'].items():
        rows.append(summarize(k,meta['camera'],mode,g,assign(r['tracks'],ids,mode),ids,t))
    # Independent measurements given exact region locations in shuffled order.
    target=np.array(list(g));clock=np.interp(target,ids,t)
    cap=cv.VideoCapture(b['file']);frames=[]
    for f in range(b['n']):
        assert cap.grab()
        if f in g:
            ok,im=cap.retrieve();assert ok
            frames.append(cv.resize(im,(192,128),interpolation=cv.INTER_AREA))
    cap.release()
    rng=np.random.default_rng(1207)
    stream=[];prev=None
    for i,(x,(f,gs))in enumerate(zip(frames,g.items())):
        gray=cv.cvtColor(x,cv.COLOR_BGR2GRAY)
        m=camera(prev,gray) if prev is not None else np.eye(2,3,dtype='f')
        boxes=rng.permutation(np.asarray(list(gs.values())))
        stream.append((boxes,appearance(x,boxes),m));prev=gray
    for name in ('persistent','reset','uncorrected','clockless','nearest'):
        if name=='nearest':result=nearest_policy(stream,target)
        else:
            j,s=follow(stream,target,clock,net,name);result=assign(j.tracks,target,name)
        rows.append(summarize(k,meta['camera'],'boxes_'+name,g,result,target,clock))
    # A two-interval bridge with one annotation observation removed. No image editing.
    skip=np.arange(len(target))%4!=2
    # Use the original steps with no detections in the middle step.
    withheld=[r if a else (r[0][:0],r[1][:0],r[2])for r,a in zip(stream,skip)]
    reduced={f:g[f] if a else {}for f,a in zip(target,skip)}
    for name in ('persistent','reset','uncorrected','clockless'):
        j,s=follow(withheld,target,clock,net,name);result=assign(j.tracks,target,name)
        rows.append(summarize(k,meta['camera'],'gap_'+name,reduced,result,target,clock,True))
    return rows
def main():
    net=Affinity();labels=load('labels.json');bank=load('bank.json');out=[]
    for k,r in labels.items():
        out+=evaluate(k,r,bank[k],net);print(k,flush=True)
    dump('tracking',out);summary=[]
    for cam in ('all','moving','stationary'):
        for name in dict.fromkeys(x['mode']for x in out):
            subset=[x for x in out if x['mode']==name and (cam=='all'or x['camera']==cam)]
            n={a:sum(r[a]for r in subset)for a in list(out[0])[3:]}
            ratio=lambda a,b:round(100*n[a]/max(n[b],1),3)
            summary.append(dict(camera=cam,mode=name,**n,recall=ratio('matches','boxes'),precision=ratio('matches','detections'),conditional=ratio('same','covered'),overall=ratio('same','links'),gap_pct=ratio('recovered','gaps')))
    dump('tracking_summary',summary)
if __name__=='__main__':main()
