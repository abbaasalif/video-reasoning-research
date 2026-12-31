"""Offline tests with known answers, constructed in memory. Never writes model output."""
import itertools,unittest,re
from collections import Counter
from unittest import mock
import numpy as np
import score, paired, effects, counterfactual, preferences
from questions import blocks,versions,PLAN,DUAL,prompt
def key(axis,question,x,y,rev):
    screen=(x,y)[axis] * (-1 if rev else 1)
    if question=='axis':return ['horizontal','vertical'][axis]
    if question=='lookup':return format(screen,'+.3f')
    if question=='sign':return 'positive' if screen>0 else 'negative'
    if question in ('direction','rephrase_dir'):
        return ('right' if screen>0 else 'left') if axis==0 else ('down' if screen>0 else 'up')
    last=(screen>0) if question!='opposite' else (screen<0)
    if question=='rename':return 'end' if last else 'start'
    assert question in ('endpoint','opposite','rephrase_end')
    return 'last frame' if last else 'first frame'
def videos():
    for i,(sx,sy,big) in enumerate(itertools.product((-1,1),(-1,1),(0,1))):
        x,y=(30.5*sx,12.25*sy)if not big else (15*sx,33.75*sy)
        yield i,x,y
def example(i,x,y,behavior='gold'):
    origin=[85,60];finish=[85+x,60+y]
    label=dict(centers=[origin]*14+[finish],sheet='unit-test',source='fixture'+str(i),cell=str(i))
    for axis,task,arm in blocks():
        for order,rev in versions():
            text=prompt([origin,finish],axis,task,arm,order,rev)
            choices=[s[3:]for s in text.splitlines()if s.startswith(('A. ','B. '))]
            truth=key(axis,task,x,y,rev)
            idx=choices.index(truth)
            if behavior=='gold':answer=idx
            elif behavior=='letter':answer=0
            elif behavior=='positive':answer=1-order
            elif behavior=='tie':answer=0
            elif behavior=='given':
                wrong=arm.endswith(('_target','_both'))
                answer=int(wrong)^idx
            elif behavior=='other':
                wrong=arm.endswith(('_other','_both'))
                answer=int(wrong)^(x*y<0)^idx
            else:raise ValueError(behavior)
            logits=[1.,-1.]if answer==0 else [-1.,1.]
            if behavior=='tie':logits=[1.,1.]
            r=dict(id='fixture'+str(i),sheet=label['sheet'],axis=axis,task=task,arm=arm,
                order=order,rev=rev,prompt=text,scores=logits,answer='AB'[answer])
            row=score.score_row(r,label)
            assert row['wanted']==truth
            yield row
