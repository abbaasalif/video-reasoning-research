"""Traceable examples and descriptive breakdowns. No model calls. No new primary tests."""
from collections import Counter,defaultdict
from panel import read,table,load
from questions import CORE,FORMS,TRANSFORMS,OPERATORS,METRICS
import csv,itertools
from pathlib import Path
FIELDS=('id','mode','field','request')
def key(row,fields=FIELDS):return tuple(row[v]for v in fields)
def href(row,probe='id'):
    return 'Explore.html#'+'/'.join((*key(row),probe))
# The first row in inference order is used if the specified pattern occurs.
# A control with a different denominator is always marked in the export.
FILTERS={
 'format':('The three direct codes select different answers','row'),
 'named':('A supplied name fixes the ID','given_id'),
 'named_wrong':('The ID still fails with the winning name supplied','given_id'),
 'named_mixed':('Reporting a supplied name varies by answer format','given_letter'),
 'three':('All three direct answers miss, all three supplied answers pass','given_id'),
 'all_wrong':('Three direct answers select the same wrong result','letter'),
 'recipe_miss':('The ID fails even with the correct operation supplied','recipe'),
 'recipe_fix':('The operation alone fixes the ID','recipe'),
 'off_pair':('The direct ID selects the extra action','id'),
 'false_tie':('The direct ID incorrectly claims a tie','id'),
 'exact_fail':('The program is exact and the direct ID is wrong','id'),
 'coincidence':('An incorrect program returns the right result','input1'),
 'field':('The field alone is wrong in the selected program','field'),
 'operator':('The min or max choice alone is wrong','operator'),
 'pair':('Only the IDs are wrong in the selected program','input1'),
 'duplicate':('The selected program repeats an ID','input2'),
 'distractor':('The selected program includes the extra action','input1'),
 'direct_win':('The direct ID is right and execution fails','id'),
 'fixed':('Execution is right and the direct ID fails','id'),
 'top_tie':('Direct ID scores tie at the top','id'),
 'stable':('The direct ID follows a changed label correctly','id'),
 'same_token':('The ID stays fixed as the correct ID changes','id'),
 'reverse':('The start winner changes on reversal and the chosen action stays fixed','id'),
 'opposite':('The direct ID is the same on both opposite questions','id'),
 'decoy':('The model follows the deliberately wrong supplied title','wrong_id'),
 'missed_equality':('A real equal count is missed','id')
}
def active(mode,field,op):
    if mode.startswith('tie'):return ('missed_equality',)
    if mode not in CORE:return ()
    a=[k for k in FILTERS if k not in ('stable','same_token','reverse','opposite','decoy','missed_equality')]
    if mode=='renamed':a+=['stable','same_token']
    if mode=='reverse'and field=='start':a.append('reverse')
    if op=='min':a.append('opposite')
    if mode in CORE[:2]:a.append('decoy')
    return tuple(a)
def collect(n=144):
    records=read('programs.csv');scores=read('questions.csv')
    sources={r['id']:r['source']for r in read('sources.csv')}
    choice={key(r):r for r in read('choices.csv')if r['stage']=='id'}
    book={key(r):r for r in records}
    assert len(records)==len(book)==len(choice)==len(scores)==n*52
    hits=defaultdict(list);pool=Counter();flags=[]
    for r,s in zip(records,scores,strict=True):
        case=key(r);assert case==key(s)
        k,v,m,o=case;a=book[k,'forward',m,o];b=book[k,v,m,'max']
        ok=lambda t:int(s['ok_'+t])
        correct=ok('id');oper=ok('program')
        opts={
            'format':not ok('agreement'),'named':ok('given_id')and not correct,
            'named_wrong':not ok('given_id'),'named_mixed':not ok('given_agreement'),
            'three':ok('all_given')and not any(ok(f)for f in FORMS),
            'all_wrong':ok('agreement')and not correct,
            'recipe_miss':not ok('recipe'),'recipe_fix':ok('recipe')and not correct,
            'off_pair':r['tok_id']==r['distractor'],'false_tie':r['tok_id']=='X',
            'exact_fail':ok('exact')and not correct,'coincidence':oper and not ok('exact'),
            'field':r['pattern']=='011','operator':r['pattern']=='101','pair':r['pattern']=='110',
            'duplicate':r['binding']=='duplicate','distractor':r['binding']=='distractor',
            'direct_win':correct and not oper,'fixed':oper and not correct,'top_tie':int(choice[case]['tied']),
            'stable':correct and a['tok_id']==a['truth'],
            'same_token':r['tok_id']==a['tok_id'] and r['tok_id']in(r['first'],r['second']),
            'reverse':r['as_id']==a['as_id']and r['as_id']in ('repeat','single'),
            'opposite':r['tok_id']==b['tok_id'],
            'decoy':s.get('ok_follow_wrong')=='1','missed_equality':not correct}
        assert list(opts)==list(FILTERS)
        selected=[]
        for flag in active(v,m,o):
            pool[flag]+=1
            if opts[flag]:selected.append(flag);hits[flag].append(r)
        flags.append(dict(**{f:r[f]for f in FIELDS},flags=' '.join(selected)))
    assert pool['format']==24*n and pool['decoy']==12*n and pool['opposite']==12*n and pool['reverse']==2*n
    assert pool['missed_equality']==4*n and pool['stable']==6*n and pool['top_tie']==24*n
    table('case_flags.csv',flags)
    index=[]
    for flag,(what,stage)in FILTERS.items():
        matches=hits[flag]
        r=matches[0]if matches else{}
        row=dict(pattern=flag,description=what,cases=len(matches),eligible=pool[flag],recordings=len({s['id'] for s in matches}),
                 example=href(r,stage)if r else'',source=sources[r['id']]if r else'',probe=stage,
                 **{k:r.get(k,'')for k in (*FIELDS,'first','second','v1','v2','truth','tok_id','tok_row','tok_letter',
                'tok_given_id','tok_given_row','tok_given_letter','tok_recipe','op_field','op_dir','op_a','op_b','result','binding')})
        row['components']=r.get('pattern','')
        index.append(row)
    table('case_notes.csv',index)
    return len(index)
