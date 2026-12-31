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
from encoder import Encoder,desc
from links import link
def evaluate(k,meta,b,net,encoder):
    data=load('records/'+k+'.json');ids=np.array(data['frame']);t=np.array(data['seconds'])
    g=gt(k,b['n']);rows=[]
    if not g:return []
    for mode,r in data['modes'].items():
        fr=np.array(r.get('frame',ids))
        rows.append(summarize(k,meta['camera'],mode,g,assign(r['tracks'],fr,mode),fr,t))
    target=np.array(list(g));clock=np.interp(target,ids,t)
    cap=cv.VideoCapture(b['file']);frames=[]
    for f in range(b['n']):
        assert cap.grab()
        if f in g:
            ok,im=cap.retrieve();assert ok
            frames.append(cv.resize(im,(192,128),interpolation=cv.INTER_AREA))
    cap.release()
    toks,_=encoder(np.stack(frames));rng=np.random.default_rng(1207)
    stream=[];previous=[];prev=None
    for i,(x,(f,gs))in enumerate(zip(frames,g.items())):
        gray=cv.cvtColor(x,cv.COLOR_BGR2GRAY)
        m=camera(prev,gray) if prev is not None else np.eye(2,3,dtype='f')
        boxes=rng.permutation(np.array(list(gs.values())))
        previous.append((boxes,appearance(x,boxes),m))
        stream.append((boxes,desc(toks[i],x,boxes),m,np.ones(len(boxes),'f')));prev=gray
    for masked in [False,True]:
        keep=[not masked or j%4!=2 for j in range(len(target))]
        short=[s if a else (s[0][:0],s[1][:0],s[2])for a,s in zip(keep,previous)]
        dense=[s if a else (s[0][:0],s[1][:0],s[2],s[3][:0])for a,s in zip(keep,stream)]
        ref={f:g[f]if a else {} for f,a in zip(target,keep)}
        for mode in ['previous','motion','dino','nearest']:
            if mode=='nearest':
                if masked:continue
                obs=nearest_policy(short,target)
            else:
                tracks=follow(short,target,clock,net,'persistent')[0].tracks if mode=='previous' else link(dense,target,clock,mode)['tracks']
                obs=assign(tracks,target,mode)
            rows.append(summarize(k,meta['camera'],('gap_'if masked else 'boxes_')+mode,ref,obs,target,clock,masked))
    return rows
def main():
    encoder=Encoder();net=Affinity();labels=load('labels.json');bank=load('bank.json');out=[]
    for k,r in labels.items():
        tmp=Path('../../work/pulse')/('diag_'+k+'.json')
        if not tmp.exists():tmp.write_text(json.dumps(evaluate(k,r,bank[k],net,encoder)))
        out+=load(tmp);print(k,flush=True)
    dump('tracking',out);summary=[]
    for cam in ('all','moving','stationary'):
        for name in dict.fromkeys(x['mode']for x in out):
            subset=[x for x in out if x['mode']==name and (cam=='all'or x['camera']==cam)]
            n={a:sum(r[a]for r in subset)for a in list(out[0])[3:]}
            ratio=lambda a,b:round(100*n[a]/max(n[b],1),3)
            summary.append(dict(camera=cam,mode=name,**n,recall=ratio('matches','boxes'),precision=ratio('matches','detections'),conditional=ratio('same','covered'),overall=ratio('same','links'),gap_pct=ratio('recovered','gaps')))
    dump('tracking_summary',summary)
if __name__=='__main__':main()
