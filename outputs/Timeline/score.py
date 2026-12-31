from trial import *
from collections import Counter,defaultdict
import csv,numpy as np
names=dict(gpt='GPT-5.4 mini',astra='GPT-6.3 Astra',claude='Sonnet 4.6',sonnet='Sonnet 5.6',gemini='Gemini 3.5 Flash-Lite',neon='Gemini 4 Neon',qwen25='Qwen2.5-VL 3B',qwen3='Qwen3-VL 2B',qwen35='Qwen3.5 4B',qwen4='Qwen4 35B-A3B',smol='SmolVLM2 2.2B',muse='Muse Glimmer 1.5 30B')
arms=['image','ordered','shuffled','lookup']
kinds=['before','after','between','repeat']
def data(key):return records(Path(key+'.jsonl'))
def table(key,rows):
    if not rows:return
    with open(key+'.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def parse(s):
    # Only a final option line or an explicit final answer at the end. No scanning intermediate letters.
    t=s.upper().strip().replace('*','').replace(chr(96),'').strip()
    m=re.search(r'(?:^|\n|(?:\b(?:FINAL )?ANSWER(?: IS)?\s*[:=]?\s*))\s*[\(\[]?([A-E])[\)\].! ]*$',t)
    if not m:m=re.search(r'(?:^|\n)\s*([A-D])[.): -]+\s*(?:RED|GREEN|BLUE|YELLOW)[.! ]*$',t)
    return m[1] if m else '?'
def groups(rows,f):
    d=defaultdict(list)
    for x in rows:d[x[f]].append(x)
    return d
def counts(z,arm):return sum(r[arm]==r['target'] for r in z)
def summarize(tag,subset,z,cols):
    row=dict(tag=tag,subset=subset,n=len(z),clusters=len(groups(z,'scene')))
    for arm in arms:
        row[arm]=counts(z,arm) if arm in cols else ''
        row[arm+'_invalid']=sum(x[arm]=='?' for x in z) if arm in cols else ''
    return row
def contrast(tag,subset,z,a,b):
    A=np.array([int(r[a]==r['target']) for r in z])
    B=np.array([int(r[b]==r['target']) for r in z])
    g=list(groups(z,'scene').values())
    v=np.array([counts(c,b)-counts(c,a) for c in g])
    sz=np.array([len(c) for c in g])
    idx=np.random.default_rng(24095).integers(len(g),size=(10000,len(g)))
    lo,hi=np.percentile(100*v[idx].sum(1)/sz[idx].sum(1),[2.5,97.5]).round(2)
    return dict(tag=tag,subset=subset,baseline=a,treatment=b,n=len(z),clusters=len(g),both=int((A*B).sum()),fixed=int((B>A).sum()),lost=int((B<A).sum()),neither=int(((A+B)==0).sum()),delta_pp=round(100*(B-A).mean(),2),lo=lo,hi=hi)
def stats():
    lab={r['id']:r for r in data('labels')}
    jobs={(r['id'],r['arm']):r for r in data('requests')+data('lookup')}
    out=[];fixed=[];coverage=[];usage=[];raw=[];sensitivity=[]
    for tag,model in names.items():
        d={};fx={}
        for folder in ['runs','control','expanded','checks','fixed']:
            arr=data(folder+'/'+tag)
            if arr:
                usage.append(dict(tag=tag,stage=folder,n=len(arr),model=arr[0]['model'],quant=arr[0].get('quant',''),inputs=sum(x.get('input_tokens',x.get('usage',{}).get('input_tokens',x.get('usage',{}).get('promptTokenCount',0))) for x in arr),outputs=sum(x.get('output_tokens',x.get('usage',{}).get('output_tokens',x.get('usage',{}).get('candidatesTokenCount',0)))+x.get('usage',{}).get('thoughtsTokenCount',0) for x in arr),first=min(x['utc'] for x in arr),last=max(x['utc'] for x in arr)))
            if folder=='checks':continue
            for x in arr:
                if folder=='fixed':
                    x=dict(x,arm=x['arm'].removeprefix('fixed_'))
                key=x['id'],x['arm']
                assert all(x[k]==v for k,v in jobs[key].items())
                ans=parse(x['output'])
                if ans=='E' and lab[key[0]]['source']=='controlled':ans='?'
                if folder=='fixed':
                    assert key not in fx
                    fx[key]=ans
                elif folder!='expanded':
                    assert key not in d
                    d[key]=ans
                else:assert key in d
                raw.append(dict(tag=tag,stage=folder,id=key[0],arm=key[1],target=lab[key[0]]['target'],answer=ans,correct=int(ans==lab[key[0]]['target']),stop=x['stop'],valid=int(ans!='?'),literal=int(x['output'].strip().upper()==ans and ans!='?')))
        err=data('events/'+tag)
        full=d.keys()==jobs.keys()
        coverage.append(dict(tag=tag,model=model,received=len(d),planned=len(jobs),complete=int(full),fixed=len(fx),last_error=(str(err[-1]['status'])+' '+err[-1]['reason']) if err and not full else ''))
        if not full:continue
        expanded={(x['id'],x['arm']):parse(x['output']) for x in data('expanded/'+tag)}
        for uid,l in lab.items():
            r=dict(tag=tag,**l)
            for arm in arms:
                r[arm]=d.get((uid,arm),'')
                r[arm+'_expanded']=expanded.get((uid,arm),r[arm])
            out.append(r)
            if fx:
                assert fx.keys()==jobs.keys()
                v=dict(tag=tag,**l)
                for arm in arms:v[arm]=v[arm+'_expanded']=fx.get((uid,arm),'')
                fixed.append(v)
    table('coverage',coverage);table('usage',usage);table('answers',raw)
    if not out:return
    report(out,'')
    corrected=[]
    for r in out:
        s=r.copy()
        for a in arms:s[a]=s[a+'_expanded']
        corrected.append(s)
    report(corrected,'expanded_')
    if fixed:report(fixed,'fixed_')
def report(out,prefix):
    table(prefix+'decisions',out)
    sums=[];diff=[];paired=[];sensitivity=[]
    for tag,z in [('all',out),*groups(out,'tag').items()]:
        syn=[x for x in z if x['source']=='controlled'];real=[x for x in z if x['source']!='controlled']
        subsets={'controlled':syn,'real':real,**groups(syn,'kind'),**groups(real,'source'),'fresh':[x for x in syn if int(x['scene'][1:])>12],'legacy':[x for x in syn if int(x['scene'][1:])<=12]}
        for n in range(1,5):subsets['distance'+str(n)]=[x for x in syn if x['kind'] in ['before','after'] and x['n']==n]
        for n in [2,3]:subsets['repeat'+str(n)]=[x for x in syn if x['kind']=='repeat' and x['n']==n]
        for subset,v in subsets.items():
            if not v:continue
            ctrl=v[0]['source']=='controlled'
            sums.append(summarize(tag,subset,v,arms if ctrl else arms[:3]))
            for a,b in [('image','ordered'),('ordered','shuffled')]+([('ordered','lookup')] if ctrl else []):
                diff.append(contrast(tag,subset,v,a,b))
            if subset in ['real','controlled']:
                for arm in arms if ctrl else arms[:3]:
                    ss=[r for r in v if r[arm]!='?']
                    sensitivity.append(dict(tag=tag,subset=subset,arm=arm,n=len(v),correct=counts(v,arm),valid=len(ss),expanded=counts(v,arm+'_expanded')))
        for subset,v in [('real',real),('controlled',syn)]:
            pairs=defaultdict(list)
            for r in v:
                if r['kind'] in ('before','after'):pairs[r['tag'],r['key']].append(r)
            pp=[p for p in pairs.values() if len(p)==2 and (p[0]['color']!=p[1]['color'] if subset=='controlled' else p[0]['target']!=p[1]['target'])]
            paired.append(dict(tag=tag,subset=subset,n=len(pp),**{a:sum(counts(p,a)==2 for p in pp) for a in arms[:3]}))
    for f,rows in [('scores',sums),('effects',diff),('direction_pairs',paired),('sensitivity',sensitivity)]:table(prefix+f,rows)
    for x in sums:
        if x['subset']=='controlled':print(prefix,x['tag'],[x[arm] for arm in arms],[x[arm+'_invalid'] for arm in arms])
if __name__=='__main__':stats()
