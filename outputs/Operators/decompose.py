"""Reassemble word choices for interpretation. Never use the correct prefix in selection.
No new inference. See word_diagnostic.md. Results are descriptive only."""
from collections import Counter, defaultdict
from itertools import groupby, product
from pathlib import Path
import csv,json
from questions import facts, FIELDS, OPS
from execute import compare
from panel import table, load

STEPS=('independent','first_only','second_only','both')
EDGES=[(0,1),(0,2),(1,3),(2,3),(0,3)]
OUTCOMES=('exact','other_program','one_right','both_wrong')
TIES=('first','last')
ORDERS=('q_first','o_first')
NATURAL=('short','alternate')

def choice(x,rule):
    top=max(x['logits'])
    indices=[i for i,s in enumerate(x['logits'])if s==top]
    return x['options'][indices[-1 if rule=='last' else 0]].strip(),x['slot']

def choose(inputs,order,step,tie):
    """Inputs contain only question probes. A branch prefix always comes from the first decision."""
    first,second=('word_q','word_o')if order=='q_first'else('word_o','word_q')
    a,u=choice(inputs[order if step in ('first_only','both')else first],tie)
    b,v=choice(inputs['given_'+a if step in ('second_only','both')else second],tie)
    q,o=(a,b)if order=='q_first'else(b,a)
    assert q in FIELDS and o in OPS and u!=v
    return q,o,u,v

def state(exact,hits):
    assert 0<=hits<=2 and (hits==2 or not exact)
    return OUTCOMES[0 if exact else 3-hits]

def pair_state(pair):
    return state(int(pair['exact']),int(pair['right_members']))

def classify(key,records,values,pair,order,step,tie):
    name,play,style,field=key
    row=dict(id=name,play=play,wording=style,field=field,order=order,tie=tie,path=step)
    qok=ook=hits=0
    for op in OPS:
        q,o,u,v=choose(records[op],order,step,tie)
        result=compare(values,q,o,*pair)
        expected=compare(values,field,op,*pair)
        assert result in pair and expected in pair
        row.update({op+'_quantity':q,op+'_comparison':o,op+'_answer':result,
                    op+'_reference':expected,op+'_slots':str(u)+' '+str(v)})
        qok+=int(q==field)
        ook+=int(o==op)
        hits+=int(result==expected)
    exact=int(qok==ook==2)
    row.update(quantity_ok=int(qok==2),comparison_ok=int(ook==2),exact=exact,answer_ok=int(hits==2),
               right_members=hits,state=state(exact,hits))
    return row

def validate_match(r,s):
    for col in ('quantity_ok','comparison_ok','exact','answer_ok','right_members'):
        assert r[col]==int(s[col]),(r['id'],col)
    for op,part in product(OPS,('quantity','comparison','answer','reference','slots')):
        name=op+'_'+part
        if part=='slots':
            assert sorted(r[name].split())==sorted(s[name].split())
        else:assert r[name]==s[name]
    assert r['state']==pair_state(s)
def group(path):
    with Path(path).open(newline='',encoding='utf8')as f:
        for name,rows in groupby(csv.DictReader(f),key=lambda r:r['id']):
            cases={}
            for row in rows:
                if row['wording']not in NATURAL:continue
                key=tuple(row[z]for z in ('play','wording','field','book','method'))
                assert key not in cases
                cases[key]=row
            assert len(cases)==16*13
            yield name,cases
def probes(raw,r):
    bundle=defaultdict(lambda:defaultdict(dict))
    for i in range(720):
        token=json.loads(next(raw))
        play,w,q,o,book,probe=token['key']
        assert token['id']==r['id'] and token['slot']==i
        if w not in NATURAL or book!='words' or probe=='direct':continue
        d=bundle[play,w,q][o];assert probe not in d
        d[probe]=dict(options=token['options'],logits=token['logits'],slot=i)
        if probe.startswith('given_'):assert token['prompt'].endswith(probe[6:])
    assert len(bundle)==16 and all(set(d)==set(OPS)and all(len(p)==10 for p in d.values())for d in bundle.values())
    return bundle

def change(c,x,y):
    c.update(pairs=1,before=x,after=y,fixed=int(y and not x),lost=int(x and not y))
def collect_steps(paths,steps,trace):
    first=trace[0];tie=first['tie'];order=first['order']
    for style,field in product(('main',first['wording']),('all',first['field'])):
        k=(tie,order,style,field)
        for x in trace:
            paths[k+(x['path'],)].update(pairs=1,exact=x['exact'],answers=x['answer_ok'],
                quantities=x['quantity_ok'],comparisons=x['comparison_ok'],accidental=x['answer_ok']-x['exact'])
        for measure in ('exact','answer_ok'):
            for i,j in EDGES:
                change(steps[k+(measure,STEPS[i],STEPS[j])],trace[i][measure],trace[j][measure])
