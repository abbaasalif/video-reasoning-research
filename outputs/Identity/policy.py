"""Two decisions followed by one answer. No answer keys."""
from trial import *
arms=['direct','tools','memory','evolve']
tags='gpt astra claude sonnet gemini neon qwen25 qwen3 qwen35 qwen4 smol muse'.split()
def initial(row):
    s=row['output'].strip().upper().strip('*\x60 ').strip()
    m=re.fullmatch(r'(?:(?:ANSWER|ACTION|OPTION|CHOICE|FINAL ANSWER)\s*[:=]?\s*)?[\(\[]?(['+row['allowed']+r'])[\)\].!:\s]*',s)
    return m[1] if m else None
def extract(r):
    hit=initial(r)
    if hit:return hit
    s=re.sub('[*\x60#]','',r['output']).strip()
    abc='(['+r['allowed']+'])'
    end=r'(?:[.\s!]+)?$'
    options=[r'(?:^|\n)\s*(?:[-:]\s*)?'+abc, r'(?:^|[\s:])\('+abc+r'\)(?:\s*(?:Right|Left|Center))?',r'(?i:answer|action|letter|option|choice)(?:\s+(?i:is|would be))?\s*[:=]?\s*'+abc,r'(?:^|\n)'+abc+r'[.)\-:]\s*(?:Right|Left|Center)']
    for opt in options:
        m=re.search(opt+end,s)
        if m:return m[1]
    if r['phase']!=3:
        choices=set(re.findall(r'(?i:choose|choose action|select|select action|action|choice|use|pick|option|I would like to run)\s*[:=]?\s*\(?'+abc+r'\b',s))
        if len(choices)==1:return choices.pop()
    else:
        m=re.search(r'(?i)(?:^|\n|answer[: ]+)\s*(left|right|center)'+end,s)
        if m:
            letter=re.search(r'\(([A-C])\) '+m[1],r['prompt'],re.I)
            if letter:return letter[1]
    return None
def parse(r):
    option=extract(r)
    if option or r['phase']==3:return option
    singles=set(m.group(1) for line in r['output'].splitlines() if (m:=re.fullmatch(r'[\s*(]*([A-F])[\s*.)]*',line)))
    return singles.pop() if len(singles)==1 and singles<=set(r["allowed"]) else None
guide=dict(base='',track='Verify the reveal, then prefer a continuous identity path. Do not switch to a nearby cup when they cross.',repair='Seek independent evidence. Compare the reverse path with the forward path. If they disagree, check a high-risk interval and use the corrected path as a provisional estimate.')
menu={'A':'reveal and cover','B':'forward motion path','C':'reverse motion path','D':'early local risk peak','E':'middle local risk peak','F':'late local risk peak'}
def available(r,first):
    if not first:return 'ABCDEF'
    return ''.join(c for c in menu if r['actions'][c]['hash']!=r['actions'][first]['hash'])
def resolve(index,r,arm,phase):
    if arm=='direct':return []
    choices=[]
    for t in range(1,phase):
        allowed=available(r,choices[0] if choices else None)
        got=parse(index[r['key'],arm,t])
        choices.append(got if got and got in allowed else next(c for c in r['uncertain']+'ABCDEF' if c in allowed))
    return choices
def score(r,a,b):
    x,y=[r['actions'][c] for c in (a,b)]
    seen=set(x['frames']+y['frames'])
    novelty=len(seen-set(r['indices']['evolve']))/24
    track=bool(set(a+b)&set('BC'))
    check='A' in a+b or set(a+b)==set('BC')
    repair=r['uncertain'] in a+b and r['conflict']
    return round(.4*track+.15*check+.15*repair+.2*(x['quality']+y['quality'])/2+.1*novelty,5)
