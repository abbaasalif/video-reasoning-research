# Qwen used motion estimates when it could read them as numbers

**On the same 15 frames, original Qwen got 138 of 268 direction questions right. Updating its visual features got 140. Giving it the tracker's estimated movement as numbers alongside the images got 186.** The improvement came from horizontal questions. It disappeared on vertical questions and when we asked about first versus last frames.

This matters for our harness. The tracker can estimate a direction that Qwen often fails to express. We can recover part of that signal by making it explicit. We still need to establish which object is moving, and we cannot assume the model will use the estimate consistently.

[Explore the object tracks and answers · local archive](../../evidence/LOCAL.md) · [Review failures](failure_modes.csv) · [Study design](protocol.md) · [Reproduce the experiment](README.md)

## What we trained and where we tested it

We froze Qwen3-VL-2B-Instruct and trained a **944,739-parameter tracking module** on 160 Perception Test videos. We held out another 36 for validation. OpenCV followed groups of points to supply automatic motion targets. The module learned to retain an appearance reference, update a location estimate and compare earlier with later positions. Reversing playback flips the estimated vector by design. The difficult part is getting its sign right on the original sequence.

Training used no answer letters, questions, category labels or human object annotations. We trained for 800 steps on a Colab L4. No test answers were used for checkpoint selection. The new module follows local visual regions. It has no guarantee of staying on the same semantic object.

