"""Score the reader without invoking Qwen. Unit of inference is a recording."""
from collections import Counter,defaultdict
import json,csv,re,math,itertools
from pathlib import Path
import numpy as np
from prompts import ARMS,FORMS,stimulus,conditions,wording
from corpus import load,dump,digest,write_table
from measure import readlines
from analysis import group,tests,contrast
def table(k):
    with open(k,encoding='utf-8',newline='')as f:return list(csv.DictReader(f))
def all_trials():
    expected=load('preflight.json');meta=load('runtime.json')
    assert meta['complete']and meta['frozen']and meta['objects']==expected['objects']
    assert not meta['cache']or (meta['verification']and all(v['logit_gap']==0 and v['processor_equal']for v in meta['verification']))
    for f,h in expected['hashes'].items():assert h==digest(Path(f).read_bytes()),f
    for f,h in meta['hashes'].items():
        p=Path('../Tracks' if f in ('tracks.py','hardware.json','tracks.safetensors')else '.')/f
        assert digest(p.read_bytes())==h,f
    movies=load('movies.json');keys=load('labels.json');clips=load('clips.json')
    fs=readlines('features.jsonl')
    features={r['id']:r for r in fs}
    assert len(features)==len(fs)==len(movies)
    def code(c):return (c['id'],c['axis'],c['form'],c['order'],c['rev'],c['arm'])
    raw=readlines('predictions.jsonl');pred={code(row):row for row in raw}
    assert len(pred)==len(raw)==expected['expected_predictions']
    measurements={(r['id'],r['axis']):r for r in table('motion.csv')}
    trials=[]
    for m in movies:
        key=m['id'];g=keys[key];feat=features[key];video=g['video'];panel=clips[video]['group']
        assert m['h']==feat['h']==digest(Path('images/'+key+'.jpg').read_bytes())
        assert feat['replay_equal']and feat['vision_reversal_equal']
        vs=dict(exact=g['displacement'],**{k:feat[k]['forward']['vector']for k in ['estimate','guided']})
        for u,form,order,reverse in itertools.product(m['axes'],FORMS,(0,1),(0,1)):
            gold=int((g['centers'][-1][u]>g['centers'][0][u])!=bool(reverse))
            options=wording(u,form,order).splitlines()[1:]
            axis='xy'[u]
            calc=measurements[key,axis]
            assert np.isclose(float(calc['reference']),g['displacement'][u])
            name=f"{key}-{axis}-{form[0]}-{order}{reverse}"
            out=dict(j=name,id=key,video=video,source=g['source'],panel=panel,object=g['object'],h=m['h'],
                     axis=axis,form=form,order=order,rev=reverse,A=options[0][3:],B=options[1][3:],
                     truth='AB'[gold^order],positive=gold,estimate_sign_ok=int(calc['estimate_display_ok']),
                     guided_sign_ok=int(calc['guided_display_ok']),both_inside=int(calc['both_inside']))
            for arm in ARMS:
                row=pred.pop((key,u,form,order,reverse,arm))
                assert row['h']==m['h']
                text=stimulus(row,vs)
                assert row['prompt'].count(text)==1 and row['prompt'].count('<|image_pad|>')==(0 if arm.startswith('text_')else 15)
                a,b=row['scores']
                assert math.isfinite(a)and math.isfinite(b)and row['answer']=='AB'[int(b>a)]
                out[arm]=row['answer'];out[arm+'_ok']=int(row['answer']==out['truth'])
                out[arm+'_positive']=int(b>a)^order
                out[arm+'_tie']=int(a==b);out[arm+'_b_ok']=int('AB'[int(b>=a)]==out['truth'])
                out[arm+'_A']=a;out[arm+'_B']=b
            trials.append(out)
    assert not pred
    write_table('trials.csv',trials)
    return trials
