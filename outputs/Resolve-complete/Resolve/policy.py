"""Uniform interface across all evaluations. No task routing. No access to labels."""
from trial import *

tags='gpt astra claude sonnet gemini neon qwen25 qwen3 qwen35 qwen4 smol muse'.split()
arms='uniform coverage blind active shuffled swap'.split()
names=['Even spacing','Coverage','Blind gain','Interactive gain','Relabeled gain','Partner replay']
def parse(row):
    legal=row.get('allowed','')
    if not legal:return None
    s=re.sub(r'[*#\x60]','',row['output']).strip()
    for pat in [r'(?:^|\n)\s*(?:[-:]\s*)?[(\[]?([A-M])[\])\.!: \t]*$',r'(?i:answer|action|letter|option|choice|reply|select|choose)(?:\s+(?i:is|would be))?\s*[:=]?\s*\(?([A-M])\)?[.! ]*$',r'\(([A-M])\)\s*$']:
        hit=re.search(pat,s)
        if hit:return hit[1] if hit[1]in legal else None
    explicit=set(re.findall(r'(?m)^\s*\(?([A-M])\)?(?:[.:]\s+.*)?$',s))
    if len(set(re.findall(r'\b[A-M]\b',s))&set(legal))>1:return None
    if len(explicit)==1 and explicit<=set(legal):return explicit.pop()
    return None
def read_media(r):
    files=[]
    for h in r['hashes']:
        p=Path('cache',h+'.jpg')
        if not p.exists():p=Path('derived',h+'.jpg')
        b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==h
        files.append(b)
    return files
def host(tag):
    import hosted
    for name in ['events','runs','errors','decisions']:Path(name).mkdir(exist_ok=True)
    path=Path('runs',tag+'.jsonl')
    for jobs in rounds(path):
        if not jobs:continue
        print(utc(),tag,len(jobs),jobs[0]['arm'],jobs[0]['phase'],flush=True)
        hosted.execute(tag,path,[(r,read_media(r))for r in jobs],extended='retry' if tag=='neon' else True)
    print(tag,len(records(path)),'finished',flush=True)




def partner(k):return k[:-1]+('x' if k[-1]=='y' else 'y')
def mapping(k,phase,perm):
    labels='ABCDEFGH'if phase==1 else 'ABCDEFGHIJKL'
    order=list(labels)
    if perm:
        rnd=random.Random('resolve-117:'+k[:-1]+':'+str(phase))
        while any(x==y for x,y in zip(labels,order)):rnd.shuffle(order)
    return dict(zip(labels,order))
def choice(rows,k,a):
    raw=parse(rows[k,a])
    if not raw:return 'H'
    m=mapping(k,2 if a.startswith('inspect_')else 1,a in ['permplan','inspect_shuffled'])
    return {v:u for u,v in m.items()}[raw]
def route(rows,k,a,stage=2):
    if a=='swap':k,a=partner(k),'active'
    if a=='uniform':return ['base','E1H','E2H'][:stage+1]
    mode='S' if a=='coverage' else 'U'
    first='H' if a=='blind' else choice(rows,k,'permplan' if a=='shuffled'else'plan')
    codes=['base',mode+'1'+first]
    if stage==2:
        last='H' if a=='blind' else choice(rows,k,'inspect_'+a)
        codes+=[mode+'2'+first+last]
    return codes
def request(data,k,a,phase,codes):
    q=data['questions'][k]
    bank=data['bank'][q['clip']]
    pre='Silent video. Read each sheet left to right, then down. Labels show source frame F and seconds. The first sheet has eight images in time order, numbered 1 to 8 in reading order.\n'
    if phase<3 and a!='initial':
        descriptions=['between images %d and %d of sheet one'%(i,i+1)for i in range(1,8)]+['across the whole video']
        if phase==2:
            pre+='Sheet two shows four extra observations. Check what is still uncertain. Detail views follow a nearby region if possible.\n'
            descriptions+=['inspect '+p+' near the SECOND tile of sheet two' for p in ['top left','top right','bottom left','bottom right']]
        m=mapping(k,phase,a in ['permplan','inspect_shuffled'])
        options='\n'.join('('+c+') '+desc for c,desc in zip(m.values(),descriptions))
        allowed=''.join(m)
        question=re.sub(r'(?m)^\(([ABC])\) ',lambda h:'- ',q['question'])
        prompt=pre+'Question and possible answers\n'+question+'\nConsider which alternatives are still plausible. Where would four new observations best distinguish them? Choose one action. Use the letter printed next to the action, even if letters are out of order.\n'+options+'\nReturn only the uppercase action letter. Do not answer the question yet.'
    else:
        allowed='ABC'
        if phase==3:pre+='The next two sheets add observations. Use timestamps to reconstruct their order. Letters I, J, K, L on a tile mark a detail view starting near top left, top right, bottom left, bottom right respectively. The crop can move.\n'
        prompt=pre+q['question']+'\nRespond with exactly one uppercase letter A, B or C. No additional text.'
    return dict(id=k,arm=a,phase=phase,hashes=[bank[c]for c in codes],prompt=prompt,allowed=allowed,valid=allowed)
def generate(data,rows,phase):
    options=[['plan','permplan','repeat','initial'],['inspect_'+a for a in ('coverage','active','shuffled')],arms][phase-1]
    for i,k in enumerate(data['questions']):
        for j in range(len(options)):
            a=options[(j+i)%len(options)]
            codes=['base'] if phase==1 else route(rows,k,a.removeprefix('inspect_'),phase-1)
            yield request(data,k,a,phase,codes)
def rounds(path):
    data=json.loads(Path('requests.json').read_bytes())
    for phase in (1,2,3):
        rows={(r['id'],r['arm']):r for r in records(path)}
        jobs=[r for r in generate(data,rows,phase)if (r['id'],r['arm'])not in rows]
        for j in range(0,len(jobs),64):
            yield jobs[j:j+64]
if __name__=='__main__':host(sys.argv[1])