def case_job(r,arm,phase,hint,first=None,second=None):
    mode='uniform' if arm in ['direct','tools'] else 'adaptive' if arm=='memory' else 'evolve'
    mem=arm not in ['direct','tools']
    pictures=[r[mode]]
    text=['One silent video. First sheet is an overview, 4 columns read by rows. F is the source frame number. The last frame is F'+str(r['info']['frames']-1)+'.',r['question']]
    if hint:text.append(hint)
    for n,c in enumerate([first,second],1):
        if c:
            v=r['actions'][c];pictures.append(v['hash'])
            text.append('Next sheet. Action '+str(n)+' '+c+'. '+v['summary'])
    if mem:
        if second:
            pictures.append(r['memo'])
            text.append('Visual memory, 5 columns. Top row shows the revised track at the start of tracking, three high-risk frames and the end. Bottom shows a single sweep for comparison. Rings are estimates. '+r['journal'])
        else:
            text.append('Memory. '+r['origin']+('Tracking directions disagree. ' if r['conflict'] else 'Tracking directions agree. ')+('Highest priority local check is '+r['uncertain']+'.' if r['seed_ok'] else 'Prioritize reveal verification.'))
    if phase==3:
        allowed='ABC'
        text.append('Answer the original question. Give only its single option letter A, B or C.')
    else:
        allowed=available(r,first)
        text+=['Select one OpenCV action to investigate the question. Do not give the answer yet.',', '.join(c+' '+menu[c] for c in allowed)+'.','Reply with only one action letter from '+allowed+'.']
    return dict(id=r['key'],arm=arm,phase=phase,hashes=pictures,prompt='\n'.join(text),allowed=allowed)


def rounds(path):
    data=json.loads(Path('cases.json').read_text())
    test=[r for r in data.values() if r['split']=='test']
    dev=[r for r in data.values() if r['split']=='development']
    def index():return {(r['id'],r['arm'],r['phase']):r for r in records(path)}
    def read(i,k,a,p):return parse(i[(k,a,p)])
    def step(rows,methods,phase):
        i=index();jobs=[]
        for r in rows:
            for a,h in methods.items():
                if a=='direct' and phase!=3 or (r['key'],a,phase) in i:continue
                choices=resolve(i,r,a,phase)
                jobs.append(case_job(r,a,phase,h,*choices))
        return jobs
    yield step(test,{'direct':''},3)
    scores=[];best=''
    for v in ['base','track','compose']:
        hint=guide[v] if v!='compose' else (best+' '+guide['repair']).strip()
        arm='cal_'+v
        for phase in [1,2]:yield step(dev,{arm:hint},phase)
        i=index();events=[]
        for r in dev:
            a,b=resolve(i,r,arm,3)
            penalty=.4*sum(not read(i,r['key'],arm,t) for t in [1,2])
            events.append(dict(id=r['key'],first=a,second=b,value=round(score(r,a,b)-penalty,4)))
        scores.append(dict(trial=v,hint=hint,evidence=events,score=round(sum(x['value'] for x in events)/len(events),5)))
        best=max(scores,key=lambda x:x['score'])['hint']
    winner=max(scores,key=lambda x:x['score'])
    selected=winner if winner['score']>=scores[0]['score']+.05 else scores[0]
    Path('decisions').mkdir(exist_ok=True)
    Path('decisions',path.stem+'.json').write_text(json.dumps(dict(probes=scores,selected=selected),indent=2))
    methods={'tools':'','memory':'','evolve':selected['hint']}
    for phase in (1,2,3):yield step(test,methods,phase)
def read_media(r):
    files=[(Path('cache')/(h+'.jpg')).read_bytes() for h in r['hashes']]
    assert [hashlib.sha256(b).hexdigest() for b in files]==r['hashes']
    return files
def runhost(tag):
    import hosted
    for name in ['events','runs','errors','decisions']:Path(name).mkdir(exist_ok=True)
    path=Path('runs',tag+'.jsonl')
    for jobs in rounds(path):
        if not jobs:continue
        print(utc(),tag,len(jobs),jobs[0]['arm'],jobs[0]['phase'],flush=True)
        hosted.execute(tag,path,[(r,read_media(r)) for r in jobs],extended='retry' if tag=='neon' else True)
    print(tag,len(records(path)),'finished',flush=True)
if __name__=='__main__':runhost(sys.argv[1])
