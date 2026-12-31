"""Check that the identity, not just a response token, follows the specified transformation."""
from panel import read,table
from questions import TRANSFORMS,CORE,METRICS,OPERATORS,FORMS
from collections import defaultdict,Counter
import itertools
TESTS=[('forward',m)for m in TRANSFORMS[1:]]+[('renamed','reverse_renamed'),('reverse','reverse_renamed')]
def before_after(recordings=144):
    rows=read('programs.csv');scored=read('questions.csv')
    by={(r['id'],r['mode'],r['field'],r['request']):(r,t) for r,t in zip(rows,scored,strict=True)}
    assert len(by)==52*recordings
    modes=('id','row','letter','recipe','given_id','given_row','given_letter','program')
    freq=defaultdict(Counter)
    details=[]
    for k in sorted({r['id']for r in rows}):
        for field in METRICS:
            for src,dest in TESTS+[('forward','opposite')]:
                for op in OPERATORS[:1]if dest=='opposite'else OPERATORS:
                    a,s=by[k,src,field,op];b,t=by[k,dest if dest!='opposite'else src,field,op if dest!='opposite'else'max']
                    swap=(a['winner']!=b['winner'])
                    for name in modes:
                        one,two=[d['as_'+name]for d in (a,b)]
                        tok='tok_'+name if name!='program'else 'result'
                        equal=(a[tok]==b[tok])
                        was=int(s['ok_'+name]);now=int(t['ok_'+name])
                        semantic_stable=one==two
                        equiv=int((one!=two if swap else one==two)and {one,two}<={'repeat','single'})
                        x=dict(total=1,base=was,after=now,both=was*now,gain=(1-was)*now,loss=(1-now)*was,token_fixed=int(equal),
                               same_event=int(semantic_stable and one in ('repeat','single','other')),switched_event=int(not semantic_stable and {one,two}<={'repeat','single','other'}),
                               changed_result=int(not semantic_stable),relation_consistent=equiv,off_pair=int(bool({one,two}-{'repeat','single'})))
                        for f in (field,'all'):freq[src,dest,f,name,int(swap)].update(x)
                        details.append(dict(id=k,field=field,request=op,base=src,change=dest,method=name,should_flip=int(swap),previous=one,later=two,
                                            token1=a[tok],token2=b[tok],ok1=was,ok2=now,consistent=equiv))
    out=[dict(start=s,edit=t,metric=m,method=name,should_flip=h,**d) for (s,t,m,name,h),d in sorted(freq.items())]
    table('changes.csv',out);table('changes_by_query.csv',details)
def breakdown(recordings=144):
    signals=read('programs.csv');scores=read('questions.csv');pairs=read('pairs.csv')
    assert len(scores)==len(signals)==52*recordings
    effects=defaultdict(Counter);patterns=defaultdict(Counter);agree=defaultdict(Counter)
    bygroup=defaultdict(Counter);semantics=defaultdict(Counter)
    for r,s in zip(signals,scores,strict=True):
        assert all(r[k]==s[k]for k in ('id','mode','field','request'))
        if r['mode'] not in CORE:continue
        for typ in (r['field'],'all'):
            diag=patterns[typ,r['pattern']]
            diag['questions']+=1;diag['executed_correct']+=int(s['ok_program']);diag['direct_id_correct']+=int(s['ok_id'])
            diag['invalid']+=int(r['binding']=='duplicate')
            for a in ('id','row','letter','recipe','given_id','given_row','given_letter','program'):
                chosen=r['as_'+a]
                for group,lev in [('all','all'),('op',r['request']),('true_role',r['winner']),('unique_global',r['global_unique']),('true_mention','first'if r['truth']==r['first']else'second')]:
                    v=bygroup[typ,a,group,lev];v['n']+=1;v['correct']+=int(s['ok_'+a]);v[chosen]+=1
            for band,modes in [('direct',FORMS),('given',('given_id','given_row','given_letter'))]:
                res=[r['as_'+a]for a in modes]
                valid=len(set(res))==1
                agree[typ,band].update(dict(n=1,unanimous=int(valid),unanimous_correct=int(valid and res[0]==r['winner']),
                    unanimous_wrong=int(valid and res[0]!=r['winner']),different=int(not valid),
                    all_distinct=int(len(set(res))==3),two_equal=int(len(set(res))==2)))
            for x,y in [('id','row'),('id','letter'),('row','letter'),('id','recipe'),('id','program'),('id','given_id'),('exact','id'),('exact','given_id'),('program','given_id'),('recipe','given_id'),('id','all_given')]:
                a=int(s['ok_'+x]);b=int(s['ok_'+y]);out=effects[typ,x,y]
                out.update(dict(n=1,both=a*b,only_x=a*(1-b),only_y=b*(1-a),neither=(1-a)*(1-b)))
            for marker,outcome in [('field',r['op_field']),('operator',r['op_dir']),('binding',r['binding'])]:
                semantics[typ,r['request'],marker][outcome]+=1
    table('operation_patterns.csv',[dict(metric=m,field_operator_arguments=key,**d)for (m,key),d in sorted(patterns.items())])
    table('semantic_agreement.csv',[dict(metric=m,result=scope,**d)for (m,scope),d in sorted(agree.items())])
    table('steps.csv',[dict(metric=m,a=x,b=y,**v)for (m,x,y),v in sorted(effects.items())])
    table('component_choices.csv',[dict(metric=m,operator=op,part=name,answer=a,frequency=f)for (m,op,name),v in sorted(semantics.items())for a,f in sorted(v.items())])
    table('response_groups.csv',[dict(metric=m,stage=s,group=g,value=k,**{name:v[name]for name in ('n','correct','repeat','single','other','tie','invalid')})for (m,s,g,k),v in sorted(bygroup.items())])
    pair_effects=defaultdict(Counter)
    for s in pairs:
        if s['mode']not in CORE:continue
        for typ in (s['field'],'all'):
            for x,y in [('id','row'),('id','letter'),('row','letter'),('id','recipe'),('id','program'),('id','given_id'),('exact','id'),('exact','given_id'),('program','given_id'),('recipe','given_id'),('id','all_given'),('all_forms','all_given')]:
                a=int(s['ok_'+x]);b=int(s['ok_'+y])
                pair_effects[typ,x,y].update(dict(n=1,both=a*b,only_x=a*(1-b),only_y=b*(1-a),neither=(1-a)*(1-b)))
    table('pair_steps.csv',[dict(metric=m,a=x,b=y,**v)for (m,x,y),v in sorted(pair_effects.items())])
def compliance():
    data=read('choices.csv')
    summary=defaultdict(Counter);info=defaultdict(Counter)
    for v in data:
        for scope in (['total']+(['primary']if v['mode']in CORE else['ties']if v['mode'].startswith('tie')else['variations'])):
            for probe in [v['stage'],'all']:
                summary[scope,probe].update(dict(questions=1,correct=int(v['correct']),tied=int(v['tied']),changed=int(v['chosen']!=v['last_tie_choice']),
                                     legal_top=int(v['unrestricted_legal']),right_top=int(v['unrestricted_correct']),
                                     x=int(v['chosen']=='X'),tokens=int(v['tokens'])))
        if v['mode']in CORE:info[v['field'],v['stage'],v['target']].update([v['chosen']])
    table('first_token.csv',[dict(scope=s,probe=k,**v)for (s,k),v in sorted(summary.items())])
    table('response_tokens.csv',[dict(metric=m,stage=s,target=k,token=w,n=f)for(m,s,k),v in sorted(info.items())for w,f in sorted(v.items())])
if __name__=='__main__':
    before_after();breakdown();compliance()
