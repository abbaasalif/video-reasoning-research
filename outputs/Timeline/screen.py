from build import *
from verify_views import rows
def rating(out):
    p=re.findall(r'(\d+)\D{1,5}(\d+)\W{1,6}(clear|partial|absent)',out.lower())
    if not p:return (0,0,'?')
    a,b,c=p[-1]
    return (int(a),int(b),c)
def screen():
    a,b=[{r['id']:rating(r['output']) for r in records(Path('checks',tag+'.jsonl'))} for tag in ('claude','sonnet')]
    audit=[]
    for row in rows():
        k=row['key'];prev=0;reason=set();events=[]
        for role in ('earlier','pivot','later'):
            l,r,c=a[k+'-'+role];u,v,d=b[k+'-'+role]
            if not (1<=l<=r<=32 and 1<=u<=v<=32 and 'clear' in [c,d] and {c,d}<={'clear','partial'}):reason.add('unclear')
            if max(l,u)>min(r,v):reason.add('disjoint')
            if min(l,u)<=prev:reason.add('order')
            prev=max(r,v)
            events.append(dict(view=(max(l,u)+min(r,v))//2,description=row[role],a=[l,r,c],b=[u,v,d]))
        audit.append(dict(key=k,exclude=','.join(sorted(reason)),events=events))
    return audit
if __name__=='__main__':
    z=screen();write('screen',z)
    for t in z:
        if not t['exclude']:print(t['key'],[(v['view'],v['a'][-1],v['b'][-1]) for v in t['events']])
    print(collections.Counter(t['exclude'] for t in z))
