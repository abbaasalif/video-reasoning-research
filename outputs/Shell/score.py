from core import *
import csv,collections
def save(f,rows):
    with open(f,'w',encoding='utf8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
by={r['id']:r for r in rows}
N=['Left','Center','Right']
logs={k:json.loads(Path('paths',k+'.json').read_text()) for k in keys}
old={x['id']:x['pred'] for x in records(src/'solver.jsonl') if x['arm']=='dense' and x['id'] in keys}
greedy={x['id']:x['greedy'] for x in records(Path('ablation.jsonl'))}
def gold(k):return by[k]['choices'][by[k]['answer_index']]
def record(k):
    r=logs[k];s=r['start']
    ans=lambda a:N[a.index(s)]
    seq=[0,1,2]
    for _,a in r['swaps']:seq[a],seq[a+1]=seq[a+1],seq[a]
    assert seq==r['end']
    return dict(id=k,source='real' if real(k) else 'rotating',dev=int(dev(k)),panel=int(k in panel),gold=gold(k),start=N[s],original=old[k],greedy=ans(greedy[k]),forward=ans(r['forward']),backward=ans(r['reverse']),verified=ans(r['end']),same_target=int(ans(r['forward'])==ans(r['reverse'])),same_permutation=int(r['forward']==r['reverse']),conflicts=sum(z[2] for z in r['segments']),segments=len(r['segments']),unstable_frames=r['disagree'],frames=len(r['track']),swaps=len(r['swaps']))
base={k:record(k) for k in keys}
methods=['original','greedy','forward','backward','verified']
arms=['direct','dense','tracked','segments']
host='gpt astra claude sonnet gemini neon'.split()
gpu='qwen25 qwen3 qwen35 qwen4 smol muse'.split()
tags=host+gpu
names=['GPT-5.4 mini','GPT-6.3 Astra','Claude Sonnet 4.6','Claude Sonnet 5.6','Gemini 3.5 Flash-Lite','Gemini 4 Neon','Qwen2.5-VL 3B','Qwen3-VL 2B','Qwen3.5 4B','Qwen4 35B-A3B','SmolVLM2 2.2B','Muse Glimmer 1.5 30B']
def parse(k,s):
    s=s.strip().upper().replace('*','').strip(' .\n()')
    if s.split() and s.split()[-1] in ('LEFT','RIGHT','CENTER'):return s.split()[-1].title()
    m=re.search(r'(?<!\w)([ABC])$',s)
    return by[k]['choices'][ord(m[1])-65] if m else '?'
def get(t):
    fix={(r['id'],r['arm']):r for r in records(Path('retries',t+'.jsonl'))}
    out=[]
    for r in records(Path('runs',t+'.jsonl')):
        k,a=r['id'],r['arm']
        if (k,a) in fix:r=fix[k,a]
        pred=parse(k,r['output']);ref=base[k]['original' if a=='dense' else 'verified'] if a!='direct' else ''
        out.append(dict(id=k,source=base[k]['source'],tag=t,model=r['model'],arm=a,gold=gold(k),pred=pred,correct=int(pred==gold(k)),implied=ref,follows=int(pred==ref) if ref else '',stop=r['stop'],retry=int((k,a) in fix)))
    return out
if __name__=='__main__':
    save('tracking.csv',list(base.values()))
    for R in [False,True]:
        for P in [False,True]:
            v=[x for k,x in base.items() if not dev(k) and real(k)==R and (not P or k in panel)]
            print(R,P,len(v),[sum(x[a]==x['gold'] for x in v) for a in methods],[(len([x for x in v if x['same_target']==m]),sum(x['verified']==x['gold'] for x in v if x['same_target']==m)) for m in [1,0]])
        print([(k,x['gold'],x['verified'],x['conflicts']) for k,x in base.items() if real(k)==R and not dev(k) and x['gold']!=x['verified']])
    out=[]
    for t in tags:
        v=get(t);out+=v
        if not v:continue
        print(t,len(v),[sum(x['correct'] for x in v if x['arm']==a) for a in arms],[(x['arm'],x['id'],x['stop']) for x in v if x['pred']=='?'])
    save('predictions.csv',out)
