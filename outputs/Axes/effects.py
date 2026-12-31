"""Compare interventions within recordings. Only the four vertical contrasts are primary."""
import numpy as np
from collections import Counter
from paired import groups,paired,holm,interval
from score import read,save,load,dump
from questions import PLAN,SIMPLE
PRIMARY=(
 ('A','sign.xy','sign.single','Remove the other number'),
 ('B','direction.single','direction.polarity','Replace signed decimal by polarity word'),
 ('C','direction.single','sign.single','Read sign instead of translating it into direction'),
 ('D','endpoint.word','direction.word','Copy direction instead of inferring the endpoint'),
)
def comparisons():
    for tag,base,alt,label in PRIMARY:yield tag,base,alt,label
    for task in ('direction','endpoint'):
        for a,b,s in (
          ('image','xy','Supply the exact two components'),
          ('xy','yx','Reverse the order of the two fields'),
          ('xy','single','Remove the other field'),
          ('yx','single','Remove the other field from y-first input'),
          ('single','bare','Remove the positive sign legend'),
          ('single','explicit','Also define negative changes'),
          ('single','positions','Show the two coordinates in playback order'),
          ('single','word','Supply the direction word and omit the legend'),
          ('polarity','word_gloss','Use the direction word with the same legend'),
          ('word','word_gloss','Add the positive sign legend to the word'),
          ('image','word','Supply the direction in words'),
          ('image','positions','Add coordinates and legend'),
          ('single','word_gloss','Replace the number by direction, keep the legend'),
          ('xy','xy_other','Flip the other sign, x first'),
          ('yx','yx_other','Flip the other sign, y first'),
          ('xy_target','xy','Correct the target sign, x first'),
          ('yx_target','yx','Correct the target sign, y first'),
          ('xy_both','xy','Correct both signs, x first'),
          ('yx_both','yx','Correct both signs, y first')):
            yield 'diagnostic',task+'.'+a,task+'.'+b,s
        if task=='endpoint':yield 'diagnostic','endpoint.single','endpoint.polarity','Use a polarity word for the endpoint'
        for arm in SIMPLE:
            yield 'diagnostic',task+'.'+arm,('rephrase_dir'if task=='direction'else'rephrase_end')+'.'+arm,'Rephrase the question'
            if task=='endpoint':
                yield 'diagnostic','endpoint.'+arm,'opposite.'+arm,'Ask for the opposite endpoint'
                yield 'diagnostic','endpoint.'+arm,'rename.'+arm,'Replace first/last by start/end'
    for task,arms in PLAN.items():
        for arm in arms:
            if arm.startswith('text_'):
                yield 'diagnostic',task+'.'+arm,task+'.'+arm[5:],'Add frames and playback preamble'
    for a,b,label in (
        ('axis.image','axis.xy','Mention both components in the axis question'),
        ('lookup.xy','lookup.yx','Reverse field order in lookup'),
        ('sign.xy','sign.yx','Reverse field order in sign'),
        ('sign.yx','sign.single','Remove other number from y-first input'),
        ('sign.single','sign.bare','Remove the positive sign legend'),
        ('sign.xy','sign.xy_other','Change unrelated sign, x first'),
        ('sign.yx','sign.yx_other','Change unrelated sign, y first'),
        ('sign.text_xy','sign.text_single','Remove other number without images'),
        ('direction.text_single','direction.text_polarity','Use polarity without images'),
        ('direction.text_single','sign.text_single','Read the single sign without images'),
        ('endpoint.text_word','direction.text_word','Copy the word without images'),
        ('endpoint.xy','direction.xy','Read direction from both numbers'),
        ('endpoint.single','direction.single','Read direction from a single number'),
        ('endpoint.polarity','direction.polarity','Read direction from polarity'),
        ('endpoint.positions','direction.positions','Read direction from positions'),
        ('direction.xy','sign.xy','Read sign from both numbers'),
        ('direction.bare','sign.bare','Read the single sign without a legend'),
        ('sign.xy','lookup.xy','Select a number rather than its sign, x first'),
        ('sign.yx','lookup.yx','Select a number rather than its sign, y first')):
        yield 'diagnostic',a,b,label

