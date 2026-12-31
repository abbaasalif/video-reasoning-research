# E35 · Can Qwen use the right motion when it gets it?

This is an extension of [E34](../Tracks/protocol.md) with a new dataset and frozen weights. E34 varied the interface and used a different set of objects for each axis. E35 keeps both axes on the very same marked object and varies only the evidence or the wording within each comparison. It tests visible motion in an image, including camera movement. It does not measure 3D position.

## Questions fixed before inference

1. If we replace the estimated displacement with the visible mask's displacement, does the answer change correctly?
2. If we give the **same frozen estimator** correct correspondence information, does it recover the sign? Does a simple calculation on the same spatial grid do better?
3. If the direction is supplied correctly, will the answer reverse when playback reverses, retain its meaning under a change in option order and generalize to a first/last question?

The primary comparison is **exact versus estimated motion**, with the same images, vocabulary, choice order and sign convention. We plan to call a gain material on this panel if strict success increases by at least five percentage points and the paired 95% recording interval excludes zero. This threshold is a practical choice for this experiment. We report losses as well as fixes. A small difference alone cannot establish that tracking is adequate.

## Test material and exposure

Use [YouTube-VOS](https://youtube-vos.org/dataset/vos/) frames and object masks from the [2019 archive mirror](https://huggingface.co/datasets/yinloonga/YouTube_VOS_2019/tree/7a0eb80c729b0dbbceaea15950e86ed606ab21ed). It is a public dataset partition named train. We use it exclusively for evaluation. We fit nothing on it and do not need hidden test labels. These are project-defined probes. Prior exposure during Qwen pretraining cannot be ruled out.

Sort video and object IDs by SHA-256 ranks with seed 52891. Sample 15 uniformly spaced **annotated frames** over the available clip, with both endpoints. Require all 15 to have the target visible and at least 0.05% of the image, and at least 0.2% at the first, middle and last. Retain objects with at least 9.6 pixels of absolute visible-mask centroid change on **each** axis after fitting to 192 × 128. This intentionally selects clear two-axis movement. One target per video, up to 160 independent recordings. We do not infer a population accuracy for all motions or occlusions.

Use a separate stress panel of up to 64 other videos. Require two eligible visible objects with opposite signs and at least 9.6 pixels of absolute motion on the same axis. The other axis is unrestricted. Use one pair and one axis per video. Choose one assignment in hash order when several qualify. The frames stay fixed when the target changes. Only the middle dot changes. This panel tests whether a system follows the specified object when scene motion is an unreliable shortcut.

Exclude known source matches, exact reused frame sets and videos with a mean difference of 18% or less in a five-frame perceptual fingerprint against earlier project videos or the new panel, checking both playback directions. Review candidate contact sheets for obvious animation, graphics, corrupt frames or repeated footage before inference. Use the next eligible videos to replace exclusions. This screen cannot rule out all edits or misidentified footage. Counts and exclusions will be saved. No inclusion criterion uses predictions.

## Measurement

We resize and pad as in E34. A magenta dot inside the downsampled target mask marks the middle frame. On the original-resolution indexed annotations, average every visible target pixel's x and y coordinates separately. Convert centers to the displayed image grid using the per-axis resize factors. The reference is the last center minus the first. The calculated vector is exact relative to these masks. Occlusion, deformation or a camera pan can move this visible center. Precision in the prompt is three decimal places.

- **Estimated.** Reuse the E34 944,739-parameter network and Qwen3-VL-2B-Instruct at the saved revision. The tracker has access to the middle dot position and the 15 marked frames. Interpolate the same four-neighbor grid outputs at the dot. No test masks or reference estimates enter this branch.
- **Mask-guided.** Keep the inputs, checkpoint, recurrent state updates, learned offset correction and motion head fixed. Replace each frame's predicted patch attention distribution by the visible target's normalized pixel mass over the same 4 × 6 patch grid. This is a privileged intervention that changes the input distribution to the trained head. Verify that the unconstrained version reproduces the archived network's output. Disagreement after the intervention can reflect the head, quantization or sensitivity to this artificial input.
- **Grid calculation.** Weight patch centers by that same mask mass and subtract endpoint positions. This diagnostic bypasses the trained motion head and the language reader. It estimates what the low-resolution signal by itself can support.
- **Tracking checks.** Check the predicted point against the marked object's mask on each sampled frame, both endpoints and all sampled frames. Include a stationary point, a classical forward/backward OpenCV point-group tracker and the sign of the motion inferred directly from the learned path. Count missing tracks as failures. Report how often a point hits a different annotated object. Compare opposing targets within the same scene. A region can miss a deforming object despite a correct sign. Mask overlap is a diagnostic of spatial support, not proof of identity.
- **Exact and wrong.** The reference vector comes from the visible masks. The deliberately incorrect input is its negative, preserving both magnitudes. Both are diagnostics. Neither is a deployable estimator.

Compute both playback directions for the learned tracker and verify antisymmetry within rounding tolerance. Use the exact negative of the forward estimate for reverse numerical prompts to avoid leaking small rounding differences. For any deterministic sign-based calculation, forward and reverse are one observation.

The scene-motion control accumulates median, forward/backward-checked optical flow across adjacent unmarked frames. It is the same for both targets. It can reflect foreground motion as well as a moving camera. We also score the other target's prediction on each member of a pair. Neither comparator enters Qwen's prompts. There is no claim about recovery after full occlusion because the eligibility rule requires visibility.

## Reader conditions

Use the same frozen Qwen checkpoint and preprocessor on a Colab L4 or other approved high-memory GPU. No answer labels, correct letters or masks are in reader prompts. All image arms have 15 separate 192 × 128 views in playback order. A given target has one hashed image bank. Every question is asked forward and backward with the same options, then with both options exchanged. Direction asks left/right or up/down. Endpoint asks when the visible center was farthest right or lowest, choosing first or last. Keep the original E34 definitions. Every axis has exactly one positive and one negative answer per playback pair.

| Arm | Images | Supplied evidence |
|---|---|---|
| image | Yes | No numerical information |
| estimate | Yes | E34 estimated vector |
| guided | Yes | Same estimator, annotated patch correspondences |
| exact | Yes | Visible-mask vector |
| wrong | Yes | Negated visible-mask vector |
| text_estimate | No | Same estimated vector |
| text_exact | No | Same visible-mask vector |
| explicit_estimate | Yes | Estimated vector with both positive and negative directions explained |
| explicit_exact | Yes | Visible-mask vector with both positive and negative directions explained |

Use the same source-blind wording for all ordinary numerical arms. Do not name the source of the vector. The two explicit arms test a fixed clarification of the coordinate convention. No prompt search or adaptive retries. Compare A and B next-token logits, save both and use the first maximum for ties. Record ties and recompute results under alternative tie treatment. Verify visual feature reuse against a full, uncached call before using it. Keep hashes and answer keys in separate records.

## Scoring and limits

For each target, axis and question form, strict success requires **all four** presentations correct, two playback directions × two option orders. Also report individual response accuracy, both directions at a fixed option order, repeated semantic responses, stability after swapping options, and when wrong vectors override a correct image answer. Pair changes on the identical case. For the primary analysis average across the four axis-by-form cells within a video. Use 20,000 paired whole-video bootstrap draws, seed 52891, and a two-sided paired recording-level sign-flip test. Show interval and point estimate in percentage points. Analyze the two-target stress panel separately. Other breakdowns and interventions are diagnostic. They do not supply independent replications or additive causal percentages.

We will flag three distinct observations. Loss of spatial support or failure on opposite targets implicates target following. A sign error with reliable correspondence, especially if the grid calculation is right, implicates motion estimation. A mistake with exact evidence implicates the reader's use of the supplied information, including wording, choice biases and visual conflict. Exact text-only trials remove the visual conflict. Multiple failures can coexist.

## Image integrity amendment before inference

The initial JPEG sheets used default chroma subsampling. OpenCV found up to 22 changed pixels in an unmarked adjacent tile for eight pairs. Local Pillow found none. We re-encoded every sheet from its original frames at quality 93 with 4:4:4 sampling. The frame indices, markers, target IDs, prompts, estimators and scoring rules stayed fixed. No model predictions existed at correction time. Compare [first checks](initial_pixels.csv) and [final checks](paired_pixels.csv). The GPU also checks the 14 unmarked images per pair after its own Pillow decode. A sensitivity check excludes entire recordings where the marker crosses a mask edge. The primary set retains every eligible marked center.
