# Does visual memory help track the hidden cup?

**The self-evolving harness has yet to show a reliable gain.** It scored 55/144 compared with 52/144 direct. It fixed 21 wrong answers and spoiled 18 correct ones. The difference was +2.08 percentage points with a clip-resampled 95% interval of −8.33 to +11.81. A single change in how the parser handled a calibration response moved the result by the same three answers as the entire measured advantage. The corrected and earlier traces are both available.

**The effect depended on the scene.** Relative to direct, evolution gained five answers on rotating tables and lost two on real clips. Excluding the two previously demonstrated videos, the score went from 39/120 to 45/120. A particularly difficult real clip was R10, where just 1/12 checkpoints answered correctly with evolution. Nine of those trials contained a lost track.

**Tracking and action selection deserve attention first.** The evolved runs lost 102 of 131 selected tracks. Another 27 of 144 trials requested the same temporal window twice. Muse Glimmer scored 4/12 across all conditions despite choosing 24 tracks in each assisted condition. Twenty of those tracks were lost in each condition. Qwen4 scored best with tools only (6/12), while Qwen3-VL scored best with memory and adaptive sampling (6/12). In this panel, always responding Right also scores 6/12.

**Recommendation.** Keep direct and tools-only baselines in future experiments. Prioritize verifying the initial object, recovering after loss and balancing spatial targets. The current evidence does not justify enabling self-evolution by default.

[Explore the selected images and original clips · local archive](../../evidence/LOCAL.md) · [Review the per-model changes](changes.csv) · [Check the parser sensitivity](replays.csv)

This comparison contains **576 final answers** from 12 checkpoints on 12 shell games, with four conditions per clip. Models chose two operations in every assisted trial. The same questions and option order were used across all four conditions.

## Results

| Group | Direct | Tools only | Memory + adaptive | Self-evolving |
| --- | --- | --- | --- | --- |
| All | 52/144 (36.11%) | 52/144 (36.11%) | 50/144 (34.72%) | 55/144 (38.19%) |
| Hosted | 29/72 (40.28%) | 27/72 (37.5%) | 25/72 (34.72%) | 30/72 (41.67%) |
| Open | 23/72 (31.94%) | 25/72 (34.72%) | 25/72 (34.72%) | 25/72 (34.72%) |

A model always selecting Right would score 6/12 on this panel. Always selecting letter A scores 5/12. Uniform random selection has expected accuracy 4/12. Equal weighting of the three true spatial positions gives direct 37.73%, tools only 36.11%, memory + adaptive 34.95%, self-evolving 40.28%.

## Every checkpoint

| Checkpoint | Direct | Tools | Memory | Evolved | Fixed vs direct | Regressed | Selected instructions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 6 | 5 | 3 | 7 | 2 | 1 | base |
| GPT-6.3 Astra | 4 | 4 | 5 | 6 | 3 | 1 | base |
| Claude Sonnet 4.6 | 6 | 6 | 6 | 6 | 1 | 1 | base |
| Claude Sonnet 5.6 | 2 | 3 | 2 | 2 | 2 | 2 | base |
| Gemini 3.5 Flash Lite | 7 | 6 | 5 | 6 | 2 | 3 | base |
| Gemini 4 Neon | 4 | 3 | 4 | 3 | 1 | 2 | base |
| Qwen2.5-VL 3B | 4 | 2 | 3 | 3 | 1 | 2 | compose |
| Qwen3-VL 2B | 4 | 5 | 6 | 5 | 2 | 1 | track |
| Qwen3.5 4B | 5 | 5 | 5 | 5 | 2 | 2 | compose |
| Qwen4 35B-A3B | 3 | 6 | 4 | 5 | 4 | 2 | track |
| SmolVLM2 2.2B | 3 | 3 | 3 | 3 | 0 | 0 | base |
| Muse Glimmer 1.5 30B | 4 | 4 | 4 | 4 | 1 | 1 | base |

Each score is out of 12. Base means that no instruction change met the calibration threshold. The sampler still tested candidate policies on each clip. Track emphasizes continuity and reverse verification. Compose adds guidance to recover from a lost track.

## Does a gain survive the choice of clips?

| Subset | Answers per condition | Direct | Tools only | Memory + adaptive | Self-evolving |
| --- | --- | --- | --- | --- | --- |
| Real hands and cups | 72 | 29 | 24 | 25 | 27 |
| Rotating table | 72 | 23 | 28 | 25 | 28 |
| Exclude both earlier workbench demos | 120 | 39 | 41 | 39 | 45 |

