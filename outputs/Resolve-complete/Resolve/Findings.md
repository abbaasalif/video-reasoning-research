# Better timing estimates did not improve video answers

**The learned selector found frames that distinguished different timings, but missed many moments that mattered to the question.** On 32 new recordings, 12 models answered 487 of 768 questions correctly with interactive retrieval (63.4%). Fixed spacing scored 489 (63.7%). The eight-frame overview alone scored 503 (65.5%).

[Inspect every prediction · local archive](../../../evidence/LOCAL.md) · [See three illustrated examples](Examples.md) · [Results by model](Tables.md) · [Read the protocol](protocol.md)

## Did retrieval help at the same frame budget?

All six final conditions showed 16 distinct frames, including the same eight overview frames. The reader could request four more images twice. In the interactive conditions, a model chose a time window or region. A small learned selector ranked candidate frames there. The answer came from a fresh call with the images and the original question.

| Evidence | Correct | Accuracy |
| --- | --- | --- |
| Overview only, 8 frames | 503 / 768 | 65.5% |
| Even spacing | 489 / 768 | 63.7% |
| Earlier interactive coverage score | 481 / 768 | 62.6% |
| New score without reader guidance | 480 / 768 | 62.5% |
| New score with reader guidance | 487 / 768 | 63.4% |
| New score with reassigned letters | 490 / 768 | 63.8% |
| Frames chosen for the other question | 478 / 768 | 62.2% |

The new method fixed **49** uniform errors and lost **51** correct answers. The paired change was **-0.26 percentage points** with a 95% interval from -3.52 to +2.73. Against the earlier selector the change was +0.78 points. Against the other question's evidence it was +1.17 points (-0.78 to +3.12). The study required at least three points over both fixed spacing and partner replay, with both lower bounds above zero. It failed that test. The data do not establish that every method is equivalent.

[Changes by model with recording-level bootstrap intervals](effects.svg)

The first eight frames were already informative. Interactive retrieval corrected 64 initial mistakes but replaced 80 correct initial answers with errors. Adding sheets changes the visual context and prompt length. The comparison cannot isolate distraction from other effects of the extra input.

## What happened when readers disagreed?

On 38 questions, the most common initial answer received at most two thirds of valid votes. Interactive retrieval scored 51.5%, versus 52.2% with fixed spacing and 50.2% with partner replay. This is a diagnostic of disagreement among models. We did not observe an individual model's internal uncertainty.

## Where the search failed

Two blinded model reviewers, Claude Sonnet 4.6 and Gemini 3.5 Flash Lite, independently inspected 48 frames. They marked overlapping local evidence on 23 questions. The overview already reached 14 of those intervals. The other nine produced 108 reader–question pairs.

| Outcome on these nine questions | Interactive | Fixed spacing |
| --- | --- | --- |
| Outside the 148-frame index | 0 | 0 |
| Outside both requested frame pools | 58 | 0 |
| Available in a pool but skipped | 21 | 60 |
| At least one selected timestamp inside | 29 | 48 |

These are [observed paths](opportunities.csv). The second request depends on what the first returned. A timestamp inside the overlap may still miss a detail in a crop. A correct answer can also come from another part of the recording. The spans are model judgments, with no human adjudication. An earlier second Claude review is retained separately. The final results use the original cross-provider plan.

One [device question · local archive](../../../evidence/LOCAL.md) shows the problem. Qwen4 focused on the outlet after the device was plugged in. That established its later state. The question depended on whether it had been plugged in at the beginning.

## Action letters affected the search

On 768 valid triples, the models repeated the same first action 86.6% of the time with the same menu. After all the letters changed, they chose the same physical action 46.7% of the time. On Qwen2.5-VL the counts were 64 of 64 and 1 of 64. It kept the old letter 38 times. This is evidence of sensitivity to how actions are presented. It does not show that every change is a letter preference.

For 176 of 768 answers the two questions on the same recording produced identical interactive sheets. On those paths the replay comparison cannot show any value from question-specific retrieval.

## What the training signal did learn

We trained on 40 unlabeled simulations. Given seven ways the same motion could unfold between two endpoints, the selector learned which observation should reduce uncertainty about visual states at hidden moments. On eight held-out simulations, it beat the earlier score on all eight and pure visual novelty on six. The table shows estimated information gain in bits per hidden binary comparison. Compare methods within each row. The candidate sets and time windows differ between rows.

| Test | Average choice | Farthest in time | Novelty | Coverage | New score | Best possible |
| --- | --- | --- | --- | --- | --- | --- |
| 2,000 simulated choices | 0.0347 | 0.0463 | 0.0500 | 0.0454 | 0.0546 | 0.0646 |
| 256 real first windows | 0.2139 | 0.2719 | 0.3195 | 0.2500 | 0.3546 | 0.3801 |

