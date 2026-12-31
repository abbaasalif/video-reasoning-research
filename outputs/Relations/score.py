"""Decode the evidence, evaluate the model-selected program and write one auditable row per decision."""
from panel import load,read,write,table,sha
from questions import alias,schedule,reverse,prompt,CORE,FORMS,OPERATORS,METRICS,TRANSFORMS,STAGES,CONTROLS
from execute import compare,report,TIE,INVALID
import csv,json,math,itertools,sys
from pathlib import Path
from collections import Counter,defaultdict
ROLES=('repeat','single','other')
PARTS=('field','operator','pair')
PROBES=('field','operator','input1','input2')
FORMATS=('id','row','letter','given_id','given_row','given_letter','recipe')
MAIN=FORMATS+PROBES+('args','ordered','exact','program','reference','agreement','given_agreement','all_forms','all_given')
FIXES={tuple(combo):'fix_'+'_'.join(combo) for n in (1,2) for combo in itertools.combinations(PARTS,n)}
def winner(logits,tokens,last):
    high=max(logits)
    best=[i for i,k in enumerate(logits)if k==high]
    return tokens[best[-1 if last else 0]]
def outcome(item,selected,args,records,last=False):
    mode,metric,op=args
    shown,(i,j)=alias(item,mode)
    a,b=shown[i],shown[j]
    codes={t['id']:t for t in shown}
    nums={t['id']:{m:t[m]for m in METRICS}for t in shown}
    roles={u['id']:role for u in shown for role,key in zip(ROLES,'abc')if u['title']==selected[key]}
    roles.update({TIE:'tie',INVALID:'invalid'})
    assert len(roles)==5
    inverse={col:{**{t[col]:t['id']for t in shown},TIE:TIE}for col in FORMS}
    pair=(a['id'],b['id'])
    truth=compare(nums,metric,op,*pair)
    assert truth!=INVALID and (truth==TIE)==mode.startswith('tie')
    rivals=[t for t in codes if t not in pair];assert len(rivals)==1
    focus=rivals[0]
    global_values=[v[metric]for v in nums.values()]
    correct_global=truth!=TIE and nums[truth][metric]==(min if op=='min'else max)(global_values) and global_values.count(nums[truth][metric])==1
    key=dict(id=item['id'],mode=mode,field=metric,request=op)
    base=dict(**key,cell=selected['cell'],first=pair[0],second=pair[1],v1=nums[pair[0]][metric],v2=nums[pair[1]][metric],
              distractor=focus,other_value=nums[focus][metric],global_unique=int(correct_global),truth=truth,winner=roles[truth])
    ok={};parsed={};retrieved={};decisions=[]
    goals={'field':metric,'operator':op,'input1':pair[0],'input2':pair[1]}
    for stage,v in records.items():
        opts=v['options'];val=v['logits']
        token=winner(val,opts,last);idx=val.index(max(val))
        if not last:assert v['choice']==token
        if stage in goals:
            target=goals[stage];meaning=token
        else:
            label='id'if stage=='recipe'else stage.split('_')[-1]
            target=report(truth,codes,label)
            meaning=roles[inverse[label][token]]
            assert (token==target)==(meaning==roles[truth])
        parsed[stage]=meaning
        retrieved[stage]=token
        ok[stage]=int(token==target)
        if last:continue
        margin=val[opts.index(target)]-max(z for o,z in zip(opts,val)if o!=target)
        decisions.append(dict(**key,stage=stage,slot=v['slot'],target=target,chosen=token,decoded=meaning,correct=ok[stage],
                margin=margin,tied=int(val.count(max(val))>1),top1=v['top_text']if v['top_text']in opts else '',
                unrestricted_legal=int(v['top_text']in opts),unrestricted_correct=int(v['top_text']==target),
                last_tie_choice=winner(val,opts,True),tokens=v['tokens']))
    f,o,x,y=[retrieved[k]for k in PROBES]
    ok['args']=int({x,y}==set(pair));ok['ordered']=int((x,y)==pair)
    ok['exact']=int(ok['args']and ok['field']and ok['operator'])
    def run(fixes=()):
        return compare(nums,metric if 'field'in fixes else f,op if 'operator'in fixes else o,
                       *(pair if 'pair'in fixes else(x,y)))
    pred=run()
    for fixes,name in [((),'program'),*FIXES.items(),(PARTS,'reference')]:
        got=run(fixes);parsed[name]=roles[got]
        ok[name]=int(got==truth)
    assert ok['reference']==1 and ok['exact']<=ok['program']
    for fmt in FORMS:
        val=report(pred,codes,fmt)
        assert val==INVALID or inverse[fmt][val]==pred
    ok['agreement']=int(len({parsed[k]for k in FORMS})==1)
    ok['given_agreement']=int(len({parsed['given_'+k]for k in FORMS})==1)
    ok['all_forms']=int(all(ok[k]for k in FORMS))
    ok['all_given']=int(all(ok['given_'+k]for k in FORMS))
    if 'wrong_id'in records:
        assert truth!=TIE
        ok['follow_wrong']=int(retrieved['wrong_id']==(pair[0]if truth==pair[1]else pair[1]))
    pattern=''.join('1'if ok[k]else'0'for k in ('field','operator','args'))
    binding=('ordered' if ok['ordered']else 'reversed' if ok['args']else 'duplicate' if x==y else 'distractor')
    detail=dict(**base,op_field=f,op_dir=o,op_a=x,op_b=y,binding=binding,pattern=pattern,result=pred,
                executed_row=report(pred,codes,'row'),executed_letter=report(pred,codes,'letter'),
                **{'as_'+k:v for k,v in parsed.items()},**{'tok_'+k:v for k,v in retrieved.items()})
    return detail,ok,decisions
