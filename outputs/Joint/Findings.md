# Qwen learned to repair visual features. Did it learn which way time runs?

**We found no reliable improvement in video answers.** The new module lets all 16 frames interact before Qwen reads the question. It improved reconstruction on held-out training-domain footage by 0.95%. On a different dataset, original Qwen got **391 of 575** published questions right and Qwen with the module got **387**.

The clearest failure was playback direction. When reversing the frames required the opposite answer, **both systems repeated their answer on 64 of 80 pairs**. They each solved both directions 14 times. The module changed the visual tokens, but those changes rarely changed the final choice.

[Explore all frames and answers · local archive](../../evidence/LOCAL.md) · [Review the 188 remaining errors](failures.csv) · [See the study design](protocol.md) · [Reproduce the run](README.md)

## What changed in Qwen?

The previous exercise encoded one image at a time. Here the new module takes all 384 visual tokens from 16 frames together. A 3D convolution compares nearby patches across space and time. Two attention layers can compare any patch with any other patch across the clip. The result is added to Qwen's original visual representation before language decoding.

We froze all of Qwen3-VL-2B-Instruct and trained 1,087,361 new parameters for 600 steps on an NVIDIA L4. We used 160 Perception Test recordings and held out another 36 for validation. Training hid visual regions, matched their features to the correct time and identified swapped time positions. The model received no questions, answer letters, task categories or human labels during training. The training archive contains images and sampling metadata. The test questions were uploaded only after the weights were saved. The answer keys stayed local.

## A fair comparison on a different collection

