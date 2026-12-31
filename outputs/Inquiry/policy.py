"""Uniform interface across all evaluations. No task routing. No access to labels."""
from trial import *

tags='gpt astra claude sonnet gemini neon qwen25 qwen3 qwen35 qwen4 smol muse'.split()
arms='uniform blind even active swap'.split()
names=['Uniform','Blind SSL','Interactive even','Interactive SSL','Partner replay']
def parse(row):
    legal=row.get('allowed','')
    if not legal:return None
    s=re.sub(r'[*#\x60]','',row['output']).strip()
    for pat in [r'(?:^|\n)\s*(?:[-:]\s*)?[(\[]?([A-M])[\])\.!: \t]*$',r'(?i:answer|action|letter|option|choice|reply|select|choose)(?:\s+(?i:is|would be))?\s*[:=]?\s*\(?([A-M])\)?[.! ]*$',r'\(([A-M])\)\s*$']:
        hit=re.search(pat,s)
        if hit:return hit[1] if hit[1]in legal else None
    explicit=set(re.findall(r'(?m)^\s*\(?([A-M])\)?[.:]?(?:\s+.*)?$',s))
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
def choice(rows,k,a):return parse(rows[k,a]) or 'H'
def route(rows,k,a,stage=2):
    if a=='swap':k,a=partner(k),'active'
    mode='E' if a in ['uniform','even']else'S'
    fixed=a in ['uniform','blind']
    first='H' if fixed else choice(rows,k,'plan')
    codes=['base',mode+'1'+first]
    if stage==2:
        last='H' if fixed else choice(rows,k,'inspect_'+a)
        codes+=[mode+'2'+(first if last in 'IJKL'else'')+last]
    return codes
def request(data,k,a,phase,codes):
    q=data['questions'][k]
    bank=data['bank'][q['clip']]
    pre='Silent video. Read each sheet left to right, then down. Each label gives source frame F and seconds. The first sheet is an overview in time order with eight images numbered 1 to 8 in reading order.\n'
    if phase<3:
        options='A between overview images 1 and 2, B 2 and 3, C 3 and 4, D 4 and 5, E 5 and 6, F 6 and 7, G 7 and 8, H across the whole video.'
        if phase==2:
            pre+='The second sheet shows four additional observations. Use what you learned to decide what evidence is still missing.\n'
            options+=' Or inspect detail near the SECOND tile of the SECOND sheet, following a nearby region when possible. I top left, J top right, K bottom left, L bottom right.'
        allowed='ABCDEFGH'if phase==1 else 'ABCDEFGHIJKL'
        prompt=pre+'Question to investigate\n'+q['stem']+'\nWhere would four new images be most useful? Choose one retrieval action. '+options+'\nReturn only the uppercase action letter. Do not answer the question yet.'
    else:
        allowed='ABC'
        prompt=pre+'The next two sheets add observations. Use timestamps to reconstruct their order. Letters I, J, K, L on a tile mark a detail view starting near top left, top right, bottom left, bottom right respectively. The crop can move.\n'+q['question']+'\nRespond with exactly one uppercase letter A, B or C. No additional text.'
    return dict(id=k,arm=a,phase=phase,hashes=[bank[c]for c in codes],prompt=prompt,allowed=allowed,valid=allowed)
def generate(data,rows,phase):
    options=[['plan'],['inspect_'+a for a in arms[:-1]],arms][phase-1]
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