def choice_rows(raw,inputs):
    layout=list(schedule())
    with Path(raw).open(encoding='utf-8')as f:
        for r in inputs:
            grouped=defaultdict(dict)
            for j,args in enumerate(layout):
                v=json.loads(next(f));assert v['slot']==j and v['id']==r['id'] and v['key']==list(args) and v['sheet']==r['sheet']
                q,opts=prompt(r,*args)
                assert v['options']==opts and q in v['prompt']
                grouped[args[:3]][args[3]]=v
            yield r,grouped
        assert not f.readline()
def union_table(p,rows):
    columns=list(dict.fromkeys(k for r in rows for k in r))
    with Path(p).open('w',encoding='utf8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=columns,lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
    files=load('inputs.json');sel=load('selected.json')
    assert sha(Path('predictions.jsonl').read_bytes())==load('receipt.json')['sha256']
    rows=[];alt=[];details=[];pairs=[];lastpairs=[];count=0
    with Path('choices.csv').open('w',encoding='utf-8',newline='')as out:
        for r,g in choice_rows('predictions.jsonl',files):
            assert len(g)==52
            grouped=defaultdict(dict)
            for args,obs in g.items():
                mode,metric,op=args
                vars1,w,d=outcome(r,sel[r['id']],args,obs)
                vars2,u,_=outcome(r,sel[r['id']],args,obs,True)
                if not count:
                    save=csv.DictWriter(out,fieldnames=list(d[0]),lineterminator='\n');save.writeheader()
                save.writerows(d);count+=len(d)
                key={k:vars1[k]for k in ('id','mode','field','request','cell')}
                rows.append(dict(**key,**{'ok_'+k:v for k,v in w.items()}))
                alt.append(dict(**key,**{'ok_'+k:v for k,v in u.items()}))
                details.append(vars1)
                grouped[mode,metric][op]=(w,u)
            for (mode,metric),b in grouped.items():
                for i,result in enumerate((pairs,lastpairs)):
                    one,two=b['min'][i],b['max'][i]
                    assert set(one)==set(two)
                    result.append(dict(id=r['id'],mode=mode,field=metric,cell=sel[r['id']]['cell'],
                                 **{'ok_'+k:int(one[k]and two[k])for k in one}))
    for name,x in [('questions.csv',rows),('questions_alt.csv',alt),('programs.csv',details),('pairs.csv',pairs),('pairs_alt.csv',lastpairs)]:union_table(name,x)
    assert count==94464 and len(rows)==7488 and len(pairs)==3744
    print('Reconciled',count,'decisions',len(rows),'questions',len(pairs),'pairs',flush=True)
if __name__=='__main__':main()
