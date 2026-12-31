"""Exploratory checks specified in diagnostics.md. No recalibrated answers."""
from itertools import groupby,product
import csv
from collections import Counter
import numpy as np
from score import save
from paired import groups,interval
from questions import PLAN,SIMPLE
from counterfactual import mean
def by_meaning(pairs):
    """Decompose semantic margins within an order, using pairs with opposite required answers."""
    response=[];bias=[];reversal_correct=[];ties=0;ok=0
    for a,b in pairs:
        if int(a['positive']):a,b=b,a
        assert int(a['positive'])==0 and int(b['positive'])==1
        ma=float(a['margin']);mb=float(b['margin'])
        r=(mb-ma)/2;z=(mb+ma)/2
        response.append(r);bias.append(z)
        assert abs(z+r-mb)<1e-12 and abs(z-r-ma)<1e-12
        ties+=int(a['tie'])+int(b['tie'])
        ok+=int(a['ok'])+int(b['ok'])
        reversal_correct.append(int(a['ok'])*int(b['ok']))
        if ma!=0 and mb!=0:assert (r>abs(z))==bool(reversal_correct[-1])
    n=len(pairs)
    assert n in (2,4)
    strict=int(ok==2*n)
    signal=sum(response)/n;constant=sum(bias)/n
    d=(sum(response[::2])-sum(response[1::2]))/n
    b=(sum(bias[::2])-sum(bias[1::2]))/n
    if n==2:
        for j,(v,w)in enumerate(zip(response,bias)):
            assert abs(v-(signal+d*(1-2*j)))<1e-10
            assert abs(w-(constant+b*(1-2*j)))<1e-10
    literal=sum(float(r['correct_gap']) for p in pairs for r in p)/(2*n)
    assert abs(literal-signal)<1e-8
    all_pos=int(min(response)>0)
    dominant=int(any(v>0 and v<abs(h) for v,h in zip(response,bias)))
    return dict(pairs=n,strict=strict,correct=ok,ties=ties,signal=signal,
        mean_word_bias=constant,absolute_word_bias=abs(constant),
        letter_B_bias=b,absolute_letter_bias=abs(b),order_interaction=d,
        absolute_order_interaction=abs(d),minimum_response=min(response),maximum_response=max(response),
        positive_pairs=sum(s>0 for s in response),flat_pairs=sum(s==0 for s in response),
        negative_pairs=sum(s<0 for s in response),all_positive=all_pos,
        any_positive=int(max(response)>0),all_negative=int(max(response)<0),
        positive_mean=int(signal>0),flat_mean=int(signal==0),negative_mean=int(signal<0),
        positive_but_failed=all_pos*(1-strict),
        positive_but_dominated=all_pos*dominant,
        correct_pairs=sum(reversal_correct),all_passed_pairs=int(min(reversal_correct)>0))

def measures(d):
    for task,conditions in PLAN.items():
        for arm in conditions:
            if task in ('axis','lookup'):
                pairs=[(d['x',task,arm,order,rev],d['y',task,arm,order,rev]) for rev,order in product(range(2), repeat=2)]
                yield dict(id=pairs[0][0]['id'],task=task,arm=arm,axis='both',contrast='request',**by_meaning(pairs))
            else:
                for axis in 'xy':
                    pairs=[(d[axis,task,arm,order,0],d[axis,task,arm,order,1]) for order in (0,1)]
                    yield dict(id=pairs[0][0]['id'],task=task,arm=arm,axis=axis,contrast='playback',**by_meaning(pairs))
def summaries(data):
    out=[]
    for (t,arm,x),part in groups(data,'task','arm','axis').items():
        part.sort(key=lambda r:r['id'])
        assert len(part)==160 and len(set(r['id']for r in part))==160
        a=dict(task=t,arm=arm,axis=x,contrast=part[0]['contrast'],videos=160)
        for k in part[0]:
            if k in a or k=='id':continue
            values=[r[k]for r in part]
            if k in ('signal','mean_word_bias','absolute_word_bias','letter_B_bias','absolute_letter_bias',
                     'order_interaction','absolute_order_interaction','minimum_response','maximum_response'):
                a[k]=mean(values)
                if k=='signal':
                    a['lo_signal'],a['hi_signal']=[round(v,7)for v in interval(values)]
            else:a[k]=sum(values)
        assert a['strict']==a['all_passed_pairs']
        assert a['pairs']==a['positive_pairs']+a['flat_pairs']+a['negative_pairs']
        assert a['positive_mean']+a['flat_mean']+a['negative_mean']==a['videos']
        out.append(a)
    return out

