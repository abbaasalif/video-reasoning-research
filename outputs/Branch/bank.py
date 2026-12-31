"""Build all allowed selections before asking the readers. Final sheets are chronological."""
from history import *
from vision import cv,grid,jpeg
import hashlib,json,time,sys
from pathlib import Path
from review import read
root=Path('../../work/branch/index')
anchors=[4+16*i for i in range(8)]
uniform=list(range(4,128,8))
def load(p):return json.loads(Path(p).read_bytes())
def digest(b):return hashlib.sha256(b).hexdigest()
def guided(scores,bin_id):
    # Reassign three picks from the lowest scoring other bins. Keep all eight anchors.
    extra=[16*i+int(r.argmax())for i,r in enumerate(scores)]
    targets=[i for i in range(8)if i!=bin_id]
    omit=sorted(targets,key=lambda i:scores[i].max())[:3]
    idx=anchors+[u for i,u in enumerate(extra)if i not in omit]
    for _ in range(3):
        can=[16*bin_id+j for j in range(16) if 16*bin_id+j not in idx]
        u=max(can,key=lambda x:(min(2,min(abs(x-y)for y in idx)),scores[bin_id][x%16]))
        idx.append(u)
    return sorted(idx)
def reviewed(frame,ann):
    if ann is None:return uniform
    l,h=ann
    # Keep overview. Use four views at the proposed span and fill by farthest time.
    idx=anchors.copy()
    for target in np.linspace(l,h,4):
        idx.append(min((i for i in range(128)if i not in idx),key=lambda i:abs(frame[i]-target)))
    while len(idx)<16:idx.append(max(range(128),key=lambda i:min(abs(i-j)for j in idx)))
    return sorted(idx)
def span(v,a):
    if not isinstance(a,list):return None
    x=load('review/'+v+'.json')
    return [x['first'][a[0]-1],x['last'][a[1]-1]]
def build(v,nets,review,check):
    p=Path('videos',v+'.mp4')
    with np.load(root/(v+'.npz'))as z:s=json.loads(z['meta'].item());tok=compact(z['tokens'])
    frames=s['frame'];seconds=s['seconds']
    assert digest(p.read_bytes())==s['sha']
    c=cv.VideoCapture(str(p));tiles={}
    for i in range(s['n']):
        assert c.grab()
        if i in frames:
            ok,im=c.retrieve();assert ok
            h,w=im.shape[:2];k=min(1,470/max(h,w))
            tiles[frames.index(i)]=('F%d  %.2fs'%(i,seconds[frames.index(i)]),cv.resize(im,None,fx=k,fy=k,interpolation=cv.INTER_AREA))
    c.release();assert len(tiles)==128
    rows=[rank(tok[j:j+16],nets)for j in range(0,128,16)]
    tab={k:np.stack([r[k]for r in rows])for k in rows[0]}
    routes=dict(initial=anchors)
    for k,a in tab.items():routes[k]=sorted(anchors+[16*i+int(row.argmax())for i,row in enumerate(a)])
    assert routes['uniform']==uniform
    for i in range(8):routes['focus'+str(i+1)]=guided(tab['simulation'],i)
    s['judgments']={}
    for t in 'xy':
        a=span(v,review[v+t]);b=span(v,check[v+t])
        routes['review'+t]=reviewed(frames,a)
        s['judgments'][t]=dict(planner=review[v+t],evaluator=check[v+t],plan_span=a,eval_span=b)
    s['routes']={}
    for k,ids in routes.items():
        assert sorted(set(ids))==ids and set(anchors)<=set(ids) and len(ids)==(8 if k=='initial'else 16)
        hashes=[]
        for j in range(0,len(ids),8):
            b=jpeg(grid([tiles[t]for t in ids[j:j+8]],4,208,126));h=digest(b)
            dest=Path('cache',h+'.jpg')
            if not dest.is_file():dest.write_bytes(b)
            hashes.append(h)
        s['routes'][k]=dict(hashes=hashes,idx=ids,frames=[frames[i]for i in ids],seconds=[seconds[i]for i in ids])
    s['scores']={k:a.round(7).tolist()for k,a in tab.items()}
    Path('records',v+'.json').write_text(json.dumps(s))
    print(v,flush=True)
if __name__=='__main__':
    nets={a:getnet(a)for a in ('simulation','shuffle','legacy','real')}
    a=read('claude');b=read('gemini');assert len(a)==len(b)==96
    for p in sorted(Path('videos').glob('*.mp4')):
        if not Path('records',p.stem+'.json').exists():build(p.stem,nets,a,b)