def contrasts(data):
    out=[]
    for axis in 'yx':
        for tag,base,alt,label in comparisons():
            a=data[(axis,*base.split('.'))];b=data[(axis,*alt.split('.'))]
            p=paired(a,b);second=paired(a,b,'strict_B')
            primary=tag!='diagnostic'and axis=='y'
            out.append(dict(axis=axis,contrast=tag,scope='primary'if primary else'diagnostic',label=label,
                 base=base,alternative=alt,**p,holm_p='',clear='',delta_B_pp=second['delta_pp'],
                 fixed_B=second['fixed'],lost_B=second['lost']))
    assert len({(r['base'],r['alternative'],r['axis'])for r in out})==len(out)
    prim=[r for r in out if r['scope']=='primary']
    assert len(prim)==4 and ''.join(p['contrast']for p in prim)=='ABCD'
    for c,q in zip(prim,holm([p['p']for p in prim])):
        c['holm_p']=q
        c['clear']=int(abs(c['delta_pp'])>=5 and (c['low_pp']>0 or c['high_pp']<0)and q<.05)
    return out,prim

def stages(rows):
    grid=[];joint=[]
    for (video,),rs in sorted(groups(rows,'id').items()):
        assert len(rs)==148
        idx={(r['axis'],r['task']+'.'+r['arm']):int(r['strict'])for r in rs}
        both={t+'.'+u:idx[('x',t+'.'+u)]*idx[('y',t+'.'+u)]for t in PLAN for u in PLAN[t]}
        h=rs[0]
        joint.append(dict(id=video,source=h['source'],cell=h['cell'],**both))
        for axis in 'xy':
            h=next(r for r in rs if r['axis']==axis)
            o={c:idx[(axis,c)] for c in both}
            for k in ('axis.image','axis.xy','lookup.xy','lookup.yx','sign.xy','sign.yx','sign.single','sign.bare'):
                o['both.'+k]=both[k]
            o['both.axis_and_lookup']=both['axis.xy']*both['lookup.xy']
            o['both.axis_lookup_orders']=o['both.axis_and_lookup']*both['lookup.yx']
            o['both.checks']=o['both.axis_lookup_orders']*both['sign.xy']*both['sign.yx']
            o['word_directions']=o['direction.word']*o['rephrase_dir.word']
            o['word_endpoints']=o['endpoint.word']*o['opposite.word']
            o['word_all_endpoints']=o['word_endpoints']*o['rename.word']*o['rephrase_end.word']
            grid.append({k:h[k]for k in ('id','source','cell','axis','agree','larger')}|o)
    return grid,joint
def tie_sensitivity(data):
    """Apply the same four-contrast rule when B wins exact score ties."""
    out=[]
    for tag,base,alt,_ in PRIMARY:
        a=data[('y',*base.split('.'))];b=data[('y',*alt.split('.'))]
        out.append(dict(contrast=tag,tie_winner='B',base=base,alternative=alt,**paired(a,b,'strict_B')))
    for r,p in zip(out,holm([r['p']for r in out])):
        r['holm_p']=p
        r['clear']=int(abs(r['delta_pp'])>=5 and (r['low_pp']>0 or r['high_pp']<0)and p<.05)
    return out

def axis_checks(rows):
    checks=[]
    for (task,arm),rs in groups(rows,'task','arm').items():
        x={r['id']:r for r in rs if r['axis']=='x'};y={r['id']:r for r in rs if r['axis']=='y'}
        assert set(x)==set(y) and len(x)==160
        strict=[int(x[k]['strict'])*int(y[k]['strict'])for k in x]
        both=sum(strict)
        lo,hi=interval(np.array(strict)*100)
        left=sum(int(v['strict'])for v in x.values());right=sum(int(v['strict'])for v in y.values())
        repeats=[int(a==b)for k in x for a,b in zip(x[k]['picks'],y[k]['picks'])]
        checks.append(dict(task=task,arm=arm,n=len(x),horizontal=left,vertical=right,both=both,
                           both_pct=both*100/len(x),low_pct=round(lo,6),high_pct=round(hi,6),
                           both_B=sum(int(x[k]['strict_B'])*int(y[k]['strict_B'])for k in x),
                           horizontal_only=left-both,vertical_only=right-both,neither=len(x)-left-right+both,
                           same_option_meaning_index=sum(repeats),pairs=len(repeats)))
    return checks

