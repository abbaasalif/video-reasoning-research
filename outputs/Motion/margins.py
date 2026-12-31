"""Exploratory paired logit analysis of saved choices. No new queries or fitted thresholds.

All score differences below are raw next-token logits. Positive answer means
right, down, or last frame. Within-case averages balance both option orders
and both directions. Each matched comparison holds videos and wording fixed.
"""
import csv,json
from pathlib import Path
import numpy as np
from analysis import group,sample
def read(name):
    with open(name,encoding='utf8',newline='')as f:return list(csv.DictReader(f))
def save(name,rows):
    with open(name,'w',encoding='utf8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def mean(vals):return sum(vals)/len(vals)
def margin(row,method):
    # The positive direction is the second option before swapping.
    out=float(row[method+'_B'])-float(row[method+'_A'])
    diff=-out if int(row['order']) else out
    assert out==0 or int(row[method+'_positive'])==int(diff>0)
    return diff
def summary(block,field):
    per_video=group(block,'video')
    assert len({len(x)for x in per_video.values()})==1
    before=[mean([x[field]for x in per_video[k]])for k in sorted(per_video)]
    values=np.array(before,dtype=float)
    low,high=np.percentile(values[sample(len(values))].mean(axis=1),[2.5,97.5])
    return {field:round(float(values.mean()),5),field+'_lo':round(float(low),5),
            field+'_hi':round(float(high),5),field+'_above_zero':int((values>0).sum()),
            field+'_at_zero':int((values==0).sum())}
def build():
    labels=json.loads(Path('labels.json').read_bytes())
    tests=read('trials.csv')
    names=json.loads(Path('runtime.json').read_bytes())['arms']
    rows=[];out=[]
    for (panel,video,ident,axis,form),rs in group(tests,'panel','video','id','axis','form').items():
        assert len(rs)==4 and len({(r['order'],r['rev'])for r in rs})==4
        assert sum(int(r['positive'])for r in rs)==2
        x,y=labels[ident]['displacement']
        part='same' if x*y>0 else 'different' if x*y<0 else 'zero'
        for a in names:
            d=[margin(r,a)for r in rs]
            truth=[1 if r['positive']=='1'else -1 for r in rs]
            bias=mean(d)
            evidence=mean([v*t for v,t in zip(d,truth)])
            right=mean([z for z,t in zip(d,truth)if t==1])
            left=mean([z for z,t in zip(d,truth)if t==-1])
            assert abs(evidence-(right-left)/2)<1e-10
            for v,t,r in zip(d,truth,rs):
                correct=r['truth']
                other='A' if correct=='B' else 'B'
                assert abs(v*t-(float(r[a+'_'+correct])-float(r[a+'_'+other])))<1e-9
            rows.append(dict(panel=panel,video=video,id=ident,axis=axis,form=form,components=part,
                      arm=a,positive_margin=bias,correct_margin=evidence,
                      when_positive=right,when_negative=left,
                      exact_minus_wrong=mean([(margin(r,'exact')-margin(r,'wrong'))*t for r,t in zip(rs,truth)])if a=='exact'else '',
                      strict=int(all(r[a]==r['truth'] for r in rs))))
    assert len(rows)==896*len(names)
    for (panel,axis,form,a),rs in group(rows,'panel','axis','form','arm').items():
        for parts in (['all','same','different']if panel=='main'else ['all']):
            selected=[r for r in rs if parts=='all'or r['components']==parts]
            if not selected:continue
            s=dict(panel=panel,axis=axis,form=form,components=parts,arm=a,
                   cases=len(selected),recordings=len({r['video']for r in selected}),
                   strict=sum(r['strict']for r in selected))
            for field in ('positive_margin','correct_margin','exact_minus_wrong'):
                if field=='exact_minus_wrong'and a!='exact':continue
                s.update(summary(selected,field))
            s['when_positive']=round(mean([r['when_positive']for r in selected]),5)
            s['when_negative']=round(mean([r['when_negative']for r in selected]),5)
            out.append(s)
            if a=='exact'and parts=='all':
                print(panel,axis,form,s['recordings'],s['positive_margin'],s['correct_margin'],
                    s['exact_minus_wrong'],s['exact_minus_wrong_lo'],s['exact_minus_wrong_hi'],
                    s['exact_minus_wrong_above_zero'],s['exact_minus_wrong_at_zero'])
    save('margins.csv',rows)
    out.sort(key=lambda r:(r['panel'],r['axis'],r['form'],r['components'],r['arm']!='exact',r['arm']))
    save('margin_totals.csv',out)
if __name__=='__main__':build()
