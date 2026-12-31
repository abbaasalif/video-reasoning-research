from prepare import *
import csv,collections
def gold(r):
    return str(r['choices'][r['answer_index']] if r['choices'] else r['answer'])
def parse(r,x):
    s=x.strip().upper().replace('*','').strip(' .()\n')
    if r['choices'] and s.splitlines() and s.splitlines()[-1].split()[-1] in ('LEFT','RIGHT','CENTER'):return s.splitlines()[-1].split()[-1].title()
    m=re.search(r'(?<!\w)([ABC])$' if r['choices'] else r'(?<!\w)(\d+)$',s)
    return (r['choices'][ord(m[1])-65] if r['choices'] else m[1]) if m else '?'
tags=['gpt','astra','claude','sonnet','gemini','neon']
ref={r['id']:r for r in rows}
def results():
    out=[]
    for t in ['state']+tags:
        xs=records(Path('solver.jsonl') if t=='state' else Path('runs',t+'.jsonl'))
        fixes={(j['id'],j['arm']):j for j in records(Path('retries',t+'.jsonl'))}
        for x in xs:
            if not x.get('output','x').strip():x=fixes.get((x['id'],x['arm']),x)
            r=ref[x['id']];a=x['pred'] if t=='state' else parse(r,x['output'])
            out.append(dict(id=r['id'],category=r['source_task'],set='development' if dev(r) else ('panel' if subset(r) else 'additional'),agent=r['agent'],system=t,arm=x['arm'],gold=gold(r),pred=a,correct=int(gold(r)==a)))
    return out
def write(path,out):
    with open(path,'w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
cats=list(dict.fromkeys(x['source_task'] for x in rows))
if __name__=='__main__':
    out=results()
    write('predictions.csv',out)
    print('format',[(x['system'],x['id']) for x in out if x['pred']=='?'])
    for t in ['state']+tags:
        for arm in ['direct','matched','dense','rules','blind']:
            v=[x for x in out if x['system']==t and x['arm']==arm and x['set']=='panel']
            if v:print(t,arm,len(v),[sum(x['correct'] for x in v if x['category']==k) for k in cats],sum(x['correct'] for x in v))
    for k in cats:
        v=[x for x in out if x['system']=='state' and x['arm']=='dense' and x['set']!='development' and x['category']==k]
        print(k,len(v),sum(x['correct'] for x in v))