def transitions(grid):
    pairs=[
     ('both.axis.image','both.axis.xy'),
     ('both.axis.xy','both.lookup.xy'),
     ('both.lookup.xy','both.lookup.yx'),
     ('both.lookup.xy','sign.xy'),
     ('both.lookup.yx','sign.yx'),
     ('both.axis_lookup_orders','sign.xy'),
     ('both.checks','direction.xy'),
     ('sign.xy','direction.xy'),
     ('sign.yx','direction.yx'),
     ('sign.single','direction.single'),
     ('sign.bare','direction.bare'),
     ('sign.single','direction.polarity'),
     ('sign.single','endpoint.single'),
     ('direction.single','endpoint.single'),
     ('direction.xy','endpoint.xy'),
     ('direction.polarity','endpoint.polarity'),
     ('direction.word','endpoint.word'),
     ('direction.word','opposite.word'),
     ('direction.word','rename.word'),
     ('direction.word','rephrase_end.word'),
     ('word_directions','word_endpoints'),
     ('word_directions','word_all_endpoints'),
     ('direction.positions','endpoint.positions'),
     ('sign.text_single','direction.text_single'),
     ('direction.text_word','endpoint.text_word'),
    ]
    for arm in SIMPLE:
        for t in ('opposite','rename','rephrase_end'):
            pairs.append(('endpoint.'+arm,t+'.'+arm))
        pairs.append(('direction.'+arm,'rephrase_dir.'+arm))
    report=[]
    for (axis,),rs in sorted(groups(grid,'axis').items()):
        assert len(rs)==160
        for a,b in pairs:
            c=Counter((r[a],r[b])for r in rs)
            denom=c[1,0]+c[1,1]
            report.append(dict(axis=axis,earlier_probe=a,later_probe=b,n=len(rs),both=c[1,1],
                            passes_first_only=c[1,0],passes_second_only=c[0,1],neither=c[0,0],
                            passes_first=denom,passes_second=c[1,1]+c[0,1],
                            second_given_first_pct=round(100*c[1,1]/denom,4)if denom else ''))
    return report

def split_cells(rows):
    table=[]
    for (axis,task,arm),rs in groups(rows,'axis','task','arm').items():
        for fields in [('agree',),('larger',),('agree','larger'),('cell',)]:
            for key,part in sorted(groups(rs,*fields).items()):
                assert len(part)==(20 if fields==('cell',)else 80 if len(fields)==1 else 40)
                s=lambda name:sum(int(r[name])for r in part)
                table.append(dict(axis=axis,task=task,arm=arm,split='_'.join(fields),
                               group='/'.join(map(str,key)),videos=len(part),strict=s('strict'),strict_B=s('strict_B'),
                               correct=s('correct'),decisions=4*len(part),reversal_changes=s('playback_changes'),
                               swap_changes=s('option_changes'),average_gap=round(np.mean([float(r['correct_gap'])for r in part]).item(),6)))
    return table
def analyze():
    cases=read('cases.csv');assert len(cases)==23680
    data=groups(cases,'axis','task','arm')
    all_pairs,primary=contrasts(data)
    grid,joint=stages(cases)
    summaries=axis_checks(cases)
    assert len(grid)==320 and len(joint)==160
    for r in summaries:
        assert sum(p[r['task']+'.'+r['arm']]for p in joint)==r['both']
    save('primary.csv',primary);dump('primary.json',primary)
    save('sensitivity.csv',tie_sensitivity(data))
    save('effects.csv',all_pairs);save('stages.csv',grid);save('joint.csv',joint)
    save('both_axes.csv',summaries);save('transitions.csv',transitions(grid));save('subgroups.csv',split_cells(cases))
    print('Paired contrasts',len(all_pairs),'including',len(primary),'primary. Recordings',len(joint))
    for r in primary:print(*(r[k]for k in ('contrast','before','after','delta_pp','low_pp','high_pp','holm_p','clear')))
if __name__=='__main__':analyze()
