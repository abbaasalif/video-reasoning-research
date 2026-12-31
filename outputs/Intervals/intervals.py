"""Evaluate intervals after freezing the predictions. All 128-slot spans are inclusive."""
from metrics import *
from dense import put
from engine import window
def read(n,k):return {t[k]:t for t in records(Path(n+'.jsonl'))}
def convert(s):
    a,b,quality=re.findall(r'\b(\d+)\s+(\d+)\s+(partial|clear|absent)\b',s.lower())[-1]
    a,b=int(a),int(b)
    if quality=='absent' or a==0 or b==0:return [],quality
    assert 1<=a<=b<=64
    return [2*a-2,2*b-1],quality
def iou(a,b):
    if not a or not b:return 0
    n=max(0,min(a[1],b[1])-max(a[0],b[0])+1)
    return n/(a[1]-a[0]+b[1]-b[0]+2-n)
def med(a,b):return [(i+j)//2 for i,j in zip(a,b)]
def fraction(ix,r,z):
    return mean([int(j<z[0] if r=='before' else j>z[1]) for j in ix])
def main():
    first,second=[read('annotations/'+tag,'id') for tag in ['claude','sonnet']]
    clocks=read('clocks','key')
    traj=read('trajectory','group')
    rows=[];both={};comparison=[]
    for r in records(Path('references.jsonl')):
        g,k=r['group'],r['key']
        z=traj[g];c=z['point'];span=z['span'];times=clocks[k]['seconds']
        def sec(a):return [times[i] for i in a]
        if r['start']:
            a=b=[0,0];q=t='boundary';u='defined start'
        else:
            a,q=convert(first[g]['output']);b,t=convert(second[g]['output'])
            u='both absent' if not a and not b else 'one absent' if not a or not b else 'agree' if iou(a,b)>=.5 else 'weak agreement'
        ref=med(a,b) if u in ('agree','defined start') else []
        if u=='agree':both[g]=ref
        row=dict(group=g,key=k,phrase=r['phrase'],a=a,b=b,quality_a=q,quality_b=t,a_seconds=sec(a),b_seconds=sec(b),status=u,overlap=round(iou(a,b),4),consensus=ref,consensus_seconds=sec(ref),point=c,span=span,span_seconds=sec(span))
        rows.append(row)
        for target,obs in [('46',a),('56',b),('agreed',ref)]:
            if not obs or r['start']:continue
            for name,pred in [('point',[c,c]),('fixed',[max(0,c-4),min(127,c+4)]),('adaptive',span)]:
                comparison.append(dict(group=g,key=k,annotator=target,method=name,tiou=round(iou(pred,obs),5),at50=int(iou(pred,obs)>=.5),center_inside=int(obs[0]<=c<=obs[1]),endpoint_error=(abs(obs[0]-pred[0])+abs(obs[1]-pred[1]))/2,seconds_error=round(sum(abs(p-j) for p,j in zip(sec(pred),sec(obs)))/2,4)))
    put('intervals.jsonl',rows);csvout('intervals',rows);csvout('localization',comparison)
    print(Counter(x['status'] for x in rows))
    result=[]
    for obs in ['46','56','agreed']:
        for name in ['point','fixed','adaptive']:
            p=[r for r in comparison if r['method']==name and r['annotator']==obs]
            result.append(dict(annotator=obs,method=name,n=len(p),**{k:round(mean(r[k] for r in p),4) for k in ('tiou','at50','center_inside','endpoint_error','seconds_error')}))
    csvout('localization_summary',result)
    evidence=[]
    for x in records(Path('selection.jsonl')):
        if x['group'] not in both:continue
        target=both[x['group']];r=x['relation']
        old=window(x['point'],r)
        old=[old[round(i*(len(old)-1)/15)] for i in range(16)]
        evidence.append(dict(id=x['id'],group=x['group'],relation=r,point=fraction(old,r,target),adaptive=fraction(x['views'],r,target)))
    csvout('side_purity',evidence)
    print('Requested side',len(evidence),[mean(r[k] for r in evidence) for k in ['point','adaptive']])
if __name__=='__main__':main()
