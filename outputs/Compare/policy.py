"""Two decisions followed by one answer. No answer keys."""
from trial import *
arms=['direct','tools','memory','evolve']
tags='gpt astra claude sonnet gemini neon qwen25 qwen3 qwen35 qwen4 smol muse'.split()
guide={'base':'','track':'Follow one candidate through motion. Check it from the other direction if a track survives. Treat unmarked frames and hand crossings as uncertain.',
 'repair':'If the track drifts or is lost, inspect a different temporal third around the uncertainty. Preserve context across camera changes.'}
def parse(row):
    s=row['output'].strip().upper().strip('*\x60 ').strip()
    m=re.fullmatch(r'(?:(?:ANSWER|ACTION|OPTION|CHOICE|FINAL ANSWER)\s*[:=]?\s*)?[\(\[]?(['+row['allowed']+r'])[\)\].!:\s]*',s)
    return m[1] if m else None
def branch(r,n,c):
    return r['actions'][str(n)+c] if c in 'ABC' else r['dense'][c]
def label(r,n,c):
    cards=r['recall'][str(n)+c]
    return str(n)+c+' '+' '.join('F'+str(v['frame'])+'@'+str(round((v['box'][0]+v['box'][2])*50))+'%' if c in 'ABC' else 'F'+str(v['frame']) for v in cards)
def score(r,a,b):
    if not a or not b:return -2.
    x=branch(r,1,a);y=branch(r,2,b)
    bins=lambda seq:{min(11,i*12//r['info']['frames']) for i in seq}
    novelty=len(bins(x['frames']+y['frames'])-bins(r['indices']['evolve']))
    reliable=sum(t.get('flag')=='cycle consistent' for t in (x,y))
    broken=sum(t.get('lost',False) for t in (x,y))
    return round(novelty/12+.25*reliable-.20*broken-.4*int(x['hash']==y['hash']),4)
def case_job(r,arm,phase,hint,first=None,second=None):
    mode='uniform' if arm in ['direct','tools'] else 'adaptive' if arm=='memory' else 'evolve'
    mem=arm not in ['direct','tools']
    pictures=[r[mode]]
    text=['One silent video. First sheet is an overview, 4 columns read by rows. F is the source frame number. The last frame is F'+str(r['info']['frames']-1)+'.',r['question']]
    if hint:text.append(hint)
    for n,c in enumerate([first,second],1):
        if c:
            v=branch(r,n,c)
            pictures.append(v['hash'])
            text.append('Next sheet. Action '+str(n)+' '+c+'. '+v['summary'])
            if mem:text.append('Saved visual anchors (frame @ horizontal center). '+label(r,n,c))
    if mem and second:
        pictures.append(r['visual'][first+second])
        text.append('Final sheet recalls the two selected observations, one row each, in inspection order. A marked candidate can drift to other objects. Check identity across occlusions.')
    if phase==3:
        text.append('Answer the original question. Give only its single option letter A, B or C.')
    else:
        text+=['Select one OpenCV action to investigate the question. Do not give the answer yet.',
              'A, B, C run '+('forward flow from the first frame' if phase==1 else 'backward flow from the last frame')+' on the left, middle or right screen region respectively. D, E, F inspect 12 evenly spaced frames of the early, middle or final third respectively.',
              'Reply with only one action letter A through F.']
    return dict(id=r['key'],arm=arm,phase=phase,hashes=pictures,prompt='\n'.join(text),allowed='ABC' if phase==3 else 'ABCDEF')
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
                choices=[read(i,r['key'],a,t) or ('D' if t==1 else 'F') for t in range(1,phase)] if a!='direct' else []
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
            a,b=[read(i,r['key'],arm,t) for t in [1,2]]
            events.append(dict(id=r['key'],first=a,second=b,value=score(r,a,b)))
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
        hosted.execute(tag,path,[(r,read_media(r)) for r in jobs],extended=True)
    print(tag,len(records(path)),'finished',flush=True)
if __name__=='__main__':runhost(sys.argv[1])
