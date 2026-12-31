"""Written interpretation for this fixed set of clips, reading counts from the verified ledger."""
from score import *
def render():
    scores=rows('scores');pairs=rows('paired');cases=rows('clips')
    assert len(rows('trials'))==2160
    sub=rows('subgroups');stability=rows('stability')
    def score(m,a,f='all'):return next(r for r in scores if r['family']==f and r['model']==m and r['method']==a)
    def pair(m='all',b='previous'):return next(r for r in pairs if r['family']=='all'and r['model']==m and r['baseline']==b)
    def pct(m,a):return f"{float(score(m,a)['accuracy']):.1f}%"
    def case(k):
        r=next(v for v in cases if v['clip']==k)
        return f"{r['persistent']}/12 correct with persistence and {r['previous']}/12 with the previous harness"
    def ci(r):return f"{float(r['delta']):+.1f} points (95% interval {float(r['low']):+.1f} to {float(r['high']):+.1f})"
    def summary(m,label):
        r=pair(m)
        return '| '+label+' | '+' | '.join([pct(m,a)for a in arms])+' | '+r['gained']+' / '+r['lost']+' |'
    overall=pair();short=pair(b='reset');ps=score('all','persistent')
    sens=rows('sensitivity')
    def removal(ix):
        x=sens[ix];return f"{float(x['delta']):+.1f} points"
    def bycam(cam):
        return ci(next(x for x in sub if x['group']=='all' and x['baseline']=='previous' and x['camera']==cam))
    same={v['group']:v for v in stability}
    def consistency(k):
        r=same[k];return f"{r['same']}/{r['n']}"
    best=sorted(families,key=lambda f:int(score('all','persistent',f)['correct']))
    def family(f):return f"{f} ({score('all','persistent',f)['correct']}/72)"
    counts=np.concatenate([np.diff(load('records/'+k+'.json')['seconds'])for k in labels])
    prior=sum(int(x['delta'])>0 for x in cases);losses=sum(int(x['delta'])<0 for x in cases)
    report=f"""# Persistent memory did not establish a gain

[Inspect the recordings](Study.html) · [Results by model and task](Tables.md) · [Methods](Methods.md) · [Reproduce](README.md)

We trained a time-aware visual matcher on 48 simulated videos, froze the harness, and ran 12 models on 36 previously unused real recordings from [Google DeepMind's Perception Test](https://github.com/google-deepmind/perception_test). All **2,160 answers** are recorded. Every model saw one silent sheet of twelve frames per trial. Only the harness learned from simulations. The VLMs were fixed.

**Persistent memory answered {ps['correct']}/432 correctly ({pct('all','persistent')}). The previous selector answered {score('all','previous')['correct']}/432 ({pct('all','previous')}).** The paired change was {ci(overall)}. This small study is compatible with some benefit or harm. It supplies no reliable evidence of improvement. The interval resamples whole videos within each question tag. Twelve answers to the same clip do not provide twelve independent examples.

| Group | Uniform | Raw | Previous | Short | Persistent | Gains / losses vs previous |
| --- | --- | --- | --- | --- | --- | --- |
{summary('all','All twelve')}
{summary('hosted','Hosted')}
{summary('open','Open weights')}

Persistence fixed {overall['gained']} previous errors and cost {overall['lost']} correct answers. Across clips, {prior} gained votes, {losses} lost votes and {36-prior-losses} had no net change. Against adjacent-only tracking, the result was {ci(short)}. Both tracking arms use the same new network and proposals. They differ in state retention, velocity, template history and the priority assigned to returns.

## Where responses changed

The change for the six hosted models was {ci(pair("hosted"))}. For the six open checkpoints it was {ci(pair("open"))}. None of the open checkpoints gained correct answers on net. Among hosted models, GPT-5.4 mini rose from 15 to 21 correct and GPT-6.3 Astra from 25 to 26. Both Claude checkpoints lost three. Gemini 3.5 Flash Lite was level. Gemini 4 Neon fell from 31 to 27, still the highest persistent total. These are exploratory comparisons on 36 questions.

The [choice counts](stability.csv) show an additional complication. With Persistent, SmolVLM2 never selected A and Muse selected B on 27 of 36 questions, although each position was correct twelve times. This is a reason to counterbalance option order in a future run. Without a permutation test it does not establish a decoding bias.

* Moving-camera recordings gave {bycam('moving')} relative to Previous. Stationary recordings gave {bycam('stationary')}. These are different scenes with only 18 clips per group. A randomized camera intervention would be needed to attribute the difference to camera motion.
* The lowest persistent totals were {family(best[0])} and {family(best[1])}. Each tag contains six videos. [The error table](Tables.md) gives the number missed by each checkpoint in each tag.
* Hosted models gave the same answer across all five conditions on {consistency('hosted')} model–clip pairs. Open checkpoints did so on {consistency('open')}. A stable answer might reflect shared evidence, a prompt prior or a repeated mistake. The [persistent error ledger](mistakes.csv) identifies each wrong option in words and which other methods got it right. {sum(int(x['all_failed'])for x in rows('mistakes'))} model–clip pairs were wrong under every method.
* {sum(int(r['invalid'])for r in rows('trials'))} of the 2,160 outputs failed the locked answer parser. Cross-model comparisons are descriptive. Some checkpoints use quantization, different image budgets or one-token constrained decoding.

## Four clips worth replaying

**[First launch · r06](Study.html#r06).** The question asks which object was hit on the first launch. The annotated launch occupies frames 75–81. Persistent jumps from 71 to 109, and the later launches are easier to see. The official choice is the potted plant. There were {case('r06')}. Missing the launch weakens direct evidence for the first contact. The annotation covers the launch. The exact contact frame is unknown.

**[Indicated region · r24](Study.html#r24).** The gesture defining the counting region occupies frames 30–83. The persistent sheet includes frame 58 alone inside that interval. All six hosted models chose three objects, while the official count is two. Previous has two frames in the interval and also failed on all six hosted checkpoints. There were {case('r24')}. A few isolated frames can leave the traced boundary hard to reconstruct.

**[Final location · r28](Study.html#r28).** The paper is visible through the middle glass in the last frame. The correct option is the second position. There were {case('r28')}. The persistent tracker kept the same identity on zero of eight links where both ends matched, across the annotated scene. The final image alone offers a clue. Neither a correct answer nor an incorrect one establishes whether the model tracked the shuffle.

**[Occlusion · r16](Study.html#r16).** This is a positive example with {case('r16')}. Ten selected frames are identical. Persistent substitutes 159 and 785 for 141 and 168. Frame 785 falls inside a later annotated placement interval. The answer changed on several checkpoints, but this single comparison cannot identify the decisive frame.

## Where the harness broke

1. **Region proposals missed most objects.** At IoU ≥ 0.5, the automatic regions matched 1,355 of 13,032 annotated boxes (10.4%). Of 9,069 consecutive reference links, only 640 had matched boxes at both ends. Even perfect association within those matches would cover just 7.1% of all links. This is an immediate limit on the current tracking pipeline.
2. **Longer memory often lost the ID.** Among those same 640 links, Persistent preserved 131 (20.5%), Short preserved 443 (69.2%) and a post-hoc nearest-center control preserved 405 (63.3%). In 445 persistent breaks the later matched box carried a different existing ID. The 87,268 logged returns across the panel are proposed links, not confirmed recoveries. Four links in each of the two frozen modes reuse one indexed sample.
3. **The expiry rule breaks sparse association.** With shuffled reference boxes supplied as detections, the persistent tracker preserved 409 of 9,067 matched links. In 8,478 breaks the earlier ID was new and the next observation arrived after its 0.6-second expiry. With identical boxes and a fixed 120 ms clock, 5,677 links survived. Nearest center retained 8,683. Suppressing camera compensation retained 356. With one observation removed, only 56 of 2,504 bridges survived in the timestamped version. These are sparse diagnostic streams. Their timing differs from the dense stream used for QA, where the fixed-step control improved 131 retained links to just 141.
4. **Time conditioning also misbehaved at short steps.** In a [stationary-box check](probe.csv), a single identical box with unchanged appearance followed 15 or 35 observations 100 ms apart. The matcher declined a perfect continuation after 33.3 ms yet kept it after 66.7 ms. After two observations both steps worked. The index contains {sum(counts<.04):,} of {len(counts):,} gaps below 40 ms. Training covered diverse delays but only a short track history. This probe establishes a failure case, without estimating how often it caused an actual switch.
5. **Twelve frames routinely missed brief events.** In a post-hoc check against 227 annotated actions in 33 recordings, Persistent covered 142 with at least one frame. It missed 50 of 81 subsecond actions, saw 30 once and only one twice or more. Uniform also missed 50. These annotations include actions unrelated to the chosen question. They reveal sampling limits without assigning every mistake to a missed event.

## Which videos were new

The real recordings were held out from training, and none matched any of 425 earlier project MP4 files by digest. Model pretraining exposure is unknown. We used the official validation split and balanced answer positions, camera flags and question tags. This is a selected panel. It is not a benchmark-wide score.

The cup-game flag was zero for every selected clip. Review found glass shuffling in r00 and r28, a familiar task in new footage. Dropping both gives {removal(3)} against Previous. Dropping the entire object-permanence group gives {removal(5)}. Removing only r01, whose decoded length differs from metadata by three frames, gives {removal(1)}. The locked main result retains all clips. [All exclusions](sensitivity.csv) are recorded.

## Decision for the next iteration

Keep Previous and Raw as baselines. Before another paid run, require the learned matcher to preserve stationary identities across irregular time steps, stand up to the nearest-center control on held-out simulations and improve proposal coverage on a separate development split. Train with independent variation in track age, gap, missed observations and similar distractors. Use genuine camera trajectories with depth changes. Compare short local bursts with single snapshots at a matched image budget. Reserve a fresh real panel for evaluation. The current clips have now been inspected.

This experiment measures offline frame selection. It does not establish how well models could use the journal directly, write OpenCV code or reason from an accurate event timeline.
"""
    Path('Findings.md').write_text(report,encoding='utf8')
if __name__=='__main__':render()
