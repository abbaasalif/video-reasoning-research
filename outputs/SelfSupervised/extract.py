"""Unlabeled visual track and line-crossing memory. Depends only on images and model weights."""
from learn import read,background,pseudo,digest,Student,cv,torch,np,Path,argparse,json,SEED
from scipy.optimize import linear_sum_assignment
import math
def landmarks(bg):
    # Find persistent pale bands on a static scene, without a camera matrix or supplied coordinates.
    h,w=bg.shape[:2]
    white=bg.astype('float32').min(2)
    bright=white>max(135,np.percentile(white,92))
    lo,hi=int(.09*h),int(.89*h)
    yy,xx=np.where(bright[lo:hi]);yy+=lo
    if not len(xx):return []
    peaks=[]
    for m in np.arange(-.20,.201,.005):
        col=np.clip(np.rint(xx-m*(yy-h/2)).astype(int),0,w-1)
        hist=np.bincount(col,minlength=w)
        density=np.convolve(hist,np.ones(3)/3,'same')/(hi-lo)
        peaks.extend((density[i],float(m),int(i))for i in np.flatnonzero(density>.27))
    lines=[]
    for density,m,mid in sorted(peaks,reverse=True):
        if any(abs(mid-(a*h/2+b))<.06*w for a,b,_ in lines):continue
        good=abs(xx-mid-m*(yy-h/2))<.029*w
        if len(np.unique(yy[good]))<.58*(hi-lo):continue
        centers=[(y,float(np.median(xx[good&(yy==y)])))for y in np.unique(yy[good])]
        y,x=np.array(centers).T
        a,b=np.polyfit(y,x,1)
        if np.std(x-a*y-b)>w*.012:continue
        lines.append([round(float(a),7),round(float(b),4),round(float(density),3)])
    return sorted(lines,key=lambda l:l[0]*h/2+l[1])
def candidates(mask,im):
    d=cv.distanceTransform(mask,cv.DIST_L2,5)
    score=cv.GaussianBlur(d,(3,3),.8)
    maxima=(score>=cv.dilate(score,np.ones((7,7),'uint8'))-1e-5)&(score>=2.4)
    ys,xs=np.nonzero(maxima)
    out=[]
    for u,v in sorted(zip(xs,ys),key=lambda a:-score[a[1],a[0]]):
        radius=float(d[v,u])
        if any(np.hypot(x-u,y-v)<max(rad,radius)*1.18 for x,y,rad,_ in out):continue
        # Local subpixel refinement by a weighted distance-transform centroid.
        x0=max(0,u-3);y0=max(0,v-3);wt=score[y0:v+4,x0:u+4].astype(float)**3
        y,x=np.indices(wt.shape)
        cx=x0+(x*wt).sum()/wt.sum();cy=y0+(y*wt).sum()/wt.sum()
        span=max(1,int(radius*.48))
        pix=im[max(0,v-span):v+span+1,max(0,u-span):u+span+1]
        out.append((float(cx),float(cy),radius,np.median(pix.reshape(-1,3),0)[::-1]))
    return out
def associate(dets,appearance=True):
    # Online Hungarian association, with a short track lifetime to bridge brief misses.
    tracks=[];active=[]
    for i,obs in enumerate(dets):
        active=[j for j in active if i-tracks[j]['p'][-1][0]<=6]
        cost=np.full((len(active),len(obs)),1e4)
        for u,j in enumerate(active):
            z=tracks[j];t,x,y,r=z['p'][-1];gap=i-t
            for v,(a,b,s,rgb)in enumerate(obs):
                delta=np.array([a-x,b-y]);dist=np.linalg.norm(delta-z['vel']*gap)
                hue=np.linalg.norm(z['rgb']-rgb)/255 if appearance else 0
                if np.linalg.norm(delta)>max(7.,r*2.7)*gap or hue>.58:continue
                cost[u,v]=dist/(r*(1+.5*gap))+hue*4+.42*abs(math.log(s/r))
        used=set()
        for u,v in zip(*linear_sum_assignment(cost)):
            if cost[u,v]>3.7:continue
            used.add(v)
            z=tracks[active[u]];t,x,y,r=z['p'][-1];a,b,s,rgb=obs[v]
            z['vel']=.42*z['vel']+.58*np.array([a-x,b-y])/(i-t)
            z['rgb']=.91*z['rgb']+.09*rgb
            z['p'].append([i,a,b,s]);z['samples'].append(rgb)
        for v,(a,b,s,rgb)in enumerate(obs):
            if v in used:continue
            active.append(len(tracks))
            tracks.append(dict(p=[[i,a,b,s]],rgb=rgb,vel=np.zeros(2),samples=[rgb]))
    return tracks
def collect(dets,lines,fps,appearance=True):
    series=[];events=[]
    for z in associate(dets,appearance):
        q=np.array(z['p'])
        if len(q)<max(5,len(dets)*.075)or np.linalg.norm(np.ptp(q[:,1:3],0))<np.median(q[:,3])*1.25:continue
        track=len(series);rgb=np.median(z['samples'],0).round(1).tolist()
        series.append(dict(track=track,rgb=rgb,observations=q.round(3).tolist()))
        for j,(a,b,_) in enumerate(lines):
            offset=q[:,1]-a*q[:,2]-b
            for i in np.flatnonzero((offset[:-1]*offset[1:]<=0)&(offset[:-1]!=offset[1:])):
                t0,t1=q[i:i+2,0];fraction=float(-offset[i]/(offset[i+1]-offset[i]))
                events.append(dict(track=track,line=j,direction='right' if offset[i]<offset[i+1] else 'left',time=round(float(t0+fraction*(t1-t0))/fps,6),frames=[int(t0),int(t1)],gap=int(t1-t0)-1))
    return dict(lines=lines,tracks=series,events=sorted(events,key=lambda e:e['time']))
def predict(net,frames):
    for pos in range(0,len(frames),8):
        x=torch.from_numpy(frames[pos:pos+8]).permute(0,3,1,2).float()/127.5-1
        masks=(net(x)[:,0]>0).numpy().astype('uint8')
        yield from masks
def loadnet(weights):
    torch.manual_seed(SEED)
    net=Student().eval()
    if weights:net.load_state_dict(torch.load(weights,map_location='cpu',weights_only=True))
    return net.to(memory_format=torch.channels_last)
@torch.inference_mode()
def extract(path,student,ablations=False):
    x,fps=read(path);bg=background(x);lines=landmarks(bg)
    pred=[candidates(m,f) for m,f in zip(predict(student,x),x)]
    output=dict(digest=digest(path),fps=fps,n=len(x),shape=list(x.shape[1:3]),student=collect(pred,lines,fps))
    if ablations:
        output['motion']=collect([candidates(pseudo(f,bg),f)for f in x],lines,fps)
        output['kinematic']=collect(pred,lines,fps,False)
    return output
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source');p.add_argument('--weights',default='frozen/weights.pt');p.add_argument('--out',default='memory');p.add_argument('--ablations',action='store_true')
    a=p.parse_args();src=Path(a.source);folder=Path(a.out);folder.mkdir(exist_ok=True,parents=True)
    net=loadnet(a.weights)
    for f in ([src]if src.is_file()else sorted(src.glob('*.mp4'))):
        if f.name.endswith('.tmp.mp4'):continue
        out=extract(f,net,a.ablations)
        (folder/(f.stem+'.json')).write_text(json.dumps(out))
        print(f.name,'lines',len(out['student']['lines']),'tracks',len(out['student']['tracks']),'events',len(out['student']['events']),flush=True)