def paired_meanings(d):
    comparisons=[('sign','sign',a,a+'_other','ignore_other')for a in ('xy','yx')]
    for a in SIMPLE:
        comparisons.extend([('endpoint',t,a,a,'invert' if t=='opposite'else 'preserve')for t in ('rename','opposite','rephrase_end')])
        comparisons.append(('direction','rephrase_dir',a,a,'preserve'))
        comparisons.append(('direction','endpoint',a,a,'map_direction'))
    for axis in 'xy':
        for t1,t2,a1,a2,kind in comparisons:
            pairs=[(d[axis,t1,a1,o,r],d[axis,t2,a2,o,r])for o,r in product(range(2),repeat=2)]
            head=pairs[0][0];opp=kind=='invert'
            for r,s in pairs:
                assert (r['positive']!=s['positive'])==opp
                assert (r['ok']==s['ok'])==((r['pick']!=s['pick'])==opp)
            success=[int(r['ok'])for r,s in pairs];alternative=[int(s['ok'])for r,s in pairs]
            unchanged=sum(r['pick']==s['pick']for r,s in pairs)
            obeys=(4-unchanged if opp else unchanged)
            gap_delta=sum(float(r['correct_gap'])-float(s['correct_gap'])for r,s in pairs)/4
            yield dict(id=head['id'],axis=axis,task=t1,alternative=t2,arm=a1,alternative_arm=a2,relation=kind,agree=int(head['agree']),
                     presentations=4,both_correct=sum(a*b for a,b in zip(success,alternative)),
                     first_only=sum(a>b for a,b in zip(success,alternative)),second_only=sum(a<b for a,b in zip(success,alternative)),
                     both_wrong=sum(a==b==0 for a,b in zip(success,alternative)),same_meaning_index=unchanged,
                     changed=4-unchanged,expected_relation=obeys,consistent_all=int(obeys==4),both_strict=min(success+alternative),
                     mean_original_minus_variant=gap_delta,other_aligned=(2*int(head['agree'])-1)*gap_delta if kind=='ignore_other'else'')

def consistency(data):
    out=[]
    cols=('axis','task','alternative','arm','alternative_arm','relation')
    for key,rs in groups(data,*cols).items():
        assert len(rs)==160
        line=dict(zip(cols,key));line['n']=len(rs)
        for k in rs[0]:
            if k in cols or k in ('id','agree'):continue
            if k in ('mean_original_minus_variant','other_aligned'):
                if rs[0][k]=='':line[k]='';continue
                line[k]=mean([r[k]for r in rs])
            else:line[k]=sum(r[k]for r in rs)
        assert line['both_correct']+line['first_only']+line['second_only']+line['both_wrong']==640
        assert line['both_correct']+line['both_wrong']==line['expected_relation']
        out.append(line)
    return out
def analyze():
    data=[];pairs=[]
    with open('choices.csv',newline='',encoding='utf8')as f:
        for k,rows in groupby(csv.DictReader(f),key=lambda r:r['id']):
            d={(r['axis'],r['task'],r['arm'],int(r['order']),int(r['rev'])):r for r in rows}
            assert len(d)==592
            data.extend(measures(d));pairs.extend(paired_meanings(d))
    summary=summaries(data);relations=consistency(pairs)
    assert len(data)==141*160 and len(summary)==141
    assert len(pairs)==44*160 and len(relations)==44
    assert sum(r['pairs']for r in summary)*2==94720
    save('preference_by_video.csv',data);save('preferences.csv',summary)
    save('relation_by_video.csv',pairs);save('relations.csv',relations)
    print('Checked',len(summary),'sets of score changes and',len(relations),'question pairs')
if __name__=='__main__':analyze()