We tested on **134 objects from 73 previously unused [DAVIS 2017 videos](https://davischallenge.org/davis2017/dataset.html)**. These are our questions derived from published masks, separate from official DAVIS scoring. In each sequence a magenta dot marks the target in the middle frame. We ask which way the center of its visible mask moved from the first frame to the last along its larger movement axis. The comparison includes camera motion. Every target appears again with exactly the same images reversed and unchanged answer choices.

The study used the 90 sequences in the official training and validation archive only for testing. Of 205 object IDs we excluded 38 with insufficient visibility and 33 with little displacement. The results apply to visible movement with a marked target and a specified axis. The source collection was new to the project. We checked 53,600 five-frame visual comparisons against the 196 development clips and 204 sources in the preceding test. No close match surfaced. We cannot rule out edited overlaps or prior exposure during Qwen pretraining.

## Same images, different ways of supplying motion

| Condition | Correct direction | Both playbacks correct | Same answer twice |
| --- | ---: | ---: | ---: |
| Original Qwen | 138/268 · 51.5% | 7/134 | 124/134 |
| Qwen with motion added to visual features | 140/268 · 52.2% | 8/134 | 124/134 |
| Qwen with images and estimated numbers | **186/268 · 69.4%** | **79/134** | 28/134 |
| Qwen with estimated numbers only | 182/268 · 67.9% | 70/134 | 42/134 |

The main visual modification adds a signed feature to the middle frame's 24 visual tokens. The same prompt and images go to original and modified Qwen. The numerical condition uses original Qwen with the same images and an additional sentence giving estimated horizontal and vertical pixel displacement and explaining the sign convention. The numbers come from the trained motion head. They are never taken from the endpoint masks. The numerical head receives the coordinates of the visible dot to localize the query. The image-only readers must locate it visually. This difference and the explicit sign convention limit what we can attribute to the interface alone.

**The visual update gave no reliable gain.** It changed four answers, fixing three and losing one. All four changes involved a tie in at least one reader's scores. The difference was +0.75 percentage points, with a 95% interval from −0.78 to +2.71. The two-sided paired test gave *p* = 0.75. The reader chose the same option on both playbacks for 124 of 134 objects.

**The explicit numbers helped on this prompt.** Compared with original Qwen, adding them fixed 77 errors and introduced 29. Accuracy rose by 17.91 percentage points, with a 95% interval from +9.35 to +26.30. Whole-pair success rose from 7 to 79, a gain of 53.73 points with an interval from +42.34 to +64.84. The gain stayed when the two choices swapped positions. The numerical reader solved 80 pairs with the swapped order and 79 pairs under both orders. Neither image-only reader solved any pair across both choice orders.

The numbers alone were nearly as effective. Including the images added 1.49 points over numbers alone, with an interval from −1.80 to +4.68. This suggests the estimate carried most of the useful information in this condition. It does not show that Qwen improved its own visual perception.

All intervals resample whole videos 20,000 times. The 268 presentations are 134 matched pairs from 73 videos. We ran one training seed. The primary contrast was the visual update. The other conditions diagnose failure modes.

[All model responses](trials.csv) · [Matched intervals and tests](contrasts.csv) · [Pair scores](pairs.csv)

## Where the motion signal was lost

We separately estimated displacement from the stored visual features. The linear readouts were fit using only automatic targets from training videos. We selected the grid positions around the visible middle-frame dot, then used the sign of the estimate on the queried axis. These checks bypass multiple-choice language generation.

| Numerical readout | Correct direction over 268 presentations | Both right out of 134 |
| --- | ---: | ---: |
| Original middle-frame features alone | 134 | 0 |
| Frozen last minus first features at the same location | 130 | 65 |
| Updated middle-frame features | 180 | 57 |
| Signed update in isolation | 200 | 100 |
| Learned motion head | **202** | **101** |
| Difference between predicted trajectory endpoints | 200 | 100 |

The original middle frame is identical under reversal, so its single-frame readout cannot get both directions right. The updated middle features contain usable direction information. A linear readout solved 57 pairs while the modified Qwen reader solved eight. The signed update alone retained more information than its combination with the original appearance features. The update changed the central tokens by a median of only 3.1% of their original norm.

The dedicated motion head got the sign right on **101 of 134 targets, or 75.4%**. Its video-level 95% interval was 67.4% to 83.5%. Its sign must flip by construction. A correct initial prediction therefore solves both directions without an additional reasoning step. This is a useful measurement of direction prediction, not directly comparable to having Qwen interpret the wording. The median absolute error in distance along the selected axis was 30.1 pixels, so the sign was more useful here than the magnitude.

On 98 of those 101 correct motion estimates, the visual update still failed to make Qwen answer both playbacks correctly. The numbers-plus-images condition solved 79 of the 101 and none of the 33 pairs with a wrong estimate. The gap spans both feature integration and language interpretation.

[Object-by-object measurements](object_summary.csv) · [Readout and tracking breakdown](breakdown.csv) · [Validation details](validation.json)

## Three failures the overall score hides

### 1. Horizontal success did not transfer to vertical motion

| Test | Motion head correct | Original Qwen, both right | Visual update, both right | Images plus numbers, both right |
| --- | ---: | ---: | ---: | ---: |
| Horizontal | 81/110 | 7/110 | 8/110 | **79/110** |
| Vertical | 20/24 | 0/24 | 0/24 | **0/24** |

For horizontal motion, Qwen with images and numbers agreed with the estimated sign on 216 of 220 presentations. For vertical motion it answered **down on all 48 presentations**, including when the numerical estimate said up. Text alone produced the same bias. This is evidence of a sign or wording problem in this setup. The small vertical sample and a single prompt do not establish a universal inability to reason vertically.

[The bear is marked in the middle frame. The visible center rises between the first and last images. · local archive](../../evidence/LOCAL.md)

[Inspect the bear · local archive](../../evidence/LOCAL.md). The mask center rose 10.8 pixels. The head estimated a rise of 2.6 pixels and the learned point stayed on the bear at both ends. The numerical reader still answered down both times. Reversing the frames makes the difference visible.

### 2. An equivalent first-or-last question erased the gain

For an object moving right, the last frame must have its center farther right. For leftward movement, the first frame must. We asked this equivalent question with the same evidence. The vertical version asked when the center was lowest.

Original Qwen, the visual update and the images-plus-numbers reader each chose **last frame on every presentation**. Each scored 134/268 individually and **0/134 complete pairs**. Text alone also solved zero pairs. A model can follow the numerical sign in one phrasing while failing to translate that sign into a time comparison.

[Inspect the camel · local archive](../../evidence/LOCAL.md). The marked camel faces right, but its visible center moves 11.4 pixels left in the image. The head estimated 8.8 pixels left. Original Qwen and the visual update chose right both ways. With the numbers, Qwen got the direction pair right. Switch the viewer to “First or last” to see the failure return.

### 3. The tracker can follow the wrong motion

[Marked boxer in a crowded scene with overlapping people and camera motion · local archive](../../evidence/LOCAL.md)

[Inspect the boxer · local archive](../../evidence/LOCAL.md). The target's mask center moved 21.5 pixels left. The head estimated 5.5 pixels right. Both image-only readers solved the pair. Supplying the incorrect motion reversed both answers. This is a case where trusting the tool made the answer worse.

## Did the tracker preserve identity?

Only **22 of 134** learned trajectories landed inside the target mask at both endpoints. Leaving the marker fixed in the image achieved 19. The OpenCV point group returned a supported estimate at both endpoints for only 23 targets. Of the 23, it predicted 18 correct directions and landed inside the object at both ends for 13. We count lost tracks in the denominator.

Across 1,865 visible, noncentral observations the learned point fell inside the mask 832 times. Median per-object mean displacement error was 15.6 pixels, versus 17.6 for an unmoving marker. The trajectory and the signed displacement head are distinct outputs. Getting direction right does not guarantee that the estimated location stays on the same object.

| Movement on queried axis | Head predicted the right direction | Learned track hit both masks |
| --- | ---: | ---: |
| 9.6 to under 32 pixels | 40/61 | 19/61 |
| 32 pixels or more | 61/73 | 3/73 |

The discrepancy was strongest on large movements. An exploratory check on 98 targets with another eligible object in the same scene found 70 correct signs using the intended target and 68 using a neighboring target's vector. On 27 pairs of objects moving in opposite directions along the same axis, the head got both signs right nine times. Objects can share motion and pairs overlap. These checks raise the possibility that global scene or camera motion explains some successes. They do not demonstrate robust object identity.

[Tracking table](tracking.csv) · [Wrong-target check](neighbors.csv) · [Opposing motion](opposite.csv)

## What to do next

1. **Keep the motion estimate available to the harness.** For a structured query, test a deterministic sign and endpoint calculation separately from the model's ability to identify the object and understand the question. A calculation can also propagate a bad track, so expose uncertainty and evidence.
2. **Improve identity supervision.** Train on denser unlabeled clips with independent foreground and camera motion. Explicitly test nearby objects moving in opposite directions, reappearance after occlusion and endpoint mask coverage. The present training signals came mostly from easy, slow tracks.
3. **Test alignment with the tracker frozen.** Train a small connector using automatically generated coordinate comparisons, varied sign conventions and equivalent temporal descriptions. Hold out wording families, recordings and motion sources. Include an exact-coordinate control to distinguish interpretation errors from tracking errors.

This run supports a narrow use of the harness. It does not establish general temporal reasoning, reliable object persistence or a need to retrain the whole language model.

### Data quality and reproducibility

A geometry check before scoring found ten targets whose dot centers landed outside the downsampled masks at the image border. We moved those dots inside, kept the same source frames and questions and reran every method on those targets. All 134 centers passed after correction. The original and visually updated scores were unchanged. Images plus numbers fell from 189 to 186 correct. The other 124 targets alone gave 128 versus 176 correct out of 248, comparing original Qwen with images plus numbers. [See sensitivity results](sensitivity.csv).

The first checkpoint export failed for the linear readouts. The rerun used the same settings after fixing the storage layout. Its validation counts matched. The saved code, weights and raw predictions are included. [See reproduction notes](README.md).

*Images are from the [DAVIS benchmark](https://davischallenge.org/davis2017/dataset.html). We resized, sampled and grouped the frames and marked the target on frame eight. The diagnostic point overlays are visible only in the viewer.*
