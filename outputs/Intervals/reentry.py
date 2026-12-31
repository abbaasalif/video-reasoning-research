"""Independent assessment of claimed re-entries. Candidate boxes are hidden from both annotators."""
from real import *
def prepare():
    tracks=index('tracks','group')
    jobs=[];pred=[]
    for q in records(Path('trajectory.jsonl')):
        c=q['point']
        a=inputs(q['key'])
        for name,seq in q['tracks'].items():
            for item in seq:
                if item['state']!='reentry':continue
                seed=next(x['box'] for x in seq if x['state']=='seed')
                start=a[c].copy()
                x,y,w,h=seed
                cv.rectangle(start,(x,y),(x+w-1,y+h-1),(0,225,255),2)
                b=[encode(cv.resize(f,(640,360),interpolation=cv.INTER_CUBIC)) for f in (start,a[item['i']])]
                for img in b:Path('annotation_media',sha(img)+'.jpg').write_bytes(img)
                uid='check%03d'%len(jobs)
                desc=tracks[q['group']][name]
                msg=f'The first still has a yellow box around a candidate {name}: {desc}. In the second still, find the SAME target. A similar background or a different person does not qualify. If absent or identity uncertain return exactly 0 0 0 0. Otherwise return the tight bounding rectangle of the visible target in the SECOND still. Give left top right bottom as four integers each scaled 0 through 1000 relative to full image width and height. Output only four integers separated by spaces.'
                jobs.append(dict(id=uid,key=q['key'],arm='box_audit',hashes=[sha(z) for z in b],prompt=msg))
                pred.append(dict(id=uid,key=q['key'],group=q['group'],kind=name,seed=c,frame=item['i'],predicted=item['box'],score=item['score']))
    put('audit_jobs.jsonl',jobs);put('reentries.jsonl',pred)
    print('Re-entries',len(jobs))
def iou(a,b):
    def area(z):return (z[2]-z[0])*(z[3]-z[1])
    i=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return round(i/(area(a)+area(b)-i),4)
def bbox(s):
    s=s.strip().splitlines()[-1] if s.strip() else ''
    m=re.fullmatch(r'[\s\[\]*,0-9]+',s)
    if not m:return None
    z=list(map(int,re.findall('[0-9]+',s)))
    if z==[0]*4:return []
    if len(z)!=4 or not(0<=z[0]<z[2]<=1000 and 0<=z[1]<z[3]<=1000):return None
    return z
def score():
    from metrics import csvout
    a,b=[index('annotations/box_'+k,'id') for k in ['claude','sonnet']]
    out=[]
    for x in records(Path('reentries.jsonl')):
        u=x['id']
        f,g=[bbox(v[u]['output']) for v in (a,b)]
        l,t,w,h=x['predicted'];z=[l/.32,t/.18,(l+w)/.32,(t+h)/.18]
        ab=iou(f,g) if f and g else 0
        az=iou(f,z) if f else 0;bz=iou(g,z) if g else 0
        status=('invalid' if f==None or g==None else 'both unavailable' if not f and not g else 'disagree' if ab<.5 else 'supported' if min(az,bz)>=.5 else 'box mismatch')
        out.append(dict(**x,claude=f,sonnet=g,agreement=ab,iou46=az,iou56=bz,status=status))
    csvout('reentry_audit',out)
    from collections import Counter
    print(Counter(x['status'] for x in out))
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    elif sys.argv[1]=='score':score()
    else:
        from hosted import execute
        tag=sys.argv[1];out=Path('annotations','box_'+tag+'.jsonl')
        done={r['id'] for r in records(out)}
        execute(tag,out,[(r,[Path('annotation_media',h+'.jpg').read_bytes() for h in r['hashes']]) for r in records(Path('audit_jobs.jsonl')) if r['id'] not in done])

