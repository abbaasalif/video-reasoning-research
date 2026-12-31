"""Label-free shell specialist. DINO and ARC are diagnostic challengers."""
import sys
sys.path[:0]=['../../work/identity/ort','../../work/identity/deps']
from associate import *
from arcsort import ARCTracker
import onnxruntime as ort
work=Path('../../work/identity')
opts=ort.SessionOptions();opts.intra_op_num_threads=3
net=ort.InferenceSession(str(work/'model.onnx'),opts,providers=['CPUExecutionProvider'])
cases=json.load(open('../Compare/cases.json'))
for p in ['cache','tracks']:Path(p).mkdir(exist_ok=True)
def save(tiles,cols=4,w=240,h=158):
    b=jpeg(grid(tiles,cols,w,h));key=sha(b);Path('cache',key+'.jpg').write_bytes(b)
    return key
def frames(k,wide,R):
    v=cv.VideoCapture(str(src/'videos'/(k+'.mp4')))
    while True:
        ok,f=v.read()
        if not ok:break
        if wide:
            s=round(f.shape[1]*.179);x=f.shape[1]//2
            f=f[x-s:x+s,x-s:x+s]
        yield cv.resize(f,(384,216) if R else (320,320),interpolation=cv.INTER_AREA)
    v.release()
def seedcheck(d,R,init):
    if R:
        # Two independent time windows. A warm-colored inner cup on the table.
        votes=[[int((cv.subtract(f[:,:,2],f[:,:,0])[112:175,x-28:x+28]>27).sum()) for x in (116,207,298)] for f in init[:20]]
    else:
        # Vertical lift relative to first view while the ball is exposed.
        votes=[(d[0,:3][order(d[0,:3]),1]-v[:3][order(v[:3]),1]).tolist() for v in d[10:29]]
    score=np.median(votes,0);s=int(score.argmax());m=float(np.diff(sorted(score))[-1])
    agree=sum(int(np.argmax(v)==s) for v in votes)
    ok=agree>=.75*len(votes) and m>(18 if R else 7)
    return dict(index=s,verified=bool(ok),support=agree,total=len(votes),measure=score.round(2).tolist(),margin=round(m,2),cue='inner cup color' if R else 'upward lift')
def feature(f,pts,R):
    patches=[]
    for x,y in pts:
        c=(float(x),float(y)-20) if R else (float(2*x),float(2*y))
        a=cv.getRectSubPix(f,(40,48) if R else (68,86),c)
        patches.append(cv.resize(a,(224,224))[:,:,::-1])
    x=((np.array(patches)/255.-[.485,.456,.406])/[.229,.224,.225]).transpose(0,3,1,2).astype('float32')
    h=net.run(['last_hidden_state'],{'pixel_values':x})[0][:,5:].reshape(3,14,14,-1)[:,3:11,3:11].mean((1,2))
    return h/np.maximum(np.linalg.norm(h,axis=1,keepdims=True),1e-8)
