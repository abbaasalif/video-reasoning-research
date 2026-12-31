from benchmark import *
import csv,math
def save(file,rows):
    with open(file+'.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def parse(out,k):
    pat=r'[A-Z]{8}' if k in ('code','word') else r'\d+,\d+'
    for line in [out]+out.splitlines()[::-1]:
        if re.fullmatch(pat,norm(line)):return norm(line)
    return '?'
def gemini():
    for line in Path('gemini_boards.txt').read_text().splitlines():
        file,*answers=line.split('|')
        ids=json.loads(Path('boards',file+'.json').read_text())
        assert len(ids)==len(answers)==8
        for i,a in zip(ids,answers):
            yield dict(id=i,arm=file[:-1],output=a,model='Gemini Auto')
def score():
    ref={x['id']:x for x in items()}
    pred=[];summ=[];effect=[]
    for tag in ['gpt','claude','qwen','qwen3','matched2','matched3','counts','gemini_web','actions','functions','reasoning','claude_low']:
        if tag=='gemini_web':
            if not Path('gemini_boards.txt').exists():continue
            rows=gemini()
        else:rows=map(json.loads,Path(tag+'.jsonl').read_text().splitlines())
        if tag=='claude':
            rows=list(rows)
            done={(x['id'],x['arm']) for x in rows}
            rows.extend(x for x in map(json.loads,Path('timeouts.jsonl').read_text().splitlines()) if (x['id'],x['arm']) not in done)
        d={}
        for r in rows:
            if r['arm']=='coding':continue
            i=r['id'];a=r['arm'];k=ref[i]['kind'];gt=ref[i]['answer']
            assert i not in d.setdefault(a,{})
            y=parse(r['output'],k)
            if r.get('status')=='timeout':y='timeout'
            if r['output']=='[output limit]':y='limit'
            d[a][i]=int(y==gt)
            pred.append(dict(run=tag,id=i,arm=a,kind=k,answer=gt,prediction=y,correct=int(y==gt),strict=int(norm(r['output'])==gt),invalid=int(y in ('?','timeout','limit'))))
        for a in sorted(d):
            z=d[a]
            hit=sum(z.values());n=len(z)
            x=dict(run=tag,arm=a,n=n,hits=hit,pct=round(100*hit/n,2))
            for k in ('word','count','code','split'):
                g=[v for i,v in z.items() if ref[i]['kind']==k]
                x[k]=str(sum(g))+'/'+str(len(g))
            summ.append(x)
        base={'functions':'text_equal','actions':'optional'}.get(tag,'video')
        if tag=='gpt':original=d['video']
        if tag=='reasoning':
            base='gpt_none'
            d[base]=original
            d['medium']=d['video']
        for a in ['grid','opencv','repeat','whole','reverse','images','guided','api_equal','medium']:
            if a not in d:continue
            b=d[base];z=d[a];ids=b.keys()&z.keys()
            wins=sum(z[i]>b[i] for i in ids);loss=sum(z[i]<b[i] for i in ids)
            n=wins+loss
            p=min(1,2*sum(math.comb(n,k) for k in range(min(wins,loss)+1))/2**n)
            both=sum(z[i]*b[i] for i in ids)
            effect.append(dict(run=tag,baseline=base,alternative=a,n=len(ids),both=both,alternative_only=wins,baseline_only=loss,neither=len(ids)-wins-loss-both,delta_pp=round(100*(wins-loss)/len(ids),2),mcnemar_two_sided=round(p,7)))
    save('predictions',sorted(pred,key=lambda x:(x['run'],x['id'],x['arm'])))
    save('summary',summ);save('paired',effect)
    print(Path('summary.csv').read_text(encoding='utf-8-sig'))
    print('unparsed',sum(x['invalid'] for x in pred))
if __name__=='__main__':score()