| Paired comparison | Fixed | Regressed | Same correctness | Net points | 95% interval, points |
| --- | --- | --- | --- | --- | --- |
| Direct → Tools only | 19 | 19 | 106 | 0.0 | -6.25 to 6.94 |
| Direct → Memory + adaptive | 20 | 22 | 102 | -1.39 | -11.81 to 9.72 |
| Direct → Self-evolving | 21 | 18 | 105 | 2.08 | -8.33 to 11.81 |
| Tools only → Memory + adaptive | 20 | 22 | 102 | -1.39 | -12.5 to 11.11 |
| Memory + adaptive → Self-evolving | 17 | 12 | 115 | 3.47 | -2.8 to 9.72 |

Intervals resample the 12 whole clips, holding the models fixed. They are descriptive and cannot account for shared selection effects or model randomness. The same correctness category includes wrong answers changed to another wrong option. These runs do not establish an improvement in general temporal reasoning.

## How the tools failed

| Condition | Avg. distinct frames shown | Same time window twice | Tracks lost / selected | Final invalid |
| --- | --- | --- | --- | --- |
| Tools only | 26.7 | 48 | 94/122 | 0 |
| Memory + adaptive | 30.7 | 29 | 106/140 | 0 |
| Self-evolving | 31.1 | 27 | 102/131 | 0 |

The precomputed action bank has 72 possible flow tracks across the test clips. 57 stopped early, 13 reached the opposite endpoint with a review warning and 2 passed every segment check. A cycle check measures motion consistency, which cannot guarantee identity. The fixed region can include multiple objects or a background edge. No independent identity labels exist between the first and last frames.

The memory condition automatically retrieves anchors. A failed track can save a short, unhelpful sequence or replay the same observation. Choosing the same temporal window twice gives identical pixels. These diagnostics overlap and are observational. A hard clip can cause both a tracking loss and an incorrect answer.

## Persistent errors by model

R denotes real footage and S denotes a synthetic rotating table. The number is the last two digits of the clip ID. An always-wrong item was missed in all four conditions. The action pair refers to the most common evolved tool choices.

| Checkpoint | Always wrong | Evolved misses | Frequent evolved actions | Most common evolved prediction |
| --- | --- | --- | --- | --- |
| GPT-5.4 mini | R07 S49 | R06 R07 R09 S47 S49 | FF × 10 | Right × 6 |
| GPT-6.3 Astra | R07 R10 S46 S48 | R06 R07 R10 S45 S46 S48 | CD × 3 | Center × 6 |
| Claude Sonnet 4.6 | R01 R08 R09 S48 S49 | R01 R08 R09 R10 S48 S49 | FF × 11 | Right × 9 |
| Claude Sonnet 5.6 | R06 R07 S46 S47 S48 | R01 R06 R07 R09 R10 S45 S46 S47 S48 S50 | DE × 9 | Center × 7 |
| Gemini 3.5 Flash Lite | none | R06 R08 R10 S46 S47 S48 | FF × 4 | Left × 8 |
| Gemini 4 Neon | R06 R07 R09 R10 | R06 R07 R09 R10 S45 S47 S48 S49 S50 | DE × 6 | Center × 10 |
| Qwen2.5-VL 3B | R06 R07 S45 S46 S49 S50 | R01 R06 R07 R10 S45 S46 S48 S49 S50 | DF × 12 | Center × 9 |
| Qwen3-VL 2B | R01 R08 R10 S46 S50 | R01 R06 R08 R10 S45 S46 S50 | DF × 9 | Left × 10 |
| Qwen3.5 4B | R01 R08 R09 S50 | R01 R08 R09 R10 S46 S48 S50 | AC × 6 | Right × 7 |
| Qwen4 35B-A3B | S47 S49 | R01 R10 S45 S46 S47 S49 S50 | CA × 6 | Left × 6 |
| SmolVLM2 2.2B | R01 R06 R08 R09 R10 S45 S46 S48 S50 | R01 R06 R08 R09 R10 S45 S46 S48 S50 | CA × 10 | Left × 6 |
| Muse Glimmer 1.5 30B | R01 R06 R08 R10 S45 S46 S50 | R01 R06 R08 R10 S45 S46 S47 S50 | AA × 11 | Left × 10 |

