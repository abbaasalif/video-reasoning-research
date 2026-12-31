"""Evaluator only. All inputs are closed before any clip or source is joined with a question."""
from score import *
def family(k):return labels[k]['family'] if k in labels else k.rstrip('0123456789')
def run():
    sources=[];omit=[];quality=[];metrics=[]
    for k,b in bank.items():
        f=family(k);domain='VSTAT' if k in labels else 'simulation'
        if k in labels:
            l=labels[k]
            assert l['answer'] in 'ABCD'
            if l['numeric']:assert str(l['original'])==l['choices']['ABCD'.index(l['answer'])]
            sources.append(dict(id=k,file=b['file'],source='https://huggingface.co/datasets/nyu-visionx/vstat/resolve/main/'+l['source'],sha256=b['sha'],credit='VSTAT / Sihyun Yu et al.',license='https://creativecommons.org/licenses/by/4.0/',changes='Renamed, indexed, resized, tiled and timestamped.'+(' Added numeric options.' if l['numeric']else'')))
        for a,v in b['picks'].items():
            quality.append(dict(clip=k,family=f,method=a,max_gap=round(max(np.diff(v))/b['fps'],3),overlap_raw=len(set(v)&set(b['picks']['raw'])),overlap_uniform=len(set(v)&set(b['picks']['uniform']))))
        tr=b['trace']
        for task,v in tr['omit'].items():
            omit.append(dict(clip=k,domain=domain,family=f,task=task,changed=12-len(set(v)&set(b['picks']['learned'])),selected=' '.join(map(str,v))))
        for model,z in tr['metrics'].items():
            for task,(total,count)in z.items():
                metrics.append(dict(clip=k,domain=domain,family=f,model=model,task=task,total=total,count=count,mean=total/max(count,1)))
    dump('sources',sources);dump('omissions',omit);dump('metrics',metrics);dump('quality',quality)
    stats=[]
    for name in ['simulation','VSTAT','spring','shutter']+families:
        for task in ['permanence','identity','temporal','physics','memory','match']:
            def avg(m):
                sub=[x for x in metrics if x['task']==task and x['model']==m and name in [x['family'],x['domain']] and x['count']]
                return np.mean([x['mean']for x in sub])
            initial,final=avg('initial'),avg('learned')
            stats.append(dict(group=name,task=task,initial=round(initial,6),learned=round(final,6)))
    dump('objectives',stats)
if __name__=='__main__':run()
