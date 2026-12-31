# The gain comes from tracking on rotating tables

[Explore the evidence · local archive](../../evidence/LOCAL.md) · [Methods](README.md) · [Failures](failures.csv) · [All trial outcomes](trials.csv)

**The upgraded system improved on the 12-clip panel, with a sharp split by scene.** From direct to evolved, the panel moved from 46 to 79 correct out of 144. The six rotating clips contributed +32 correct answers and the six filmed clips contributed +1. The same tracker alone solved 6/6 rotating clips and 2/6 filmed clips. This is evidence for specialized perception assistance. The run cannot establish that the underlying models learned to reason better.

**Evolution has no clear independent advantage.** Memory and adaptive sampling scored 78/144. The change from that condition to evolution was +0.7 points (-2.8 to +4.2). The evolved policy chose base guidance on 8/12 checkpoints, identity guidance on 2 and composed guidance on 2. Sampling, tool choices and instructions can all change together. The development set has just two clips.

**The main remaining weakness is the real shuffle.** Compared with the previous evolved system, the new version goes from 28 to 57 correct on rotating tables and from 27 to 22 on filmed shuffles. The improvements are concentrated in one scene type. On the same 12 clips the vision specialist alone scores 8/12, equivalent to 96/144 if repeated for every model. That exceeds the best model-panel average. General-purpose models have yet to add value over the specialist here.

## Results

| Method | Correct | Accuracy | Filmed | Rotating | Excluding demos | Balanced accuracy |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 46/144 | 31.9% | 21/72 | 25/72 | 36/120 | 30.8% |
| Tools only | 58/144 | 40.3% | 17/72 | 41/72 | 45/120 | 35.2% |
| Visual memory + adaptive | 78/144 | 54.2% | 22/72 | 56/72 | 57/120 | 51.6% |
| Self-evolving | 79/144 | 54.9% | 22/72 | 57/72 | 59/120 | 51.2% |
| Evolved without endpoint text | 64/144 | 44.4% | 19/72 | 45/72 | 51/120 | 39.4% |

Always choosing Right scores 72/144 since six targets end Right, four Left and two Center. Always choosing A scores 60/144. Balanced accuracy weights each of the three true positions equally. Each model has only 12 scored questions per condition. One answer changes its score by 8.3 percentage points. The no-end-text control retains all the images, including the markers.

| Checkpoint | Direct | Tools | Memory | Evolved | No end text | Evolved minus direct |
|---|---:|---:|---:|---:|---:|---:|
| GPT-5.4 mini | 3 | 5 | 7 | 6 | 4 | +3 |
| GPT-6.3 Astra | 4 | 6 | 9 | 8 | 7 | +4 |
| Claude Sonnet 4.6 | 6 | 6 | 7 | 7 | 7 | +1 |
| Claude Sonnet 5.6 | 1 | 5 | 8 | 8 | 7 | +7 |
| Gemini 3.5 Flash Lite | 4 | 5 | 7 | 8 | 6 | +4 |
| Gemini 4 Neon | 5 | 7 | 8 | 8 | 7 | +3 |
| Qwen2.5-VL 3B | 4 | 3 | 3 | 2 | 3 | -2 |
| Qwen3-VL 2B | 4 | 4 | 4 | 5 | 5 | +1 |
| Qwen3.5 4B | 5 | 6 | 6 | 6 | 5 | +1 |
| Qwen4 35B-A3B | 3 | 4 | 7 | 8 | 7 | +5 |
| SmolVLM2 2.2B | 3 | 3 | 4 | 5 | 3 | +2 |
| Muse Glimmer 1.5 30B | 4 | 4 | 8 | 8 | 3 | +4 |
| Hosted | 23 | 34 | 46 | 45 | 38 | +22 |
| Open | 23 | 24 | 32 | 34 | 26 | +11 |

Hosted and open group rows are out of 72. Muse Glimmer improved from 4/12 to 8/12. All four additional correct answers came from rotating scenes. Qwen4 gained four on rotating scenes and one on filmed shuffles. The open checkpoints have constrained decoding and different image-token budgets. Any difference between groups reflects these choices as well as differences in the models.

## Paired changes

| Comparison | Fixed | Broke | Change in points | 95% clip bootstrap |
|---|---:|---:|---:|---:|
| Direct → Tools only | 29 | 17 | +8.3 | -4.2 to +20.1 |
| Direct → Visual memory + adaptive | 45 | 13 | +22.2 | +6.2 to +37.5 |
| Direct → Self-evolving | 44 | 11 | +22.9 | +6.9 to +38.2 |
| Visual memory + adaptive → Self-evolving | 6 | 5 | +0.7 | -2.8 to +4.2 |
| Self-evolving → Evolved without endpoint text | 7 | 22 | -10.4 | -20.8 to +0.7 |
| Direct → Evolved without endpoint text | 32 | 14 | +12.5 | +2.8 to +23.6 |

