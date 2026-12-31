"""Post-hoc error attribution using the frozen journal. No QA or changes to the lock."""
from evaluate_tracking import *
from collections import Counter

def classify(g,obs,frames,times,tracks):
    # Use the original scoring definition. Decompose outcomes into an exhaustive partition.
    prev={};bins={k:Counter() for k in ('all','le600','gt600')}
    starts={i:x[0][0]for i,x in enumerate(tracks)};pairs=[]
    for i,(f,gtboxes)in enumerate(g.items()):
        j=np.argmin(abs(frames-f));row=obs.get(frames[j],{})
        hit=match(gtboxes,row)
        for a in gtboxes:
            if a in prev:
                tick,ix,last=prev[a]
                if tick==i-1:
                    dt=times[j]-times[ix]
                    cat='le600'if dt<=.6 else 'gt600'
                    if a not in hit or last is None:result='miss'
                    elif ix==j:result='same_sample'
                    elif hit[a]==last:result='stable'
                    elif starts[last]==frames[ix] and dt>.600001:result='first_long_gap'
                    elif last in row:result='old_reassigned'
                    elif starts[hit[a]]<frames[j]:result='different_existing'
                    else:result='new_id'
                    for z in ('all',cat):bins[z][result]+=1
            prev[a]=(i,j,hit.get(a))
    return bins

def perclip(k,b,net):
    r=load('records/'+k+'.json');fs=np.array(r['frame']);ts=np.array(r['seconds']);G=gt(k,b['n'])
    sparse=np.array(list(G));clock=np.interp(sparse,fs,ts)
    rng=np.random.default_rng(1207);s=[];dense=[];prev=None
    proposals=assign(r['modes']['persistent']['tracks'],None,None)
    wi={f:i for i,f in enumerate(fs)}
    cap=cv.VideoCapture(b['file'])
    for f in range(b['n']):
        assert cap.grab()
        if f not in G and f not in wi:continue
        ok,x=cap.retrieve();assert ok
        im=cv.resize(x,(192,128),interpolation=cv.INTER_AREA)
        if f in G:
            gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
            m=camera(prev,gray)if prev is not None else np.eye(2,3,dtype='f')
            boxes=rng.permutation(np.array(list(G[f].values())))
            s.append((boxes,appearance(im,boxes),m));prev=gray
        if f in wi:
            boxes=np.array(list(proposals.get(f,{}).values()),'f').reshape(-1,4)
            dense.append((boxes,appearance(im,boxes),np.array(r['camera'][wi[f]],'f')))
    cap.release()
    output=[];rows=[]
    for mode in ['persistent','reset','boxes_persistent','dense_nearest','dense_clockless','dense_uncorrected']:
        ids,t=(sparse,clock)if mode.startswith('boxes')else(fs,ts)
        tracks=None
        if mode in r['modes']:tracks=r['modes'][mode]['tracks']
        elif mode=='dense_nearest':obs=nearest_policy(dense,ids)
        else:
            j,_=follow(s if mode.startswith('boxes')else dense,ids,t,net,mode.split('_')[-1])
            tracks=j.tracks
        if tracks is not None:obs=assign(tracks,None,None)
        a=summarize(k,labels[k]['camera'],mode,G,obs,ids,t)
        rows.append(a)
        if mode in ['persistent','reset','boxes_persistent']:
            bins=classify(G,obs,ids,t,tracks)
            assert a['same']==bins['all']['stable']+bins['all']['same_sample']
            for bin,counts in bins.items():
                output.append(dict(clip=k,camera=labels[k]['camera'],mode=mode,elapsed=bin,links=sum(counts.values()),**{name:counts[name]for name in ['miss','same_sample','stable','first_long_gap','old_reassigned','different_existing','new_id']}))
    return output,rows
if __name__=='__main__':
    net=Affinity();labels=load('labels.json');bank=load('bank.json')
    out=[];rows=[]
    for k,b in bank.items():
        a,c=perclip(k,b,net);out+=a;rows+=c;print(k,flush=True)
    dump('id_errors',out);dump('dense',rows)
    for key,data,cols in [('id_error_summary',out,4),('dense_summary',rows,3)]:
        v=[]
        for g in dict.fromkeys(tuple(list(x.values())[2:cols])for x in data):
            sub=[x for x in data if tuple(list(x.values())[2:cols])==g]
            v.append({**dict(zip(list(data[0])[2:cols],g)),**{f:sum(x[f]for x in sub)for f in list(data[0])[cols:]}})
        dump(key,v)

