"""Post-analysis checks of constrained decoding, agreement with irrelevant quantities and semantic reversal.
All quantities use previously collected evidence. No question edits or model reruns."""
from pathlib import Path
import csv,json,math
from collections import Counter,defaultdict
import numpy as np
def rows(f):
    with Path(f).open(encoding='utf-8',newline='')as stream:yield from csv.DictReader(stream)
def save(f,entries):
    with Path(f).open('w',encoding='utf-8',newline='')as stream:
        w=csv.DictWriter(stream,fieldnames=list(entries[0]),lineterminator='\n');w.writeheader();w.writerows(entries)
def key(r):return r['id'],r['mode'],r['field'],r['request']
def audit():
    outputs=[];by_cell={r['id']:r['cell']for r in rows('sources.csv')}
    cols=('id','args','program','exact','joint_args','joint_program','joint_exact','fix_pair')
    all_stats=list(rows('binding_effects.csv'))
    control={key(r):r for r in rows('programs.csv')}
    splits={'held_out':sorted(c for c in by_cell if c>'R024'),'development':sorted(c for c in by_cell if c<='R024'),'all':sorted(by_cell)}
    checks=0
    for tie in ('first','last'):
        answers={key(r):r for r in rows('binding_choices.csv') if r['tie']==tie}
        assert len(answers)==3456
        for k,r in answers.items():
            assert r['target']==control[k]['truth']
            assert (r['target']==r['result'])==bool(int(r['ok_joint_program']))
            assert (r['chosen_a']!=r['chosen_b']) and int(r['ok_joint_exact'])<=int(r['ok_joint_program'])
            assert (r['orig_a']==r['orig_b'])==bool(int(r['duplicate']))
            if r['orig_a']!=r['orig_b']:assert (r['orig_a'],r['orig_b'])==(r['chosen_a'],r['chosen_b'])
        pairs=defaultdict(dict)
        for (code,view,field,op),a in answers.items():
            if op!='min':continue
            b=answers[code,view,field,'max']
            # With two distinct event types, agreement for min is equivalent to agreement for max.
            same=a['target']==answers[code,view,'length','min']['target']
            assert same==(b['target']==answers[code,view,'length','max']['target'])
            wrong=b['chosen_field']!=field
            pairs[code,field][view]=dict(agrees=same,wrong_max_field=wrong,
                   **{name:int(a['ok_'+name])*int(b['ok_'+name]) for name in cols})
        assert len(pairs)==432 and all(len(set(r))==4 for r in pairs.values())
        for split,ids in splits.items():
            blocks=defaultdict(list)
            for code in ids:blocks[by_cell[code]].append(code)
            order=[c for g in sorted(blocks)for c in blocks[g]]
            batches=[];rng=np.random.default_rng(370617);offset=0
            for c in sorted(blocks):
                L=len(blocks[c]);batches.append(offset+rng.integers(L,size=(20000,L)));offset+=L
            indices=np.hstack(batches)
            for metric in ('all','start','length','count'):
                fields=['start','length','count']if metric=='all'else [metric]
                for cohort in (['all','agree','conflict']if metric=='start'else ['all']):
                    perclip={}
                    def eligible(r):return cohort=='all'or r['agrees']==(cohort=='agree')
                    for c in ids:
                        perclip[c]=[r for f in fields for r in pairs[c,f].values()if eligible(r)]
                    assert {len(a)for a in perclip.values()}=={4*len(fields)if cohort=='all'else 2}
                    cases=[r for sub in perclip.values()for r in sub]
                    total=len(cases)
                    matched={k:sum(r[k]for r in cases)for k in cols}
                    strict={k:sum(all(r[k]for r in pairs[c,f].values()) for c in ids for f in fields) if cohort=='all' else '' for k in cols}
                    bad=sum(int(r['wrong_max_field'])for r in cases)
                    outputs.append(dict(split=split,tie=tie,metric=metric,length_alignment=cohort,recordings=len(ids),pairs=total,
                        wrong_max_field=bad,correct_but_inexact=matched['joint_program']-matched['joint_exact'],
                        **{'pair_'+k:v for k,v in matched.items()},strict_denominator=len(ids)*len(fields)if cohort=='all'else'',
                        **{'strict_'+k:v for k,v in strict.items()}))
                    if cohort!='all':continue
                    for t in all_stats:
                        if (t['split'],t['tie'],t['metric'])!=(split,tie,metric):continue
                        a,b=t['base'],t['alternative']
                        assert int(t['before'])==matched[a]and int(t['after'])==matched[b]and int(t['pairs'])==total
                        if split!='held_out':continue
                        delta=np.array([sum(r[b]-r[a]for r in perclip[c])for c in order])
                        ci=np.percentile(delta[indices].sum(1)*100/total,[2.5,97.5])
                        assert np.allclose(ci,[float(t['lo']),float(t['hi'])],rtol=0,atol=1e-9)
                        checks+=1
    assert checks==40
    save('binding_breakdown.csv',outputs)
    # Polarity by presentation, including prespecified paraphrases, to diagnose the quantity switch.
    counter=defaultdict(Counter)
    for r in control.values():
        k,v,m,o=key(r)
        if v.startswith('tie'):continue
        t=counter[v,m,o]
        t.update(dict(n=1,correct_direct=int(r['truth']==r['tok_id']),correct_operator=int(o==r['op_dir']),
            right_field=int(r['op_field']==m),right_ids=int(r['binding']in ('ordered','reversed')),
            exact=int(r['pattern']=='111'),correct_result=int(r['result']==r['truth'])))
        t[r['op_field']]+=1
    assert len(counter)==48 and all(d['n']==144 for d in counter.values())
    save('polarity.csv',[dict(mode=v,field=m,request=o,**{k:t[k]for k in
          ('n','correct_direct','correct_operator','right_field','start','length','count','right_ids','exact','correct_result')})
          for (v,m,o),t in counter.items()])
    print('Rechecked',checks,'recording-level bootstrap intervals in the reserved sample and all 48 wording and polarity cells.')
if __name__=='__main__':audit()
