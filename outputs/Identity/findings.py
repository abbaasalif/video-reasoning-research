from score import *
def rows(f):return list(csv.DictReader(open(f+'.csv',encoding='utf8')))
def one(f,**kw):return next(r for r in rows(f) if all(r[k]==v for k,v in kw.items()))
def summary(a,m='all'):return one('summary',model=m,arm=a)
def pair(a,b,m='all'):return one('paired',model=m,base=a,new=b)
def pp(v):return '%+.1f'%float(v)
def interval(p):return pp(p['low'])+' to '+pp(p['high'])
def effect(p):return pp(p['pp'])+' points ('+interval(p)+')'
def n(a,m='all'):return int(summary(a,m)['correct'])
def agree(a,m='all'):return one('adherence',model=m,arm=a,scene='all')
def countfield(a,f):return int(summary(a)[f])
def pane(m):return '| '+names.get(m,m.title())+' | '+' | '.join(str(n(a,m)) for a in methods)+' | '+('%+d'%(n('evolve',m)-n('direct',m)))+' |'
assert len(rows('trials'))==720
d,u,v,w,h=methods
p=pair(d,w);q=pair(v,w);t=pair(w,h);hist=pair('previous',w);change=one('changes',model='all',arm=w)
prior=[summary(a)['prior'] for a in arms]
a=agree(w);g=agree(w,'hosted');o=agree(w,'open')
alltrials=rows('trials')
probes=Counter(i['hint'] for i in rows('probes') if i['selected']=='1')
def line(k):
    r=one('per_clip',short=k)
    return '| '+k+' | '+r['truth']+' | '+' | '.join(str(r[x]) for x in ['forward','reverse','stitched']+methods)+' |'
titles=['Direct','Tools only','Visual memory + adaptive','Self-evolving','Evolved without endpoint text']
def totals(i,m):
    a=summary(m)
    return f"| {titles[i]} | {a['correct']}/144 | {float(a['rate']):.1f}% | {a['real']}/72 | {a['rotation']}/72 | {a['other_ten']}/120 | {float(one('bias',model='all',arm=m)['balanced_accuracy']):.1f}% |"
def cond(a,b):
    p=pair(a,b)
    return f"| {titles[methods.index(a)]} → {titles[methods.index(b)]} | {p['rescued']} | {p['regressed']} | {pp(p['pp'])} | {interval(p)} |"
