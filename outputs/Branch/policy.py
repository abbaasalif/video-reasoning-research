"""Uniform interface across all evaluations. No task routing. No access to labels."""
from trial import *

tags='gpt astra claude sonnet gemini neon qwen25 qwen3 qwen35 qwen4 smol muse'.split()
arms='initial uniform novelty shuffle simulation legacy real guided reviewer timeline'.split()
names=['Overview','Uniform','Novelty','Shuffled training','Physics pairs','Edited simulations','Edited real','Reader guided','Reviewer guided','Action timeline']
def parse(row):
    legal=row.get('allowed','')
    if not legal:return None
    if legal=='12345678':
        match=re.fullmatch(r'\s*\(?([1-8])\)?[.!]?\s*',row['output'])
        return match[1] if match else None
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





def route(rows,k,a):
    if a in ('plan','initial'):return 'initial'
    if a=='guided':
        c=parse(rows[k,'plan'])
        return 'focus'+c if c else'simulation'
    if a=='reviewer':return 'review'+k[-1]
    if a=='timeline':return 'uniform'
    return a
def generate(data,rows,phase):
    arms_now=['initial','plan'] if phase==1 else arms[1:]
    for i,(k,q)in enumerate(data['questions'].items()):
        bank=data['bank'][q['clip']]
        for j in range(len(arms_now)):
            a=arms_now[(i+j)%len(arms_now)]
            r=route(rows,k,a)
            digits=a=='plan';legal='12345678'if digits else'ABC'
            pre='Silent video. Read left to right in each row, then down, in sheet order. Each image shows its source frame and time in seconds.\n'
            if digits:
                prompt=pre+'There are eight equal time segments, one image per segment. The images are numbered 1 to 8 in reading order.\n'+q['question']+'\nConsider the possible explanations. Which segment would most help you tell them apart if seen in more detail? Reply only with its digit 1 to 8. Do not answer the question yet.'
            else:
                note='Published action intervals in seconds. The list may omit relevant details.\n'+data['actions'][q['clip']]+'\n' if a=='timeline'else''
                prompt=pre+note+q['question']+'\nReply with exactly one uppercase letter A, B or C. No other text.'
            yield dict(id=k,arm=a,phase=phase,hashes=bank[r],prompt=prompt,allowed=legal,valid=legal)
def rounds(path):
    data=json.loads(Path('requests.json').read_bytes())
    for phase in (1,2):
        rows={(r['id'],r['arm']):r for r in records(path)}
        jobs=[r for r in generate(data,rows,phase)if (r['id'],r['arm'])not in rows]
        for i in range(0,len(jobs),64):yield jobs[i:i+64]
if __name__=='__main__':host(sys.argv[1])

