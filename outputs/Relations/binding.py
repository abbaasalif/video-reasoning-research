"""Exploratory, logit-only constraint on two independently reported IDs. See binding_plan.md."""
from pathlib import Path
from itertools import product
from collections import defaultdict,Counter
import json,hashlib
from panel import load,read,table,sha
from score import winner,choice_rows,CORE,METRICS,OPERATORS
from questions import alias
from execute import compare
from statistics37 import compare as contrast,strata
def distinct(left,right,last=False):
    """Exact maximizer under one restriction. It cannot see titles, reference IDs or the question."""
    assert left['options']==right['options']and len(left['options'])==3
    a=list(zip(left['options'],left['logits'],strict=True))
    b=list(zip(right['options'],right['logits'],strict=True))
    candidates=[(x+y,t,u)for (t,x),(u,y)in product(a,b)if t!=u]
    peak=max(x[0]for x in candidates)
    ties=[(t,u)for s,t,u in candidates if s==peak]
    return ties[-1 if last else 0],len(ties)
def key(r):return tuple(r[k]for k in ('id','mode','field','request'))
def measurements(n=144):
    check=load('binding_lock.json')
    assert (check['inspected_through'],check['excluded_through'],check['held_out'])==(12,24,120)
    assert check['plan_sha256']==sha(Path('binding_plan.md').read_bytes())
    assert check['preflight_sha256']==sha(Path('preflight.json').read_bytes())
    if n==144:
        source='predictions.jsonl'
        assert check['source_block']==sha(Path('raw/block01.zip').read_bytes())
    else:
        assert n<=24
        source='../stream.jsonl'
    known=[{key(r):r for r in read(file)}for file in ('questions.csv','questions_alt.csv')]
    observed=[]
    for item,groups in choice_rows(source,load('inputs.json')[:n]):
        for args,records in groups.items():
            mode,metric,op=args
            if mode not in CORE:continue
            k=item['id'];rowkey=(k,*args)
            book,(i,j)=alias(item,mode)
            numbers={t['id']:{f:t[f]for f in METRICS}for t in book}
            pair=(book[i]['id'],book[j]['id'])
            goal=compare(numbers,metric,op,*pair)
            for tie,mode_scores in zip(('first','last'),known,strict=True):
                baseline=mode_scores[rowkey]
                last=tie=='last'
                def one(tag):
                    d=records[tag];return winner(d['logits'],d['options'],last)
                f=one('field');o=one('operator')
                orig=one('input1'),one('input2')
                opt,nties=distinct(records['input1'],records['input2'],last)
                dupe=int(orig[0]==orig[1])
                assert len(set(opt))==2 and (dupe or orig==opt)
                def got(ps):return compare(numbers,f,o,*ps)
                def good(ps):return int(set(pair)==set(ps))
                def exact(ps):return int(f==metric and o==op and good(ps))
                def correct(ps):return int(got(ps)==goal)
                values=dict(id=int(one('id')==goal),args=good(orig),program=correct(orig),exact=exact(orig),fix_pair=correct(pair))
                assert all(v==int(baseline['ok_'+name])for name,v in values.items())
                values.update(joint_args=good(opt),joint_program=correct(opt),joint_exact=exact(opt))
                assert all(values['joint_'+a]>=values[a]for a in ('args','program','exact'))
                observed.append(dict(id=k,mode=mode,field=metric,request=op,cell=baseline['cell'],tie=tie,
                   first=pair[0],second=pair[1],target=goal,chosen_field=f,chosen_operator=o,orig_a=orig[0],orig_b=orig[1],
                   chosen_a=opt[0],chosen_b=opt[1],result=got(opt),duplicate=dupe,equal_best=nties,
                   wrong_pair=int(not good(opt)),accidental=int(correct(opt)and not exact(opt)),
                   **{'ok_'+a:b for a,b in values.items()}))
    assert len(observed)==n*24*2
    return observed
def run(n=144):
    data=measurements(n);summary=[];effects=[]
    table('binding_choices.csv',data)
    for split in (('held_out','development','all')if n==144 else ('development',)):
        subset=[r for r in data if split=='all'or (split=='development')==(int(r['id'][1:])<=24)]
        index=strata(sorted({(r['id'],r['cell'])for r in subset}))
        for tie in ('first','last'):
            for m in ('all',*METRICS):
                chosen=[r for r in subset if r['tie']==tie and (m=='all'or m==r['field'])]
                units=defaultdict(list)
                for r in chosen:units[r['id'],r['mode'],r['field']].append(r)
                pairrows=[]
                for (k,v,t),rows in units.items():
                    a,b=rows;assert (a['request'],b['request'])==OPERATORS
                    vals={f:int(a[f]*b[f])for f in a if f.startswith('ok_')}
                    pairrows.append(dict(id=k,mode=v,field=t,**vals))
                keys=[k for k in chosen[0]if k.startswith('ok_')]
                meta=dict(split=split,tie=tie,metric=m)
                summary.append(dict(**meta,recordings=index.shape[1],singles=len(chosen),pairs=len(pairrows),
                    duplicates=sum(r['duplicate']for r in chosen),
                    distractor_given_duplicate=sum(r['duplicate']*r['wrong_pair']for r in chosen),
                    distractor_total=sum(r['wrong_pair']for r in chosen),
                    accidental=sum(r['accidental']for r in chosen),
                    fixed_accidental=sum(r['accidental']*r['duplicate']for r in chosen),
                    tied_pair_score=sum(r['equal_best']>1 for r in chosen),
                    **{'single_'+k[3:]:sum(r[k]for r in chosen)for k in keys},
                    **{'pair_'+k[3:]:sum(r[k]for r in pairrows)for k in keys}))
                for a,b in [('args','joint_args'),('exact','joint_exact'),('program','joint_program'),('id','joint_program'),('id','fix_pair')]:
                    diff=contrast(pairrows,a,b,index)
                    # Descriptive intervals only. This lies outside the original family of five tests.
                    diff.pop('p')
                    effects.append(dict(**meta,**diff))
    table('binding_results.csv',summary);table('binding_effects.csv',effects)
    print('Scored both ID tie priorities for',len(data)//2,'questions. Original primary predictions unchanged.')
if __name__=='__main__':run()