class Checks(unittest.TestCase):
    def test_complete(self):
        for i,x,y in videos():
            rs=list(example(i,x,y));assert len(rs)==592
            grouped=paired.groups(rs,'axis','task','arm')
            self.assertEqual(len(grouped),148)
            for (a,t,u),part in grouped.items():
                c=score.case(part)
                self.assertEqual((c['strict'],c['correct'],c['strict_B'],c['ties'],c['option_changes']),(1,4,1,0,0))
                self.assertEqual(c['playback_changes'],0 if t in ('axis','lookup')else 2)
                self.assertEqual(c['correct_gap'],2)
            s=list(counterfactual.summarize_video(rs))
            self.assertTrue(all(d['target']==d['other']==d['both']==d['target_switch']==d['other_switch']==0 for d in s))
    def test_one_answer_or_one_letter(self):
        for behavior in ['positive','letter','tie']:
            groups=paired.groups(list(example(1,-25,15,behavior)),'axis','task','arm')
            for (a,t,u),part in groups.items():
                c=score.case(part);pass_case=behavior=='positive'and t in ('lookup','axis')and a=='y'
                self.assertEqual(c['strict'],int(pass_case))
                if t not in ('lookup','axis'):
                    self.assertEqual(c['correct'],2)
                    self.assertEqual(c['playback_changes'],0)
                self.assertEqual(c['option_changes'],0 if behavior=='positive'else 2)
                self.assertEqual(c['ties'],4 if behavior=='tie'else 0)
                if behavior=='tie':
                    self.assertEqual(c['correct_gap'],0)
                    self.assertEqual(c['strict_B'],0)
    def test_perturbations(self):
        for i,x,y in videos():
            for behavior in ('given','other'):
                rs=list(example(i,x,y,behavior))
                for p in counterfactual.summarize_video(rs):
                    self.assertEqual(p['target'],4 if behavior=='given'else 0)
                    self.assertEqual(p['other_aligned'],4 if behavior=='other'else 0)
                    self.assertEqual(p['other'],(4 if x*y>0 else -4) if behavior=='other'else 0)
                    self.assertEqual(p['target_switch'],8 if behavior=='given'else 0)
                    self.assertEqual(p['other_switch'],8 if behavior=='other'else 0)
                    self.assertEqual(p['always_follows_target'],int(behavior=='given'))
                    self.assertEqual(p['always_follows_other'],int(behavior=='other'))
                    self.assertEqual(p['interaction'],0)
    def test_pairs(self):
        self.assertEqual(paired.holm([.03,.001,.2,.02]),[.06,.004,.2,.06])
        self.assertEqual(paired.exact(0,0),1.0)
        self.assertEqual(paired.exact(4,0),.125)
        self.assertEqual(paired.exact(1,5),14/64)
        self.assertEqual(paired.interval([0]*8),[0.,0.])
        a=[dict(id=str(i),strict=t)for i,t in enumerate([0,1,1,0,1,0])]
        b=[dict(id=str(i),strict=t)for i,t in enumerate([1,1,0,1,1,0])]
        d=paired.paired(a,list(reversed(b)))
        self.assertEqual((d['n'],d['before'],d['after'],d['fixed'],d['lost'],d['neither'],d['both']),(6,3,4,2,1,1,2))
        self.assertRaises(AssertionError,paired.paired,a,b[1:])
    def test_legend_and_counterfactual(self):
        for i,x,y in videos():
            ends=[[85,60],[85+x,60+y]]
            for axis in (0,1):
                for arm in DUAL:
                    for rev in (0,1):
                        text=prompt(ends,axis,'direction',arm,0,rev)
                        printed=re.findall(r'(horizontal|vertical) ([+-]\d+\.\d{3})',text,re.I)
                        self.assertEqual(len(printed),2)
                        for name,v in printed:
                            pos=int(name.lower()=='vertical')
                            sign=-1 if rev else 1
                            if arm.endswith('_both')or (pos==axis and arm.endswith('_target'))or (pos!=axis and arm.endswith('_other')):sign=-sign
                            self.assertEqual(float(v),sign*[x,y][pos])
                self.assertNotIn('Negative vertical',prompt(ends,axis,'direction','single',0,0))
                self.assertIn('Negative vertical means up',prompt(ends,axis,'direction','explicit',0,0))
    def test_plan(self):
        pairs=list(effects.comparisons())
        self.assertEqual(len({(a,b)for tag,a,b,n in pairs}),len(pairs))
        self.assertEqual([tag for tag,*_ in pairs if tag!='diagnostic'],list('ABCD'))
        for tag,a,b,des in pairs:
            for k in (a,b):
                task,arm=k.split('.')
                self.assertIn(arm,PLAN[task])
        all_arms=list(blocks())
        self.assertEqual(len(set(all_arms)),148)
        self.assertEqual(sum(a.startswith('text_')for u,t,a in all_arms),32)
    def test_tie_sensitivity(self):
        rows=list(example(0,30,-20,'gold'))
        for key,part in paired.groups(rows,'axis','task','arm').items():
            if key!=('x','direction','xy'):continue
            option_a=next(r for r in part if r['truth']=='A')
            option_a.update(tie=1,ok_B=0)
            self.assertEqual((score.case(part)['strict'],score.case(part)['strict_B']),(1,0))
    def test_response_is_not_accuracy(self):
        for test in ('gold','positive','letter','tie'):
            rows=list(example(0,23,-17,test))
            d={(r['axis'],r['task'],r['arm'],r['order'],r['rev']):r for r in rows}
            metrics=list(preferences.measures(d))
            self.assertEqual(len(metrics),141)
            self.assertEqual(len(list(preferences.paired_meanings(d))),44)
            for r in metrics:
                self.assertEqual(r['strict'],int(test=='gold'))
                self.assertEqual(r['signal'],2*int(test=='gold'))
                self.assertEqual(r['mean_word_bias'],2*int(test=='positive'))
                self.assertEqual(r['letter_B_bias'],-2*int(test=='letter'))
            if test=='gold':
                for row in rows:
                    row['margin']+=3
                    row['correct_gap']=row['margin']*(2*row['positive']-1)
                    row['ok']=int(row['correct_gap']>0)
                for r in preferences.measures(d):
                    self.assertEqual((r['signal'],r['mean_word_bias'],r['positive_but_failed'],r['strict']),(2,3,1,0))
    def test_full_shape_in_memory(self):
        # Repeat the eight known vectors with unique dummy IDs to test table shapes.
        # No file or model result is read, created or edited by this check.
        cases=[];prefs=[];relations=[];factors=[]
        for i,x,y in videos():
            examples=list(example(i,x,y,'gold'))
            d={(r['axis'],r['task'],r['arm'],r['order'],r['rev']):r for r in examples}
            cur=[score.case(part)for part in paired.groups(examples,'axis','task','arm').values()]
            for rows,store in [(cur,cases),(list(preferences.measures(d)),prefs),
                               (list(preferences.paired_meanings(d)),relations),
                               (list(counterfactual.summarize_video(examples)),factors)]:
                for n in range(20):store.extend([r|{'id':'unit-%s-%s'%(i,n)}for r in rows])
        self.assertEqual(len(score.summarize(cases)),148)
        self.assertEqual(len(effects.split_cells(cases)),148*16)
        self.assertTrue(all(r['both']==160 for r in effects.axis_checks(cases)))
        grid,joint=effects.stages(cases)
        self.assertEqual((len(grid),len(joint)),(320,160))
        self.assertTrue(all(r['both']==160 for r in effects.transitions(grid)))
        pairs,primary=effects.contrasts(paired.groups(cases,'axis','task','arm'))
        self.assertTrue(all(p['delta_pp']==0 and p['p']==1 for p in pairs))
        self.assertEqual(sum(p['clear']for p in primary),0)
        self.assertTrue(all(r['signal']==2 for r in preferences.summaries(prefs)))
        self.assertTrue(all(r['both_strict']==160 for r in preferences.consistency(relations)))
        self.assertTrue(all(r['target']==0 for r in counterfactual.tables(factors)))
if __name__=='__main__':unittest.main(verbosity=2)
