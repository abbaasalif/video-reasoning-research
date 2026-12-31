"""Follow-up motivated by fourth-before errors. New verified schedules, no reused frames."""
from build import *
def prepare():
    r=random.Random(221917)
    seen={x['sha256'] for x in records(Path('timeline.jsonl'))}
    ep=[];jobs=[];labels=[]
    for i in range(64):
        k='D%02d'%(i+1);path=Path('clips',k+'.avi')
        x,events,anchor=make(r,*r.sample(list(colors),2),100+i)
        if not path.exists():avi(path,x)
        f,ev,fl=decode(path)
        assert ev==events and fl==[2,anchor,17] and digest(f)==digest(x) and digest(x) not in seen
        seen.add(digest(x))
        ep.append(dict(key=k,events=ev,flashes=fl,sha256=digest(x)))
        lines=[f'{t:02d} | '+('flash' if c=='*' else colors[c]+' crossing') for t,c in sorted(ev+[(t,'*') for t in fl])]
        choices=r.sample(list(colors),4)
        for kind in ('before','after'):
            t,c=oracle(ev,fl,kind,4,0,'')
            assert (t,c)==sql(ev,fl,kind,4,0,'')
            uid=k+'-'+kind
            q=f'Which color made the fourth crossing strictly {kind} the middle flash? Count from that flash outward.'
            labels.append(dict(id=uid,key=k,kind=kind,time=t,color=c,target='ABCD'[choices.index(c)],choices=''.join(choices)))
            for arm in ('ascending','descending'):
                prompt='There are 10 crossings and 3 flashes. A flash and a crossing can share a time. Strictly excludes the boundary time(s).\nComplete event log. Time is the frame number, from 00 to 19. Use timestamps for order. Rows are '+('earliest first.' if arm=='ascending' else 'latest first.')+'\ntime | event\n'+'\n'.join(lines if arm=='ascending' else lines[::-1])+'\n'+q+'\n'+'   '.join(x+'. '+colors[y] for x,y in zip('ABCD',choices))+'\nReply with only one option letter.'
                jobs.append(dict(id=uid,key=k,arm=arm,prompt=prompt,hashes=[]))
    r.shuffle(jobs)
    write('direction_labels',labels);write('direction_requests',jobs);write('direction_timelines',ep)
    from executor import solve
    targets={x['id']:x for x in labels}
    for job in jobs:
        a=solve(job['prompt']);x=targets[job['id']]
        assert a['letter']==x['target'] and a['time']==x['time']
    print(len(jobs),'checked')
if __name__=='__main__':
    if len(sys.argv)==1:prepare()
    else:
        from hosted import execute
        tag=sys.argv[1];path=Path('direction',tag+'.jsonl')
        done={(r['arm'],r['id']) for r in records(path)}
        execute(tag,path,[(r,[]) for r in records(Path('direction_requests.jsonl')) if (r['arm'],r['id']) not in done],extended=True)
