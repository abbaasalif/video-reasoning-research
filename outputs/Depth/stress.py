"""Exploratory follow-up. Two new three-block sequences are concatenated in time."""
from build import *
from zipfile import ZipFile
def duration(S,r):return max(0,min(S[1],r[1])-max(S[0],r[0]))
def generate():
    rng=random.Random(814901)
    jobs=[];labs=[];logs=[]
    for i in range(24):
        while True:
            u,v=make(rng.randrange(10**10)),make(rng.randrange(10**10))
            log=dict(initial=u['initial'],events=u['events']+[[s+435,e+435,j,a] for s,e,j,a in v['events']],swaps=u['swaps']+[[t+435,x,y] for t,x,y in v['swaps']])
            candidates={0:[],1:[]}
            for S in log['events']:
                if not 110<S[0]<820:continue
                ranking=sorted([r for r in log['events'] if r!=S and duration(S,r)>0],key=lambda r:(-duration(S,r),r[0]))
                if len(ranking)<6:continue
                x,y=ranking[:2]
                gap=duration(S,x)-duration(S,y)
                if gap in candidates and x[3]!=y[3] and duration(S,y)>duration(S,ranking[2]):
                    candidates[gap].append((S,x,y))
            if all(candidates.values()):break
        k=f'H{i+1:02d}'
        logs.append(dict(key=k,log=log))
        def add(kind,q,opts,ans,details,hint=''):
            uid=k+'-'+kind
            prompt=render(log,False)+hint+q+'\n'+'  '.join(a+'. '+(b if b!='?' else 'undetermined') for a,b in zip('ABCDE',opts))+'\nReply with only one option letter.'
            jobs.append(dict(id=uid,key=k,arm='stress',prompt=prompt,hashes=[],allowed='ABCDE'))
            labs.append(dict(id=uid,key=k,world=i+1,size=192,kind=kind,order=opts,target='ABCDE'[opts.index(ans)],answer=ans,question=q,details=details))
        for margin,kind in enumerate(['tie','near']):
            ref,x,y=rng.choice(candidates[margin])
            q=f'Which sender sent the OTHER signal sharing the most time with the signal starting at {ref[0]}? Measure intersection duration. Break ties by earliest start. Choose undetermined only if no unique answer remains.'
            add(kind,q,rng.sample(A+['?'],5),x[3],dict(reference=ref,first=x,second=y,durations=[duration(ref,x),duration(ref,y)]))
        start=rng.randrange(100,390);end=start+400
        parts=[]
        for l in range(start,end,100):
            count=dict.fromkeys(A+K,0)
            for tick in range(l,l+100):
                h=state(log,tick)
                for a in set(a for s,e,j,a in log['events'] if s<=tick<e):
                    count[a]+=1;count[h[a]]+=1
            parts.append(count)
        totals={a:sum(c[a] for c in parts) for a in A+K}
        def winner(options):
            winners=[a for a in options if totals[a]==max(totals[b] for b in options)]
            return '?' if len(winners)>1 else winners[0]
        intro=f'Use the time window [{start},{end}), including {start} but excluding {end}. A person is active whenever at least one signal they sent is active, including signals that began before the window. Count overlapping signals of one person only once. '
        q1=intro+'Who has the greatest total active duration in this window? Choose undetermined for a tie at the top.'
        q2=intro+'A key earns one point per time unit while its CURRENT holder is active. Swaps transfer scoring immediately, even during a signal. Which key scores the most in the window? Choose undetermined for a tie at the top.'
        d=dict(start=start,end=end,totals=totals,parts=parts)
        add('union',q1,rng.sample(A+['?'],5),winner(A),d)
        opts=rng.sample(K+['?'],5)
        add('live',q2,opts,winner(K),d)
        hint='Verified key points in four disjoint time blocks. Each excludes its end.\n'+''.join(f'{l} to {l+100}: '+' '.join(f'{a}={c[a]}' for a in K)+'\n' for l,c in zip(range(start,end,100),parts))
        add('blocks',q2,opts,winner(K),d,hint)
    rng.shuffle(jobs)
    dump('stress_logs',logs);dump('stress_labels',labs);dump('stress_jobs',jobs)
    print('stress',len(jobs),max(len(r['prompt']) for r in jobs),collections.Counter(r['target'] for r in labs))
def solve(prompt):
    # Parse the visible rows. Work over event boundaries, with backward key tracing.
    slots={v:k for k,v in re.findall(r'(\w+)=(\w+)',prompt.split('Initial keys: ')[1].splitlines()[0])}
    rows=[];sw=[]
    for line in prompt.splitlines():
        if not re.match(r'^\d+ (swap|\d+ )',line):continue
        s,e,j,a=line.split()
        if e=='swap':sw.append((int(s),j,a))
        else:rows.append((int(s),int(e),a))
    assert len(sw)==48 and len(rows)==144
    q=prompt.splitlines()[-3]
    options={a:b for b,a in re.findall(r'([A-E])\. (\w+)',prompt.splitlines()[-2])}
    if q.startswith('Which sender'):
        at=int(re.search(r'starting at (\d+)',q)[1])
        S,=[set(range(s,e)) for s,e,a in rows if s==at]
        ans=min((-len(S&set(range(s,e))),s,a) for s,e,a in rows if s!=at)[2]
    else:
        l,h=map(int,re.search(r'\[(\d+),(\d+)',q).groups())
        times=sorted({t for r in rows+sw for t in r[:2] if isinstance(t,int) and l<t<h}|set(range(l,h+1,100)))
        pieces=[dict.fromkeys(set(slots)|set(slots.values()),0) for _ in range(4)]
        for x,y in zip(times,times[1:]):
            senders={a for s,e,a in rows if s<y and e>x}
            p=pieces[(x-l)//100]
            for person in senders:
                p[person]+=y-x
                old=person
                for t,a,b in reversed(sw):
                    if t<=x:old={a:b,b:a}.get(old,old)
                key,=[k for k in slots if slots[k]==old]
                p[key]+=y-x
        if 'Verified key' in prompt:
            hints=[{k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',line)} for line in prompt.splitlines() if re.match(r'^\d+ to ',line)]
            assert hints==[{k:c[k] for k in slots} for c in pieces]
        participants=set(options)-{'undetermined'}
        results={name:sum(c[name] for c in pieces) for name in participants}
        best=max(results.values());answers=[a for a in results if results[a]==best]
        ans=answers[0] if len(answers)==1 else 'undetermined'
    return options[ans]
def check():
    raw=records(Path('stress_jobs.jsonl'))
    assert len({r['prompt'] for r in raw})==120
    assert {r['id']:solve(r['prompt']) for r in raw}=={r['id']:r['target'] for r in records(Path('stress_labels.jsonl'))}
    print('Verified all 120 follow-up answers and subtotal hints.')
if __name__=='__main__':
    if len(sys.argv)==1:
        generate();check()
        with ZipFile('../Depth-stress.zip','w',8) as z:
            z.write('stress_jobs.jsonl','requests.jsonl')
            for name in ('trial','gguf','prepare_gguf','open_vl','run8'):z.write(name+'.py')
    else:
        from hosted import execute
        tag=sys.argv[1];path=Path('stress',tag+'.jsonl')
        done={r['id'] for r in records(path)}
        execute(tag,path,[(x,[]) for x in records(Path('stress_jobs.jsonl')) if x['id'] not in done],extended=True)
