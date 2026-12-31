# Exact motion fixed left and right. Qwen still missed up and down.

**E35 · Completed 29 December 2026 · Frozen Qwen3-VL-2B-Instruct · 224 real recordings**

We gave Qwen the same 15 frames and replaced a learned motion estimate with the displacement measured from the object masks. On the 160 main videos, it went from **131/640 to 160/640 cases**. Every gain was on left versus right. Even with the exact measurement, it chose “down” on all 640 vertical presentations and “last frame” on all 1,280 first/last presentations.

**The tracked point often missed the object. The motion layer sometimes got the direction wrong even with a useful path. Qwen often failed to use a correct measurement.** The last problem persisted even when we bypassed the first two steps. This result applies to one model, these prompts and a forced choice between A and B.

[See the same train in all four tests · local archive](../../evidence/LOCAL.md) · [Compare two targets in one video · local archive](../../evidence/LOCAL.md) · [Read the protocol](protocol.md) · [Reproduce the results](README.md)

## What the test changes

The [previous study](../Tracks/Findings.md) had a puzzle. Writing a motion estimate beside the frames helped on horizontal questions, but the improvement vanished for vertical and first/last questions. Different objects were tested on each axis, so we could not tell whether the clips or the reader caused the difference.

Here, one dot marks an object in the middle of 15 frames. Every main target moves enough on **both** axes. We ask about horizontal and vertical movement and then restate each question as a choice between the first and last frames. Asking which way the center moved horizontally and asking which endpoint is farther right require the same sign. Reversing playback must reverse the answer. Swapping A and B must preserve the answer’s meaning.

We kept the Qwen3-VL-2B-Instruct checkpoint, the prior tracking network, the objects and the image order within each matched comparison fixed. We changed what measurement accompanied the images. “Exact” means the last visible mask center minus the first, measured on the source annotations and expressed in the input image’s pixels. Both camera movement and changing visibility count. Positive x means right. Positive y means down.

Each main video yields four cases. A case is one target, one axis and one question form. **A pass requires all four answers correct** across forward and reverse playback with both option orders. The 640 cases come from 160 recordings. A single correct choice is a much weaker test because a constant answer gets half of these balanced presentations right.

## How much did the right number help?

| Evidence shown to Qwen | Left or right / 160 | Up or down / 160 | First or last / 320 | All cases / 640 | Individual answers / 2,560 |
|---|---:|---:|---:|---:|---:|
| Images only | 1 | 1 | 0 | 2 | 1,277 |
| Images + estimate | 131 | 0 | 0 | 131 | 1,487 |
| Images + mask-guided estimate | 157 | 0 | 0 | 157 | 1,589 |
| Images + exact change | 160 | 0 | 0 | 160 | 1,600 |
| Images + negated exact change | 0 | 0 | 0 | 0 | 961 |
| Estimated change alone | 86 | 0 | 0 | 86 | 1,439 |
| Exact change alone | 129 | 0 | 0 | 129 | 1,537 |
| Images + estimate, both signs explained | 131 | 6 | 0 | 137 | 1,522 |
| Images + exact change, both signs explained | 160 | 3 | 0 | 163 | 1,659 |

**Primary comparison.** Estimated motion passed 20.47% and exact motion passed 25.00%. The difference was **+4.53 percentage points** with a paired 95% interval of **+3.13 to +6.09**. Exact motion fixed 29 cases, lost none and left 480 unsolved. The same 29 recordings improved. The interval excludes zero and includes five points. The observed gain fell short of our predeclared five-point minimum. It would have taken 32 fixes with no losses to meet it.

The horizontal gain alone was +18.13 points, from 131 to 160, with a 95% interval of +12.50 to +24.38. Replacing the estimate corrected a wrong horizontal sign in 28 of those 29 cases. In [the remaining case · local archive](../../evidence/LOCAL.md), the estimate already had the correct sign but said +0.077 pixels instead of +115.063. Both vector components changed, so we cannot attribute this exception to magnitude alone.

