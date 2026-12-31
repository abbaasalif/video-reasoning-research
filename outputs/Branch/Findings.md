# The selector learned where simulated histories differ. Real video answers barely changed.

**Keep uniform sampling as the default.** Training on competing physical histories helped the selector find observations that distinguish those histories. On real recordings it corrected 57 errors and lost 60 correct answers. Across 12 models, accuracy changed by **−0.26 percentage points** with a paired 95% interval of **−2.69 to +2.08**. That falls short of the gain we specified before inference.

[Explore every answer and frame · local archive](../../evidence/LOCAL.md) · [All 12 models](Tables.md) · [Illustrated failures](Examples.md) · [Distribution shift](Transfer.md) · [Reproduce the study](README.md)

## What we tested

We trained a small model to predict which extra observation would help distinguish two possible histories of a scene. For example, the same objects can start and finish in similar positions after moving in different orders. We generated the competing histories in MuJoCo. A frozen DINOv3 encoder supplied the visual features. We trained the selector without benchmark questions, answer labels or simulator state. The twelve answering models stayed frozen.

We took two original three-choice questions from each of 48 new Perception Test recordings. Every model made 96 segment requests and gave 960 answers. In total, we verified 1,152 plans or attempted plans and 11,520 answers. The independent sampling units are the **48 recordings**. The six open models ran on a Colab NVIDIA L4. The viewer shows the exact timestamped images sent to each model.

| Evidence | Correct out of 1,152 | Accuracy | Change from uniform |
| --- | --- | --- | --- |
| Eight-frame overview | 698 | 60.6% | −0.69 points |
| Uniform, 16 frames | 706 | 61.3% | Reference |
| Visual novelty | 694 | 60.2% | −1.04 points |
| Shuffled training targets | 697 | 60.5% | −0.78 points |
| **Paired physical simulations** | **703** | **61.0%** | **−0.26 points** |
| Temporal edits of simulations | 682 | 59.2% | −2.08 points |
| Temporal edits of earlier real footage | 695 | 60.3% | −0.95 points |
| Answering model requests a segment | 695 | 60.3% | −0.95 points |
| Independent reviewer proposes an interval | 701 | 60.9% | −0.43 points |
| Uniform plus published action intervals | 764 | 66.3% | +5.03 points |

All but the overview use 16 distinct source frames. The choice of eight additional frames varies. Indexing, planning, a separate review pass and access to published text have different costs and information budgets.

[Paired changes in accuracy relative to uniform sampling](effects.svg)

The physics selector gained 0.52 points over shuffled targets (−1.48 to +2.60) and 0.78 over novelty (−1.65 to +3.21). The [pre-inference design](design.md) required at least three points and a positive lower interval bound against all three controls. No comparison met that rule. These results leave room for smaller effects.

## Which models benefited?

The six hosted models fell from 69.1% to 67.9% with physical-pair selection. The six open models rose from 53.5% to 54.2%. Both intervals include zero. GPT-6.3 Astra and Gemini 4 Neon each tied their uniform scores at 75 and 80 out of 96. Claude Sonnet 5.6 and Gemini 3.5 Flash Lite each gained three. GPT-5.4 mini lost nine. Qwen4 lost one. Muse Glimmer gained two. No individual reader had a strictly positive lower interval bound. [Every score and interval](Tables.md)

A separate rerun completed the two missing GPT models in our earlier 32-recording study, Resolve. Its interactive method gained five answers for GPT-5.4 mini and four for Astra. Across all twelve models, interactive retrieval scored 487/768 against 489/768 for uniform (−0.26 points, −3.52 to +2.73). Its policy, recordings and image layouts differ. We report it separately. The new edited-real control uses visual features from those 32 recordings and 16 earlier Inquiry recordings.

## Where the system failed

**Finding the right time can help or hurt.** For a [sign on a palm · local archive](../../evidence/LOCAL.md), one extra frame clearly showed a red cross. Correct answers rose from 1 to 8 of 12. For [counting drawn shapes · local archive](../../evidence/LOCAL.md), the selector skipped the moment when the person held up the page. Accuracy fell from 5 to 1 of 12. The first view was outside the estimated evidence interval. The second selection still counted as an interval hit. This explains why timing metrics need a check for visible, sufficient evidence.

**A model can ask for a useful segment and still miss the detail.** On the 12 questions where the overview missed Gemini's review interval, Astra and Sonnet 5.6 each directed a request to a relevant segment eight times. Permuting their requests across recordings gave about 2.5 hits on average. Qwen3-VL and SmolVLM2 both scored zero on this subset. They requested segment one on 92 and 89 of 96 questions respectively. Sonnet 4.6 returned extra text on its planning calls. The strict parser rejected all 96, so its guided arm always used the default physics selection. One invalid final answer was scored wrong. [Planning diagnostics](localization.csv)

