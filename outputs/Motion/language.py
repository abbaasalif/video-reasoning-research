"""Interpretation diagnostic. Read only the printed numbers and words, before joining to reference outcomes.

This is an arithmetic check restricted to the two recorded question templates.
It is never in the Qwen inference path. It has no object masks, image features or gold letters.
"""
from pathlib import Path
import json,csv,re
from collections import defaultdict
from analysis import group
from corpus import write_table
def parse(prompt):
    matches=re.search(r'Horizontal ([+-]\d+\.\d+), vertical ([+-]\d+\.\d+)\.',prompt)
    assert matches
    x,y=(float(z)for z in matches.groups())
    opts=re.findall(r'^[AB]\. (.+)$',prompt,re.MULTILINE)
    assert len(opts)==2
    if 'horizontal image axis?'in prompt:
        axis='x';form='direction';words=('left','right')
    elif 'vertical image axis?'in prompt:
        axis='y';form='direction';words=('up','down')
    else:
        assert ('rightmost in the image?'in prompt)!=('lowest in the image?'in prompt)
        axis='x'if 'rightmost in the image?'in prompt else 'y'
        form='endpoint';words=('first frame','last frame')
    assert set(words)==set(opts)
    def answer(value):
        return 'AB'[opts.index(words[int(value>0)])]if value else '?'
    return dict(axis=axis,form=form,sign_x=answer(x),sign_y=answer(y),
                required=answer(x if axis=='x'else y),positive=answer(1),negative=answer(-1),
                opposed=int(x*y<0),order=int(opts!=list(words)))
def rows():
    with open('trials.csv',encoding='utf-8',newline='')as stream:
        answers={(r['id'],r['axis'],r['form'],int(r['order']),int(r['rev'])):r for r in csv.DictReader(stream)}
    for line in Path('predictions.jsonl').read_bytes().splitlines():
        obj=json.loads(line)
        if obj['arm']=='image':continue
        d=parse(obj['prompt'])
        ident=(obj['id'],d['axis'],d['form'],d['order'],obj['rev'])
        r=answers[ident]
        assert r[obj['arm']]==obj['answer']
        correct=int(d['required']==r['truth'])
        if obj['arm']in ('exact','text_exact','explicit_exact'):assert correct==1
        if obj['arm']=='wrong':assert correct==0
        other=d['sign_x']if d['axis']=='y'else d['sign_y']
        q=obj['answer']
        yield dict(panel=r['panel'],video=r['video'],id=r['id'],arm=obj['arm'],axis=d['axis'],form=d['form'],
            order=d['order'],reverse=obj['rev'],opposed=d['opposed'],printed_rule=d['required'],reference=r['truth'],
            qwen=q,rule_ok=correct,reader_ok=int(q==r['truth']),follows_rule=int(q==d['required']),
            follows_other_axis=int(q==other),positive=int(q==d['positive']),zero=int(d['required']=='?'))
def analyze():
    raw=list(rows())
    assert len(raw)==28672
    write_table('sign_reading.csv',raw)
    results=[]
    for (panel,arm,axis,form),block in group(raw,'panel','arm','axis','form').items():
        for subset in ('all','same','opposite'):
            pick=[r for r in block if subset=='all'or r['opposed']==int(subset=='opposite')]
            if not pick:continue
            cells=group(pick,'id')
            assert all(len(rs)==4 for rs in cells.values())
            def total(key):return sum(r[key]for r in pick)
            def strict(key):return sum(all(r[key]for r in rs)for rs in cells.values())
            results.append(dict(panel=panel,arm=arm,axis=axis,form=form,components=subset,cases=len(cells),
                   readings=len(pick),calculation_right=total('rule_ok'),calculation_strict=strict('rule_ok'),
                   qwen_right=total('reader_ok'),qwen_strict=strict('reader_ok'),matches_supplied_sign=total('follows_rule'),
                   matches_other_sign=total('follows_other_axis'),positive_responses=total('positive'),
                   zero_values=total('zero'),all_four_follow_supplied=strict('follows_rule'),
                   all_four_follow_other=strict('follows_other_axis'),all_four_positive=strict('positive')))
    write_table('sign_totals.csv',results)
    for arm in ['estimate','exact','guided','explicit_exact','text_exact']:
        match=[r for r in results if r['components']=='all'and r['panel']=='main'and r['arm']==arm]
        print(arm,'rule strict',sum(r['calculation_strict']for r in match),'Qwen strict',sum(r['qwen_strict']for r in match),
              'answers matching printed sign',sum(r['matches_supplied_sign']for r in match),'of',sum(r['readings']for r in match))
if __name__=='__main__':analyze()
