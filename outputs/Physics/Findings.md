# Seeing the crossing versus reasoning about it

**Giving models a verified event timeline improved accuracy by 21.9 percentage points. Selecting the exact crossing frames improved it by only 2.1 points, with an interval that includes zero.** The existing visual memory harness tied the direct baseline.

[Try the paired races · local archive](../../evidence/LOCAL.md) · [Watch three examples · local archive](../../evidence/LOCAL.md) · [Compare all 12 models](Tables.md) · [Reproduce the analysis](README.md)

The experiment measures the effect of supplying better evidence to existing models. The models received no training. A simulator provided a way to know exactly which events occurred and when. The experiment does not establish that the harness can extract those measurements itself or that simulation training improves real-video performance.

## The experiment

We simulated 24 races arranged into 12 pairs. Within a pair, the camera, pins, other three marbles, question and choices stay fixed. Moving one marble by 8–48 mm at release changes the correct answer through the subsequent dynamics. Four pairs ask which marble crossed immediately before another, four ask which crossed immediately after, and four ask which took longest between two gates.

Each of 12 models completed eight conditions, giving 2,304 scored answers from 3,168 primary model calls. The analysis pairs each model's results on the same race and checks whether it solved **both** variants. A further 144 post hoc calls checked the strongest direct results. The task and contrasts are recorded in the [frozen design](protocol.md).

| Evidence supplied | Correct out of 288 | Accuracy | Both races correct out of 144 pairs |
|---|---:|---:|---:|
| Question alone | 69 | 24.0% | 1 |
| Uniform 12 frames | 135 | 46.9% | 39 |
| Adaptive 12 frames | 135 | 46.9% | 38 |
| Uniform 36 frames | 136 | 47.2% | 43 |
| Visual memory with review | 135 | 46.9% | 41 |
| Simulator-selected 12 frames | 141 | 49.0% | 43 |
| Same frames with identity initials | 134 | 46.5% | 42 |
| Verified event timeline, text only | 198 | 68.8% | 76 |

**Retrieval.** The primary contrast compared 12 event-selected and 12 uniformly sampled frames at equal image resolution and call count. Selection included the first video frame at or after each crossing, filling the remaining slots with endpoints and temporal coverage. The share of crossings within 25 ms of a displayed frame rose from 15.6% to 100%. The model fixed 18 errors but lost 12 previous successes, a net +2.08 points. The descriptive 95% pair-bootstrap interval was −1.39 to +5.90 points. Even perfect timing coverage is different from reading the evidence correctly.

**Identity and memory.** Adding simulator-provided color initials to the same frames corrected 23 decisions and lost 30. These marbles already have distinct colors, and overlays can obscure small objects. This comparison has limited bearing on tracking visually identical or occluded objects. The general harness with two inspections and a review corrected 24 direct misses and lost 24 direct successes. Its extra calls showed no net improvement on the panel. It revised evidence in 78 of 288 trials.

**Structured measurements.** The timeline gave only the gate, marble color and first crossing time for each of eight events, sorted by time. It fixed 83 direct errors and lost 20 direct successes. The change was +21.88 points, with a 95% pair-bootstrap interval of +16.32 to +27.78. Supplying the log simultaneously changes the modality, localizes the events, resolves identity and orders the observations. For before and after, the model can read a neighbor in an already ordered list. This is an informative diagnostic, with no way to attribute all 21.88 points to any one component.

The intervals resample complete twin pairs within each question type 20,000 times while retaining all models' paired outcomes. A second parser recovering explicit terminal choices raised Direct 12 from 135 to 138 and Event 12 from 141 to 144. The primary gap stayed at six answers. Invalid choices count as errors in primary scoring. See [paired changes](paired_changes.csv) and the [sensitivity analysis](sensitivity.csv).

## Before, after and duration

| Query | Direct 12 | Event 12 | Memory | Timeline |
|---|---:|---:|---:|---:|
| Immediately before | 47/96 | 50/96 | 48/96 | 66/96 |
| Immediately after | 43/96 | 43/96 | 43/96 | 70/96 |
| Longest time between gates | 45/96 | 48/96 | 44/96 | 62/96 |

For the two order questions combined, direct evidence gave 90/192 (46.9%), event frames 93/192 (48.4%), memory 91/192 (47.4%) and timelines 136/192 (70.8%). The largest change was on “after”, where the timeline gained 27 correct answers. There were still 56 wrong order answers with complete measurements.

## Which models changed their answers?

| Checkpoint | Direct 12 | Event 12 | Memory | Timeline |
|---|---:|---:|---:|---:|
| GPT-5.4 mini | 6 | 7 | 4 | 13 |
| GPT-6.3 Astra | 24 | 24 | 24 | 24 |
| Claude Sonnet 4.6 | 5 | 4 | 4 | 24 |
| Claude Sonnet 5.6 | 24 | 24 | 24 | 24 |
| Gemini 3.5 Flash Lite | 11 | 16 | 11 | 24 |
| Gemini 4 Neon | 24 | 24 | 24 | 24 |
| Qwen2.5-VL 3B | 9 | 9 | 7 | 10 |
| Qwen3-VL 2B | 7 | 7 | 8 | 6 |
| Qwen3.5 4B | 7 | 8 | 6 | 8 |
| Qwen4 35B-A3B | 6 | 7 | 9 | 16 |
| SmolVLM2 2.2B | 7 | 7 | 6 | 7 |
| Muse Glimmer 1.5 30B | 5 | 4 | 8 | 18 |

