# Visual memory and adaptive sampling

**Use adaptive sampling for an overview and the learned policy when looking for brief changes.** At the same ten-frame input budget, the learned policy captured three times as many synthetic flashes as 1 FPS. It also left longer gaps and missed several real events. Model answer accuracy is still an open question.

## 1. Can a brief event reach the model?

Each generated clip lasts ten seconds at 24 fps. Six short colored squares appear for 2–8 frames each. The background can pan, distractors move, and some clips contain exposure changes. A hit requires at least one selected index inside the true inclusive interval. The test measures temporal coverage. It gives no credit for recognizing the object, tracking identity or answering a question.

Eight clips were used to select sampling parameters with pixel-based probes, then 24 new clips were evaluated. The sampler never receives event annotations. The fixed sample budget controls how many views can be passed to the model. Adaptive policies still decode all 240 frames locally, so this comparison does not control CPU time. The 1 FPS baseline samples frames 0, 24, …, 216. Other policies include both endpoints.

| Method | Events captured / 144 | Rate | Mean largest gap between selected frames |
|---|---:|---:|---:|
| 1 FPS | 29 | 20.1% | 1.00 s |
| Uniform incl. endpoints | 18 | 12.5% | 1.12 s |
| Adaptive overview | 59 | 41.0% | 1.99 s |
| Learned transient weights | **87** | **60.4%** | 2.14 s |
| Probe alternatives on each clip | 64 | 44.4% | 2.02 s |

The original search favored coverage of common visual states. On an earlier split it hit 30 events using the saved policy, versus 67 for the fixed sampler. I added a short-lived change signal comparing both sides of each frame at lags of 2, 5 and 10. On the new split the previous learned method hit 59 and the revised one 87. The per-clip search can favor a smoother reconstruction over capturing short events. These are two generators with the same underlying design and different seeds. Generalization to other event types is unproven.

[Fresh scores](evaluation_v2/summary.csv) · [Frame choices and windows](evaluation_v2/test.json) · [Proposals and selection](evaluation_v2/calibration.json) · [Earlier settings on fresh split](evaluation_v1_fresh/summary.csv) · [Original pilot](evaluation/summary.csv)

## 2. What transfers to real clips?

This retrospective check used 68 cached, reconstructed videos from the earlier NExT-QA and Video-MME work. Frame selection ran on all 128 cached views per clip before loading the interval labels. Two earlier isolated Claude annotation passes used 64 views and event phrases. Of 72 references, 23 passed the temporal intersection-over-union threshold of 0.50. The others had weak agreement (42), absent annotations (6), or a defined clip-start boundary (1). We scored hits on the midpoint consensus boundaries from the agreed subset only. No human adjudication was available.

| Forwarded views | Uniform | Adaptive overview | Learned transients | Per-clip probes |
|---|---:|---:|---:|---:|
| 12 | 15/23 | 15/23 | 14/23 | 14/23 |
| 24 | 20/23 | 21/23 | 18/23 | 21/23 |
| 32 | 22/23 | **23/23** | 18/23 | **23/23** |

At 32 views both adaptive overview and learned transients covered 7/7 NExT-QA references. On Video-MME the counts were 16/16 and 11/16. The transient policy's mean largest gap was 17.35 slots versus 8.00 for adaptive overview. Camera motion or distractors can absorb the budget. Selecting more frames with a policy can change which frames it chooses.

These reconstructions can mix neighboring moments. Their cadence varies, so the table does not call uniform sampling 1 FPS. Agreement filtering favors clearer examples. This is a development check on selected reference intervals, without fresh model answers. It cannot establish gains on before/after accuracy. The default was chosen after these results. [Selections and boundaries](interval_check.csv)

## 3. Can a model choose tools?

We ran GPT-6.3 Astra three times on the same 431-frame rotating shell clip, using a maximum of nine decisions per run. Only visual observations, tool descriptions, the question, and practice instructions were available to the agent. The answer key was checked separately. The benchmark labels the rightmost cup as correct.

| Saved session | Decisions | Behavior | Answer | Process score |
|---|---:|---|---|---:|
| adaptation-base | 8 | Uniform sample, frames, replay | Unknown | 2.00 |
| adaptation-probe | 9 | Per-clip sample, remember, three flow segments | Right | 2.35 |
| adaptation-compose | 7 | Added guidance to vary repeated inspections | Right | 2.35 |

The change of 0.35 comes entirely from rewarding use of a CV tool. Each run covered the six temporal bins and cited valid IDs. The score checks whether cited calls exist. It cannot tell whether the cited evidence supports the answer. Neither revised run invoked explicit recall or editing. One flow segment kept only 5 of 27 points and was flagged for review. The two correct answers share one clip, and both sampling and instructions changed. This is one encouraging example with no causal estimate.

In a separate real-shell pilot restricted by prompt to frames 0–199, the agent used memory, flow, recall, artifact replay and an OpenCV pipeline. The tracker lost the small cup at frame 67. Its later location was inferred from a covering cup. No verified final identity was established. Two older 12-decision rotating trials abstained. Four parsing failures in the first dropped to zero after consuming only the first JSON object per turn. Abstention persisted.

## 4. What evolves?

This is a bounded adaptation of [Google Research Harness²](https://github.com/google-research/harness2/). The implementation proposes parameter or instruction changes, evaluates variants on the same material, composes candidates and saves a versioned decision. It uses deterministic candidate families and local scores. Model weights are fixed. No process can write arbitrary executable code through the tool interface.

Versions 1–8 record calibration, version 9 retained overview and region guidance after the model probes, and version 10 records my manual change to default to an adaptive overview after the transfer test. The revised default prompt has not been rerun through the paid model. Saved prompts remain available in each case file. [Policy history](policies.json)

A stronger follow-up would freeze these defaults and compare direct, sampling-only, tools-only, memory-enabled and evolved policies across unseen videos using matched budgets, blinded identity labels and repeated model trials. Count wrong confident answers, abstentions, identity switches, event coverage, tool calls and cost separately.
