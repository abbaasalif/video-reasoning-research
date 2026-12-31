"""Offline unit tests on artificial arrays only. These arrays never enter the evaluation."""
from preflight import independent_reference
from prepare import measure,canvas
from prompts import conditions,stimulus,ARMS
from analysis import contrast,signflip
from itertools import product
from unittest.mock import patch
import numpy as np
def paired_design():
    # In-memory scoring fixtures only. Never create evidence files for these tests.
    import score
    from measure import point_info
    rows=[]
    for panel,target_ids,axes in [('main',['m'],[0,1]),('opposite',['a','b'],[1])]:
        for key in target_ids:
            for r in conditions(axes):
                if r['arm']!='image':continue
                sign=int((key!='b')!=bool(r['rev']))
                little=dict(id=key,video=panel,panel=panel,source=panel,object=1,axis='xy'[r['axis']],
                    form=r['form'],rev=r['rev'],order=r['order'],truth='AB'[sign^r['order']],
                    positive=sign,estimate_sign_ok=0,guided_sign_ok=1,both_inside=0)
                for arm in ARMS:
                    a=sign if arm in ('exact','guided','explicit_exact')else 1-sign
                    letter='AB'[a^r['order']]
                    little.update({arm:letter,arm+'_positive':a,arm+'_ok':int(a==sign),arm+'_tie':0,arm+'_b_ok':int(a==sign)})
                rows.append(little)
    with patch.object(score,'write_table')as writer:
        cases=score.strict_cases(rows)
        assert len(cases)==8 and all(c['exact']==1 and c['estimate']==0 and c['wrong']==0 for c in cases)
        stats=list(score.summary_rows(cases))
        assert all(r['strict']==r['cases']and r['correct']==r['responses']for r in stats if r['arm']=='exact')
        changes=list(score.effects(cases,rows))
        assert all(r['delta_pp']==100 for r in changes if r['baseline']=='estimate'and r['comparison']=='exact')
        score.changes(cases,rows);score.opposite(cases,rows)
        assert any(c.args[0]=='pair_totals.csv' for c in writer.call_args_list)
        assert score.tie_checks(cases)
    masks=np.zeros((15,128,192),dtype='uint8')
    masks[:,41,32]=3;masks[1,41,32]=2
    p=np.array([[32.,41.]]*15);p[0,0]=float('nan');p[-1,0]=192
    result,ids=point_info(p,masks,3)
    assert result['hit']==12 and result['both']==0 and result['other_hits']==1 and result['valid']==14 and result['offscreen']==1
def check():
    count=0
    for h,w in [(720,1280),(450,800),(640,480),(360,480),(90,160),(128,192),(107,193),(181,177)]:
        masks=[]
        for t in range(15):
            mask=np.zeros((h,w),'uint8')
            i=round(h*(.6-.024*t));j=round(w*(.12+.025*t))
            mask[i:i+h//4,j:j+w//4]=3
            mask[i+2:i+7,j+1:j+10]=4
            masks.append(mask)
        d,centers,areas,mass=measure(masks,3)
        assert d[0]>0 and d[1]<0
        for i,m in enumerate(masks):
            c,v,n=independent_reference(m,3,canvas(h,w))
            assert np.allclose(c,centers[i])and n==areas[i]and np.allclose(v,mass[i]);count+=1
    directions=list(conditions([0,1]))
    assert len(directions)==144 and len(set(tuple(r.values())for r in directions))==144
    values=dict(exact=[+12.,-15.],estimate=[+12.,-15.],guided=[+12.,-15.])
    for r in directions:
        text=stimulus(r,values)
        if r['arm'] in ['exact','estimate','guided']:
            assert text==stimulus({**r,'arm':'wrong','rev':1-r['rev']},values)
            assert text==stimulus({**r,'arm':'exact'},values)
        assert text.startswith('These 15')!=r['arm'].startswith('text_')
        assert ('in pixels' in text)==(r['arm']!='image')
        assert text.endswith('Reply with only A or B.')
        options=text.split('\n')
        other=stimulus({**r,'order':1-r['order']},values).split('\n')
        assert options[1][3:]==other[2][3:] and options[2][3:]==other[1][3:]
    for changes in [[0],[4,-2,3,0,2],[2,2,-2],[1,1,1,1,1]]:
        exact=np.mean([abs(np.dot(changes,s))>=abs(sum(changes)) for s in product([1,-1],repeat=len(changes))])
        assert np.isclose(signflip(changes),exact)
    ds=[dict(video=i//4,a=0,b=1)for i in range(16)]
    c=contrast('test','strict',ds,'a','b')
    assert c['fixed']==16 and c['low_pp']==c['high_pp']==c['delta_pp']==100 and c['p_signflip']==.125
    paired_design()
    print('PASS',count,'mask measurements,',len(directions),'prompt variants, paired outcomes, missing tracks and sign-flip/bootstrap tests')
if __name__=='__main__':check()
