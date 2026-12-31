from trial import *
from collections import Counter,defaultdict
import csv,numpy as np
names=dict(gpt='GPT-5.4 mini',astra='GPT-6.3 Astra',claude='Sonnet 4.6',sonnet='Sonnet 5.6',gemini='Gemini 3.5 Flash-Lite',neon='Gemini 4 Neon',qwen25='Qwen2.5-VL 3B',qwen3='Qwen3-VL 2B',qwen35='Qwen3.5 4B',qwen4='Qwen4 35B-A3B',smol='SmolVLM2 2.2B',muse='Muse Glimmer 1.5 30B')
core='lookup before after between overlap identity nested joint invariant ambiguous'.split()
extras='edit times states both suffix_before suffix_after'.split()
def data(key):return records(Path(key+'.jsonl'))
def table(key,rows):
    if not rows:return
    with open(key+'.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def read(key):return list(csv.DictReader(open(key+'.csv',encoding='utf-8-sig')))
def parse(text):
    s=text.upper().replace('*','').replace(chr(96),'').strip()
    m=re.search(r'(?:^|\n|\b(?:ANSWER|OPTION|CHOICE|LETTER)(?: IS)?[\s:=]+)\s*[\(\[]?([A-E])[\)\].! ]*(?:(?:IVO|LUZ|MEI|RAJ|RED|BLUE|JADE|GOLD|UNDETERMINED)[.! ]*)?$',s)
    return m[1] if m else '-'
def group(arr,col):
    d=defaultdict(list)
    for a in arr:d[a[col]].append(a)
    return d
def dec(x,l):
    a=parse(x['output'])
    pred=l['order']['ABCDE'.index(a)] if a!='-' else '-'
    hit=int(a==l['target'])
    status='correct' if hit else 'invalid' if a=='-' else 'false abstention' if pred=='?' else 'missed ambiguity' if l['answer']=='?' else 'wrong person'
    return dict(id=l['id'],world=l['world'],size=l['size'],kind=l['kind'],primary=int(l['kind'] in core),target=l['target'],answer=l['answer'],choice=a,prediction=pred,hit=hit,status=status,stop=x['stop'],same_sender=l.get('same_sender',''),tie=l.get('tie',''),moves=len(l.get('transfers',l['path'])) if l['kind'] in ('joint','identity','edit','both','times','states') else '',literal=int(x['output'].strip() in list('ABCDE')))
def stats(tag,subset,z):
    n=len(z)
    return dict(tag=tag,subset=subset,n=n,correct=sum(r['hit'] for r in z),percent=round(100*sum(r['hit'] for r in z)/n,2),invalid=sum(r['choice']=='-' for r in z),abstentions=sum(r['prediction']=='?' for r in z),worlds=len(group(z,'world')))
idx=np.random.default_rng(40819).integers(0,24,(10000,24))
def pair(tag,test,pairs):
    # The 24 worlds are the sampling units. Keep all related questions together.
    v=np.array([[b['hit']-a['hit'] for a,b in pairs if a['world']==i] for i in range(1,25)])
    assert v.ndim==2 and v.shape[1]>0
    eff=v.mean(axis=1)*100
    ci=np.percentile(eff[idx].mean(axis=1),[2.5,97.5])
    return dict(tag=tag,test=test,n=len(pairs),base=sum(a['hit'] for a,b in pairs),comparison=sum(b['hit'] for a,b in pairs),fixed=int((v>0).sum()),lost=int((v<0).sum()),both_correct=sum(a['hit']*b['hit'] for a,b in pairs),same_prediction=sum(a['prediction']==b['prediction'] and a['prediction']!='-' for a,b in pairs),delta_pp=round(eff.mean(),2),low=round(ci[0],2),high=round(ci[1],2))
def summaries(tag,z):
    primary=[r for r in z if r['primary']]
    a=[stats(tag,'primary',primary)]
    for size in [32,96]:
        a.append(stats(tag,str(size),[r for r in primary if r['size']==size]))
    for k in core+extras:
        sub=[r for r in z if r['kind']==k];a.append(stats(tag,k,sub))
        for size,rows in group(sub,'size').items():a.append(stats(tag,k+str(size),rows))
        if k in ['ambiguous','invariant']:
            for same,rows in group(sub,'same_sender').items():a.append(stats(tag,k+('_same' if same else '_different'),rows))
        if k=='overlap':
            for tie,rows in group(sub,'tie').items():a.append(stats(tag,k+('_tie' if tie else '_unique'),rows))
    p={(r['tag'],r['world'],r['size'],r['kind']):r for r in z}
    def match(src,dst,s1=None,s2=None):
        return [(r,p[r['tag'],r['world'],s2 or r['size'],dst]) for r in z if r['kind']==src and (s1==None or r['size']==s1)]
    b=[pair(tag,'scale',sum((match(k,k,32,96) for k in core),[])),pair(tag,'suffix',sum((match(k,'suffix_'+k,32,96) for k in ['before','after']),[]))]
    b.extend(pair(tag,'scale_'+k,match(k,k,32,96)) for k in core)
    for x,y in [('identity','edit'),('joint','times'),('joint','states'),('joint','both'),('times','both'),('states','both')]:
        for size in [None,32,96]:
            b.append(pair(tag,x+'_'+y+('_'+str(size) if size else ''),match(x,y,size)))
    return a,b
def main():
    labels={r['id']:r for r in data('labels')}
    jobs={r['id']:r for r in data('requests')}
    assert labels.keys()==jobs.keys() and len(jobs)==720
    out=[];scores=[];changes=[];coverage=[];usage=[]
    for tag,name in names.items():
        rows=data('runs/'+tag)
        assert len(rows)==len({x['id'] for x in rows})
        for x in rows:assert all(x[k]==v for k,v in jobs[x['id']].items())
        coverage.append(dict(tag=tag,name=name,complete=int(len(rows)==720),received=len(rows),planned=720))
        if len(rows)!=720:continue
        assert len({r['model'] for r in rows})==1
        run=[dict(tag=tag,**dec(x,labels[x['id']])) for x in rows]
        out.extend(run)
        usage.append(dict(tag=tag,model=rows[0]['model'],quant=rows[0].get('quant',''),revision=rows[0].get('revision',''),device=rows[0].get('device','API'),calls=len(rows),input_tokens=sum(r.get('input_tokens',r.get('usage',{}).get('input_tokens',r.get('usage',{}).get('promptTokenCount',0))) for r in rows),output_tokens=sum(r.get('output_tokens',r.get('usage',{}).get('output_tokens',r.get('usage',{}).get('candidatesTokenCount',0)))+r.get('usage',{}).get('thoughtsTokenCount',0) for r in rows),first=min(x['utc'] for x in rows),last=max(x['utc'] for x in rows),stops=json.dumps(Counter(x['stop'] for x in rows))))
        print(tag,'primary',sum(r['hit'] for r in run if r['primary']),'invalid',sum(r['choice']=='-' for r in run),'by task',*[sum(r['hit'] for r in run if r['kind']==k) for k in core+extras])
    for tag,v in group(out,'tag').items():
        a,b=summaries(tag,v);scores+=a;changes+=b
    for name,tags in [('hosted',list(names)[:6]),('open',list(names)[6:]),('all',list(names))]:
        rows=[r for r in out if r['tag'] in tags]
        if len(rows)==len(tags)*720:
            a,b=summaries(name,rows);scores+=a;changes+=b
    table('decisions',out);table('scores',scores);table('effects',changes);table('coverage',coverage);table('usage',usage)
    table('errors',[x for x in out if not x['hit']])
if __name__=='__main__':main()

