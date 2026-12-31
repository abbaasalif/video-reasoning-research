"""Exploratory breakdown. Family and media origin cannot be disentangled in this sample."""
from score import *
def main():
    tr=rows('trials')
    rng=np.random.default_rng(701)
    out=[]
    for media in ['self_recorded','synthetic']:
        group=sorted(set(v['family']for v in labels.values()if v['source'].split('/')[1]==media))
        ks=[k for f in group for k,l in labels.items()if l['family']==f]
        draws=(rng.integers(0,4,(20000,len(group),4))+4*np.arange(len(group))[None,:,None]).reshape(20000,-1)
        for name,ms in [('all',tags),('hosted',tags[:6]),('open',tags[6:])]:
            r=[x for x in tr if x['clip']in ks and x['model']in ms]
            y={a:sum(int(x['correct'])for x in r if x['method']==a)for a in arms}
            changes=np.array([[int(v['change_vs_raw'])for v in r if v['clip']==k and v['method']=='learned']for k in ks])
            low,high=np.percentile(changes.mean(1)[draws].mean(1)*100,[2.5,97.5])
            out.append(dict(media=media,group=name,n=changes.size,**y,gains=(changes>0).sum(),losses=(changes<0).sum(),delta_pp=round(100*changes.mean(),2),low=round(low,2),high=round(high,2)))
    dump('subgroups',out)
if __name__=='__main__':main()
