"""Render the study interpretation and a figure from the verified result tables."""
from tables import *
def figure():
    data=[r for r in csvrows('contrasts')if r['test']=='active'and r['control']=='uniform']
    width=980;height=148+len(data)*44
    x=lambda val:477+float(val)*10.2
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="Paired accuracy differences with 95 percent confidence intervals. Positive favors the interactive selector."><rect width="100%" height="100%" rx="14" fill="#f0f4ef"/><g font-family="Segoe UI,Arial,sans-serif" fill="#173c39">']
    def label(X,Y,txt,fs=15,wt=400,align='start'):
        s.append(f'<text x="{X}" y="{Y}" text-anchor="{align}" font-size="{fs}" font-weight="{wt}">{txt}</text>')
    label(20,36,'Interactive retrieval vs. even spacing',24,650)
    label(20,64,'Accuracy change in percentage points. Bars show 95% paired intervals across recordings.',16)
    s.append('<rect x="10" y="83" width="958" height="42" rx="6" fill="#d6e7df"/>')
    for z in [-20,-10,0,10,20]:
        X=x(z)
        s.append(f'<path d="M {X} 80 V {height-42}" stroke="'+('#183b39'if z==0 else '#b6c9bf')+'"/>')
        label(X,height-17,str(z)if z<=0 else '+'+str(z),14,500,'middle')
    for i,r in enumerate(data):
        y=105+i*44
        label(20,y+5,titles.get(r['model'],'All complete'),16,600 if not i else 450)
        m=x(r['delta']);l=x(r['low']);h=x(r['high'])
        col='#036958'if float(r['delta'])>0 else'#b24e24'if float(r['delta'])<0 else'#426079'
        s.append(f'<path d="M{l} {y} H{h} M{l} {y-5}v10 M{h} {y-5}v10" stroke="{col}" stroke-width="2.5"/><circle cx="{m}" cy="{y}" r="6.5" fill="{col}"/>')
        label(796,y+5,point(r['delta']),16,650,'end');label(958,y+5,point(r['low'])+' to '+point(r['high']),15,400,'end')
    Path('effects.svg').write_text(''.join(s)+'</g></svg>',encoding='utf8')