Each comparison resamples whole clips with all models kept together. A wide interval is expected. See [reference.csv](reference.csv) for comparisons with the majority baseline and tracker alone. These 144 paired outcomes represent 12 previously used videos. Results are exploratory. A single run also mixes in decoding variation.

The previous direct, tools, memory and evolved totals were 52, 52, 50, 55 out of 144. Compared with prior evolution, this run fixed 42 and spoiled 18 answers, a change of +16.7 points (-3.5 to +34.0). The direct baseline also moved by -6 answers despite identical prompts and overview images. On [24 of 144 direct trials](baseline_match.csv), all hosted, the predicted option changed. Recorded model identifiers match. The Neon token cap increased for this run. The increase in evolved advantage over its own direct baseline was +20.8 points (+2.8 to +36.8). This compares whole harness versions. It cannot assign the effect to any single change. See [paired.csv](paired.csv) and [changes.csv](changes.csv).

## When the harness is wrong

The harness reports a **predicted endpoint in words** in both memory conditions. On the 96 model trials where the revised track was right, evolved answers agreed 75 times. On the 48 where it was wrong, models repeated that wrong estimate 36 times, recovered the correct answer 4 times and chose the remaining incorrect position 8 times. Hosted models recovered 0/24. Open models recovered 4/24. These are observed endpoint matches, not proof of why a particular model answered as it did.

Removing all three endpoint sentences changed the total from 79 to 64. The replay fixed 7 and lost 22 answers. It uses the exact same ordered images and selected tools. Other estimates, including the starting location, remain visible. A model can still use the last ring. This measures sensitivity to endpoint text, not an isolated reasoning skill.

| Clip | Truth | Forward | Reverse | Revised | Direct | Tools | Memory | Evolved | No end text |
|---|---|---|---|---|---:|---:|---:|---:|---:|
| R01 | Center | Right | Center | Center | 4 | 4 | 9 | 9 | 4 |
| R06 | Right | Left | Right | Left | 4 | 7 | 3 | 3 | 4 |
| R07 | Left | Right | Center | Left | 6 | 2 | 9 | 9 | 5 |
| R08 | Center | Left | Left | Right | 2 | 2 | 1 | 0 | 1 |
| R09 | Left | Right | Right | Right | 3 | 0 | 0 | 0 | 3 |
| R10 | Right | Right | Center | Left | 2 | 2 | 0 | 1 | 2 |
| S45 | Right | Right | Right | Right | 4 | 8 | 10 | 10 | 9 |
| S46 | Right | Right | Right | Right | 5 | 7 | 7 | 9 | 6 |
| S47 | Right | Right | Right | Right | 6 | 9 | 12 | 11 | 9 |
| S48 | Left | Left | Left | Left | 4 | 4 | 8 | 8 | 5 |
| S49 | Left | Left | Left | Left | 4 | 6 | 10 | 10 | 9 |
| S50 | Right | Right | Right | Right | 2 | 7 | 9 | 9 | 7 |

The last five columns count correct models out of twelve. R denotes a filmed shuffle and S a rotating table.

* **R07 shows a useful correction.** Neither single sweep selects Left. The revised path uses three reverse replacements and gets Left. [See the memory sheet · local archive](../../evidence/LOCAL.md).
* **R08 shows localization drift.** At F732 the revised ring is on a dark sleeve. The two single sweeps both end Left. The revised track ends Right and the target ends Center. [Inspect F732 · local archive](../../evidence/LOCAL.md).
* **R09 shows false agreement.** Both directions and the revised path predict Right. The reference is Left. Five disputed intervals remain despite identical terminal estimates.
* **R10 shows a harmful edit.** Forward reaches the correct Right. The revised path takes two disputed reverse segments and ends Left. [Inspect the paths · local archive](../../evidence/LOCAL.md).
* **Option bias remains.** SmolVLM2 chose C on all 12 direct questions and 10/12 evolved ones. Qwen3.5 selected A on 11/12 evolved trials. Qwen2.5-VL declined from 4 to 2 correct with evolution, while Qwen4 rose from 3 to 8. [All letter counts](bias.csv).

The harness delivered zero duplicate inspection sheets across 432 assisted trials. It substituted actions 25 times, including 23 unambiguous requests for an unavailable letter. The remaining fallbacks include responses the parser could not confidently map. Open decoding prevents invalid choices. The control reused the same decisions and is excluded from this count.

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
2. Expose conflicting paths and defer a single endpoint when the sweeps disagree internally. A retrospective rule using assistance only with a verified start, matching endpoints and zero disputed segments gives 78/144. It selects precisely the six rotating clips. This is a diagnostic after seeing results and cannot validate a deployment rule.
3. Collect fresh filmed shuffles with balanced targets and independently annotated identities immediately before and after hand crossings. Measure identity switches and recovery time as well as final rank. Test DINOv3 on masked crops and ARC-SORT on short tracklets with re-entry against the same detections.