def table(lines):return '\n'.join(lines)
route=one('posthoc',model='all',arm=w)
def cnt(k):return sum(int(r[k]) for r in alltrials if r['arm'] in (u,v,w))
msg=f"""# The gain comes from tracking on rotating tables

[Explore the evidence](Study.html) · [Methods](README.md) · [Failures](failures.csv) · [All trial outcomes](trials.csv)

**The upgraded system improved on the 12-clip panel, with a sharp split by scene.** From direct to evolved, the panel moved from {n(d)} to {n(w)} correct out of 144. The six rotating clips contributed {countfield(w,'rotation')-countfield(d,'rotation'):+d} correct answers and the six filmed clips contributed {countfield(w,'real')-countfield(d,'real'):+d}. The same tracker alone solved 6/6 rotating clips and 2/6 filmed clips. This is evidence for specialized perception assistance. The run cannot establish that the underlying models learned to reason better.

**Evolution has no clear independent advantage.** Memory and adaptive sampling scored {n(v)}/144. The change from that condition to evolution was {effect(q)}. The evolved policy chose base guidance on {probes['base']}/12 checkpoints, identity guidance on {probes['track']} and composed guidance on {probes['compose']}. Sampling, tool choices and instructions can all change together. The development set has just two clips.

## Results

| Method | Correct | Accuracy | Filmed | Rotating | Excluding demos | Balanced accuracy |
|---|---:|---:|---:|---:|---:|---:|
{table(totals(i,m) for i,m in enumerate(methods))}

Always choosing Right scores 72/144 since six targets end Right, four Left and two Center. Always choosing A scores 60/144. Balanced accuracy weights each of the three true positions equally. Each model has only 12 scored questions per condition. One answer changes its score by 8.3 percentage points. The no-end-text control retains all the images, including the markers.

| Checkpoint | Direct | Tools | Memory | Evolved | No end text | Evolved minus direct |
|---|---:|---:|---:|---:|---:|---:|
{table(pane(m) for m in tags)}
{pane('hosted')}
{pane('open')}

Hosted and open group rows are out of 72. The open checkpoints have constrained decoding and different image-token budgets. Any difference between groups reflects these choices as well as differences in the models.

## Paired changes

| Comparison | Fixed | Broke | Change in points | 95% clip bootstrap |
|---|---:|---:|---:|---:|
{table(cond(x,y) for x,y in [(d,u),(d,v),(d,w),(v,w),(w,h),(d,h)])}

Each comparison resamples whole clips with all models kept together. A wide interval is expected. These 144 paired outcomes represent 12 previously used videos. Results are exploratory. A single run also mixes in decoding variation.

The previous direct, tools, memory and evolved totals were {', '.join(prior)} out of 144. Compared with prior evolution, this run fixed {hist['rescued']} and spoiled {hist['regressed']} answers, a change of {effect(hist)}. The direct baseline also moved by {n(d)-int(prior[0]):+d} answers despite identical overview images. The increase in evolved advantage over its own direct baseline was {pp(change['difference_pp'])} points ({interval(change)}). This compares whole harness versions. It cannot assign the effect to any single change. See [paired.csv](paired.csv) and [changes.csv](changes.csv).

## When the harness is wrong

The harness reports a **predicted endpoint in words** in both memory conditions. On the 96 model trials where the revised track was right, evolved answers agreed {a['agreed_correct']} times. On the 48 where it was wrong, models repeated that wrong estimate {a['agreed_wrong']} times, recovered the correct answer {a['recovered']} times and chose the remaining incorrect position {a['alternate_wrong']} times. Hosted models recovered {g['recovered']}/24. Open models recovered {o['recovered']}/24. These are observed endpoint matches, not proof of why a particular model answered as it did.

Removing all three endpoint sentences changed the total from {n(w)} to {n(h)}. The replay fixed {t['rescued']} and lost {t['regressed']} answers. It uses the exact same ordered images and selected tools. Other estimates, including the starting location, remain visible. A model can still use the last ring. This measures sensitivity to endpoint text, not an isolated reasoning skill.

| Clip | Truth | Forward | Reverse | Revised | Direct | Tools | Memory | Evolved | No end text |
|---|---|---|---|---|---:|---:|---:|---:|---:|
{table(line(label(k))for k in sorted(gold))}

The last five columns count correct models out of twelve. R denotes a filmed shuffle and S a rotating table.

* **R07 shows a useful correction.** Neither single sweep selects Left. The revised path uses three reverse replacements and gets Left. [See the memory sheet](cache/{cases['shell_game-0007']['memo']}.jpg).
* **R08 shows localization drift.** At F732 the revised ring is on a dark sleeve. The two single sweeps both end Left. The revised track ends Right and the target ends Center. [Inspect F732](cache/{cases['shell_game-0008']['memo']}.jpg).
* **R09 shows false agreement.** Both directions and the revised path predict Right. The reference is Left. Five disputed intervals remain despite identical terminal estimates.
* **R10 shows a harmful edit.** Forward reaches the correct Right. The revised path takes two disputed reverse segments and ends Left. [Inspect the paths](cache/{cases['shell_game-0010']['memo']}.jpg).
* **Option bias remains.** SmolVLM2 chose C on all 12 direct questions and 10/12 evolved ones. Qwen3.5 selected A on 11/12 evolved trials. Qwen2.5-VL declined from 4 to 2 correct with evolution, while Qwen4 rose from 3 to 8. [All letter counts](bias.csv).

The harness delivered zero duplicate inspection sheets across 432 assisted trials. It substituted actions {cnt('fallback')} times, including {cnt('blocked')} unambiguous requests for an unavailable letter. The remaining fallbacks include responses the parser could not confidently map. Open decoding prevents invalid choices. The control reused the same decisions and is excluded from this count.

## Should DINOv3 or ARC-SORT be added?

| Association method | Model panel, 12 clips | Supplemental, 46 clips | Filmed, 9 combined | Rotating, 49 combined |
|---|---:|---:|---:|---:|
| Forward | 7 | 39 | 2 | 44 |
| Reverse | 8 | 38 | 3 | 43 |
| Revised motion | 8 | 40 | 3 | 45 |
| DINOv3 appearance | 4 | 19 | 3 | 20 |
| Motion with DINOv3 gate | 7 | 39 | 1 | 45 |
| ARC-SORT, losses scored as misses | 3 | 7 | 0 | 10 |

**Keep the motion estimate as the current default.** [DINOv3 features](https://github.com/facebookresearch/dinov3) matched crops between anchors. The selective gate changed the correct R07 endpoint to a wrong one. On R09 it changed one wrong endpoint to another. A similar loss occurred on the extra real clip 0004. Matching near-identical cups using appearance can also match lighting, hands or background. The experiment does not test distinctive objects or dense segmentation tracking.

[ARC-SORT](https://github.com/Athlitix/arcsort) retained a matchable final ID on 3/12 plus 10/46 clips. Among those 13 endpoints, ten were right. On all nine filmed clips it failed to deliver a final match. That is a coverage problem with these detections and this configuration. It does not test an independently trained cup detector. Neither DINOv3 nor ARC-SORT contributed to model prompts. See the [panel](tracking.csv) and [additional clips](supplemental.csv).

On the additional 46 videos, five opening cues failed the support check. The top-candidate track nevertheless got three of those right. Restricting to strong openings yields 37/41. The two development clips are excluded from both tables.

## What to change next

1. Require a visible cup base or mask before accepting an anchor. During hand occlusion store a missing observation instead of updating the appearance template on a sleeve.
2. Expose conflicting paths and defer a single endpoint when the sweeps disagree internally. A retrospective rule using assistance only with a verified start, matching endpoints and zero disputed segments gives {route['posthoc_routed']}/144. It selects precisely the six rotating clips. This is a diagnostic after seeing results and cannot validate a deployment rule.
3. Collect fresh filmed shuffles with balanced targets and independently annotated identities immediately before and after hand crossings. Measure identity switches and recovery time as well as final rank. Test DINOv3 on masked crops and ARC-SORT on short tracklets with re-entry against the same detections.
"""
Path('Findings.md').write_text(msg,encoding='utf8')

p=Path('Findings.md')
s=p.read_text(encoding='utf8')
if '24 of 144' not in s:
    s=s.replace('## Results','''**The main remaining weakness is the real shuffle.** Compared with the previous evolved system, the new version goes from 28 to 57 correct on rotating tables and from 27 to 22 on filmed shuffles. The improvements are concentrated in one scene type. On the same 12 clips the vision specialist alone scores 8/12, equivalent to 96/144 if repeated for every model. That exceeds the best model-panel average. General-purpose models have yet to add value over the specialist here.

## Results''')
    s=s.replace('despite identical overview images.', 'despite identical prompts and overview images. On [24 of 144 direct trials](baseline_match.csv), all hosted, the predicted option changed. Recorded model identifiers match. The Neon token cap increased for this run.')
    s=s.replace('Hosted and open group rows are out of 72.', 'Hosted and open group rows are out of 72. Muse Glimmer improved from 4/12 to 8/12. All four additional correct answers came from rotating scenes. Qwen4 gained four on rotating scenes and one on filmed shuffles.')
    s=s.replace('These 144 paired outcomes', 'See [reference.csv](reference.csv) for comparisons with the majority baseline and tracker alone. These 144 paired outcomes')
p.write_text(s,encoding='utf8')