def findings():
    figure()
    acc=csvrows('accuracy')[0];n=int(acc['total'])
    con={r['control']:r for r in csvrows('contrasts') if r['model']=='all' and r['test']=='active'}
    o={r['arm']:r for r in csvrows('opportunity_summary')if r['reader']=='all'}
    active=o['active'];u=o['uniform']
    dis={r['arm']:r for r in csvrows('evidence')if r['model']=='all' and r['group']=='disagree'}
    b=csvrows('behavior')[0]
    ev=csvrows('audit');inv=csvrows('inventory')
    pairs=[r for r in inv if r['complete']=='0']
    score=lambda a:pct(acc[a],n)
    as_pc=lambda r:pct(r['correct'],r['n'])
    a=con['uniform'];c=con['coverage'];r=con['swap'];q=con['initial']
    assert not all(float(t['delta'])>=3 and float(t['low'])>0 for t in [a,r])
    assert sum(s['agreement']=='local'for s in ev)==23
    assert int(active['found'])<int(u['found'])
    assert int(acc['active'])<=int(acc['uniform'])
    report=f"""# Better timing estimates did not improve video answers

**The learned selector found frames that distinguished different timings, but missed many moments that mattered to the question.** On 32 new recordings, {len(tags)} models answered {acc['active']} of {n} questions correctly with interactive retrieval ({score('active')}). Fixed spacing scored {acc['uniform']} ({score('uniform')}). The eight-frame overview alone scored {acc['initial']} ({score('initial')}).

[Inspect every prediction](Study.html) · [See three illustrated examples](Examples.md) · [Results by model](Tables.md) · [Read the protocol](protocol.md)

## Did retrieval help at the same frame budget?

All six final conditions showed 16 distinct frames, including the same eight overview frames. The reader could request four more images twice. In the interactive conditions, a model chose a time window or region. A small learned selector ranked candidate frames there. The answer came from a fresh call with the images and the original question.

{table(['Evidence','Correct','Accuracy'],[[name,acc[k]+' / '+str(n),score(k)]for k,name in [('initial','Overview only, 8 frames'),('uniform','Even spacing'),('coverage','Earlier interactive coverage score'),('blind','New score without reader guidance'),('active','New score with reader guidance'),('shuffled','New score with reassigned letters'),('swap','Frames chosen for the other question')]])}

The new method fixed **{a['wins']}** uniform errors and lost **{a['losses']}** correct answers. The paired change was **{point(a['delta'])} percentage points** with a 95% interval from {point(a['low'])} to {point(a['high'])}. Against the earlier selector the change was {point(c['delta'])} points. Against the other question's evidence it was {point(r['delta'])} points ({point(r['low'])} to {point(r['high'])}). The study required at least three points over both fixed spacing and partner replay, with both lower bounds above zero. It failed that test. The data do not establish that every method is equivalent.

![Changes by model with recording-level bootstrap intervals](effects.svg)

The first eight frames were already informative. Interactive retrieval corrected {q['wins']} initial mistakes but replaced {q['losses']} correct initial answers with errors. Adding sheets changes the visual context and prompt length. The comparison cannot isolate distraction from other effects of the extra input.

## What happened when readers disagreed?

On {dis['active']['questions']} questions, the most common initial answer received at most two thirds of valid votes. Interactive retrieval scored {as_pc(dis['active'])}, versus {as_pc(dis['uniform'])} with fixed spacing and {as_pc(dis['swap'])} with partner replay. This is a diagnostic of disagreement among models. We did not observe an individual model's internal uncertainty.

## Where the search failed

Two blinded model reviewers, Claude Sonnet 4.6 and Gemini 3.5 Flash Lite, independently inspected 48 frames. They marked overlapping local evidence on 23 questions. The overview already reached 14 of those intervals. The other nine produced {active['n']} reader–question pairs.

{table(['Outcome on these nine questions','Interactive','Fixed spacing'],[[desc,active[k],u[k]]for desc,k in [('Outside the 148-frame index','index_miss'),('Outside both requested frame pools','window_miss'),('Available in a pool but skipped','within_window_miss'),('At least one selected timestamp inside','found')]])}

These are [observed paths](opportunities.csv). The second request depends on what the first returned. A timestamp inside the overlap may still miss a detail in a crop. A correct answer can also come from another part of the recording. The spans are model judgments, with no human adjudication. An earlier second Claude review is retained separately. The final results use the original cross-provider plan.

One [device question](Study.html#v09x/qwen4/active) shows the problem. Qwen4 focused on the outlet after the device was plugged in. That established its later state. The question depended on whether it had been plugged in at the beginning.

## Action letters affected the search

On {b['valid']} valid triples, the models repeated the same first action {pct(b['repeat_same'],b['valid'])} of the time with the same menu. After all the letters changed, they chose the same physical action {pct(b['meaning_same'],b['valid'])} of the time. On Qwen2.5-VL the counts were 64 of 64 and 1 of 64. It kept the old letter 38 times. This is evidence of sensitivity to how actions are presented. It does not show that every change is a letter preference.

For {b['identical_partner']} of {n} answers the two questions on the same recording produced identical interactive sheets. On those paths the replay comparison cannot show any value from question-specific retrieval.

## What the training signal did learn

We trained on 40 unlabeled simulations. Given seven ways the same motion could unfold between two endpoints, the selector learned which observation should reduce uncertainty about visual states at hidden moments. On eight held-out simulations, it beat the earlier score on all eight and pure visual novelty on six. The table shows estimated information gain in bits per hidden binary comparison. Compare methods within each row. The candidate sets and time windows differ between rows.

{table(['Test','Average choice','Farthest in time','Novelty','Coverage','New score','Best possible'],[['2,000 simulated choices','0.0347','0.0463','0.0500','0.0454','0.0546','0.0646'],['256 real first windows','0.2139','0.2719','0.3195','0.2500','0.3546','0.3801']])}

The real-window check is exploratory. It applies the same timing assumptions used to create the training target to every possible first window. This tests whether the proxy transfers. It cannot establish that a frame distinguishes the actual answer options. [Training record](gain_training.json) · [Real window audit](transfer.csv) · [How the teacher works](Methods.md)

## Scope and completion

Each model saw the same 64 three-choice questions on 32 full recordings chosen from 3,747 eligible Perception Test sources. The selection excluded 116 previously used source IDs. File hashes and a five-frame visual check against 489 unique prior files found no close copies. The videos were new to our experiments. Foundation model pretraining exposure is unknown. These are new recordings from a familiar benchmark, and some questions can be answered from a single image.

We froze training, prompts and scoring before answer inference. The tracker and encoder were inherited. The reader chooses where to look, and the visual score has no text input. The comparisons match final source frames, while the interactive methods also pay for indexing and planning. We resampled recordings 20,000 times with the model set fixed. The effective number of independent recordings is 32.

All six open checkpoints ran on Colab L4 hardware. After a runtime interruption, Muse Glimmer resumed from a verified 560-call prefix and generated the remaining 272 answers with the same checkpoint. All twelve models in the [inventory](inventory.csv) are complete. The original ten complete response logs passed a byte-level check. GPT-5.4 mini and GPT-6.3 Astra each completed the 832 missing calls on the same frozen inputs after API access resumed. These are different runs from the later competing-history study.

## GPT results

{table(['Reader','Overview / 64','Fixed / 64','Interactive / 64','Fixes','Losses','Gain in points'],[[titles[t],p['initial'],p['uniform'],p['active'],d['wins'],d['losses'],point(d['delta'])] for t in ['gpt','astra'] for p in csvrows('accuracy')if p['model']==t for d in csvrows('contrasts')if d['model']==t and d['test']=='active'and d['control']=='uniform'])}

[Inspect GPT-5.4 mini](Study.html#v00x/gpt/active) · [Inspect GPT-6.3 Astra](Study.html#v00x/astra/active)"""
    if 'neon'in tags:
        scores=next(i for i in csvrows('accuracy')if i['model']=='neon')
        def contrast(ref):
            return next(i for i in csvrows('contrasts')if i['model']=='neon'and i['test']=='active'and i['control']==ref)
        nu=contrast('uniform')
        report+=f"""

## Gemini 4 Neon after resuming

We kept all 326 original responses and finished the remaining 506 requests with the same model name, prompts and frame-selection policy. A byte-level check against the original archive verified the saved prefix and the other nine readers. The pre-resume answers were all planning decisions or overview answers. All 384 final Neon answers came from the resumed run.

{table(['Neon condition','Correct out of 64','Accuracy'],[[name,scores[k],pct(scores[k],64)]for k,name in [('initial','Eight-frame overview')]+list(zip(arms,names))])}

Interactive retrieval corrected {nu['wins']} of the errors made with fixed spacing and lost {nu['losses']} previously correct answers. The estimated difference was {point(nu['delta'])} points with a 95% recording-level interval from {point(nu['low'])} to {point(nu['high'])}. These are repeated questions on the same recordings. The additional reader expands model coverage and leaves the number of independent recordings unchanged.

### Which answers changed?

Neon recovered one [action description](Study.html#v01y/neon/active). It lost a [location question](Study.html#v00x/neon/active) and a [count of objects that changed while the camera looked away](Study.html#v18x/neon/active). For the count, interactive retrieval reached the reviewers' shared interval and Neon still missed the answer. A frame inside that interval alone cannot show which objects changed between two views.

Across the nine questions whose shared interval the overview missed, Neon reached six intervals interactively and four with fixed spacing. It answered eight of those nine questions correctly with interactive retrieval and all nine with fixed spacing. These few cases illustrate why we report temporal coverage and accuracy separately.

[Inspect Neon predictions](Study.html#v00x/neon/active) · [Resume verification](neon_resume.json)"""
    report+="""

## Next test

1. **Separate the action from its letter.** Let a reader point to timestamped examples or rank candidate evidence directly. Repeat the identical and relabeled tests to see whether the selected location stays stable.
2. **Train on competing explanations.** Generate pairs of simulations with nearly identical overviews but different hidden object histories, appearances or timings. Reward views that distinguish the histories. Keep task names and real benchmark questions out of training.
3. **Protect the overview.** Compare deliberate evidence replacement against simply adding more images. Keep a fixed portion of the budget for temporal coverage and require an explicit observation for revising the initial answer.
4. **Verify the next holdout independently.** Have people mark all sufficient evidence spans and flag undecidable cases before inference. Freeze the new design and test on disjoint sources from another collection. Report both the fraction of reachable evidence and paired answer changes.

[Reproduction guide](README.md) · [Paired effects](contrasts.csv) · [Every scored answer](trials.csv)"""
    Path('Findings.md').write_text(report,encoding='utf8')
if __name__=='__main__':findings()