def group(n=144):
    # Per-format paired outcomes of answering with and without the selected title.
    dic=defaultdict(Counter);parts=defaultdict(Counter);reason=defaultdict(Counter);deltas=defaultdict(Counter)
    for unit,file in [('pair','pairs.csv'),('single','questions.csv')]:
        for row in read(file):
            if row['mode']not in CORE:continue
            ok=lambda k:int(row['ok_'+k])
            for m in ('all',row['field']):
                for name,given in [(k,'given_'+k)for k in FORMS]+[('all_forms','all_given')]:
                    a=ok(name);b=ok(given);d=dic[unit,m,name]
                    d.update(dict(total=1,pass_both=a*b,fail_both=(1-a)*(1-b),cue_fixes=(1-a)*b,cue_loses=a*(1-b),unaided=a,supplied=b))
                f=ok('field');o=ok('operator');p=ok('args');e=ok('exact')
                c=ok('program');d=ok('id')
                parts[unit,m].update(dict(total=1,field=f,operator=o,field_operator=f*o,args=p,ordered=ok('ordered'),
                        exact=e,wrong_program_right_answer=c-e,executed_correct=c,executed_wrong=1-c,
                        only_field=(1-f)*o*p,only_operator=f*(1-o)*p,only_args=f*o*(1-p),
                        multiple_errors=int(f+o+p<2),exact_but_direct_wrong=e*(1-d),direct_right_execution_wrong=d*(1-c),
                        exact_direct_right=d*e,exact_direct_wrong=(1-d)*e))
                combo=''.join(str(ok(x))for x in ('id','recipe','given_id','exact'))
                reason[unit,m][combo]+=1
                pattern=''.join(str(ok(x))for x in FORMS)
                supplied=''.join(str(ok('given_'+x))for x in FORMS)
                deltas[unit,m,pattern][supplied]+=1
    for unit,r in [('single',24),('pair',12)]:
        a=parts[unit,'all']
        assert a['total']==n*r==sum(a[x]for x in ('only_field','only_operator','only_args','multiple_errors','exact'))
    table('cue_effects.csv',[dict(unit=u,relation=m,format=k,**d)for (u,m,k),d in dic.items()])
    table('component_errors.csv',[dict(unit=u,relation=m,**d)for (u,m),d in parts.items()])
    table('pathways.csv',[dict(unit=u,relation=m,id_recipe_named_exact=f'{j:04b}',n=v[f'{j:04b}']) for (u,m),v in reason.items()for j in range(16)])
    table('format_patterns.csv',[dict(unit=u,relation=m,direct=pat,supplied=k,n=v[k])for(u,m,pat),v in deltas.items()for k in sorted(v)])
def top(n=144):
    # Distinguish an invalid first token from an incorrect forced choice.
    file=Path('predictions.jsonl')
    if not file.exists():
        assert n<144;file=Path('../stream.jsonl')
    import json
    freq=defaultdict(Counter);expr=defaultdict(Counter)
    with file.open(encoding='utf-8')as stream:
        for count,line in enumerate(stream,1):
            d=json.loads(line);v,m,o,s=d['key']
            if v not in CORE:continue
            if s.startswith(('text_','visual_','wrong_'))and v not in CORE[:2]:raise AssertionError()
            q=d['top_text']
            freq[s,int(q in d['options'])][(d['top_id'],json.dumps(q,ensure_ascii=True))]+=1
            if s=='id' or s=='row' or s=='letter' or s.startswith('given_') or s in ('field','operator','input1','input2','recipe'):
                for metric in ('all',m):
                    z=expr[metric,s];z['total']+=1
                    z['changed_by_tie']+=d['logits'].count(max(d['logits']))>1
                    z['top_illegal']+=q not in d['options']
                    z['forced_differs']+=d['choice']!=q
    assert count==656*n
    table('unrestricted.csv',[dict(probe=t,legal=l,token_id=ix,piece_json=a,n=b)
        for(t,l),c in sorted(freq.items())for(ix,a),b in c.most_common()])
    table('format_ties.csv',[dict(metric=m,probe=k,**v)for(m,k),v in sorted(expr.items())])
def run(n=144):
    group(n);top(n)
    print('Indexed',collect(n),'observable response patterns for',n,'recordings.')
if __name__=='__main__':run()
