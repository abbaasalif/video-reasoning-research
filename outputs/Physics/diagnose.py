"""Secondary analyses only. Do not alter primary decisions, ranking or model actions."""
from score import *
from audit import extra
def readcsv(path):
    with open(path+'.csv',encoding='utf8')as f:return list(csv.DictReader(f))
def main():
    rows=readcsv('trials')
    runs={(t,q['id'],q['arm']):q for t in tags for q in records(Path('runs',t+'.jsonl'))if q['phase']==4}
    idx={(r['tag'],r['clip'],r['arm']):r for r in rows}
    details=[];summary=[];controls=[];end=[];cross=[]
    scored=[tag for tag in tags if any(row['tag']==tag for row in rows)]
    for tag in scored:
        for k,w in labels.items():
            case=[idx[tag,k,a]for a in ['direct','adaptive','dense','memory','event','identity']]
            seen=sum(int(r['correct'])for r in case)
            timeline=idx[tag,k,'timeline']
            cross.append(dict(tag=tag,cohort=timeline['cohort'],query=w['query'],clip=k,visual_correct=seen,all_visual_fail=int(seen==0),timeline=int(timeline['correct']),rescued=int(seen==0 and timeline['correct']=='1'),persistent=int(seen==0 and timeline['correct']=='0'),visual_and_timeline_fail=int(timeline['correct']=='0' and seen!=6),perfect_visual=int(seen==6),manual_inputs_all_fail=int(all(r['correct']=='0' for r in case[:4]))))
    for r in rows:
        k=r['clip'];w=labels[k];times=np.array(load('truth/'+k+'.json')['crossings'])
        tag=r['tag'];m=r['arm'];ref=w['ref'];pred=COLORS.index(w['choices']['ABCD'.index(r['pred'])])if r['pred']else -1
        audited=extra(runs[tag,k,m],w['question'])
        seq=np.argsort(times[:,1]).tolist()
        if r['correct']=='1':err='correct'
        elif pred<0:err='invalid'
        elif w['query']=='duration':
            err='chose last finisher' if pred==seq[-1] else 'chose shortest duration' if pred==np.argmin(times[:,1]-times[:,0]) else 'other duration error'
        else:
            d=(seq.index(pred)-seq.index(ref))*(1 if w['query']=='after'else -1)
            err='chose anchor'if d==0 else 'opposite neighbor'if d==-1 else 'skipped neighbor'if d>1 else 'other side'
        details.append(dict(tag=tag,cohort=r['cohort'],query=w['query'],clip=k,arm=m,pred=r['pred'],reference=w['answer'],audit=audited or '',strict=int(r['correct']),audit_correct=int(audited==w['answer']),pattern=err))
    for team in ['all','hosted','open']+scored:
        for arm in arms:
            rr=[r for r in details if team in ('all',r['tag'],r['cohort'])and r['arm']==arm]
            if rr:summary.append(dict(model=team,arm=arm,n=len(rr),correct=sum(r['strict']for r in rr),audited=sum(r['audit_correct']for r in rr),invalid=sum(not r['pred']for r in rr),recovered=sum(bool(r['audit'])and not r['pred']for r in rr)))
    for t in ['astra','sonnet','neon']:
        answers=records(Path('controls',t+'.jsonl'))
        assert len({(q['id'],q['arm'])for q in answers})==len(answers)==48
        for q in answers:
            k=q['id'];a=q['arm'];h,=q['hashes']
            assert q['prompt']==runs[t,k,'direct']['prompt']and hashlib.sha256(Path('controls',h+'.jpg').read_bytes()).hexdigest()==h
            pred=parse(q);ref=labels[k]['answer'];controls.append(dict(tag=t,clip=k,query=labels[k]['query'],arm=a,pred=pred or '',reference=ref,correct=int(pred==ref),invalid=int(not pred),image=h))
        for a in ['endpoints','masked']:
            ss=[r for r in controls if r['arm']==a and r['tag']==t]
            end.append(dict(tag=t,arm=a,n=len(ss),correct=sum(r['correct']for r in ss),invalid=sum(r['invalid']for r in ss)))
    for n,s in [('cross_method',cross),('error_types',details),('sensitivity',summary),('control_trials',controls),('control_scores',end)]:dump(n,s)
    print('Six visual failures, rescued by timeline, persistent',*[sum(r[key]for r in cross)for key in ['all_visual_fail','rescued','persistent']])
if __name__=='__main__':main()