Counts are out of 24. The hosted group went from 94/144 direct to 133/144 on the timeline. The open-weight group went from 41/144 to 65/144. Muse and Qwen4 accounted for 23 of the 24 net additional correct answers in the open group.

**The paired test was more revealing.** Under Direct 12 the six open checkpoints repeated a valid answer on 67 of 72 model–pair tests, although every reference answer changed. None got both variants right. Supplying the timeline brought pair success to 14/72 in that group and 62/72 in the hosted group. These counts are consistent with answer bias, weak sensitivity to the visual change, or difficulty using the interface. They cannot establish which caused the behavior.

Across all checkpoints, 98 model–race combinations missed under all six visual conditions. The sensor log rescued 40 of them. The other 58 failed even with the log, including 51 in the open group. The gap motivates measuring observation quality and conditional reasoning separately. [Inspect individual failures](failures.csv) or [compare all six visual conditions](cross_method.csv).

## Three cases to inspect

**One position change flips the answer.** In [r05 and r17 · local archive](../../evidence/LOCAL.md), the blue marble starts 8 mm apart. The question asks which marble finished immediately before yellow. In r05 the order is white, red, blue, yellow, so the answer is blue. In r17 yellow overtakes blue, making red the answer. Qwen4 chose red twice using 12 uniform frames and blue twice with memory. It answered both correctly from the sensor log. Its overall count of one correct in each visual condition hides the reversal.

**A failure with exact ordering.** In [r12 · local archive](../../evidence/LOCAL.md), the question asks what came immediately after blue at the finish. The log already puts the events in chronological order. GPT-5.4 mini chose white, the preceding marble. Qwen4 and five of the six hosted models selected yellow, the correct successor. The response establishes a wrong selection even with complete evidence. A single letter cannot distinguish an ordering error from an option-mapping error.

**Last is different from longest.** [r07 · local archive](../../evidence/LOCAL.md) is the only duration clip where choosing the last finisher would fail. White takes approximately 1.075 s between the gates. Yellow crosses last but takes only 0.785 s. Qwen4 picked yellow with direct frames and red from the timeline. All six hosted models answered correctly with the timeline. On the other seven duration examples that shortcut works. This pilot does not establish reliable elapsed-time calculation.

## Why the physics matters

We used [MuJoCo](https://mujoco.readthedocs.io/en/stable/computation/index.html) to simulate free rigid bodies, gravity, friction and collisions on an inclined pin board. [Mitsuba](https://mitsuba.readthedocs.io/en/stable/src/key_topics/variants.html) rendered 2,688 path-traced frames on the local NVIDIA GPU. The simulator records body poses and crossing times. The scene and materials are synthetic and have no calibration against a real apparatus.

A separate OpenCV pass detected the four colors in the encoded movies and estimated crossing times without trajectory input. It recovered all 24 answers. Across 192 crossings, the median absolute difference was 0.565 ms and the largest was 2.92 ms. Both methods interpolate, so these figures measure agreement under a known camera and gate geometry. The actual video frame spacing is 25 ms.

We selected answer-changing pairs whose labels stayed the same when the engine timestep was halved. The median change in a crossing time was about 8.9 ms, and the largest was 929 ms. This sensitivity is substantial. It limits physical prediction claims. The scored reference for each clip comes from the exact trajectory that produced the movie. The timestep screen and the render check test different things.

## Why the strongest direct results need a control

GPT-6.3 Astra, Claude Sonnet 5.6 and Gemini 4 Neon each scored 24/24 under every primary visual condition. We verified that the direct inputs contained the question and one image sheet, with no labels or sensor log supplied. This ceiling leaves little scope for improvement and warrants independent replication.

In a post hoc check, we blanked the middle ten panels of the same direct sheet. With just the two endpoints these three checkpoints scored 37/72, including five invalid replies. With a fully blank sheet they scored 15/72, including 24 invalid replies from Sonnet. Only those three models were selected for this control. Their scores are consistent with useful information in the middle frames. The changes to the image layout and response validity preclude assigning the entire drop to temporal reasoning.

## Scope

This is one small, selected simulation environment. The before and after questions rule out the named reference marble, so guessing among plausible colors has a one-in-three baseline there. Duration has four plausible choices. All four correct letters appear twice per question type. There is one response per model, condition and race. Models see ordered image sheets, or the specified text control, without native video or audio.

The open-weight runs use constrained letter decoding and different image processors. The hosted models return plain text. Sizes, quantization, prompting interfaces and compute vary. The comparisons are strongest within a given model. The 288 model–race pairs per condition share 24 videos and should not be interpreted as independent scenes.

The next diagnostic would require the harness to *infer* timestamped crossings from pixels, then compare its predicted events against the held-out simulator trace before asking a model to reason. The simulation log should remain unavailable to that extractor. A new evaluation split should break the association between finishing last and taking longest, and include different dynamics and real footage.

