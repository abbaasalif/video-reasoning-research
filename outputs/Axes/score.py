"""E36 offline scoring. Choices come from saved logits. References come from saved mask centers."""
from pathlib import Path
import json,csv,hashlib,math,re
from itertools import groupby
from collections import Counter,defaultdict
import numpy as np
from paired import groups,interval,paired,holm
from questions import PLAN,prompt,blocks,versions
def load(path):return json.loads(Path(path).read_bytes())
def dump(path,obj):Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):
    with open(path,newline='',encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def save(path,rows):
    with open(path,'w',newline='',encoding='utf8')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def raw():
    with open('predictions.jsonl',encoding='utf8')as f:
        for l in f:yield json.loads(l)
def score_row(r,g):
    k=r['id'];axis=r['axis'];task=r['task'];arm=r['arm'];order=r['order'];rev=r['rev']
    first,last=g['centers'][::14] if not rev else g['centers'][::-14]
    change=[b-a for a,b in zip(first,last)]
    sign=int(change[axis]>0)
    positive=axis if task in ('axis','lookup')else sign^int(task=='opposite')
    truth='AB'[positive^order]
    a,b=map(float,r['scores'])
    assert math.isfinite(a)and math.isfinite(b)
    answer='B'if b>a else'A'
    assert answer==r['answer']
    pick=int(b>a)^order
    margin=(b-a)if order==0 else (a-b)
    text=r['prompt'];opts=re.findall(r'^[AB]\. (.+)$',text,re.M)
    assert len(opts)==2
    if task=='axis':assert opts[positive^order]==('horizontal','vertical')[axis]
    if task=='lookup':assert opts[positive^order]==f'{change[axis]:+.3f}'
    if task=='sign':assert opts[positive^order]==('negative','positive')[sign]
    if task in ('direction','rephrase_dir'):assert opts[positive^order]==(('left','right'),('up','down'))[axis][sign]
    if task in ('endpoint','opposite','rename','rephrase_end'):
        names=['start','end']if task=='rename'else['first frame','last frame']
        assert opts[positive^order]==names[sign^int(task=='opposite')]
    assert r['sheet']==g['sheet']
    return dict(id=k,source=g['source'],cell=g['cell'],axis='xy'[axis],task=task,arm=arm,order=order,rev=rev,
        agree=int(change[0]*change[1]>0),larger=int(abs(change[axis])>abs(change[1-axis])),
        requested=round(change[axis],6),other=round(change[1-axis],6),A=opts[0],B=opts[1],
        truth=truth,answer=answer,word=opts[int(b>a)],wanted=opts[positive^order],ok=int(answer==truth),
        tie=int(a==b),ok_B=int('AB'[int(b>=a)]==truth),positive=positive,pick=pick,
        logit_A=a,logit_B=b,margin=margin,correct_gap=margin*(2*positive-1))
def case(rs):
    assert [(r['order'],r['rev'])for r in rs]==list(versions())
    head=rs[0]
    assert all((r['task'],r['arm'],r['axis'],r['id'])==(head['task'],head['arm'],head['axis'],head['id'])for r in rs)
    assert [r['positive']for r in rs]==[head['positive']^int(i%2==1 and head['task']not in ('lookup','axis')) for i in range(4)]
    row={k:head[k]for k in ['id','source','cell','axis','task','arm','agree','larger','requested','other']}
    total=lambda k:sum(r[k]for r in rs)
    seq=lambda k:''.join(str(r[k])for r in rs)
    swap=sum(rs[i]['pick']!=rs[i+2]['pick']for i in (0,1))
    changed=sum(rs[i]['pick']!=rs[i+1]['pick']for i in (0,2))
    return dict(**row,strict=int(total('ok')==4),correct=total('ok'),strict_B=int(total('ok_B')==4),
        ties=total('tie'),truth=seq('truth'),answers=seq('answer'),picks=seq('pick'),wanted=seq('positive'),
        original_pair=rs[0]['ok']*rs[1]['ok'],swapped_pair=rs[2]['ok']*rs[3]['ok'],
        playback_changes=changed,option_changes=swap,constant_pos=int(total('pick')==4),constant_neg=int(total('pick')==0),
        pos=total('pick'),positive_bias=total('margin')/4,correct_gap=total('correct_gap')/4,
        gap_forward=(rs[0]['margin']+rs[2]['margin'])/2,gap_reverse=(rs[1]['margin']+rs[3]['margin'])/2)
def summarize(cases):
    summary=[]
    for (axis,task,arm),rs in groups(cases,'axis','task','arm').items():
        assert len(rs)==len({r['id']for r in rs})==160
        n=len(rs)
        total=lambda k:sum(r[k]for r in rs)
        strict=total('strict')
        contrast=task not in ('axis','lookup')
        good=[r for r in rs if int(r['wanted'][0])==1]
        lo,hi=interval(np.array([r['strict']*100 for r in rs]))
        summary.append(dict(axis=axis,task=task,arm=arm,videos=n,strict=strict,percent=round(100*strict/n,4),
           low_percent=round(lo,4),high_percent=round(hi,4),strict_B=total('strict_B'),
           decisions=n*4,correct=total('correct'),individual_percent=round(25*total('correct')/n,4),
           ties=total('ties'),original_pair=total('original_pair'),swapped_pair=total('swapped_pair'),
           reversal_changes=total('playback_changes'),swap_changes=total('option_changes'),positive_choices=total('pos'),
           always_positive=total('constant_pos'),always_negative=total('constant_neg'),
           avg_positive_gap=round(total('positive_bias')/n,6),avg_correct_gap=round(total('correct_gap')/n,6),
           correct_gap_above_zero=sum(r['correct_gap']>0 for r in rs),correct_gap_tie=sum(r['correct_gap']==0 for r in rs)))
    assert len(summary)==148
    return summary
def score():
    info=load('runtime.json');labels=load('labels.json')
    assert info['complete']and info['videos']==160 and info['decisions']==94720
    assert sha('predictions.jsonl')==load('receipt.json')['sha256']
    assert all(sha(k)==v for k,v in load('preflight.json')['hashes'].items())
    seen=set();cases=[]
    with open('choices.csv','w',encoding='utf8',newline='')as f:
        w=None
        for key,rows in groupby(raw(),key=lambda r:r['id']):
            assert key not in seen;seen.add(key)
            g=labels[key]
            expected={(a,t,m,o,r)for a,t,m in blocks()for o,r in versions()}
            byblock=defaultdict(list)
            for r in rows:
                pos=tuple(r[k]for k in ('axis','task','arm','order','rev'));expected.remove(pos)
                assert prompt([g['centers'][0],g['centers'][-1]],*pos)in r['prompt']
                row=score_row(r,g)
                if not w:
                    w=csv.DictWriter(f,fieldnames=list(row));w.writeheader()
                w.writerow(row)
                byblock[pos[:3]].append(row)
            assert not expected
            for rs in byblock.values():
                cases.append(case(sorted(rs,key=lambda r:(r['order'],r['rev']))))
    assert seen==set(labels)and len(cases)==23680
    summary=summarize(cases)
    save('cases.csv',cases);save('results.csv',summary)
    print(len(cases),'cases and',sum(r['decisions']for r in summary),'choices checked.')
    return cases
if __name__=='__main__':score()
