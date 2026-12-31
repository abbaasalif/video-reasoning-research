"""Independent center and reappearance diagnostics, using simulator poses for evaluation only."""
from learner import *
from collections import defaultdict
import csv
def dump(path,allrows):
    with open(path+'.csv','w',newline='')as f:
        writer=csv.DictWriter(f,list(allrows[0]));writer.writeheader();writer.writerows(allrows)
def project(scene):
    eye=np.array(scene['eye'])
    fwd=np.array([0,0,.19])-eye;fwd/=np.linalg.norm(fwd)
    rt=np.cross(fwd,[0,0,1.]);rt/=np.linalg.norm(rt)
    up=np.cross(rt,fwd);poses=np.array(scene['frames'])[:,:,:3]
    v=poses[:,:4]-eye;f=W/2/np.tan(np.deg2rad(22))
    pix=np.stack([W/2+f*(v@rt)/(v@fwd),H/2-f*(v@up)/(v@fwd)],axis=-1)
    visible=np.ones(pix.shape[:2],bool);hidden=~visible
    if len(scene['objects'])==5:
        # Intersect rays to object centers with the front plane of the sliding box.
        s=poses[:,4:5];half=np.array(scene['objects'][4]['size'])
        u=(s[:,:,1]-half[1]-eye[1])/v[:,:,1]
        delta=np.abs(eye+u[:,:,None]*v-s)
        hidden=(delta[:,:,0]<half[0])&(delta[:,:,2]<half[2])&(u<1)&(u>0)
        # Buffer visible examples to reduce contamination from the screen edge.
        visible=(delta[:,:,0]>half[0]+.044)|(delta[:,:,2]>half[2]+.044)
    visible&=((pix>7)&(pix<np.array([W,H])-7)).all(-1)
    return pix,visible,hidden
@torch.inference_mode()
def evaluation(challenge=False):
    src='challenge' if challenge else 'test'
    prefix='matched_' if challenge else ''
    nets={a:loadnet(a+'.pt') for a in ['initial','learned']}
    matches=[];motion=[];alignment=[]
    for f in sorted(Path(src).glob('*.mp4')):
        k=f.stem
        scene=json.loads(Path('scenes',src,k+'.json').read_text())
        pix,show,occ=project(scene)
        x=decode(f)[0]
        d=np.array([describe(frame,p)for frame,p in zip(x,pix)])
        em={a:F.normalize(net.visual(torch.from_numpy(d)),dim=-1).numpy()for a,net in nets.items()}
        for j in range(4):
            # One query per contiguous center occlusion, with at least two visible candidates.
            for t in np.flatnonzero(occ[1:,j]&~occ[:-1,j])+1:
                ix=np.flatnonzero(show[:t,j]);after=np.flatnonzero(show[t:,j])+t
                if not len(ix) or not len(after):continue
                u=ix[-1];v=after[0];c=np.flatnonzero(show[v])
                if len(c)<2:continue
                r=dict(clip=k,body=j,before=u,after=v,gap=v-u,covered=int(occ[u:v,j].sum()),candidates=len(c),chance=1/len(c))
                r['pixel']=int(c[np.linalg.norm(d[v,c]-d[u,j],axis=1).argmin()]==j)
                r['nearest']=int(c[np.linalg.norm(pix[v,c]-pix[u,j],axis=1).argmin()]==j)
                for name,h in em.items():r[name]=int(c[np.argmax(h[v,c]@h[u,j])]==j)
                matches.append(r)
        for t in range(3,len(x)-6):
            past=pix[t-3:t+1]
            h=np.column_stack([d[t],*(np.diff(past,axis=0)[::-1]/16).clip(-4,4),d[t-2].reshape(4,9,3).mean(1)]).astype('f')
            pred={a:net.next(net.context(torch.from_numpy(h))).numpy()*16 for a,net in nets.items()}
            for j in np.flatnonzero(show[t-3:t+1].all(0)):
                for lag in [3,6]:
                    target=pix[t+lag,j]-pix[t,j]
                    row=dict(clip=k,body=j,start=t,lag=lag,hidden=int(occ[t+lag,j]),stationary=np.linalg.norm(target),velocity=np.linalg.norm(target-(pix[t,j]-pix[t-3,j])*lag/3))
                    for a,v in pred.items():row[a]=np.linalg.norm(target-(v[j,0:2]if lag==6 else v[j,2:]))
                    motion.append(row)
        if k in ('spring0','shutter0'):
            import os
            for t in [5,24,54]:
                image=x[t].copy()
                for j,(u,v)in enumerate(pix[t]):
                    cv.circle(image,(round(u),round(v)),4,(0,255,0)if show[t,j]else(0,0,255),1)
                alignment.append(cv.resize(image,(288,192)))
    cv.imwrite(prefix+'projection.jpg',np.vstack([np.hstack(alignment[i:i+3]) for i in range(0,len(alignment),3)]))
    dump(prefix+'reappearance',matches);dump(prefix+'motion',motion)
    summary=[]
    for lag in [3,6]:
        for where in ['all','hidden','clear']:
            sub=[r for r in motion if r['lag']==lag and (where=='all'or (r['hidden']==1)==(where=='hidden'))]
            summary.append(dict(lag=lag,condition=where,n=len(sub),**{a:round(float(np.mean([r[a]for r in sub])),4)for a in ['stationary','velocity','initial','learned']}))
    dump(prefix+'motion_summary',summary)
    print('Queries',len(matches),{a:round(float(np.mean([r[a]for r in matches])),4)for a in ['chance','nearest','pixel','initial','learned']})
if __name__=='__main__':
    evaluation()
    if Path('challenge').exists():evaluation(True)