Actions A/B/C are left, middle and right region tracking. The first action tracks forward and the second backward. D/E/F inspect the first, middle or last temporal third. See [all changes](changes.csv) for the exact fixes and regressions.

## What the evolution loop changed

Relative to fixed adaptive sampling, the evolved sampler changed the 12-frame overview on 9 of 12 clips. 4 of 12 checkpoints adopted new instructions. The proxy scores visual coverage, completed tracks and repetition without the answer key. It has no direct signal for which cup is correct.

For 19 pairs the memory and evolved final requests had exactly the same prompt and images. The answer changed on 2 of those pairs. Such changes cannot be credited to improved evidence.

## What broke in individual trials

* **A wrong seed can waste both tracking calls.** In [Qwen4's forward view on S46 · local archive](../../evidence/LOCAL.md), the center cup lifts above the ball at F13. The selected region is on the right. Forward flow reached F71, while the backward pass only covered F477 to F408. Qwen4 answered Right correctly with the direct overview and changed to Center with evolution.
* **More calls can repeat the same evidence.** On real clip R06 GPT-5.4 mini requested the final third twice. Both calls returned the same 12 frames from F1012 to F1517. It changed from Right to Center and lost a correct answer.
* **A correct answer can hide uncertain tracking.** On [Astra's forward view on S47 · local archive](../../evidence/LOCAL.md), the region overlaps multiple cups at F117 and only five of the initial 74 points remain. Both trajectories triggered review. The answer changed from Center to the correct Right. This does not establish an unbroken identity track.
* **A choice can become independent of the clip.** SmolVLM2 produced C in every final response. Sonnet 4.6 always answered Right in the direct condition. Qwen4 always selected B in the memory condition. Correct counts alone can mask these behaviors.
* **A constant score can conceal changed answers.** Qwen3.5 got five right in every condition. Evolution fixed two direct errors on R07 and S49 while introducing errors on R10 and S46.

## What to change next

1. **Check the target before tracking it.** Add a separate reveal-localization step, allow tighter model-selected boxes, and test the initial anchor against an independent annotation. The current three fixed regions can miss the cup immediately.
2. **Reject repeated observations and flag uncertain memory.** If the selected time window is identical, use the second call for the largest uncovered interval. On loss, keep alternatives, record the unsupported gap and retrieve one frame on either side of it. Measure reacquisition precision before trusting these cards.
3. **Test whether the visual evidence drives the answer.** Counterbalance both correct screen positions and option letters. Reorder the choices on matched clips and include a no-image baseline. Keep those controls separate from these primary scores.
4. **Isolate the components.** Freeze the same action sequence and frame budget, then turn memory, sampling and guidance on individually. Repeat stochastic conditions on unseen clips. With only two calibration clips, one parsing decision changed the policy. Require gains across a larger separate calibration set before promoting an update.

## Audit notes

This is a constrained experiment using model-selected OpenCV branches. Extra visual inputs, decision calls, memory and instructions vary across arms. We did not test unrestricted Python, handwritten edits, native video streams, retraining or before/after questions. All clips appeared in earlier evaluations. The workbench demos were R01 and S47. The calibration examples S01 and R02 are disjoint from all 12 scored clips.

The first parser rejected some longer responses. We recovered explicit choices for Claude Sonnet 4.6 and Gemini 3.5 Flash Lite before scoring. Changed requests triggered 40 and 76 fresh calls respectively. A subsequent audit identified a standalone F followed by an explanation. It changed the Gemini Flash Lite baseline calibration score from -1.01665 to -0.175. Tracking guidance scored -0.15835 and no longer cleared the 0.05 gain threshold. We replayed all 36 affected requests. Flash Lite scored 6/12 instead of 3/12 in evolution. This correction happened after preliminary scoring. The primary result uses the explicit action. Both runs are retained because a single parsing decision affected the overall ranking. Eight Gemini Neon final calls returned no text at the token limit. One retry with the identical prompt and images and a larger output allowance recovered all eight. In chronological order these Neon retries raised the hosted self-evolving score from 26 to 27 out of 72. The additional Flash Lite parser repair brought it to 30/72. The alternative panel total without the last repair is three correct answers lower. No change was selected according to answer correctness.

Open [Study.html · local archive](../../evidence/LOCAL.md) to view the exact images and prompts. The [methods](README.md), [failed trials](failures.csv), [position confusion tables](positions.csv), [tool diagnostics](diagnostics.csv), [policy decisions](probes.csv) and [paired changes](paired.csv) are saved alongside this report.
