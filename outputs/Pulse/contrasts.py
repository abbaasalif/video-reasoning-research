"""Paired study statistics and a control for identical model inputs."""
from score import *
def calculate():
    trials=rows('trials')
    full={(x['model'],x['clip'],x['method']):x for x in trials}
    assert len(full)==3456
    out=[];control=[];rng=np.random.default_rng(701)
    for family in ['all']+families:
        fs=families if family=='all' else [family]
        files=[k for f in fs for k,v in labels.items()if v['family']==f]
        draws=(rng.integers(0,6,(20000,len(fs),6))+6*np.arange(len(fs))[None,:,None]).reshape(20000,-1)
        for group,ms in [('all',tags),('hosted',tags[:6]),('open',tags[6:])]+[(m,[m])for m in tags]:
            for a,b in [('motion','previous'),('dino','motion'),('dino','previous'),('burst','dino'),('burst','previous'),('burst','uniform'),('burst','raw')]:
                c=np.array([[int(full[t,k,a]['correct'])-int(full[t,k,b]['correct'])for t in ms]for k in files])
                lo,hi=np.percentile(c.mean(1)[draws].mean(1)*100,[2.5,97.5])
                out.append(dict(family=family,group=group,method=a,baseline=b,n=c.size,gained=int((c==1).sum()),lost=int((c==-1).sum()),delta=round(c.mean()*100,2),low=round(lo,2),high=round(hi,2)))
                if family!='all':continue
                for same in [True,False]:
                    keys=[k for k in files if (bank[k]['panels'][a]==bank[k]['panels'][b])==same]
                    if not keys:continue
                    diff=[(full[t,k,a],full[t,k,b]) for t in ms for k in keys]
                    control.append(dict(group=group,method=a,baseline=b,identical_sheet=int(same),videos=len(keys),n=len(diff),changed=sum(x['prediction']!=y['prediction']for x,y in diff),gained=sum(int(x['correct'])>int(y['correct'])for x,y in diff),lost=sum(int(x['correct'])<int(y['correct'])for x,y in diff),overlap=round(np.mean([len(set(bank[k]['picks'][a])&set(bank[k]['picks'][b]))for k in keys]),3)))
    dump('contrasts',out);dump('repeatability',control)
    # Model-clip rows can be matched directly to a failure and its controls.
    timing=[];diagnostics=[]
    for k,rec in bank.items():
        r=load('records/'+k+'.json');picks=rec['picks']
        times=dict(zip(r['frame'],r['seconds']))
        for a,v in picks.items():
            steps=np.diff([times.get(i,i/rec['fps'])for i in v])
            hits=[int(e[a])for e in rows('actions')if e['clip']==k]
            timing.append(dict(clip=k,arm=a,maxgap=round(steps.max(),3),median=round(np.median(steps),3),close=int((steps<.35).sum()),events=len(hits),hit=sum(x>=1 for x in hits),multiple=sum(x>=2 for x in hits)))
        for j,x in enumerate(r['bursts']):
            diagnostics.append(dict(clip=k,burst=j+1,center=x['center'],frames=' '.join(map(str,x['frames'])),first=times[x['frames'][0]],last=times[x['frames'][-1]],span=round(times[x['frames'][-1]]-times[x['frames'][0]],4)))
    dump('timing',timing);dump('bursts',diagnostics)
if __name__=='__main__':calculate()
