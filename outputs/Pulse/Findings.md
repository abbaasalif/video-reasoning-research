# Better object tracking did not translate into better answers with bursts

[Replay the experiment · local archive](../../evidence/LOCAL.md) · [Every model and task](Tables.md) · [Methods](Methods.md) · [Reproduction guide](README.md)

**Keep the new tracking system available. Keep full-video sampling as the default.** The new DINOv3 tracker preserved an identity across 17.6% of all eligible annotated links, up from 1.1% with Chronicle. But spending half of the twelve frames on two short bursts left long stretches unseen. The complete system answered **278/576 correctly (48.26%)**, compared with **280/576 (48.61%)** for Chronicle. The paired difference was **−0.35 percentage points**, with a 95% interval from −3.30 to +2.60. This panel does not establish an accuracy gain.

## The experiment

We trained two correspondence metrics on 90,190 self-supervised triplets from 48 MuJoCo simulation videos. Training varied the history length, observation gap and camera transformation. We froze the two metrics, the [Meta DINOv3 ViT-S/16 backbone](https://huggingface.co/timm/vit_small_patch16_dinov3.lvd1689m), the detector, the selectors and all answer models. The detector uses prior COCO supervision. The self-supervised component learns how to combine motion, color and patch similarities. Burst allocation is a fixed algorithm.

The evaluation uses 48 new real recordings from [Perception Test, Pătrăucean et al., Google DeepMind](https://github.com/google-deepmind/perception_test). We ran six policies on six hosted and six open-weight checkpoints. Each received the same question and one chronological sheet of twelve silent frames per condition. All **3,456 response records** were checked against the image hashes and prompt text. Tracking and action annotations were reserved for independent diagnostics.

| Policy | All models | Hosted | Open weights |
| --- | --- | --- | --- |
| Uniform frames | 49.83% | 57.29% | 42.36% |
| Raw differences | **51.39%** | 59.03% | 43.75% |
| Chronicle | 48.61% | 54.17% | 43.06% |
| New tracker with motion and color | 50.87% | **60.76%** | 40.97% |
| New tracker with DINOv3 | 50.69% | 57.29% | **44.10%** |
| DINOv3 with bursts | 48.26% | 55.90% | 40.62% |

These are fixed-panel averages. Only 48 recordings are independent sampling units. The controls also use twelve stills. They do not establish what native video input, free-form tool use or interactive memory retrieval would achieve.

## What each component contributed

| Paired contrast | Gained | Lost | Change | 95% clip interval |
| --- | --- | --- | --- | --- |
| New motion and color tracker vs Chronicle | 45 | 32 | +2.26 pp | −0.87 to +5.38 |
| Adding DINOv3 vs motion and color | 34 | 35 | −0.17 pp | −3.12 to +2.95 |
| DINOv3 without bursts vs Chronicle | 43 | 31 | +2.08 pp | −0.35 to +4.51 |
| Adding bursts vs DINOv3 | 31 | 45 | −2.43 pp | −5.21 to +0.35 |
| Full system vs Chronicle | 37 | 39 | −0.35 pp | −3.30 to +2.60 |

DINOv3 showed its most promising result among open checkpoints. Compared with Motion it recovered 14 answers and lost five, a gain of 3.12 points (95% interval +0.35 to +6.25). The corresponding hosted change was −3.47 points (−7.64 to +0.69). Motion improved hosted accuracy by 6.60 points against Chronicle (+1.74 to +11.46). These are exploratory subgroup comparisons. The intervals have no adjustment for testing multiple contrasts. The hosted and open groups also differ in decoding, quantization and effective image resolution.

**A repeatability warning.** Motion and DINO produced byte-identical input sheets on r16 and r19. The prompt was identical as well. Five of twelve hosted comparisons changed answer, with one gain and four losses for DINO. All twelve open comparisons stayed fixed. On the other 46 clips DINO gained 33 and lost 31 across models. A one-answer overall difference between the two policies is readily compatible with response variation. Two repeated clips cannot estimate general model reliability.

## Where perception improved and where it still broke

| Measurement | Chronicle | Motion | DINOv3 |
| --- | ---: | ---: | ---: |
| Annotated boxes matched at IoU ≥ 0.5 | 9.32% | 29.61% | 29.61% |
| Identity preserved when both boxes matched | 19.94% | 79.94% | 79.69% |
| Identity preserved across all reference links | 1.06% | 17.67% | 17.61% |
| Identity preserved with shuffled reference boxes supplied | 4.54% | 92.77% | 93.05% |
| Recovered after one withheld detection step with supplied boxes | 1.09% | 86.34% | 86.79% |

**Most measurable improvement came with the proposal and tracking redesign.** Motion and DINO use identical regions. DINO retained seven fewer links on automatic detections and 34 more on supplied boxes than Motion. With supplied boxes a simple nearest-center assignment scored 93.10%. Easy or stationary examples are abundant. These data give little reason to credit the backbone for the large tracking gain. Several architectural changes happened together, so we cannot apportion the gain between detection and matching from these results.

**Localization remains limiting.** Of 18,244 annotated boxes only 5,402 matched. Just 2,752 of 12,453 reference links had detections at both endpoints. Perfect association on those matches would top out at 22.1% overall. DINO retained 2,193. On the 5,056 boxes smaller than 1% of frame area, recall was only 4.55%, down from 5.22%. Recall reached 54.78% on large boxes. At high apparent displacement the new tracker retained 53 of 1,275 links overall (4.16%). Movement of the camera also contributes to apparent displacement. See the [object-size](object_recall.csv) and [displacement](object_links.csv) audits.

**The earlier timing failures were addressed.** Both matchers passed 55 of 55 identical-region checks within the tested memory window. Chronicle passed 47. This controlled result and the sparse supplied-box test support the revised retention rule. Neither requires identifying a small object in clutter.

## What happened to brief events?

Of 325 annotated action intervals on 46 recordings, DINO sampled 205 and Burst sampled 159. Burst raised the number of intervals with at least two frames from 59 to 69. The average largest time gap grew from 4.00 to 6.46 seconds.

Of 103 subsecond events, DINO saw 36 at least once and two at least twice. Burst saw 29 at least once and seven at least twice. The policy concentrated samples successfully on a few events, but missed **74 of 103**. The actions can overlap and may be irrelevant to the selected question. The coverage drop is evidence of lost observations. It cannot explain each wrong answer on its own.

## Failure cases to replay

- **[Four launches, r19 · local archive](../../evidence/LOCAL.md).** Burst used nine frames by 4.63 seconds, before the first annotated launch. All four launch intervals fell between retained frames. Only 2/12 models selected four launches. Motion and DINO also missed all four intervals, yet scored 7/12 and 4/12 on identical evidence. This is a useful check on apparent gains from guessing or other cues.
- **[Counting outside a region, r23 · local archive](../../evidence/LOCAL.md).** Burst captured frames 61, 64 and 67 of a hand gesture lasting from 55 to 127. It then missed six of seven annotated placements. Only 1/12 models chose the official count of four. Full gesture geometry and placement history are both difficult to reconstruct.
- **[First collision, r24 · local archive](../../evidence/LOCAL.md).** The requested object is the green-yellow medicine bottle. Burst preserves a dense group around the start, then jumps from frame 67 to 102, when a second launch has begun. Only 1/12 chose the correct target. The launch annotation does not specify exact contact time, so contact visibility is uncertain.
- **[Glass shuffle, r46 · local archive](../../evidence/LOCAL.md).** The actual shuffle spans frames 365–696. Burst retains only 385 and 670 in that interval. The two bursts concentrate on lifts before and after the shuffle. Only 3/12 answered correctly. The scene-wide tracker retained 160 of 197 matched links. A good scene-level rate does not prove the relevant glass was tracked.
- **[A gain, r39 · local archive](../../evidence/LOCAL.md).** Four models answered correctly under Burst compared with one under Chronicle. Three burst frames fall within a placement at frames 405–446. The result illustrates a local gain. Most models still missed the count.

## Model failures

Burst was weakest on event recall (19/72) and collision (24/72). Sequencing reached 47/72. Each tag has just six recordings. Across all six methods, **199 of 576 model–clip pairs were always wrong**. The [error ledger](mistakes.csv) lists all 298 Burst errors, the selected answer and any alternative methods that succeeded.

Gemini 4 Neon scored 34/48 under Burst. GPT-6.3 Astra and Claude Sonnet 5.6 each scored 32. Gemini 3.5 Flash Lite gained three over Chronicle. GPT-5.4 mini scored 25 with Motion and 14 with Burst. Claude Sonnet 4.6 answered 22 correctly with Burst. Qwen3.5 was the strongest open checkpoint under Burst at 26, followed by Qwen4 at 25, Muse Glimmer at 21, SmolVLM2 at 18, Qwen3-VL at 17 and Qwen2.5-VL at 10. Qwen2.5-VL emitted an exclamation mark on r04 despite constrained decoding. That one invalid response was retained as an error. All other responses parsed. [Full checkpoint tables](Tables.md) include counts and intervals.

## Scope and next decision

No source ID overlaps the previous Perception Test panel, and no recording matched an earlier project file by SHA-256. Prior exposure in foundation-model pretraining is unknown. The recordings are new to the project, while the benchmark and task types are familiar. Three unflagged clips with cup or glass shuffling appear in this panel (r15, r26 and r46). Removing them changes the main estimate from −0.35 to −0.56 points. Removing the entire object-permanence group gives −0.60 points. The main comparison retains all recordings.

I would retain the new tracker for inspection and retrieval. For QA, keep Raw and the full-video selectors as controls. The next study should test whether a burst adds evidence **after** establishing whole-video coverage. Compare optional local revisits against a matched extra-frame control, counterbalance option positions, and repeat identical prompts enough times to estimate response variation. Use separate development videos for small-object detection and reserve fresh recordings for the next evaluation.

