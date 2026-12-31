"""Uniform interface across all evaluations. No task routing. No access to labels."""
from trial import *

tags='gpt astra claude sonnet gemini neon qwen25 qwen3 qwen35 qwen4 smol muse'.split()
arms='uniform raw previous motion dino burst'.split()
names=['Uniform 12','Raw 12','Chronicle 12','Motion 12','DINO 12','Burst 12']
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




def rounds(path):
    tasks=json.loads(Path('requests.json').read_text(encoding='utf8'))
    seen={(x['id'],x['arm'])for x in records(path)}
    for j in range(len(arms)):
        yield [q for q in tasks if (arms.index(q['arm'])+int(q['id'][1:]))%len(arms)==j and (q['id'],q['arm'])not in seen]
if __name__=='__main__':host(sys.argv[1])