def strict_cases(trials):
    cases=[]
    for (code,u,form),rows in group(trials,'id','axis','form').items():
        ordered=sorted(rows,key=lambda r:(r['order'],r['rev']))
        assert [(r['order'],r['rev'])for r in ordered]==[(0,0),(0,1),(1,0),(1,1)]
        assert sum(row['positive']for row in rows)==2 and sum(row['truth']=='A'for row in rows)==2
        record={k:ordered[0][k]for k in ['panel','video','source','id','object','axis','form','estimate_sign_ok','guided_sign_ok','both_inside']}
        for arm in ARMS:
            ok=[r[arm+'_ok']for r in ordered]
            pos=[r[arm+'_positive']for r in ordered]
            letters=''.join(r[arm]for r in ordered)
            record.update({arm:int(all(ok)),arm+'_b':int(all(r[arm+'_b_ok']for r in ordered)),
                arm+'_tie':sum(r[arm+'_tie']for r in ordered),arm+'_correct':sum(ok),arm+'_letters':letters,
                arm+'_both':int(ok[0]and ok[1])+int(ok[2]and ok[3]),
                arm+'_repeat':int(pos[0]==pos[1])+int(pos[2]==pos[3]),
                arm+'_stable':int(pos[0]==pos[2])+int(pos[1]==pos[3]),
                arm+'_constant_positive':int(all(pos)),arm+'_constant_negative':int(not any(pos)),
                arm+'_constant_letter':int(len(set(letters))==1),
                arm+'_positive':sum(pos),arm+'_A':letters.count('A')})
        cases.append(record)
    write_table('cases.csv',cases)
    return cases
def summary_rows(cases):
    for panel in ('main','opposite'):
        selected=[r for r in cases if r['panel']==panel]
        if not selected:continue
        for scope,rows in tests(panel,selected):
            n=len(rows)
            for arm in ARMS:
                def total(k):return sum(r[arm+k]for r in rows)
                yield dict(scope=scope,arm=arm,videos=len({r['video']for r in rows}),cases=n,
                        strict=total(''),strict_pct=round(total('')*100/n,4),
                        strict_ties_B=total('_b'),both_directions=total('_both'),pairs=2*n,
                        repeated_answer=total('_repeat'),stable_when_swapped=total('_stable'),fixed_letter=total('_constant_letter'),
                        all_positive=total('_constant_positive'),all_negative=total('_constant_negative'),
                        responses=4*n,correct=total('_correct'),single_pct=round(total('_correct')*25/n,4),
                        positive=total('_positive'),A=total('_A'),ties=total('_tie'))
def effects(cases,trials):
    planned=[('estimate','exact'),('image','estimate'),('image','exact'),('estimate','guided'),
             ('guided','exact'),('image','wrong'),('wrong','exact'),('text_estimate','text_exact'),
             ('text_exact','exact'),('text_estimate','estimate'),('estimate','explicit_estimate'),
             ('exact','explicit_exact'),('explicit_estimate','explicit_exact')]
    for panel in ('main','opposite'):
        for outcome,items,suffix in [('strict',cases,''),('tie B strict',cases,'_b'),('single',trials,'_ok')]:
            panelrows=[r for r in items if r['panel']==panel]
            if not panelrows:continue
            for scope,rows in tests(panel,panelrows):
                for a,b in planned:
                    if outcome=='tie B strict'and (a,b)!=('estimate','exact'):continue
                    yield contrast(scope,outcome,rows,a,b,suffix)
def tie_checks(cases):
    outputs=[]
    for panel in ('main','opposite'):
        selected=[r for r in cases if r['panel']==panel]
        if not selected:continue
        for scope,rows in tests(panel,selected):
            for a,b in [('estimate','exact'),('estimate','guided'),('exact','explicit_exact'),('image','exact')]:
                keep=[r for r in rows if r[a+'_tie']==0 and r[b+'_tie']==0]
                valid={r['video']for r in rows}-{r['video']for r in rows if r[a+'_tie']or r[b+'_tie']}
                full=[r for r in rows if r['video'] in valid]
                c=contrast(scope,'complete untied recordings',full,a,b)if full else None
                outputs.append(dict(scope=scope,left=a,right=b,all_cases=len(rows),untied_cases=len(keep),
                        baseline=sum(r[a]for r in keep),comparison=sum(r[b]for r in keep),
                        delta_pp=round(100*sum(r[b]-r[a]for r in keep)/len(keep),4)if keep else '',
                        clean_videos=len(valid),paired_delta_pp=c['delta_pp']if c else '',low=c['low_pp']if c else '',high=c['high_pp']if c else ''))
    return outputs