The [recording-level comparison](primary.json) uses 20,000 paired bootstrap draws and a two-sided paired sign-flip test (p = 3.73 × 10⁻⁹). All other comparisons are diagnostic. The primary arms had zero score ties or missing answers. [All conditions](results.csv) · [Fixes, losses and uncertainty](contrasts.csv) · [Tie sensitivity](sensitivity.csv)

## When the evidence was already sufficient

**Correct direction, failed answer.** The estimate had the right sign for 494 of 640 cases, counting the two question forms separately. Qwen passed 131 of those and failed 363. Of those 363, only one passed with the exact vector. Of the 146 with an incorrect sign, 28 passed with the exact vector. These counts separate observable outcomes. They cannot assign every failure to a single cause. A [simple arithmetic check](sign_totals.csv) can read the printed sign and answer 494 cases with the estimate and 640 with exact motion. It knows our two templates in advance and was never used by Qwen.

**The words mattered.** With the exact vector and images, all 640 horizontal choices were correct. Negating the vector reversed all 640, including the 317 that images alone had answered correctly. In contrast, Qwen kept choosing “down” and “last frame” when the correct answer switched. It changed the letter to preserve the word when options swapped. Exact numbers without images still solved zero vertical or endpoint cases. Explaining the negative signs explicitly solved only three vertical cases with exact evidence.

**One example.** In the [train clip · local archive](../../evidence/LOCAL.md), the visible center moves 15.41 pixels right and 12.15 pixels up. Qwen correctly says “right” forward and “left” backward. Ask [which endpoint is farther right · local archive](../../evidence/LOCAL.md) and it chooses the last frame both ways. Ask [up or down · local archive](../../evidence/LOCAL.md) and it chooses down both ways. The learned point stayed on the train in all 15 images. The exact numbers are enough to answer all three questions.

[Sign and answer breakdown](interpretation.csv) · [Wrong evidence](overrides.csv) · [Word choices](response_bias.csv) · [All paired cases](cases.csv)

## Did the scores change even when the answer did not?

After scoring, we compared the two raw choice scores, called logits. On each identical presentation we subtracted the incorrect option’s score from the correct one. We then measured how much that difference changed when we replaced the negated vector with the exact one. A positive change moves Qwen toward the correct answer. The final choice can still be wrong.

| Question | Mean change in score difference | 95% interval by video | Videos helped / 160 | Strict passes with exact motion |
|---|---:|---:|---:|---:|
| Left or right | +11.69 | +11.56 to +11.80 | 160 | 160 |
| Up or down | +2.25 | +2.01 to +2.48 | 157 | 0 |
| Which frame was rightmost? | +0.97 | +0.93 to +1.00 | 160 | 0 |
| Which frame was lowest? | −0.18 | −0.21 to −0.16 | 11 | 0 |

On exact vertical trials the score for “down” exceeded “up” by 5.66 on average when down was correct and by **3.46 even when up was correct**. The scores carried information that the selected word hid. For “lowest,” the average change went in the wrong direction. Those two failures need different checks.

This is an exploratory diagnostic on the saved predictions. Each video contributes its mean across four presentations. We changed both components together and cannot identify which component Qwen read. The vertical score gain was +3.63 when both components had the same sign and +0.75 when they differed. That observation motivates a controlled test of axis selection. It does not demonstrate that the model used the wrong axis. [Calculations](margins.py) · [Results by axis and sign](margin_totals.csv) · [Per-case scores](margins.csv)

## Tracking and converting a path to motion

The trained module first matches visual patches and predicts a path. A separate learned output layer estimates the horizontal and vertical change. We tested the same weights again with the target’s true distribution over 24 image cells substituted for the learned patch matches. We also subtracted the two endpoints of each predicted path directly. This checks whether the path contains information the output layer loses.

