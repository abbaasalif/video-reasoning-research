"""Uniform interface across all evaluations. No task routing. No access to labels."""
from trial import *
import program
tags='gpt astra claude sonnet gemini neon qwen25 qwen3 qwen35 qwen4 smol muse'.split()
arms='blind direct adaptive dense event identity timeline memory'.split()
names=['Blind','Direct 12','Adaptive 12','Uniform 36','Event 12','ID 12','Timeline','Memory']
catalog=dict(zip('ABCDEFGHIJKLM',['early third','middle third','late third','motion-centered crops','frame differences','optical flow vectors','center zoom','left detail','right detail','upper detail','lower detail','transient peaks','before/after activity samples']))
guides=dict(base='',explore='Identify what must remain consistent. Seek complementary spatial and temporal evidence across the clip.',review='Check a competing explanation. Use a different view to test the least certain observation. Restore context if a view is misleading.')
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
def allowed(r,already):
    return ''.join(c for c in catalog if r['ops'][c]['h'] not in {r['ops'][a]['h'] for a in already})
def action(r,ix,m,p):
    out=[]
    for step in range(1,p):
        row=ix[r['k'],m,step];v=parse(row)
        if not v:
            # Use a deterministic label-free substitute. It is always logged.
            opts=allowed(r,out) if step<=2 else 'A'
            v=opts[int(hashlib.sha256((r['sha']+str(step)).encode()).hexdigest(),16)%len(opts)]
        out.append(v)
    return out
def inspect(r,m,stage,hint='',acts=(),result=None):
    mode='uniform' if m in ['direct','tools','python'] else 'adaptive' if m in ['adaptive','memory'] else 'evolve'
    mem=m in ('memory','evolve') or m.startswith('dev_')
    views=[] if m=='blind' else r['dense'][:] if m=='dense' else [r[mode]]
    note=['Silent video, duration %.2f seconds. Each sheet reads across rows from top left. F denotes source frame.'%(r['n']/r['fps']) if views else 'Answer from the question alone. No visual observations are available.',r['question']]
    if hint:note.append(hint)
    if m=='python' and stage==1:
        note.append(program.HELP)
    if result:
        if result['ok']:
            views.append(result);note+=['Your code generated the next sheet. Frame pairs label differences. Executed expression follows.',result['code']]
        else:note.append('The proposed code did not execute. Use only the overview.')
    if mem and stage<=2:note.append('Keep a visual record of the uncertain moments. You can revisit observations after your second inspection.')
    edit=acts[2] if len(acts)>2 else 'A'
    journal=[]
    for j,c in enumerate(acts[:2]):
        raw=r['ops'][c];rev=(edit in ('B','D') if j==0 else edit in ('C','D'))
        val=raw['revision'] if rev else raw
        if any(v['h']==val['h'] for v in views) and rev:val=raw;rev=False
        views.append(val)
        desc='nearby full frames for '+catalog[c] if rev else catalog[c]
        note.append('Next sheet. '+desc+'.')
        if mem:
            journal.append(dict(slot=j+1,selected=c,initial=raw['h'],active=val['h'],version=1+int(rev)))
            note.append('Visual record '+str(j+1)+' version '+str(1+int(rev))+'. Frames '+','.join(map(str,val['ids']))+'.')
    a='ABCD'
    if stage==4:note.append('Give only the single correct option letter A, B, C or D.')
    elif stage==3:
        note.append('Review the two visual records. Choose what to retrieve for final reasoning. A retain both, B replace first with nearby wider frames, C replace second, D replace both. Replacements alternate just before and after each observation. Only the selected versions and the overview will remain. Reply with one action letter A through D.')
    elif m!='python':
        a=allowed(r,acts)
        note+=['Choose one visual operation. Do not answer yet.',' | '.join(c+' '+catalog[c]for c in a),'Give only one action letter from '+a+'.']
    task=dict(id=r['k'],arm=m,phase=stage,hashes=[v['h']for v in views],prompt='\n'.join(note),journal=journal)
    if m!='python' or stage!=1:task['allowed']=a
    if result:task['execution']=result
    return task
def rounds(path):
    bank=json.loads(Path('cases.json').read_text(encoding='utf-8-sig'))
    def make(r,m,stage,idx):
        if m=='memory':return inspect(r,m,stage,'',action(r,idx,m,stage))
        if m in ['direct','adaptive','dense','blind']:return inspect(r,m,4)
        if m=='timeline':
            row=inspect(r,'blind',4)
            row['prompt']=r['timeline']+'\n'+r['question']+'\nGive only the single correct option letter A, B, C or D.'
        else:
            row=inspect(r,'direct',4)
            row['hashes']=[r[m]['h']]
            if m=='identity':row['prompt']='Overlaid track labels R, B, Y, W mean red, blue, yellow, white.\n'+row['prompt']
        row['arm']=m
        return row
    for m,phase in [(a,4)for a in arms[:-1]]+[('memory',i) for i in [1,2,3,4]]:
        idx={(o['id'],o['arm'],o['phase']):o for o in records(path)}
        yield [make(r,m,phase,idx) for k,r in bank.items()if (k,m,phase)not in idx]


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
if __name__=='__main__':host(sys.argv[1])


