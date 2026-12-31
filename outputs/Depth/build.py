"""Procedural interval reasoning with persistent identities and answer-set semantics."""
from trial import *
import itertools, collections
A=['Ivo','Luz','Mei','Raj']
K=['red','blue','gold','jade']
types=['ping','scan','bell']
def dump(name,rows):
    Path(name+'.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows),encoding='ascii')
def state(log,t):
    h=dict(zip(A,log['initial']))
    for at,x,y in log['swaps']:
        if at<=t:h[x],h[y]=h[y],h[x]
    return h
def owner(log,k,t):
    s=state(log,t)
    return next(a for a in A if s[a]==k)
def shifts(log,key,start,end):
    return [at for at,x,y in log['swaps'] if start<at<=end and key in (state(log,at)[x],state(log,at)[y])]
def make(seed):
    g=random.Random(seed)
    h=g.sample(K,4)
    rows=[];swaps=[];ends=set()
    for block in range(3):
        jobs=types*8+['X']*8;g.shuffle(jobs)
        for start,job in zip(sorted(g.sample(range(block*145+1,block*145+144),32)),jobs):
            if job=='X':
                swaps.append([start,*g.sample(A,2)])
            else:
                end=g.choice([v for v in range(start+4,start+47) if v not in ends])
                ends.add(end)
                rows.append([start,end,job,g.choice(A)])
    return dict(initial=h,events=rows,swaps=swaps)
def render(log,annotate):
    def pairs(t):return ' '.join(x+'='+v for x,v in state(log,t).items())
    body=[(s,f'{s} {e} {j} {a}') for s,e,j,a in log['events']]
    for t,x,y in log['swaps']:
        body.append((t,f'{t} swap {x} {y}'+(' | '+pairs(t) if annotate else '')))
    text=('A signal row is START END TYPE SENDER. Times are integers. Intervals include START and exclude END. '
          'Signals are independent and can overlap. A signal never moves keys. Each person holds one key. '
          'A swap row is TIME swap PERSON PERSON. At that instant the two people exchange their current keys permanently until another swap. '
          'At any time use the state after all swaps up to and including that time. Only signals count as events for ranking. '
          'Use increasing start time unless specified otherwise.\nInitial keys: '+pairs(0)+'\n')
    if annotate:text+='After each swap, the text following | gives all holders immediately after that swap.\n'
    return text+'\n'.join(s for _,s in sorted(body))+'\n'
def problem(log,g,index):
    R=log['events'];n=len(R);long=n==72
    def pick(rows):
        if not rows:raise ValueError
        return g.choice(rows)
    tasks=[]
    def add(kind,params,question,answer,path,**kw):
        tasks.append(dict(kind=kind,args=params,question=question,answer=answer,path=path,**kw))
    ref=pick(R[n//3:2*n//3])
    s,e,_,a=ref
    add('lookup',[s],f'Who sent the signal starting at {s}?',a,[s])
    before=sorted((r for r in R if r[1]<=s),key=lambda r:-r[1])
    after=[r for r in R if r[0]>=e]
    if min(len(before),len(after))<4:raise ValueError
    add('before',[s],f'Use the signal starting at {s}. Among signals ending at or before its start, who sent the fourth latest by END time?',before[3][3],[s]+[r[0] for r in before[:4]])
    add('after',[s],f'Use the signal starting at {s}. Among signals starting at or after its end, who sent the fourth earliest by START time?',after[3][3],[s]+[r[0] for r in after[:4]])
    left=pick(R[:n//3]);right=pick(R[-n//3:])
    gap=[r for r in R if r[0]>=left[1] and r[1]<=right[0]]
    if len(gap)<3:raise ValueError
    add('between',[left[0],right[0]],f'Take the gap from the END of the signal starting at {left[0]} to the START of the signal starting at {right[0]}. Who sent the third signal by start fully inside that gap? Equal boundaries qualify.',gap[2][3],[left[0],right[0]]+[r[0] for r in gap[:3]])
    def duration(r):return max(0,min(e,r[1])-max(s,r[0]))
    overlaps=sorted([r for r in R if r!=ref and duration(r)],key=lambda r:(-duration(r),r[0]))
    if len(overlaps)<3:raise ValueError
    add('overlap',[s],f'Which sender sent the OTHER signal sharing the most time with the signal starting at {s}? Measure intersection duration. Break ties by earliest start.',overlaps[0][3],[s,overlaps[0][0]],overlap_count=len(overlaps),tie=duration(overlaps[0])==duration(overlaps[1]))
    key=pick([k for k in K if len(shifts(log,k,0,999))>=(11 if long else 4)])
    person=owner(log,key,999)
    q=f'Who holds the {key} key after every row has taken effect?'
    add('identity',[key],q,person,shifts(log,key,0,999))
    # A single edited exchange, same question and option order.
    variants=[]
    for idx,(at,x,y) in enumerate(log['swaps'][:-2]):
        if key not in [state(log,at)[x],state(log,at)[y]]:continue
        for z in A:
            if z in [x,y]:continue
            v=dict(log,swaps=[row[:] for row in log['swaps']]);v['swaps'][idx]=[at,x,z]
            if owner(v,key,999)!=person:variants.append((v,at))
    alt,change=pick(variants)
    add('edit',[key],q,owner(alt,key,999),shifts(alt,key,0,999),changed=change)
    # A repeated-event chain ending in an overlap filter.
    p1,p2,p3=g.sample(types,3)
    anchor=[r for r in R if r[2]==p1][2 if not long else 9]
    nth=3 if not long else 10
    target=[r for r in R if r[2]==p2 and r[0]>=anchor[1]]
    if len(target)<2:raise ValueError
    middle=target[1]
    eligible=[r for r in R if r[2]==p3 and r[0]<middle[1] and r[1]>middle[0]]
    if len(eligible)<2:raise ValueError
    chosen=max(eligible,key=lambda r:r[1])
    add('nested',[p1,nth,p2,p3],f'Find occurrence number {nth} of {p1}. Select the second {p2} starting at or after that {p1} ends. Of all {p3} signals overlapping the selected {p2} for positive time, who sent the one ending LAST?',chosen[3],[anchor[0],middle[0],chosen[0]],eligible=len(eligible))
    # Compose two event selectors with identity transport.
    triples=[]
    for p1,p2 in itertools.permutations(types,2):
        for nth in range(2,6 if not long else 13):
            a1=[r for r in R if r[2]==p1][nth-1]
            z=[r for r in R if r[2]==p2 and r[0]>=a1[1]]
            hop=3 if not long else 8
            if len(z)<hop:continue
            a2=z[hop-1];key=state(log,a1[0])[a1[3]]
            chain=shifts(log,key,a1[0],a2[1])
            if len(chain)>=(3 if not long else 6) and owner(log,key,a2[1])!=a1[3]:
                triples.append((p1,p2,nth,hop,a1,a2,key,chain))
    p1,p2,nth,hop,a1,a2,key,chain=pick(triples)
    q=f'Find occurrence number {nth} of {p1}, called P. Find occurrence number {hop} of {p2} among those starting at or after P ends, called Q. Track the key held by the sender of P at the START of P. Who holds that same key at the END time of Q?'
    for kind in ['joint','times','states','both']:
        add(kind,[p1,nth,p2,hop],q,owner(log,key,a2[1]),[a1[0],a2[0]],transfers=chain,tracked=key)
    # Exactly two possible signals, never identified by occurrence number.
    for kind in ['invariant','ambiguous']:
        choices=[]
        for job in types:
            zz=[r for r in R if r[2]==job]
            for x,y in zip(zz,zz[1:]):
                if (x[3]==y[3])!=bool(index%2):continue
                keys=[state(log,r[0])[r[3]] for r in (x,y)]
                if (keys[0]==keys[1])!=(kind=='invariant'):continue
                if not any(x[0]<t<y[0] for t,_,_ in log['swaps']):continue
                choices.append((job,x,y,keys))
        job,x,y,keys=pick(choices)
        answers=[owner(log,k,999) for k in keys]
        q=f'A note mentions one {job} starting in the inclusive range {x[0]} through {y[0]}, without specifying which. Follow the key held by its sender at that signal’s START. Who holds it after the entire log? Consider all matching signals.'
        add(kind,[job,x[0],y[0]],q,answers[0] if len(set(answers))==1 else '?',[x[0],y[0]],possible=answers,keys=keys,same_sender=x[3]==y[3])
    return tasks,alt
def main():
    labels=[];jobs=[];logs=[];rng=random.Random(718852)
    for i in range(24):
        for attempt in range(10000):
            seed=rng.randrange(10**10)
            big=make(seed);small=dict(initial=big['initial'],events=big['events'][:24],swaps=big['swaps'][:8])
            try:
                short,sa=problem(small,rng,i);full,fa=problem(big,rng,i)
            except ValueError:continue
            break
        else:raise RuntimeError(i)
        opts={}
        for size,base,alt,items in [(32,small,sa,short),(96,big,fa,full)]:
            k=f'W{i+1:02d}-{size}'
            logs.append(dict(key=k,seed=seed,base=base,edit=alt))
            if size==96:
                for src in short:
                    if src['kind'] in ('before','after'):
                        items.append(dict(src,kind='suffix_'+src['kind']))
            for item in items:
                kind=item['kind'];uid=k+'-'+kind
                fam={'edit':'identity','times':'joint','states':'joint','both':'joint'}.get(kind,kind)
                which=(size,fam) if not kind.startswith('suffix_') else (32,kind[7:])
                if which not in opts:opts[which]=rng.sample(A+['?'],5)
                order=opts[which];target='ABCDE'[order.index(item['answer'])]
                log=alt if kind=='edit' else base
                text=render(log,kind in ('states','both'))
                if kind in ('times','both'):
                    p,q=[next(r for r in base['events'] if r[0]==s) for s in item['path']]
                    text+=f'Verified event times: P starts at {p[0]} and ends at {p[1]}. Q starts at {q[0]} and ends at {q[1]}.\n'
                text+=item['question']+'\nChoose a person only if the answer is unique. Choose undetermined if multiple different people are possible.\n'
                text+='  '.join(c+'. '+(a if a!='?' else 'undetermined') for c,a in zip('ABCDE',order))+'\nReply with only one option letter.'
                jobs.append(dict(id=uid,key=k,arm='log',prompt=text,hashes=[],allowed='ABCDE'))
                labels.append(dict(id=uid,key=k,world=i+1,size=size,order=order,target=target,**item))
    rng.shuffle(jobs)
    assert len(jobs)==720
    dump('logs',logs);dump('labels',labels);dump('requests',jobs)
    print(len(jobs),max(len(j['prompt']) for j in jobs),collections.Counter(r['target'] for r in labels))
if __name__=='__main__':main()
