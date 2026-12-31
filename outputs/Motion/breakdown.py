"""Cross-tabulate observed failure modes. Rows overlap deliberately and cannot be added as causal shares."""
from score import table,write_table,group,tests,ARMS,load,dump
import numpy as np
def assoc():
    ms=table('motion.csv');cs=table('cases.csv');trial=table('trials.csv')
    traces=[];stages=[];inter=[];cross=[];response=[]
    attributes=['both_inside','all_inside','other_any','estimate_ok','guided_ok','trajectory_ok','grid_ok','guided_path_ok']
    for r in ms:
        for k in attributes:r[k]=int(r[k])
    for panel in ['main','opposite']:
        targets=[r for r in ms if r['panel']==panel]
        selected=[r for r in cs if r['panel']==panel]
        if not targets:continue
        for scope,rows in tests(panel,targets):
            def add(name,sub):
                stages.append(dict(scope=scope,subset=name,axes=len(sub),videos=len({r['video']for r in sub}),
                        **{k:sum(r[k]for r in sub)for k in attributes},
                        sign_fixed=sum(not r['estimate_ok']and r['guided_ok']for r in sub),
                        sign_lost=sum(r['estimate_ok']and not r['guided_ok']for r in sub),
                        grid_right_guided_wrong=sum(r['grid_ok']and not r['guided_ok']for r in sub),
                        path_right_head_wrong=sum(r['trajectory_ok']and not r['estimate_ok']for r in sub),
                        guided_path_right_head_wrong=sum(r['guided_path_ok']and not r['guided_ok']for r in sub)))
            add('all',rows)
            for flag in ['both_inside','all_inside','estimate_ok','guided_ok','grid_ok']:
                for val in [1,0]:add(flag+'='+str(val),[r for r in rows if r[flag]==val])
        for scope,rows in tests(panel,selected):
            for estimate_ok in ('1','0'):
                subset=[r for r in rows if r['estimate_sign_ok']==estimate_ok]
                inter.append(dict(scope=scope,sign_correct=estimate_ok,cases=len(subset),responses=4*len(subset),
                    estimate_answer_correct=sum(int(r['estimate_correct'])for r in subset),
                    estimate_always_follows=sum(r['estimate_correct']==('4'if estimate_ok=='1'else'0')for r in subset),
                    estimate_strict=sum(int(r['estimate'])for r in subset),exact_strict=sum(int(r['exact'])for r in subset),
                    exact_text_strict=sum(int(r['text_exact'])for r in subset),
                    exact_explicit_strict=sum(int(r['explicit_exact'])for r in subset),
                    estimate_explicit_strict=sum(int(r['explicit_estimate'])for r in subset),
                    recovered=sum(r['estimate']=='0'and r['exact']=='1'for r in subset),
                    regressed=sum(r['estimate']=='1'and r['exact']=='0'for r in subset)))
            for a,b in [('image','exact'),('estimate','exact'),('guided','exact'),('exact','text_exact'),
                        ('exact','explicit_exact'),('text_exact','explicit_exact'),('estimate','explicit_estimate')]:
                cross.append(dict(scope=scope,arm_a=a,arm_b=b,cases=len(rows),
                    both=sum(r[a]=='1'and r[b]=='1'for r in rows),neither=sum(r[a]=='0'and r[b]=='0'for r in rows),
                    a_only=sum(r[a]=='1'and r[b]=='0'for r in rows),b_only=sum(r[a]=='0'and r[b]=='1'for r in rows)))
        for scope,rows in tests(panel,[r for r in trial if r['panel']==panel]):
            for arm in ARMS:
                for sign in ['1','0']:
                    pick=[r for r in rows if r['positive']==sign]
                    response.append(dict(scope=scope,arm=arm,positive_ground_truth=sign,responses=len(pick),
                        correct=sum(int(r[arm+'_ok'])for r in pick),positive_answers=sum(int(r[arm+'_positive'])for r in pick),
                        ties=sum(int(r[arm+'_tie'])for r in pick)))
    write_table('stages.csv',stages);write_table('interpretation.csv',inter)
    write_table('joint_failures.csv',cross);write_table('response_bias.csv',response)
    for r in cs:
        v=next(m for m in ms if m['id']==r['id']and m['axis']==r['axis'])
        effects=[]
        if not v['estimate_ok']and v['guided_ok']:effects.append('guided_repair')
        if v['grid_ok']and not v['guided_ok']:effects.append('guided_miss')
        if r['estimate']=='0' and r['exact']=='1':effects.append('fixed')
        if r['estimate']=='1' and r['exact']=='0':effects.append('regressed')
        if r['exact']=='0'and r['text_exact']=='0':effects.append('both_exact_fail')
        if r['exact']=='0'and r['explicit_exact']=='1':effects.append('clarification_helps')
        if r['exact']=='1'and r['explicit_exact']=='0':effects.append('clarification_hurts')
        if not v['both_inside'] and v['estimate_ok']:effects.append('correct_sign_missed_endpoint')
        if v['both_inside'] and not v['estimate_ok']:effects.append('wrong_sign_hit_endpoints')
        if r['panel']=='opposite':effects.append('opposite')
        if r['image']=='1'and r['wrong']=='0':effects.append('wrong_input_loss')
        if not effects:continue
        traces.append(dict(example="Explore.html#"+r['id']+'-'+r['axis']+'-'+r['form'],
                        effects=' '.join(effects),**{k:r[k]for k in ['source','id','axis','form',*ARMS]},
                        **{k:v[k]for k in ['both_inside','estimate_ok','reference','estimate_ok','guided_ok','grid_ok','hit_nonmiddle']},
                        estimate_value=v['estimate'],guided_value=v['guided']))
    if traces:write_table('examples.csv',traces)
    report={};m=[r for r in ms if r['panel']=='main'];main=[r for r in cs if r['panel']=='main']
    for r in stages:
        if r['scope']=='main'and r['subset']=='all':report['tracking']=r
    for r in inter:
        if r['scope']=='main':report['estimate_sign_'+r['sign_correct']]=r
    dump('diagnosis.json',report)
    print(report)
if __name__=='__main__':assoc()