def transitions(dest,cases,key,tie):
    play,w,f=key
    for label,book,a,b in [('letters','A','separate','joint'),('letters','B','separate','joint'),
                           ('q_first','words','plain','q_first'),('o_first','words','plain','o_first')]:
        u,v=[pair_state(cases[key+(book,x)])for x in (a,b)]
        for col in (f,'all'):
            for scope in ([book,'both']if book!='words'else[book]):
                dest[tie,label,scope,col][u,v]+=1

def summarize(paths,steps,trans,n):
    names=['tie','order','scope','field']
    path_rows=[];step_rows=[];matrix=[]
    for k,c in sorted(paths.items()):
        assert c['exact']+c['accidental']==c['answers']<=c['pairs']
        assert c['pairs']==n*(4 if k[2]=='main'else 2)*(4 if k[3]=='all'else 1)
        path_rows.append(dict(zip(names+['path'],k),**c))
    for k,c in sorted(steps.items()):
        scope,measure=k[:4],k[4]
        column='exact'if measure=='exact'else'answers'
        points=[paths[scope+(s,)][column]for s in STEPS]
        assert c['before']==paths[scope+(k[5],)][column]and c['after']==paths[scope+(k[6],)][column]
        assert c['fixed']-c['lost']==c['after']-c['before']
        interaction=points[3]-points[1]-points[2]+points[0]
        step_rows.append(dict(zip(names+['endpoint','base','alternative'],k),**c,
            delta_pp=100*(c['after']-c['before'])/c['pairs'],interaction_pairs=interaction,
            interaction_pp=100*interaction/c['pairs']))
    for k,c in sorted(trans.items()):
        for a,b in product(OUTCOMES,repeat=2):
            matrix.append(dict(zip(['tie','interface','mapping','field'],k),before=a,after=b,pairs=c[a,b]))
        assert sum(c.values())==n*4*(4 if k[3]=='all'else 1)*(2 if k[2]=='both'else 1)
    with open('tie_check.csv',encoding='utf8')as h:
        for test in csv.DictReader(h):
            label=test['alternative']
            tie,field,metric=test['analysis'],test['scope'],test['endpoint']
            c=trans[(tie,'letters','both',field)if label=='joint'else(tie,label,'words',field)]
            passed={'exact','other_program'}if metric=='answer_ok'else{'exact'}
            fixed=sum(value for (x,y),value in c.items()if x not in passed and y in passed)
            lost=sum(value for (x,y),value in c.items()if x in passed and y not in passed)
            assert fixed==int(test['fixed'])and lost==int(test['lost'])
            if label!='joint':
                d=steps[tie,label,'main',field,metric,'independent','both']
                assert all(d[key]==int(test[key])for key in ('pairs','before','after','fixed','lost'))
    assert (len(path_rows),len(step_rows),len(matrix))==(240,600,800)
    table('word_paths.csv',path_rows);table('word_steps.csv',step_rows);table('transitions.csv',matrix)
def main():
    paths=defaultdict(Counter);steps=defaultdict(Counter);trans=defaultdict(Counter)
    rows=0;inputs=load('inputs.json')
    with open('word_traces.csv','w',encoding='utf8',newline='')as out,open('predictions.jsonl',encoding='utf8')as raw:
        for r,original,reverse in zip(inputs,group('pairs.csv'),group('pairs_last.csv'),strict=True):
            k=r['id'];assert original[0]==reverse[0]==k
            bundle=probes(raw,r)
            for tie,(_,cases)in zip(TIES,[original,reverse]):
                for key,box in bundle.items():
                    transitions(trans,cases,key,tie)
                    values=facts(r,key[0])
                    for order in ORDERS:
                        trace=[]
                        for step in STEPS:
                            row=classify((k,*key),box,values,r['pair'],order,step,tie)
                            if step in ('independent','both'):
                                method=order if step=='both'else'plain'
                                validate_match(row,cases[key+('words',method)])
                            trace.append(row)
                            if rows==0:
                                writer=csv.DictWriter(out,fieldnames=list(row),lineterminator='\n')
                                writer.writeheader()
                            writer.writerow(row);rows+=1
                        collect_steps(paths,steps,trace)
        assert not raw.readline()
    assert rows==len(inputs)*16*2*2*4
    summarize(paths,steps,trans,len(inputs))
    print('Checked',rows,'descriptive word paths and all transitions against both tie rules.')
if __name__=='__main__':main()