**Concentrating frames can sacrifice coverage elsewhere.** On those 12 questions, reader guidance scored 84/144 and reviewer guidance 87/144, versus 74/144 with uniform sampling. These differences are exploratory. On the full panel both methods scored below uniform. Gemini gave intervals on 62 questions. Of 310 physical-selector errors on those questions, 294 included a timestamp inside the estimated interval. That does not establish 294 reasoning failures. Both reviewers are models, and a timestamp says little about legibility or the other observations required.

**Spatial detail and interpretation matter.** On a [letter-block shuffle](Examples.md), the selector captured both sides of the change, but the blocks occupied a small part of a thumbnail. On a [lamp question · local archive](../../evidence/LOCAL.md), the lamp visibly changed to blue and several models still selected a failure explanation suggested by the question. The outputs cannot tell us which internal operation failed.

**Voting did little.** In an exploratory check, each model voted across six different visual selections. It scored 701/1,152 versus 706 for uniform. In 275 cases all six choices agreed on the same wrong answer. In 224 cases the model missed the question in every one of the ten conditions, including the action timeline. Repeated calls also show variability. With identical images and prompts in the reviewer fallback, 22 of 432 answers changed. Individual fixes can reflect that instability. [Voting](consensus.csv) · [Identical inputs](fallbacks.csv)

## Are self-supervised simulations useful?

**Yes for testing a defined visual skill. We have no evidence yet that this training target improves general video QA.** On 16 held-out physical worlds, the selected extra view improved an ideal observer's expected accuracy by 5.35 points. Uniform improved it by 2.48 and shuffled training by 2.62. The result held across six seeds. This is a model of how well two known histories can be distinguished under assumed noise.

The shift to real footage was substantial. Adjacent visual features changed about 11 times as much in the real videos at matched normalized times. A classifier separated the physical worlds and real clips perfectly in the sampled folds. The simulated selector also lost to a constant midpoint on artificial edits of real footage. A clip's improvement on the edit task had little measured relationship to its QA gain (correlation −0.09, interval −0.46 to +0.32). Switching from simulated to real training inputs with the same editing objective did not establish an improvement.

The simulations teach visual separation. The answer depends on **which difference would change the answer to this question**. A moving arm may be more visually distinctive than two letters swapping places. More simulation variety alone may leave that mismatch intact. The [transfer analysis](Transfer.md) separates domain differences, timing shortcuts and the link to real performance.

## Can a harness solve this?

A harness can repair an observation error when the source contains a better view and the model can interpret it. If two different histories give the same observations, no reasoning procedure using only those observations can reliably distinguish them. The system needs another view, another source of evidence or a way to express uncertainty. If even the original recording lacks the evidence, model training cannot recover the missing fact reliably.

The clearest measured benefit came from **adding semantic information**. Published action intervals on identical uniform frames raised accuracy by 5.03 points (+1.91 to +8.42), with 117 fixes and 59 losses. On sequencing questions the score rose from 80 to 92 out of 144. For action counting it went from 40 to 50 out of 84. The tags overlap. Some lists give away the count or explicitly name the action. The result measures what a partial external account can add. It does not demonstrate an automatic system capable of generating that account.

**I would test model training next and defer a new architecture.** Neither model weights nor architectures varied under controlled training in this study. The following experiment would make that decision more informative.

1. **Measure evidence sufficiency.** On disjoint recordings from a second collection, have independent people mark the smallest sufficient time spans, spatial regions, identities and state changes. Include genuinely undecidable cases. Verify that a second person can answer from the proposed representation alone. Keep these labels out of training.
2. **Separate retrieval from evidence use.** With the same frozen model compare uniform views, automatic retrieval, verified high-resolution views, an automatically extracted event record and a verified event record. Preserve temporal coverage. Match the number of visual tokens, report extra calls and latency, and measure abstention separately. A large verified-view gain identifies room for retrieval. A further gain from verified records points toward state extraction or representation.
3. **Test training before architecture.** Train a small temporal adapter on diverse, unlabeled real and simulated video. Make it distinguish histories with similar overviews and predict which extra observation changes a held-out state prediction. Randomize when differences occur. Include pairs with no decisive view. Test on unseen sources and question families. Compare with the frozen backbone using exactly the same evidence. Only then compare persistent object memory or a different temporal encoder at matched data and compute.

## What this study can support

The sample came from 3,715 eligible full validation recordings in [Perception Test](https://arxiv.org/abs/2305.13786). We excluded 148 previously used source IDs and checked against 521 distinct earlier video files using hashes and sampled visual fingerprints. The 48 recordings are new to this project. They come from a familiar public benchmark. Exposure during foundation-model pretraining is unknown. We cannot rule out related scenes or recordings.

There are 79 descriptive questions, 11 explanatory, five predictive and just one tagged counterfactual. Only four prompts literally ask about “after” and none say “before”. This sample cannot establish a general improvement on before/after or counterfactual reasoning. The study isolates frame selection with timestamped sheets. Native-video models, full tracking stacks, high-resolution crops and reader training require separate tests.

[Methods and related work](Methods.md) · [Study protocol](design.md) · [All model outputs](trials.csv) · [Model IDs](inventory.csv) · [Question-level results](per_question.csv) · [Source credits](sources.csv)
