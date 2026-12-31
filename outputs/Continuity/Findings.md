# Simulation training helped on synthetic tasks. Recorded video is still unresolved.

**A frozen visual memory improved accuracy from 30.9% to 35.8% over the raw-difference selector. All 14 net gains came from the synthetic videos.** On recorded footage the trained selector corrected seven answers and lost seven others. Both scored 25/96, close to the 24 answers expected from uniform guessing.

[Inspect the videos and predictions · local archive](../../evidence/LOCAL.md) · [Every checkpoint and activity](Tables.md) · [Five training objectives](Methods.md) · [Frozen plan](protocol.md) · [Replay the study](README.md)

| Evaluation set | Uniform | Raw differences | Initial weights | Trained | Trained − raw |
|---|---|---|---|---|---|
| All 24 videos | 85/288 | 89/288 | 91/288 | **103/288** | +4.86 pp |
| 16 synthetic videos | 67/192 | 64/192 | 68/192 | **78/192** | +7.29 pp |
| 8 recorded videos | 18/96 | 25/96 | 23/96 | **25/96** | 0.00 pp |
| Six hosted models | 43/144 | 49/144 | 48/144 | **59/144** | +6.94 pp |
| Six open checkpoints | 42/144 | 40/144 | 43/144 | **44/144** | +2.78 pp |

The predeclared trained versus raw comparison recovered 31 answers and lost 17. The stratified video bootstrap gave a 95% interval of **+1.39 to +8.33 percentage points**. Training also improved on the identical harness at random initialization by 4.17 points, with an interval of +1.04 to +7.29. These intervals describe variation among the 24 selected videos within the six activities. They do not account for repeated model calls, other random training seeds or entirely new activities.

The [recorded versus synthetic split](subgroups.csv) is exploratory. Its intervals were −5.21 to +6.25 points for recorded footage and +3.12 to +11.46 for synthetic footage. Different activities appear in each group, so the difference could reflect the tasks, cadence, appearance or other factors. This study cannot isolate the effect of realism.

## What transferred

A 45,154-parameter network was trained from scratch on 48 unlabeled MuJoCo videos spanning six motion families. OpenCV provided short, automatically checked point tracks. Five objectives teach local prediction through gaps, correspondence, midpoint reconstruction, short-term dynamics and the value of retrieving a previous patch. They jointly weight which moments the harness stores. We froze the learner, all sampling rules and the protocol before indexing the evaluation videos.

The harness never receives a question or family ID when selecting frames. Each of twelve unchanged vision-language models then answered the same question from each of four twelve-frame sheets. The experiment evaluated **1,152 answers** and recorded zero unparseable responses. It tests whether the trained harness provides better evidence. It cannot show that the underlying vision-language models learned new reasoning skills.

All six VSTAT activities are new to the project’s tracked VSTAT experiments. No selected clip matched any of 329 earlier MP4 files. Pretraining exposure of the foundation models is unknown. We used four clips per activity. We added balanced four-way choices to twenty originally numeric questions, so results are specific to this panel and scoring format. The original hockey choices were preserved.

## Where it still fails

| Activity | Raw / 48 | Trained / 48 | Observation |
|---|---|---|---|
| Coffee preparation | 14 | 23 | Nine net gains on questions requiring evidence from two pours. |
| Tightening and loosening | 15 | 20 | The initial-weight control scored 23. This family alone does not establish a training advantage. |
| Block manipulation | 11 | 14 | Even after the improvement, 34 answers were wrong. |
| Page turns | 11 | 13 | Every model failed clip u15 in all four conditions. |
| Packing | 14 | 12 | In u22, only one model answered correctly per condition. |
| Hockey | 24 | 21 | The largest regression was u05, where models had to compare game durations. |

**The gain is concentrated.** Coffee accounts for 9 of 14 net gains. Omitting it reduces the difference from +4.86 to +2.08 points. The direction remained positive when any one family was excluded, but four videos per family leave considerable uncertainty.

- **Repeated motion and direction.** In u15, the correct net change is one page backward. The trained sheet jumps from 4.00 to 13.88 seconds. A still image of a hand on a page may fit multiple histories. The gap is measurable, but these data do not prove it caused the errors.
- **Long-term accounting.** In u22 the question asks how many blue papers would equalize the cups. The longest gap in the trained sheet is 15.25 seconds. Tracking local motion for several samples cannot by itself maintain an inventory across that interval.
- **Persistent identity.** In u11 no cup receives both ingredients. Only 3/12 trained answers were correct. Matching which physical cup received each pour remains difficult. This error could originate in sampling, correspondence or the model’s interpretation.

The viewer’s **Next difficult clip** button starts with the lowest-scoring trained cases. **Replay longest gap** shows the source video between consecutive observations of the chosen method. Full [predictions](trials.csv) and [failures](failures.csv) are preserved.

## Open and hosted models behaved differently

Gemini 4 Neon led with 16/24 trained answers. GPT-6.3 Astra scored 13/24. Qwen2.5-VL 3B and Claude Sonnet 5.6 each scored 12/24. Muse Glimmer 1.5 scored 6/24, one below raw. The trained sheets helped eight checkpoints, tied one and hurt three relative to raw.

The open models returned the same letter across all four conditions on 112/144 cases, compared with 50/144 hosted cases. Their trained advantage over random initialization was a single answer. The interval for trained versus raw among open models includes zero. Constrained decoding, model size, image processing, answer priors and task difficulty could all contribute. The comparison does not identify a single cause.

## What the independent checks show

**Motion forecasting improved within the simulator.** Given true recent center locations, the trained six-step predictor reduced error for hidden centers from 20.93 pixels under constant velocity to 18.64 pixels. This was a test of forecasting with known past positions. No simulator state was used in the QA harness.

**Reappearance remained solvable by appearance alone.** With candidate centers supplied, the learned embedding matched 118 of 120 reappearances, while raw patches matched all 120. After recoloring the same objects identically, the learned result was 113/120 and raw was 118/120. Those scenes leave shape and position cues. They do not establish robust identity tracking.

**The time scale changes between training and deployment.** Six simulation steps span 0.24 seconds. In the auxiliary VSTAT check, six native frames spanned 0.23 seconds on average, with 1.37 pixels of learned endpoint error. Six steps of the sparse index spanned 1.73 seconds and gave 7.41 pixels of error. Constant velocity performed better at both rates on these matched optical-flow tracks. The slower sampling and longer horizon vary together.

**Memory selection remains weak.** The trained utility head chose a past texture that improved the future prediction on 34.5% of valid VSTAT queries. A simple mean-color lookup reached 75.6%. The learned selection improved on its initial weights but still produced negative mean normalized benefit. A better overall QA score does not establish that every training objective worked.

## Recommendation

Keep the raw selector as a deployment control. Treat this checkpoint as evidence of transfer to some new synthetic activities, with no demonstrated gain over raw on recorded footage. The next priority is to make elapsed time an explicit input and train across physical time scales with more varied cameras and occlusions. Evaluate retrieval against cheap appearance baselines before relying on it for multi-event reasoning. Use another sealed panel of recorded activities for confirmation and keep this panel for development diagnostics only.

