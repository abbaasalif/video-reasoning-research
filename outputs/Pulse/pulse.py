"""Question-blind six-arm selection. The burst policy retains six global anchors."""
from links import *
from chronicle import compress,distances,panels,digest
from weights import root
from pathlib import Path
import json

def bursts(x,ids,t,camera,idx,w,anchors):
    # Look for rapid local residual motion after robust camera compensation.
    gray=np.array([cv.cvtColor(im,cv.COLOR_BGR2GRAY)for im in x])
    speed=[0.]
    for i in range(1,len(x)):
        old=cv.warpAffine(gray[i-1],camera[i],(192,128),borderMode=cv.BORDER_REPLICATE)
        delta=cv.resize(cv.absdiff(old,gray[i]),(24,16),interpolation=cv.INTER_AREA).ravel()
        speed.append(float(np.partition(delta,-14)[-14:].mean())/np.clip(t[i]-t[i-1],.055,.25))
    a=norm(np.log1p(speed))
    peak=.47*a+.21*norm(np.abs(np.diff(a,prepend=0)))+.32*np.interp(t,t[idx],w)
    chosen=set(int(j)for j in anchors);events=[]
    # Six stored frames for two short bursts. Prefer non-overlapping neighborhoods.
    for _ in range(2):
        gap=np.min(np.abs(t[:,None]-t[list(chosen)]),axis=1)
        score=peak*(.28+.72*np.minimum(1,gap/(t[-1]/17)))
        score[gap<min(.36,t[-1]/30)]=-1
        j=int(score.argmax())
        if score[j]<0:j=int(gap.argmax())
        span=.10+.19*(1-a[j])
        ix=[]
        for target in (t[j],t[j]-span,t[j]+span):
            h=next(int(p)for p in np.argsort(abs(t-target))if int(p)not in chosen and int(p)not in ix and 0<p<len(t)-1)
            ix.append(h)
        chosen.update(ix)
        events.append(dict(center=int(ids[j]),frames=sorted(int(ids[k])for k in ix),target_seconds=round(float(span),4),score=round(float(score[j]),5)))
    return sorted(int(ids[i])for i in chosen),events,peak
def select(x,t,idx,toks,meta):
    rec=meta['record'];picks=meta['picks'];ids=np.array(rec['frame']);base=ids[idx]
    step=stream(x[idx],toks,meta['det']);dist=distances(x[idx])
    for mode in ['motion','dino']:
        tr=link(step,base,t[idx],mode)
        rec['modes'][mode]=tr
        w=np.array(tr['weights'])
        picks[mode]=base[compress(dist,12,np.exp(3*(w-.5)))].tolist()
    anchor=idx[compress(dist,6,np.exp(3*(w-.5)))]
    picks['burst'],rec['bursts'],peak=bursts(x,ids,t,np.array(rec['camera'],'f'),idx,w,anchor)
    rec['anchors']=ids[anchor].tolist();rec['peaks']=peak.round(6).tolist()
    assert all(len(set(v))==12 and v==sorted(v) and v[0]==0 and v[-1]==ids[-1]for v in picks.values())
    return dict(meta['info'],picks=picks),rec
def build(path,folder,*unused):
    z=root/'features'/(path.stem+'.npz')
    with np.load(z)as data:
        assert data['key'].item()==digest('inputs.json')
        meta=json.loads(data['meta'].item())
        assert digest(path)==meta['info']['sha']==meta['record']['source_hash']
        b,r=select(data['x'],data['t'],data['idx'],data['tokens'].astype('f'),meta)
    return save(path,folder,b,r)
def save(p,out,b,r):
    folder=Path(out);f=folder/'records'/(p.stem+'.json');f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(json.dumps(r,separators=(',',':')));b['record']=digest(f)
    panels(p,b,folder/'cache');return b
def new(path,folder):
    from chronicle import index,decode_video,loadnet,Affinity
    from encoder import Encoder
    b,r=index(path,loadnet('learned.pt'),Affinity())
    x,ids,t,base,n,fps,mode=decode_video(path);idx=np.searchsorted(ids,base)
    toks,det=Encoder(objects=True)(x[idx]);r['modes']={'previous':r['modes']['persistent']}
    meta=dict(record=r,det=det,picks=dict(uniform=b['picks']['uniform'],raw=b['picks']['raw'],previous=b['picks']['persistent']),info={k:b[k]for k in ('n','fps','duration','file','sha','timing')})
    b,r=select(x,t,idx,toks.astype('e').astype('f'),meta)
    return save(path,folder,b,r)
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('clip',type=Path);a.add_argument('--out',type=Path,default=Path('review'))
    args=a.parse_args();b=new(args.clip,args.out)
    (args.out/'index.json').write_text(json.dumps(b));print(b['picks'])