| Source of the sign | Horizontal | Vertical | Correct out of 320 |
|---|---:|---:|---:|
| Trained estimate from images | 132/160 | 115/160 | 247 |
| Subtract the learned path’s endpoints | 138/160 | 126/160 | 264 |
| Trained estimate with mask guidance | 157/160 | 154/160 | 311 |
| Subtract the guided path’s endpoints | 159/160 | 160/160 | 319 |
| Subtract mask-weighted grid centers | 158/160 | 159/160 | 317 |

**Correct patch information helped the most upstream.** Under mask guidance the same output layer fixed 67 wrong signs and lost three correct signs, a gain of 20.0 percentage points across the two axes. The paired 95% interval was +15.3 to +25.0 points. The intervention supplies information about the whole visible object and changes the distribution of the layer’s inputs. It cannot isolate an exact number of identity switches.

**The output layer also lost useful information.** Subtracting endpoint positions on the ordinary learned path fixed 25 signs and lost eight relative to the layer’s estimate. With guidance, direct subtraction got all nine of the layer’s misses right and lost one different sign. The grid calculation missed three signs because it returned zero. These are measurements before Qwen answers. The guided and grid methods use test annotations unavailable to a deployed system. [Overlapping failure counts](stages.csv)

**Mask overlap needs context.** The ordinary learned point was inside the target at both ends in 47 of 160 recordings. A stationary dot did so in 35. Even moving the dot by the exact centroid change missed at least one endpoint in 33 recordings. A deforming or partly hidden object can move away from its own center. The estimate still got 167 of 226 signs right when it missed an endpoint, and 14 of 94 signs wrong when both endpoints were inside. A correct sign alone does not show that the right object was followed.

## Two targets in the same scene

We tested another 64 videos with two visible targets moving in opposite directions on one axis. The visual input changes only at the middle marker. In numerical conditions each marked target also gets its own vector. To pass a direction question here, **both targets must pass** all four presentations, or eight correct responses per video.

| Evidence | Correct signs on both targets / 64 | Both direction questions passed / 64 | Both endpoint questions passed / 64 |
|---|---:|---:|---:|
| Images only | — | 0 | 0 |
| Estimated | 23 | 19 | 0 |
| Mask-guided | 59 | 48 | 0 |
| Exact | 64 | 51 | 0 |

The ordinary estimate gave 82/128 correct individual signs. Mask guidance raised that to 123/128. Using one shared scene movement could never give both opposing signs. The learned point hit both endpoints in 36/128 tracks, versus 44 for a stationary point and 78 with guidance. The OpenCV point tracker returned both endpoints in only 33/128 tracks. Missing tracks count as failures.

All 51 horizontal pairs passed with exact motion and all 13 vertical pairs failed. On the separate case metric, exact motion raised 65/256 to 102/256, fixing 37 cases and losing none (+14.45 points, 95% interval +10.55 to +18.36). This panel overrepresents the question type Qwen can solve. We kept it separate from the main comparison.

In [S010a · local archive](../../evidence/LOCAL.md) the pilot moves 10.71 pixels right in the image. In [S010b · local archive](../../evidence/LOCAL.md) the canopy moves 53.34 pixels left. The estimator says both moved right. Guidance changes the canopy estimate from +3.41 to −34.00 pixels and Qwen then solves both directions for both targets. Only the image-only comparison holds everything except the marker fixed. All selected targets remain visible, so recovery after a full occlusion remains untested.

[Per-scene motion](target_pairs.csv) · [Reader pairs](pair_reader.csv) · [Both-target totals](pair_totals.csv) · [Spatial support](spatial_totals.csv) · [Motion comparisons](motion_effects.csv)

## Three more cases that separate the measurements

