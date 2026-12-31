# Keeping track of the same cup

Open [Study.html · local archive](../../evidence/LOCAL.md) locally after extracting the archive. Choose a model or subset, then inspect an individual clip. The viewer shows the actual sheets, final prompt and model response. A chart above each video lets you seek to disagreements. [Findings.md](Findings.md) discusses accuracy, uncertainty and failure modes. The [tracking table](tracking.csv) and [supplemental test](supplemental.csv) use one row per video. The [model trials](trials.csv) use one row per answer.

## Scope

These are final screen position questions from [VSTAT](https://huggingface.co/datasets/nyu-visionx/vstat) by Sihyun Yu and colleagues, described in [Benchmarking Visual State Tracking in Multimodal Video Understanding](https://arxiv.org/abs/2606.03920). The six real shuffles use a smaller cup and six synthetic rotating scenes use a ball. R01 and S47 were earlier demos. All twelve appeared in previous experiments. Real 0002 and synthetic 0001 serve as separate calibration examples. The additional 46 shell videos test tracking only. Several perception components were developed in earlier studies on this family, so none of these results establishes out-of-distribution accuracy.

The source questions, annotations, self-recorded clips and synthetic videos are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived work includes renaming, sampling, cropping, annotations, path estimates and evaluation. See sources.csv for the model panel and calibration IDs, URLs and hashes. The question and original option order stay fixed per clip. No private NExT-QA or Video-MME video enters this experiment.

## What changed

1. **Verify the start.** On filmed shuffles the detector votes on the warm inner cup in three table regions over the first 20 frames. On rotating tables it measures vertical displacement of three sorted candidate centers during frames 10–28 relative to frame zero. A candidate needs 75% vote support and a median margin above 18 colored pixels or 7 normalized vertical pixels. This measures agreement of a visual cue. It cannot certify identity. If it falls short the candidate remains provisional, the policy asks for reinspection and withholds the revised endpoint sentence. Every model-panel clip passed this check.
2. **Keep competing paths.** Cached rim, base and template observations from the earlier shell study feed a joint three-object beam search with eight alternatives per direction. One observation cannot serve multiple identities in a frame. Missing matches carry a damped velocity prediction. Full-rate tracking starts at F68 on filmed clips, F0 otherwise. The real initialization uses fixed columns. Wide synthetic views use a central crop when corresponding normalized detections exist. The reverse sweep is realigned to initial horizontal order. The archive retains the two leading paths, terminal ranks from the 16 candidates, all three revised trajectories and segment choices. The beam count is not a probability.
3. **Retrieve and revise.** The two sweeps are aligned where separate detections agree. Between anchors the system selects the lower cost path based on acceleration, missing detections, proximity and continuity at the join. The original forward path stays in the log. Disagreement, missing detections, nearby cups and disputed segments increase retrieval priority. Each temporal third contributes a local peak and twelve frames spaced two apart. Memory retrieves the tracking start, peaks and last frame in two rows. The upper row shows the revised estimate, the lower row a single sweep. Both can be wrong. The memory transcript includes the hypothesized start and endpoint positions. These estimates come from the tracker. No answer key is consulted during inference.
4. **Suppress duplicate evidence.** A reveals the initial cover, B follows the forward path and C the reverse path. D, E and F inspect local risk peaks. After action one the harness removes every action that produces identical JPEG bytes, including an equivalent path from the opposite sweep. A malformed or unavailable request falls back to the highest-priority window if available, then the first available action in alphabetic order. Distinct actions can have overlapping frames. The logs distinguish requested and executed choices.
5. **Select guidance.** The [Harness²](https://github.com/google-research/harness2/) inspired search is limited to preset edits. The previous study's evolved overview sheets and selection history are held fixed. Three policies per model try the base prompt, identity guidance, then the best so far plus verification guidance. Each uses two actions per calibration example. The proxy gives 0.40 for requesting a path, 0.15 for inspecting the reveal or both directions, 0.15 for targeting the highest-priority interval when endpoints conflict, 0.20 times mean evidence quality and 0.10 times new frame fraction. Every invalid request costs 0.40. Evidence quality uses cue support, observed path fraction or the local risk score, depending on action. An improvement of 0.05 over base is required. This rewards attempts to preserve identity and seek useful evidence. It has no access to verified identity labels. No weights change.

## Conditions and attribution

| Condition | Overview | Further input |
|---|---|---|
| Direct | Same 12 uniform frames as the previous run | One answer |
| Tools | Same uniform overview | Two chosen OpenCV results and then an answer |
| Memory | Fixed adaptive overview | Two inspections, visual recall, risk guidance and written path estimates |
| Evolved | Prior evolved overview | Memory plus selected guidance |
| No end text | Replay of evolved final turn | All four images and action choices unchanged. Forward, reverse and revised endpoint sentences removed |

Overviews contain 12 frames. Adaptive sampling preserves global coverage and includes local motion, global change and sharpness. The evolved overview comes from bounded per-video parameter search on unlabeled visual reconstruction and transient coverage with a gap check. See sampler.json. The model chooses precomputed operations. It does not author Python, and there is no training on test answers. Each tool sheet shows twelve frames. The recall sheet shows ten panels over five frame indices. The vision pipeline processes many more frames than the model sees. Assistance changes both compute and input budget.

The last condition is an additional answer call, not a new decision sequence. Yellow markers, start clues and conflict information remain visible. Changes can reflect stochastic decoding. The control cannot isolate every contribution of tracking or measure unaided temporal reasoning. The four main conditions are reruns on every model. The previous study enters only as a historical comparison.

## Tracker challengers

* [ARC-SORT](https://github.com/Athlitix/arcsort) 0.1.1 uses the same candidate centers converted to fixed-size boxes, an interacting multiple model motion filter, low-score association and camera compensation on rotating frames. We match the starting target to a nearby emitted ID within the first eleven tracked frames. We require the same ID to be present at the last frame and close to a final candidate. A lost ID counts as a miss in the all-clip rate. Coverage is the fraction of frames in which this ID appeared. ID continuity does not establish true identity. No downstream re-identification is added.
* [DINOv3](https://github.com/facebookresearch/dinov3) ViT-S/16 uses the [ONNX community export](https://huggingface.co/onnx-community/dinov3-vits16-pretrain-lvd1689m-ONNX/tree/48988dfe73065df8d6f5ccc0edc7c8bcf307de41). Each cup crop is resized to 224 square, RGB normalized and encoded. The central 8 by 8 patch embeddings are averaged and normalized. We compare the six permutations of three objects by mean cosine similarity between selected anchors. Appearance-only association chains the top permutations on the motion tracker's candidate locations. The gated version follows the stitched path except across a dispute when the gap between best and runner-up exceeds 0.025. Anchor frames include endpoints, every third segment end and disputed boundaries. Gating is a hand-chosen heuristic. Both challengers use the shared proposals and final screen ordering. Neither feeds the model prompts. This is one configuration of each method.
* Frame-level ground truth is unavailable. Correctness measures the target’s final rank only. The supplemental test scores the top candidate even when initial verification is weak. Its seed flags permit a separate coverage analysis. No additional model answers are included in that table.

## Audit and replay

Each model produces 12 direct answers, 72 test decisions, 36 assisted answers, 12 calibration decisions and 12 control answers. Open weights use a constrained single-letter choice on a Colab NVIDIA L4. Qwen4 uses llama.cpp and Q4_K_M. The other five use Transformers. Muse uses 4-bit quantization on L4. Hosted APIs receive plain-text instructions and may request unavailable actions. Decoding policies and image processing differ. Per-call model versions, generation settings where recorded and token counts are in runs/ and control/. usage.csv is descriptive. Provider accounting conventions differ.

Run the following commands from the Identity directory with Python 3.10+, NumPy and Node.js. They need no credentials. The viewer requires its cache and viewer.js files. Source playback uses the sibling VSTAT/videos folder.

```text
python validate.py
python diagnose.py
python external_score.py
python score.py
python metrics.py
python reference.py
python findings.py
python render.py
node verify_ui.js
```

The scorer replays prompts from logged actions, validates hashes and guidance choices, then scores against gold.json. The previous trial matrix is previous.csv. The paired analysis resamples 12 clips with replacement 20,000 times, retaining all checkpoints for a clip. Percentile bounds use seed 113. These are descriptive intervals on this small reused panel, with no adjustment for multiple comparisons. Repeated answers on a single video do not create independent videos.

The run archive is sufficient to reproduce scoring. Recomputing perception uses the original workspace’s VSTAT source videos and measure folder, Shell/measure, Shell/base, Shell/rim and Shell/zoommeasure detections, Compare/cases.json and Compare/cache. Place model.onnx and model.onnx_data from the pinned repository under work/identity. The local run used NumPy 2.0.1, OpenCV 4.13, SciPy 1.15.3, lap 0.5.14, ONNX Runtime 1.20.1 and ARC-SORT 0.1.1. Use track.py and assemble.py in a fresh output copy. extension.py 0 and extension.py 1 process the two halves of the supplemental set. Python pack.py creates the inference input without keys or labels. The start.py script calls the hosted APIs using environment credentials. The boot.py and launch.py scripts are for Colab. The queue_control.py script schedules the final ablation after primary inference. Rerunning inference incurs API and compute charges. The public weights and API credentials are excluded from the archive.

## Additional diagnostics

* baseline_match.csv checks all 144 prior and current direct prompts and ordered image lists. Running baseline.py again requires the earlier Compare/runs folder. All returned model identifiers match. Hosted model output caps differ where needed for completion, particularly Gemini Neon. The new run uses a 16,384 token cap for Neon and parses explicit terminal choices. No final answers were unparseable. API models can still vary across requests.
* intervals.csv uses source frame numbers. Segments and DINO link indices in tracks and extra are relative to the per-video tracking offset. The stitched arrays use the verified starting index to address the target. Coordinates are in a 384 by 216 image on filmed clips and 160 by 160 after any center crop on rotating clips. Ranks 0, 1 and 2 run from left to right. In the viewer the chart follows the target in normalized tracker coordinates, including the center crop when used.
* adherence.csv counts observed agreement with the tracker and separates recovery, following a wrong estimate and overriding a correct estimate. Only the two memory conditions and their control display a revised path. The direct and tools rows compare endpoints after the fact.
* bias.csv includes macro recall across final positions and option-letter frequencies. changes.csv compares improvement over each run's own direct condition. reference.csv compares each method with fixed baselines and includes six-clip scene intervals. posthoc.csv is a retrospective simulation of a direct fallback. It reuses predictions and is separate from actual model inference.
* runs and control include 1,728 model responses. The hidden control appends 144 final answers to the 576 original final answers. Action counts and costs for the control cover the new final turn only. Trials list the associated actions inherited from evolution. Temporal intervals are tracker disagreements, not human-verified identity switches.

## Execution record

The open run completed on an NVIDIA L4 using PyTorch 2.14.1+cu130. Colab showed 258.94 compute units before allocation and 257.69 immediately after shutdown. This is a balance snapshot, not a final invoice. The session was terminated with zero active assignments and zero hourly usage. The archive contains all 14 model-panel and calibration videos for playback, plus the supplemental tracker traces. Supplemental source videos remain in the workspace.