The real-window check is exploratory. It applies the same timing assumptions used to create the training target to every possible first window. This tests whether the proxy transfers. It cannot establish that a frame distinguishes the actual answer options. [Training record](gain_training.json) · [Real window audit](transfer.csv) · [How the teacher works](Methods.md)

## Scope and completion

Each model saw the same 64 three-choice questions on 32 full recordings chosen from 3,747 eligible Perception Test sources. The selection excluded 116 previously used source IDs. File hashes and a five-frame visual check against 489 unique prior files found no close copies. The videos were new to our experiments. Foundation model pretraining exposure is unknown. These are new recordings from a familiar benchmark, and some questions can be answered from a single image.

We froze training, prompts and scoring before answer inference. The tracker and encoder were inherited. The reader chooses where to look, and the visual score has no text input. The comparisons match final source frames, while the interactive methods also pay for indexing and planning. We resampled recordings 20,000 times with the model set fixed. The effective number of independent recordings is 32.

All six open checkpoints ran on Colab L4 hardware. After a runtime interruption, Muse Glimmer resumed from a verified 560-call prefix and generated the remaining 272 answers with the same checkpoint. All twelve models in the [inventory](inventory.csv) are complete. The original ten complete response logs passed a byte-level check. GPT-5.4 mini and GPT-6.3 Astra each completed the 832 missing calls on the same frozen inputs after API access resumed. These are different runs from the later competing-history study.

## GPT results

| Reader | Overview / 64 | Fixed / 64 | Interactive / 64 | Fixes | Losses | Gain in points |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 35 | 31 | 36 | 12 | 7 | +7.81 |
| GPT-6.3 Astra | 50 | 54 | 58 | 7 | 3 | +6.25 |

[Inspect GPT-5.4 mini · local archive](../../../evidence/LOCAL.md) · [Inspect GPT-6.3 Astra · local archive](../../../evidence/LOCAL.md)

## Gemini 4 Neon after resuming

We kept all 326 original responses and finished the remaining 506 requests with the same model name, prompts and frame-selection policy. A byte-level check against the original archive verified the saved prefix and the other nine readers. The pre-resume answers were all planning decisions or overview answers. All 384 final Neon answers came from the resumed run.

| Neon condition | Correct out of 64 | Accuracy |
| --- | --- | --- |
| Eight-frame overview | 56 | 87.5% |
| Even spacing | 57 | 89.1% |
| Coverage | 57 | 89.1% |
| Blind gain | 53 | 82.8% |
| Interactive gain | 56 | 87.5% |
| Relabeled gain | 55 | 85.9% |
| Partner replay | 54 | 84.4% |

Interactive retrieval corrected 1 of the errors made with fixed spacing and lost 2 previously correct answers. The estimated difference was -1.56 points with a 95% recording-level interval from -7.81 to +3.12. These are repeated questions on the same recordings. The additional reader expands model coverage and leaves the number of independent recordings unchanged.

### Which answers changed?

Neon recovered one [action description · local archive](../../../evidence/LOCAL.md). It lost a [location question · local archive](../../../evidence/LOCAL.md) and a [count of objects that changed while the camera looked away · local archive](../../../evidence/LOCAL.md). For the count, interactive retrieval reached the reviewers' shared interval and Neon still missed the answer. A frame inside that interval alone cannot show which objects changed between two views.

Across the nine questions whose shared interval the overview missed, Neon reached six intervals interactively and four with fixed spacing. It answered eight of those nine questions correctly with interactive retrieval and all nine with fixed spacing. These few cases illustrate why we report temporal coverage and accuracy separately.

[Inspect Neon predictions · local archive](../../../evidence/LOCAL.md) · [Resume verification](neon_resume.json)

## Next test

1. **Separate the action from its letter.** Let a reader point to timestamped examples or rank candidate evidence directly. Repeat the identical and relabeled tests to see whether the selected location stays stable.
2. **Train on competing explanations.** Generate pairs of simulations with nearly identical overviews but different hidden object histories, appearances or timings. Reward views that distinguish the histories. Keep task names and real benchmark questions out of training.
3. **Protect the overview.** Compare deliberate evidence replacement against simply adding more images. Keep a fixed portion of the budget for temporal coverage and require an explicit observation for revising the initial answer.
4. **Verify the next holdout independently.** Have people mark all sufficient evidence spans and flag undecidable cases before inference. Freeze the new design and test on disjoint sources from another collection. Report both the fraction of reachable evidence and paired answer changes.

[Reproduction guide](README.md) · [Paired effects](contrasts.csv) · [Every scored answer](trials.csv)