def run(k):
    dest=Path('tracks',k+'.json')
    if dest.exists():return
    R='rotate' not in k;off=68 if R else 0
    wide=Path('../Shell/zoommeasure',k+'.json').exists()
    det=real_observations(k) if R else np.array(json.load(open(Path('../Shell','zoommeasure' if wide else 'measure',k+'.json')))['det'],float)
    seq=frames(k,wide,R);init=list(itertools.islice(seq,70));seed=seedcheck(det,R,init);s=seed['index']
    d=det[off:];assert len(det)==cases[k]['info']['frames']
    f,fh,fc=sweep(d,R,velocity=8 if R else None);b,bh,bc=sweep(d[::-1],R,velocity=8 if R else None)
    b=b[:,::-1].copy();bh=bh[:,::-1].copy()
    for i in range(len(b)):
        o=order(b[i,0]);b[i]=b[i][:,o];bh[i]=bh[i][:,o]
    pick,diag,_=stitch(f[0],b[0],fh[0],bh[0],R)
    rank=lambda pts:int(order(pts[-1]).tolist().index(s))
    risk=np.linalg.norm(f[0,:,s]-b[0,:,s],axis=-1)/(38 if R else 29)
    risk=np.minimum(1,risk)+.7*(fh[0,:,s]|bh[0,:,s])+.6*np.maximum(0,1-np.linalg.norm(pick[:,s,None]-np.delete(pick,s,1),axis=2).min(1)/(55 if R else 46))
    for a,z,dis,j,*_ in diag:
        if dis:risk[a:z+1]+=1.3
    # One local uncertainty peak per third, with disjoint, dense views.
    T=len(d);peaks=[];windows=[]
    for a,z in zip(np.linspace(0,T,4,dtype=int)[:-1],np.linspace(0,T,4,dtype=int)[1:]):
        i=int(np.argmax(np.convolve(risk,np.ones(9),'same')[a+12:z-12])+a+12)
        peaks.append(i);windows.append(list(range(i-11,i+12,2)))
    # Appearance-only reconnection between separated anchors on the same unordered positions.
    marks=sorted({0,T-1,*[z for a,z,*_ in diag[::3]],*[i for a,z,dis,*_ in diag if dis for i in [a,z]]})
    ts=np.linspace(0,T-1,12,dtype=int).tolist()
    need=set(ts+sum(windows,[])+peaks)
    arc=ARCTracker(dict(use_cmc=not R,use_imm=True,use_byte=True,min_hits=1,track_high_thresh=.48,new_track_thresh=.48,track_low_thresh=.24,track_buffer=34,cmc=dict(downscale=1)))
    arcid=None;arcpts=[];emb={};images={}
    for i,im in enumerate(itertools.chain(init[off:],seq)):
        if i in need:images[i]=im
        if i in marks:emb[i]=feature(im,pick[i],R)
        boxes=[]
        for x,y,q in d[i]:
            if q<(.25 if R else .55):continue
            boxes.append([x-18,y-41,x+18,y+1,q,0] if R else [2*x-31,2*y-40,2*x+31,2*y+40,q,0])
        tr=arc.update(np.array(boxes,dtype=float).reshape(-1,6),im)
        ids={int(t[4]):np.array([(t[0]+t[2])/2,t[3]-1] if R else [(t[0]+t[2])/4,(t[1]+t[3])/4]) for t in tr}
        if arcid is None and ids and i<=10:
            j=min(ids,key=lambda j:np.linalg.norm(ids[j]-pick[i,s]))
            if np.linalg.norm(ids[j]-pick[i,s])<20:arcid=j
        arcpts.append(ids[arcid].tolist() if arcid in ids else None)
    assert len(arcpts)==T
    arc_end=None
    if arcpts[-1] is not None:
        dist=np.linalg.norm(pick[-1,order(pick[-1])]-arcpts[-1],axis=1)
        if dist.min()<23:arc_end=int(dist.argmin())
    links=[];cur=s;gated=s
    for a,z in zip(marks,marks[1:]):
        sim=emb[a]@emb[z].T
        scores=sim[np.arange(3),PERM].mean(1);pm=PERM[scores.argmax()];gap=float(np.diff(sorted(scores))[-1])
        cur=int(pm[cur]);admit=gap>.025 and any(dis and a<=u and v<=z for u,v,dis,*_ in diag)
        if admit:gated=int(pm[gated])
        links.append([a,z,pm.tolist(),round(gap,5),admit])
    end=lambda idx:int(order(pick[-1]).tolist().index(idx))
    stats=dict(forward=rank(f[0]),reverse=rank(b[0]),stitched=rank(pick),arc=arc_end,appearance=end(cur),gated=end(gated))
    for index in range(3):stats['seed'+str(index)]=end(index)
    def draw(im,pt,color=(43,235,255)):
        out=im.copy()
        if pt is not None:
            x,y=pt
            cv.circle(out,(round(x),round(y-19)) if R else (round(2*x),round(2*y)),26 if R else 43,color,2,cv.LINE_AA)
        return out
    def tile(i,p=None):return ('F'+str(i+off),draw(images[i],p))
    reveal=[0,5,10,14,17,21,24,27,32,37,43,54] if not R else [0,4,8,12,16,20,28,36,44,52,60,68]
    act={}
    def action(c,tiles,frames,desc,q):
        act[c]=dict(hash=save(tiles),frames=frames,summary=desc,quality=round(float(q),3))
    action('A',[('F'+str(i),init[i])for i in reveal],reveal,'Inspect the initial reveal and covering sequence.',seed['support']/seed['total'])
    for c,path,desc in [('B',f[0],'Forward motion estimate'),('C',b[0],'Independently reverse-tracked path aligned at the start')]:
        action(c,[tile(i,path[i,s]) for i in ts],[i+off for i in ts],desc+'. Rings are hypotheses and can drift.',1-(fh if c=='B' else bh)[0,:,s].mean())
    for c,w in zip('DEF',windows):
        action(c,[tile(i) for i in w],[i+off for i in w],'Dense inspection at a possible crossing or tracking gap.',min(1,.35+risk[w].mean()/3))
    recall=[0,*peaks,T-1]
    memo=save([tile(i,pick[i,s]) for i in recall]+[tile(i,(b if stats['forward']==stats['stitched'] else f)[0,i,s])for i in recall],5,195,130)
    edits=[x for x in diag if x[3] and x[2]]
    out=dict(seed=seed,offset=off,wide=wide,scores=stats,beam=[rank(p) for p in np.vstack([f,b])],segments=diag,edits=edits,links=links,arcCoverage=round(sum(a is not None for a in arcpts)/T,4),arc=arcpts,forward=f[0,:,s].round(1).tolist(),reverse=b[0,:,s].round(1).tolist(),stitched=pick.round(1).tolist(),actions=act,memo=memo,peaks=[i+off for i in peaks],risk=risk.round(2).tolist())
    dest.write_text(json.dumps(out));print(k,seed,stats,len(edits),flush=True)
if __name__=='__main__':
    for k in cases:run(k)
