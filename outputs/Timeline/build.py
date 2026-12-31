"""Freeze a matched experiment. No inference outputs are read by the synthetic builder."""
from trial import *
import numpy as np,cv2 as cv,sqlite3,csv,collections
from generate import make,avi,digest
colors=dict(R='red',G='green',B='blue',Y='yellow')
def write(p,data):
    Path(p+'.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in data),encoding='ascii')
def decode(path):
    # Independent of the renderer. Infer contacts via hue and line geometry.
    frames=[];events=[];flashes=[]
    cap=cv.VideoCapture(str(path))
    for t in range(20):
        ok,f=cap.read()
        assert ok
        frames.append(f)
        h,s,v=cv.split(cv.cvtColor(f,cv.COLOR_BGR2HSV))
        if np.count_nonzero(v[1:20,4:23]>252)>220:flashes.append(t)
        line=np.where((s<10)&(v>160)&(v<220))[1]
        x=int(np.median(line))
        for c,test in zip('RGBY',[(h<10)|(h>170),(h>40)&(h<90),(h>100)&(h<140),(h>15)&(h<38)]):
            mask=((s>145)&(v>190)&test).astype('uint8')
            assert mask.sum()>270
            l,y,w,d=cv.boundingRect(mask)
            if abs(l+(w-1)/2-x)<1:events.append((t,c))
    assert not cap.read()[0]
    cap.release()
    return np.stack(frames),events,flashes
def episodes():
    dest=Path('clips');dest.mkdir(exist_ok=True)
    prior=records(Path('prior.jsonl'))
    r=random.Random(729917)
    for i in range(32):
        if i>=12:
            x,e,a=make(r,*r.sample(list(colors),2),i)
        for rev in (False,True):
            k='S%02d%s'%(i+1,'R' if rev else 'F')
            path=dest/(k+'.avi')
            if i<12:
                row,=[q for q in prior if q['scene']==i+1 and q['reverse']==rev]
                ref=list(map(tuple,row['events']));mid=row['anchor'];sha=row['clean'];source=row['id']
                if not path.exists():path.write_bytes(Path('../Order/Challenge/clips',source+'_clean.avi').read_bytes())
            else:
                frames=x[::-1].copy() if rev else x
                ref=[(19-t,c) for t,c in reversed(e)] if rev else e
                mid=19-a if rev else a
                sha=digest(frames);source='new'
                if not path.exists():avi(path,frames)
            f,ev,fl=decode(path)
            assert digest(f)==sha and ev==ref and fl==[2,mid,17] and len(ev)==10,(k,digest(f)==sha,ev,ref,fl,mid)
            # 5 columns, original lossless frames, separate label strip
            grid=np.full((4*168,5*164,3),10,np.uint8)
            for t,frame in enumerate(f):
                u=t%5*164;v=t//5*168
                grid[v+21:v+165,u+2:u+162]=frame
                cv.putText(grid,'%02d'%t,(u+6,v+16),cv.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1,cv.LINE_AA)
            img=cv.imencode('.jpg',grid,[cv.IMWRITE_JPEG_QUALITY,98])[1].tobytes()
            h=hashlib.sha256(img).hexdigest()
            Path('cache',h+'.jpg').write_bytes(img)
            yield dict(key=k,scene=i+1,reverse=rev,source=source,events=ev,flashes=fl,sha256=sha,sheet=h)
def oracle(ev,fl,kind,n,side,ref):
    left,mid,right=fl
    if kind=='before':return [x for x in ev if x[0]<mid][-n]
    if kind=='after':return [x for x in ev if x[0]>mid][n-1]
    if kind=='between':
        lo,hi=fl[side:side+2]
        return [x for x in ev if lo<x[0]<hi][n-1]
    count=0
    for t,c in ev:
        if count==n:return t,c
        count+=int(c==ref)
    raise ValueError
def sql(ev,fl,kind,n,side,ref):
    db=sqlite3.connect(':memory:')
    db.execute('create table crossing(t integer primary key, color text)')
    db.execute('create table flash(t integer primary key)')
    db.executemany('insert into crossing values(?,?)',ev)
    db.executemany('insert into flash values(?)',[(v,) for v in fl])
    mid='(select t from flash order by t limit 1 offset 1)'
    where=dict(before='t<'+mid,after='t>'+mid,between=f'(select count(*) from flash where flash.t<crossing.t)={1+side} and t not in (select t from flash)',repeat=f"t>(select t from crossing where color='{ref}' order by t limit 1 offset {n-1})")[kind]
    out=db.execute('select * from crossing where '+where+' order by t '+('desc' if kind=='before' else 'asc')+' limit 1 offset '+str(0 if kind=='repeat' else n-1)).fetchone()
    db.close()
    return out
def synthetic():
    ep=list(episodes());write('timeline',ep)
    tasks=[];jobs=[];r=random.Random(3900)
    ords=['','first','second','third','fourth']
    for item in ep:
        k=item['key'];ev=item['events'];fl=item['flashes'];j=item['scene']-1
        lines=[f'{t:02d} | '+('flash' if c=='*' else colors[c]+' crossing') for t,c in sorted(ev+[(t,'*') for t in fl])]
        mixed=lines.copy();r.shuffle(mixed)
        for ix,kind in enumerate(['before','after','between','repeat']):
            ref='';side=0;n=1+j%4
            if kind in ('before','after'):
                q=f'Which color made the {ords[n]} crossing strictly {kind} the middle flash? Count from that flash outward.'
            if kind=='between':
                side=(j//2)%2;n=1+j%2
                q=f'Which color made the {ords[n]} crossing strictly between the '+('middle and last' if side else 'first and middle')+' flashes? Count forward from the earlier flash.'
            if kind=='repeat':
                opts=[(c,m) for c in colors for m in [2,3] if sum(a==c for t,a in ev[:-1])>=m]
                ref,n=r.choice(opts)
                q=f'Which color made the very next crossing strictly after the {ords[n]} {colors[ref]} crossing? Count occurrences of {colors[ref]} from the start.'
            t,c=oracle(ev,fl,kind,n,side,ref)
            assert (t,c)==sql(ev,fl,kind,n,side,ref)
            choices=r.sample(list(colors),4)
            text=q+'\n'+'   '.join(x+'. '+colors[y] for x,y in zip('ABCD',choices))+'\nReply with only one option letter.'
            uid=k+'-'+kind
            tasks.append(dict(id=uid,key=k,scene=f'S{j+1:02d}',source='controlled',reverse=item['reverse'],kind=kind,n=n,side=side,ref=ref,time=t,color=c,target='ABCD'[choices.index(c)],choices=''.join(choices),question=q))
            common='There are 10 crossings and 3 flashes. A flash and a crossing can share a time. Strictly excludes the boundary time(s).\n'
            for arm in ['image','ordered','shuffled']:
                if arm=='image':
                    desc='All 20 frames are in row order from left to right, numbered 00 to 19. A crossing occurs exactly when a disk center is on the moving gray vertical line. A white square at upper left is a flash.'
                else:
                    desc='Complete event log. Time is the frame number, from 00 to 19. Use timestamps for order. Rows are '+('chronological.' if arm=='ordered' else 'shuffled.')+'\ntime | event\n'+'\n'.join(lines if arm=='ordered' else mixed)
                jobs.append(dict(id=uid,key=k,arm=arm,prompt=common+desc+'\n'+text,hashes=[item['sheet']] if arm=='image' else []))
    print(len(jobs),collections.Counter(t['target'] for t in tasks))
    return tasks,jobs
if __name__=='__main__':
    labels,requests=synthetic()
    random.Random(488).shuffle(requests)
    write('labels',labels);write('requests',requests)