We tested [TempCompass](https://github.com/llyx97/TempCompass), a different collection from [Perception Test](https://github.com/google-deepmind/perception_test). The [TempCompass authors](https://arxiv.org/abs/2403.00476) describe constructing contrasting clips, including reversals. We kept the 204 numeric source clips separate from edited variants. Before inference, we screened one sampled frame per source and retained 118 likely live-action recordings for the main analysis. We set aside 26 graphics or game clips and 60 uncertain clips. A single-frame review cannot certify provenance. We also report all 204 sources below.

The 118 clips spanned 3.5 to 35.2 seconds with a median of 11.8 seconds. None of the 204 source files matched our 761 historical file hashes. We also compared five visual fingerprints per source, forward and backward, against all 196 development videos. Among 39,984 combinations the smallest mean bit difference was 33%. The clips were new to our project. Re-edited excerpts and exposure during Qwen's pretraining remain possible.

Each run used the same 16 uniformly spaced frames, the same 192 × 128 pixels per frame and the same ordered choices. Qwen received separate images, without audio, duration or timestamps. We scored the most likely permitted answer letter at evaluation time. In the repeated frame control, the new module processes copies of each frame independently. The language model still sees all 16 distinct frames. This tests whether the module benefits from seeing neighboring frames, while the repeated input itself is unusual.

| Reader | Published questions | Correct | Both directions right |
| --- | ---: | ---: | ---: |
| Original Qwen | 391/575 | 68.0% | 14/80 |
| Qwen with joint module | 387/575 | 67.3% | 14/80 |
| Repeated frame control | 386/575 | 67.1% | 15/80 |

The joint module changed 18 published answers. It **fixed six, lost ten and switched between wrong options twice**. Accuracy changed by −0.70 percentage points. The 95% paired bootstrap interval was −2.25 to +0.81 points. An exact within-clip test gave *p* = 0.51. The difference between joint and repeated-frame processing was just one extra correct answer, with an interval from −0.95 to +1.29 points. Neither comparison supports a reliable gain.

The test contains multiple wordings per clip. We resampled whole clips 20,000 times. Weighting recordings equally gave a change of −1.09 points. Seven of the 16 changes in correctness involved a tied maximum in at least one reader at bfloat16 precision. Using fractional credit for tied choices instead of choosing the first gives 390 versus 388.5 out of 575. We used one training seed. These intervals represent uncertainty over videos only.

**All-source check.** Across all 946 published questions on 204 sources, original Qwen scored 643 and the joint system scored 642. Both solved 79 of 290 reversal pairs. These figures include the screened subset and are not independent replications or official full-benchmark scores.

[Paired intervals and tests](contrasts.csv) · [Ties and pair counts](summary.csv) · [Duplicate checks](audit.json)

## Recognizing an action was easier than ordering it

| Question family | Recordings | Original | Joint | Fixed | Lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Action | 87 | 271/293 | 269/293 | 1 | 3 |
| Order | 33 | 50/101 | 48/101 | 1 | 3 |
| Direction | 27 | 33/83 | 32/83 | 1 | 2 |
| Speed | 24 | 29/89 | 30/89 | 3 | 2 |
| Attribute change | 3 | 8/9 | 8/9 | 0 | 0 |

Action questions made up more than half the main set. On the remaining 282 questions the joint model got 118 right, or 41.8%. It answered every order question correctly for just **7 of 33 clips**, compared with eight for the original reader. All three readers got the four questions with the literal words “before” or “after” right. That subset is too small to establish a general result.

Speed is especially difficult to interpret. Equally spaced images without elapsed time hide absolute speed, and sparse frames can miss brief changes. The nine attribute questions cover only three recordings. The scores cannot separate sampling problems from perception and language errors.

## Three cases worth inspecting

### Correct events, wrong sequence

[Sixteen model input frames showing a chef shaping dough and smiling · local archive](../../evidence/LOCAL.md)

The joint model recognized [shaping dough first · local archive](../../evidence/LOCAL.md) and [smiling in the second part · local archive](../../evidence/LOCAL.md). When asked for [the complete sequence · local archive](../../evidence/LOCAL.md), it chose shaping dough followed by cutting it. Original Qwen and the repeated frame control got the sequence right. The joint model's two leading scores were just 0.125 apart.

After seeing this case, we inspected 13 clips with a sequence question and two questions about its constituent events. The joint model got both individual events right on two clips and all three questions right on one. The chef was the sole case of two correct parts and a wrong sequence. Original Qwen got all three questions right on three clips. This exploratory check shows that even individual event recognition is often incomplete. Different options across prompts also make the comparison imperfect.

[Review the 13 question triples](triples.csv)

### Reversed footage, unchanged answer

[The runners appear in the 16 sampled frames · local archive](../../evidence/LOCAL.md)

[The runners question · local archive](../../evidence/LOCAL.md) asks which way the athletes are moving. The benchmark labels the forward direction left to right. All three readers chose right to left both times. Select “Reverse frames” in the viewer to inspect the same evidence in the opposite order.

Across 80 two-choice pairs from 27 live-action sources, the individual score was 92/160 for both original and joint Qwen. That 57.5% obscures the failure. Each reader got 14 pairs completely right, gave the same answer twice on 64 and inverted both answers on two. The joint module gained two whole pairs and lost two. The paired change was zero, with a 95% interval of −5 to +5 points.

We derived these probes using identical question stems and differing answer texts from the benchmark's original and reversed annotations. We fixed their option order within each pair. There were 71 direction and nine attribute-change pairs. They test sensitivity to reversing a sequence. They do not measure every form of temporal reasoning.

[Inspect the reversal pairs](pairs.csv)

### A gain that depended on wording

[In the curtain clip · local archive](../../evidence/LOCAL.md), the room brightens when the curtains open. Original Qwen chose “turning brighter” in both directions. The joint module correctly changed its answer when the sequence was reversed. On [a second wording · local archive](../../evidence/LOCAL.md) and [a third wording · local archive](../../evidence/LOCAL.md) about the same clip, it repeated an answer. An improvement on one prompt did not generalize to the other two.

There were also clear gains on individual published questions. [The pineapple clip · local archive](../../evidence/LOCAL.md) shows a hand gripping the fruit and removing it from view. The joint model selected picking it up. Both other readers selected pushing it forward.

## What did self-supervision teach the module?

| Held-out diagnostic | Observation |
| --- | --- |
| Mean squared error at hidden positions | 0.5115 with mean filling, 0.5066 with the module |
| Recordings with lower mean error | 33 of 36 |
| Both swapped positions identified | 11 of 144 sequences |
| Mean correct positions among the two selected | 0.625 of 2, versus 0.25 for random selection |
| Mean cosine similarity on clean development inputs | 0.991 between original and updated tokens |

The 0.95% relative reduction in hidden-feature error had a 95% interval of 0.68% to 1.24% over validation recordings. These are standardized feature errors. The 144 sequences reuse four overlapping windows per recording. The swap head gets more information than chance but still misses at least one swapped position on 133 sequences. Its predictions are used only to evaluate training.

We checked that the new code actually used context on all 204 test clips. The median size of the change in visual tokens was 10.6% of the original token norm. Replacing cross-frame context with repeated copies changed the output by 9.3% of that norm. Shuffling the temporal module's input and restoring the output order changed it by just 2.25%. These are feature differences, not accuracy measures. The language reader received the same predicted option in all three runs on 555 of 575 questions.

The training loss fell from 1.493 to 1.378 between the first and last 50 steps. A lower loss and a measurable response to other frames did not produce reliable gains in deciding which event came first.

[Training log](steps.jsonl) · [Development metrics](development.json) · [Per-clip feature checks](effects.json) · [Saved weights · local archive](../../evidence/LOCAL.md)

## What to test next

**Keep original Qwen as the baseline.** This run changed the representations but gave the reader little additional usable information. It does not establish that all temporal modules fail or that the entire language model needs retraining.

1. **Require motion direction to matter during training.** Both forward and reversed windows were treated as valid sequences in this run. Predict signed displacement of persistent visual regions between two time points. Score the same regions with the order reversed and require the displacement to change sign. Include occlusion and similar-looking regions. This requires no answer letters.
2. **Test what reaches the reader.** Compare a small diagnostic trained on frozen visual tokens to the frozen language reader on the same unseen sequences. If the signal is available in the tokens but absent in the answer, test limited adaptation of the visual-language connection. If both fail, improve visual tracking and the training objective first.
3. **Separate missing evidence from interpretation.** On a fresh dataset, compare the same number of images with and without real timestamps. Add a dense reference condition to check whether the sparse inputs show the event. Repeat across training seeds and evaluate paired reversal success alongside ordinary accuracy.

*Images are sampled from TempCompass, with original watermarks preserved. We resized and grouped frames for inspection. See the [source and reuse notes](README.md).*