- **[M009, the green bird behind the dark bird · local archive](../../evidence/LOCAL.md).** Its visible center moved 12.47 pixels down. The estimate said 10.05 pixels up. Giving the layer the right patch distribution changed the estimate to 12.31 pixels down. Qwen still chose down when playback reversed.
- **[M024, a spectator near the water · local archive](../../evidence/LOCAL.md).** The reference was 13.54 pixels up. The guided path already indicated 12.86 pixels up. The learned output layer instead reported 1.86 pixels down.
- **[M008, the polar bear · local archive](../../evidence/LOCAL.md).** The point stayed inside the mask on all 15 frames, yet the estimate said 1.87 pixels down while the visible center moved 12.15 pixels up.

These examples were chosen after seeing the results. [Inspect all 896 cases · local archive](../../evidence/LOCAL.md) · [Failure index](examples.csv) · [Motion values](motion.csv) · [Point checks](tracking.csv)

## What to test next

Keep the tracker frozen for the next reader test. On fresh clips, vary one component at a time, exchange the order in which x and y appear and compare a signed value, a direction word and two endpoint coordinates. Check whether the reader selects the axis, understands the sign and maps it to the requested endpoint. Include unreliable measurements and preserve the reversal and option swaps. An improvement should transfer to new wording and relations without a task-specific answer rule.

Test tracking separately on held-out distractors with independently verified reappearance after occlusion. Keep direct path subtraction as a baseline for the motion layer. These results give us reasons to improve both tracking and interpretation. They do not establish that another sampler, a larger architecture or fine-tuning is required.

## How we kept the comparison fair

We used the public [YouTube-VOS](https://youtube-vos.org/dataset/vos/) 2019 training partition solely as a source of real images and annotated masks for evaluation. Nothing was fitted or tuned on these clips. We cannot establish whether Qwen encountered them during pretraining. The questions are our own diagnostic probes, so these scores do not describe the full benchmark.

The [pinned archive](source.json) contained 3,471 recordings. We found 932 that met the main movement requirements and 203 that contained an eligible opposing pair. The candidate groups overlapped. We sorted by seeded hashes, inspected 252 candidate contact sheets and flagged six potential repeat filming sessions. One was outside the selection cutoff. We checked fingerprints in both playback directions against 1,425 prior project entries, including 965 decoded movie files, 196 development image banks, 90 DAVIS sequences and 174 earlier image banks. The closest retained comparison differed in 33.6% of bits, above our 18% exclusion threshold. This screen can miss edits. We selected one main object from each of 160 recordings and two objects from each of 64 other recordings.

An independent calculation checked all 4,320 annotated target views. The initial JPEG layout caused 109 pixels to differ outside the marked tile across eight two-object pairs in OpenCV. We rebuilt all sheets without chroma subsampling before scoring. OpenCV, local Pillow and Colab’s Pillow then agreed that the 14 unmarked images were identical in all 64 pairs.

All 288 marker centers were inside the target. The colored dot crossed a mask boundary on ten targets. Excluding affected main recordings gave +4.58 points on 153 videos. Excluding any crossing by the outline too gave +4.73 points on 148. [Marker sensitivity](marker_sensitivity.csv)

The first check of cached vision features changed A/B scores by as much as 0.375 on a 16-row batch. We stopped that attempt before it saved predictions. The scored run used the full processor and model, one four-presentation case per batch. No answers were sampled or retried. We read the larger of Qwen’s A and B next-token scores and chose A in a tie.

The nine conditions produced **32,256 verified decisions** across 3,584 presentations. Uncached inference took 45 minutes 30 seconds on a Colab L4. The observed balance fell by 2.23 compute units over the session. We downloaded the output, checked the backup and released the runtime. [Session record](run_record.json) · [Model and environment](runtime.json) · [Verification](verification.json) · [Raw prompts and logits](predictions.jsonl.gz)

[Design and threshold](protocol.md) · [Source screen](screening.csv) · [Input verification](preflight.json) · [Grid checks](controls.csv) · [Marker checks](point_controls.csv) · [Reproduction guide](README.md)