def changes(cases,trials):
    transitions=[];overrides=[];patterns=[]
    for panel in ('main','opposite'):
        selected=[r for r in cases if r['panel']==panel]
        if not selected:continue
        for scope,rows in tests(panel,selected):
            for s in [0,1]:
                sub=[r for r in rows if r['estimate_sign_ok']==s]
                for a,b in [('estimate','exact'),('estimate','guided'),('exact','explicit_exact'),('image','estimate')]:
                    transitions.append(dict(scope=scope,estimate_sign_correct=s,baseline=a,comparison=b,cases=len(sub),
                        both_right=sum(r[a]and r[b]for r in sub),both_wrong=sum(not r[a]and not r[b]for r in sub),
                        fixed=sum(not r[a]and r[b]for r in sub),lost=sum(r[a]and not r[b]for r in sub),
                        different_response_patterns=sum(r[a+'_letters']!=r[b+'_letters']for r in sub)))
            for arm in ARMS:
                patterns.append(dict(scope=scope,arm=arm,cases=len(rows),all_correct=sum(r[arm]for r in rows),
                    all_wrong=sum(r[arm+'_correct']==0 for r in rows),same_across_playback=sum(r[arm+'_repeat']==2 for r in rows),
                    always_positive=sum(r[arm+'_constant_positive']for r in rows),always_negative=sum(r[arm+'_constant_negative']for r in rows),
                    unstable_option_swap=sum(r[arm+'_stable']<2 for r in rows)))
        for scope,rows in tests(panel,[r for r in trials if r['panel']==panel]):
            correct=[r for r in rows if r['image_ok']]
            overrides.append(dict(scope=scope,questions=len(rows),correct_image=len(correct),
                image_correct_wrong_input_error=sum(not r['wrong_ok']for r in correct),
                image_correct_exact_input_error=sum(not r['exact_ok']for r in correct),
                image_correct_exact_ok_wrong_input_error=sum(r['exact_ok']and not r['wrong_ok']for r in correct),
                aligned_with_wrong_sign=sum(not r['wrong_ok']for r in rows),
                exact_wrong_different=sum(r['exact']!=r['wrong']for r in rows),
                estimate_disagrees_with_sign=sum(r['estimate_ok']!=r['estimate_sign_ok']for r in rows),
                exact_text_error=sum(not r['text_exact_ok']for r in rows),
                estimate_sign_wrong=sum(not r['estimate_sign_ok']for r in rows),
                wrong_sign_still_correct=sum(not r['estimate_sign_ok']and r['estimate_ok']for r in rows)))
    write_table('transitions.csv',transitions);write_table('wording.csv',patterns);write_table('overrides.csv',overrides)
def opposite(cases,trials):
    out=[];bank=[]
    for (video,form),rows in group([r for r in cases if r['panel']=='opposite'],'video','form').items():
        assert len(rows)==2
        entry=dict(video=video,axis=rows[0]['axis'],form=form)
        selected=[t for t in trials if t['video']==video and t['form']==form]
        aligned=list(group(selected,'rev','order').values())
        assert len(aligned)==4 and all(len(p)==2 and p[0]['truth']!=p[1]['truth']for p in aligned)
        for arm in ARMS:
            entry[arm+'_both']=int(all(r[arm]for r in rows))
            entry[arm+'_opposed']=sum(p[0][arm]!=p[1][arm]for p in aligned)
            entry[arm+'_responses_both']=sum(p[0][arm+'_ok'] and p[1][arm+'_ok']for p in aligned)
        bank.append(entry)
    if not bank:return
    for (form,),rows in group(bank,'form').items():
        for arm in ARMS:
            out.append(dict(form=form,arm=arm,videos=len(rows),strict_both=sum(r[arm+'_both']for r in rows),
                       paired_presentations=4*len(rows),opposite_answers=sum(r[arm+'_opposed']for r in rows),
                       paired_answers_both_correct=sum(r[arm+'_responses_both']for r in rows)))
    write_table('pair_reader.csv',bank);write_table('pair_totals.csv',out)
def evaluate():
    trials=all_trials();cases=strict_cases(trials)
    summary=list(summary_rows(cases));write_table('results.csv',summary)
    contrasts=list(effects(cases,trials));write_table('contrasts.csv',contrasts)
    write_table('sensitivity.csv',tie_checks(cases))
    changes(cases,trials);opposite(cases,trials)
    primary=next(d for d in contrasts if d['scope']=='main'and d['unit']=='strict'and d['baseline']=='estimate'and d['comparison']=='exact')
    dump('primary.json',dict(**primary,clears_material_threshold=bool(primary['delta_pp']>=5 and primary['low_pp']>0)))
    for r in summary:
        if r['scope']in ['main','opposite']:print(r['scope'],r['arm'],r['strict'],'/',r['cases'],r['correct'],'/',r['responses'],'ties',r['ties'])
    print('Primary',primary)
if __name__=='__main__':evaluate()
