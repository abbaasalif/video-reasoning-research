# Following a hidden cup through swaps

**Keeping multiple candidate paths improved the rotating games. Real hand occlusions remain unresolved.** The frozen tracker recovered 39 of 56 final positions, up from 25. It corrected 20 mistakes and lost six previously correct answers. A separate camera-scale experiment lifted rotating accuracy from 36/48 to 46/48. We developed that change after inspecting the errors.

[Replay the games with estimated identities · local archive](../../evidence/LOCAL.md) · [Tracking results](tracking.csv) · [Model trials](predictions.csv) · [Every model error](failures.csv)

## What we ran

We used all 50 rotating and 10 hand-recorded shell games from [Yu et al., VSTAT](https://arxiv.org/pdf/2606.03920). Four clips were for development. We kept the 12 questions used in the preceding model comparison, six per category, including the authors’ two agent-test examples. All twelve checkpoints received fresh calls in four conditions. The 44 other evaluation games were assessed with code only. Every model received the same questions and option order.

1. **Frames** supplies three contact sheets containing 60 chronological frames. No tools are available.
2. **Old swaps** uses the previous detector and greedy tracker’s saved exchange list, replayed through each model.
3. **New swaps** gives the new tracker’s exchange list with the same wording. The model must apply all adjacent rank changes to the starting position.
4. **4 maps** composes those exact same exchanges within four successive video intervals. Each row maps all three incoming positions to outgoing positions. Identities reset to positions at each boundary, so a model still has to compose four operations.

The old and new logs use more temporal observations than the images. Comparing swaps to maps holds the underlying trajectories fixed. The new method uses every synthetic frame and estimates real identities every second frame after the initial reveal. All log inputs use inferred observations. No prompt includes a reference answer, annotated move sequence or final target label. This tests externally provided computation. It does not test autonomous tool selection.

## Which tracking changes helped?

| Detector and tracking method | Rotating / 48 | Real / 8 | All / 56 |
| --- | --- | --- | --- |
| Previous tracker | 24 | 1 | 25 |
| New detector, one path | 20 | 1 | 21 |
| Eight paths, forward | 33 | 2 | 35 |
| Eight paths, reverse | 33 | 4 | 37 |
| Bidirectional selection | 36 | 3 | 39 |
| Exploratory follow-up | 46 | 3 | 49 |

A new detector alone did worse than the previous tracker. With the same new measurements, retaining eight joint assignments instead of one took the forward pass from 20 to 33 correct rotating clips. Reconciling forward and reverse segments added three. The reverse pass alone was best in the small real set. Combining directions actually lost one correct answer there.

**How identity is preserved.** Each beam entry maintains three positions, velocities and missed-detection counts. A detection cannot be assigned to two tracks at the same time. A missing observation allows an identity to continue on its predicted path. Distinct detections on the same physical cup can still fool this constraint. We keep the cheapest predecessor per joint assignment and retain eight alternatives at each time step.

**Verification.** A second search starts from the other end of the video. The tracker compares triples of separate detections to find intermediate frames where the two passes can be aligned. Within each segment, it selects a path using acceleration, missed detections, separation and continuity, then transfers the identities into the next segment. Rank changes include movement of the camera. No final answer is available to either pass. Agreement between two passes that use the same detector is only a consistency check.

**A useful warning signal.** In a retrospective check, requiring at least one internal checkpoint and no conflicting segment permutations retained 21/48 rotating clips. All 21 answers were correct. The rule retained zero real clips. This is an exploratory way to route uncertain cases for review. The 21/21 result is conditional on selection and needs a fresh validation set.

## All model results

Each of the first four scores is the number of official answers correct out of 12. The last two columns measure how often a model arrived at the answer implied by the supplied log, even when it contradicted the official answer. A deterministic executor scores 2/12 from the old log and 9/12 from either new representation, including 6/6 rotating and 3/6 real.

| System | Frames | Old swaps | New swaps | 4 maps | New log agreement | Map agreement |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 5 | 4 | 4 | 1 | 3 | 0 |
| GPT-6.3 Astra | 2 | 1 | 8 | 9 | 11 | 12 |
| Claude Sonnet 4.6 | 5 | 3 | 6 | 9 | 9 | 12 |
| Claude Sonnet 5.6 | 3 | 2 | 9 | 9 | 12 | 12 |
| Gemini 3.5 Flash-Lite | 5 | 2 | 7 | 10 | 6 | 11 |
| Gemini 4 Neon | 6 | 2 | 9 | 9 | 12 | 12 |
| Qwen2.5-VL 3B | 2 | 3 | 3 | 4 | 0 | 1 |
| Qwen3-VL 2B | 6 | 5 | 5 | 4 | 6 | 1 |
| Qwen3.5 4B | 4 | 4 | 5 | 5 | 7 | 7 |
| Qwen4 35B-A3B | 5 | 4 | 4 | 6 | 1 | 4 |
| SmolVLM2 2.2B | 3 | 5 | 5 | 6 | 4 | 3 |
| Muse Glimmer 1.5 30B | 4 | 6 | 3 | 6 | 4 | 6 |

| Systems | Trials per input | Frames | Old swaps | New swaps | 4 maps |
| --- | --- | --- | --- | --- | --- |
| Hosted | 72 | 26 | 14 | 43 | 47 |
| Open weights | 72 | 24 | 27 | 25 | 31 |
| All | 144 | 50 | 41 | 68 | 78 |
| Rotating only | 72 | 26 | 22 | 41 | 44 |
| Real only | 72 | 24 | 19 | 27 | 34 |

Across the same 144 model and clip pairs, switching from frames to four maps fixed 48 mistakes and lost 20 previously correct answers. Hosted systems rose from 26 to 47 correct out of 72. The open checkpoints went from 24 to 31 out of 72. These pooled counts share the same visual inputs and tracker errors.

On the nine correct tracks, models missed 52/108 with the exchange list and 44/108 with four maps. On the three wrong tracks, models reproduced the wrong answer in 19/36 and 17/36 cases respectively. An improvement in executing the log can propagate a tracking error more reliably.

**A constant guess can look competitive.** Six of the twelve correct positions are right, four are left and two are center. Qwen3-VL 2B predicted right on every direct trial, scoring 6/12 even though its prediction never changed. Claude Sonnet 4.6 chose right 11 times, while GPT-6.3 Astra chose center nine times. The old log’s 2/12 and the direct models’ apparent successes both need this context. On the larger rotating set, the most common answer is right on 18/48.

The strongest simple constant guess on this panel gets 50%. The pooled four-map score of 54.2% only narrowly exceeds it. Giving each of the three positions equal weight, average accuracy is 34.7% for frames and 50.5% for maps. The gains came from left (14/48 to 26/48) and right (27/72 to 43/72). Center remained at 9/24, and both center clips are real games where the tracker was wrong. A new balanced panel is needed.

### How the failures differ

* **Tracker error passed through correctly.** In real 0001 the recorded target starts on the right. The two passes end at left and right. Both miss the official center. In the combined log the target finishes right. GPT-6.3 Astra, Sonnet 4.6, Sonnet 5.6 and Gemini 4 Neon all applied every four-map case to the correct implied final position, including the three erroneous real-game outcomes.
* **Execution errors with sufficient evidence.** The frozen logs imply the official answer in all six rotating panel games. GPT-5.4 mini gave no correct four-map executions across the 12 games. Its one correct official answer under that condition came from disagreeing with the tracker. Qwen2.5-VL and SmolVLM2 chose center in 11 and 10 direct trials respectively. Qwen4 chose option B in every real-game new-swap trial despite varying choices. We cannot infer an internal reasoning strategy from a final letter.
* **Correct by disagreement.** Gemini 3.5 Flash-Lite scored 10/12 from four maps, above the program’s 9/12. Its extra correct answer came from disagreeing with a wrong log. This single item cannot establish that the model repaired perception without the video.
* **Open checkpoint limitations.** Qwen4 and Muse Glimmer both obtained 6/12 correct with maps. Their respective agreement scores were 4/12 and 6/12. The open checkpoints decoded a constrained answer letter. This prevents parsing failures but gives no generated scratch space. Hosted checkpoints used provider-specific reasoning settings and larger output budgets. Model-family comparisons are conditional on these settings.

[Per-model failure counts](model_summary.csv) separate mistakes on correct logs, reproduction of incorrect logs and invalid outputs. [Individual errors](failures.csv) include the official answer, the implied answer and the model choice. Agreement is based on the endpoint. Neither final-answer scoring nor log agreement establishes every intermediate step was correct.

## Two visual failure investigations

**Scale and initial identity.** In rotating 0027, the center-cup template is too large. At frame zero the yellow estimate is on the left cup and another marker is off the table. The two directions settle on left. The correct position is center. This example has no reliable internal checkpoint. An agreement-only gate would accept it.

[The estimated target is yellow. Another track drifts outside the table. · local archive](../../evidence/LOCAL.md)

In a separate code-only follow-up, a fixed threshold on the first frame’s top and bottom brightness detected 20 wider camera views. We center-cropped those clips to about 36% of the frame width and reapplied the same tracker. It fixed ten errors, regressed none and missed rotating 0024 and 0028. Both remaining errors were on views left uncropped. The original six rotating model-panel answers were already correct. Three panel exchange histories changed after cropping. Models were evaluated on the frozen histories.

**Occlusion and false exchanges.** In real 0001, the yellow estimate drifts between cups when a hand moves in front. Later clean detections can recover a cup’s location while losing its identity. Two segments disagree. The final estimate is right instead of center.

[The real game at twelve time points with estimated cup markers. · local archive](../../evidence/LOCAL.md)

A separate full-rate experiment changed the rim detector, removed false peaks near the frame boundary, narrowed the motion scale and processed every real frame. It still scored 3/8. It fixed 0001 and 0004 and lost 0006 and 0010. This is a combined intervention, so the individual effect of sampling rate is unknown. In 0006 the number of reported exchanges rose from 39 to 123, a warning about unstable assignments.

## Limits and recommendation

The panel was reused from a previous experiment and is not blind. The rendering conventions, camera geometry and initial arrangement are task-specific. We scored the official endpoint, without independent ground truth for every crossing. The six rotating panel answers overstate the frozen tracker’s wider accuracy. Reusing the same 12 clips across models does not create 144 independent observations. This is a diagnostic comparison, not a leaderboard estimate.

For these games, run the state update in code and retain the candidate paths for review. Keep camera normalization as a candidate improvement for validation on fresh renders. For real video, annotate cup position and identity immediately before and after each occlusion, then measure identity switches and reacquisition separately. Track cup bodies, rims and contacting hands jointly so two peaks on a single cup cannot impersonate two physical objects. Validate any confidence gate on unseen clips before using it to accept answers automatically.

## Run details

The six open checkpoints ran on an NVIDIA L4 in Colab. Qwen4 used Q4_K_M with a Q8 vision projection, Muse Glimmer used NF4 and the smaller models used FP16 or BF16. Eight empty Gemini 4 Neon direct responses reached the 4,096 token cap. We retained those records and used one higher-cap retry apiece. All 576 final predictions are scored. Colab reported 260.98 units before this run and 260.06 after release. No active assignments remained. [Run instructions, settings and provenance](README.md) include the [official release](https://huggingface.co/datasets/nyu-visionx/vstat) and attribution.
