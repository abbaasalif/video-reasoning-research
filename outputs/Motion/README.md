# E35 · Motion evidence and Qwen

[Findings](Findings.md) · [Inspect individual cases · local archive](../../evidence/LOCAL.md) · [Design fixed before inference](protocol.md) · [Research log](../../RESEARCH_LOG.md#e35-motion)

**One case** is one marked object, one image axis and one question form. Each case has four presentations. We reverse the same 15 images and swap the order of the two answer choices. An arm solves the case only if all four presentations are correct. We report the number of recordings separately. Test two distinct questions on the same motion. Which direction did the visible center move? Which endpoint shows it farthest right or lowest?

## What to inspect

| Question | Evidence |
|---|---|
| Was the clip eligible and new to this project? | [Archive inventory](dataset.json), [eligibility](eligibility.csv), [review](review.csv), [screening](screening.csv), [history](history.json), [preflight checks](preflight.json) |
| What trial did Qwen see? | [Exact prompts and both scores](predictions.jsonl.gz), [trial decisions](trials.csv), [four-version cases](cases.csv), [per-target input hashes](movies.json) |
| Did the point stay on the marked object? | [Point paths and mask IDs](paths.json), [point checks](tracking.csv), [totals](spatial_totals.csv), [opposite-target decisions](target_pairs.csv) |
| Did the motion calculation return the right sign? | [Per object and axis](motion.csv), [totals](motion_totals.csv), [paired changes](motion_effects.csv), [conditional counts](stages.csv) |
| How did Qwen use that information? | [Scores](results.csv), [paired effects](contrasts.csv), [interpretation given the sign](interpretation.csv), [target pairs](pair_totals.csv), [example index](examples.csv) |
| Could predicted words or ties explain the result? | [Response bias](response_bias.csv), [wording](wording.csv), [ties](sensitivity.csv), [incorrect evidence](overrides.csv), [joint failures](joint_failures.csv), [fixes and losses](transitions.csv) |
| What if the reader used the supplied sign literally? | [Arithmetic check](sign_totals.csv), [individual printed signs](sign_reading.csv), [parser](language.py) |
| Did Qwen’s relative scores move in the right direction? | [Exploratory analysis](margins.py), [case scores](margins.csv), [recording averages](margin_totals.csv) |
| Does the marker fit the object? | [Dot geometry](markers.csv), [sensitivity to clipping](marker_sensitivity.csv), [pixel comparison after the correction](paired_pixels.csv) |
| What exactly ran? | [Session and cost](run_record.json), [GPU and software](runtime.json), [original tracker](../Tracks/tracks.py), [original training](../Tracks/protocol.md), [frame records](clips.json), [verification](verification.json) |

The inference files use `id` for a marked target and `h` for its JPEG sheet's SHA-256. The recording is `video`. In the stress panel the two aliases end in a or b and share the recording. The original public ID is `source`. The axis is x or y in tables and 0 or 1 in model inputs. `order=1` exchanges options. `rev=1` reverses playback. In the wide case table, each arm name is the strict result and its letters field is ordered original forward, original reverse, swapped forward, swapped reverse. A missing estimate stays in the denominator.

- [labels.json](labels.json) stores target IDs, visible areas and exact centers in input pixels. [diagnostic.json](diagnostic.json) supplies only the numerical reference and normalized mass in each patch. The separate GPU package has no answer letters, full masks or scoring code.
- [features.jsonl](features.jsonl) stores the two directions actually computed by the frozen estimator and its mask-guided counterpart. Paths here are displacements from the marker. In [paths.json](paths.json) positions are absolute and rounded for display. In these path records a mask ID of −1 means missing or outside the image. Zero denotes background. Points are checked before rounding for display.
- In [motion.csv](motion.csv) the estimate comes from the trained motion output layer. Trajectory subtracts the two predicted endpoints directly. The guided versions use the same weights with target mask mass substituted for attention. Grid subtracts mass-weighted cell centers without learned correction. The classical tracker uses the same marked frames. Scene flow uses unmarked views and gives a shared control for both objects.
- `explicit` adds negative sign definitions. `text` omits images. `wrong` negates both components. When scoring the estimated evidence, displayed sign correctness refers to the three-decimal value in the prompt. The motion tables also report the sign of the unrounded output. See [prompt generation](prompts.py).
- The extra arithmetic check reads the printed words and numbers from the archived prompts. It interprets only these two fixed question templates. It knows which direction corresponds to a positive component and that positive displacement means the last frame is farther in that direction. Perfect performance with the reference value follows from how the questions are defined. No inference arm used this parser. It gives a comparison for what could be recovered from the numbers alone.
- A separate [point control](point_controls.csv) carries the middle marker by the exact change of the visible centroid at every time step. Even this constructed path can leave a deforming or partly hidden object. The test measures whether a location stays inside a mask. It cannot independently identify a physical point on an object. We added this sensitivity check during inference, before inspecting model accuracy.

## Reading the exploratory score analysis

The study scores actual choices. After seeing them, we checked how much information remained in the two next-token logits even when the selected word stayed fixed. The positive option is right, down or last frame. We map A and B back to words before computing the positive option’s logit minus the negative option’s logit. The columns `when_positive` and `when_negative` group this difference by the correct response. A positive value in both columns indicates a preference for the positive word on average even when it is wrong.

The `correct_margin` field gives the correct option’s logit minus the other score, averaged across all four presentations. The `exact_minus_wrong` field subtracts this quantity in the negated-vector condition from the same quantity with the exact vector. A higher value indicates movement toward the right answer. It does not guarantee a correct choice. Both vector components change. The same-sign and different-sign groups describe whether the two reference components agree in sign. They are observational splits.

Intervals use the same 20,000 recording-level resamples as the primary analysis. In the opposing-target panel we first average both targets in each video. Counts ending in `above_zero` and `at_zero` count recordings. No threshold or calibration was fitted. No model responses were reclassified. The signs and the arithmetic check are specific to these questions.

## What changed during setup

The initial JPEG check found 109 differing pixels outside the marked tile across eight opposite-target pairs under OpenCV. Pillow found none. [Re-encoding](reencode.py) all sheets in 4:4:4 reproduced each original hash first and changed no source selection, marker or answer. [Both decoders](paired_pixels.csv) and the remote Pillow check agree on the corrected sheets. The first hashes and [pixel discrepancies](initial_pixels.csv) are retained. Use OpenCV 4.13.0 or a compatible build with JPEG sampling support to regenerate the files.

The [cache preflight · local archive](../../evidence/LOCAL.md) reproduced a two-row batch exactly. A 16-row test changed an A/B logit by up to 0.375. The assertion stopped that attempt before it saved a scored item. The [uncached launch](full.py) started from zero. All final conditions use the ordinary processor and full image forward pass with a batch of four for one target, axis, question form and arm. The four rows are forward, reverse, swapped forward and swapped reverse. This keeps each arm's batch composition matched. It also keeps the same 15 images in each visual condition.

## Reproduce the local analysis

Work from this folder with Python, NumPy, Pillow and OpenCV. Keep the sibling Tracks folder for the original code, weight file and hashes. The commands below read the archived model outputs. They do not issue model requests. Use a copy if you want to retain the exact derived file bytes.

```text
python -B sanity.py
python -B controls.py
python -B point_controls.py
python -B measure.py
python -B score.py
python -B breakdown.py
python -B marker_check.py
python -B language.py
python -B margins.py
python -B audit.py
python -B view.py
python -B pages.py
```

[analysis.py](analysis.py) implements the paired bootstrap and exact sign-flip test. [audit.py](audit.py) checks the actual prompt numbers, visible-center signs, choice letters, input hashes, visual cache settings and endpoint masks. [sanity.py](sanity.py) uses small in-memory fixtures and writes no evidence. The viewer runs locally with its adjacent images folder. The optional last command uses markdown-it-py to render HTML. The original local environment used Python 3.10.9, NumPy 2.0.1, OpenCV 4.13.0 and Pillow 9.4.0.

## Rebuild the test material

Use a separate project copy for a fresh run. Keep the old project files for the historical screen. [fetch.py](fetch.py) obtains the [public YouTube-VOS frame and mask archive](https://huggingface.co/datasets/yinloonga/YouTube_VOS_2019/tree/7a0eb80c729b0dbbceaea15950e86ed606ab21ed), checks the pinned revision and verifies the archive digest. The raw archive and byte offsets stay in the working cache. [history.py](history.py) makes five-frame fingerprints of prior project material. If the original videos are unavailable, the saved fingerprint bank allows rechecking the recorded comparisons. It cannot prove that no edited copy exists.

Run `corpus.py`, then `prepare.py screen`. Review the contact sheets before any inference. The saved [decision file](review.json) identifies the screened sources and exclusions through the hash of the candidate list. Run `prepare.py lock` and `preflight.py` before creating predictions. The preflight independently computes mean coordinates and grid histograms from the original masks. Avoid regenerating the study in place.

## Repeat inference only if needed

The recorded run used a paid Colab L4. [ship.py](ship.py) packages the verified E34 checkpoint, study code, marked JPEG sheets and diagnostic inputs. [transfer.py](transfer.py) uses an existing Colab CLI session named motion35. [Warmup](../Tracks/warmup.py) caches the pinned Qwen checkpoint. To repeat the scored run directly, put `{"E35_FULL":"1","E35_BATCH":"4"}` in `/content/options.json` before using the [launch cell](launch.py). Otherwise the initial launcher tests the experimental cache. The launcher verifies the package before [reader.py](reader.py) runs. [monitor.py](monitor.py) reports progress. Download and check the result archive before releasing that session. The reader never learns from these clips. Exact masks, patch guidance and deliberately false measurements are interventions for diagnosis.

Keep the frames and local records private. Consult the [dataset source](https://youtube-vos.org/dataset/vos/) for use and redistribution conditions.
