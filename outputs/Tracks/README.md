# Reproducing the tracking and alignment experiment

[Findings](Findings.md) · [Design](protocol.md) · [Frame viewer · local archive](../../evidence/LOCAL.md)

Extract the archive first. The HTML pages and images work offline. The viewer uses the exact JPEG frame sheets that were decoded for inference. The magenta dot was visible to all image readers. Toggle “Show diagnostics” to hide all other annotations. The displayed mask centroid and learned trajectory answer different questions. A tracked point should follow the object but need not sit at its center.

## Contents

| Artifact | What it records |
| --- | --- |
| tracks.py and tracks.safetensors | Trainable module, training loop, inference hook and trained weights. Requires the original frozen Qwen checkpoint. |
| probes.safetensors | Four ridge regressions for motion readout, trained on automatic targets only. |
| hardware.json and steps.jsonl | Revision, environment, hashes, hyperparameters, training loss and gradient norms. |
| validation.json | Direction accuracy counts on held-out automatic trajectories. Multiple windows per clip overlap. |
| learn.zip and paths.npz | Exact development input, optical flow displacements and validity flags. The separate paths file duplicates the one inside learn.zip. |
| exam.zip and movies.json | Inference inputs, including the marked images, dot locations and questions. Separate answer keys and masks stay local. |
| clips.json and labels.json | Frame IDs, SHA-256 hashes, mask moments, resolution, eligibility, direction and exclusions. |
| answers.json and trials.csv | Correct options, axis, text choices and model responses for every presentation. |
| features.jsonl and predictions.jsonl | Raw feature estimates, visibility, learned paths, prompts, answer scores and input hashes. |
| tracking.csv, opencv.json and coordinates.json | Mask overlap, OpenCV coverage, annotated centers and learned point positions in image coordinates. |
| object_summary.csv and failure_modes.csv | One row per target, with a filtered list of failures for the visual update on the primary playback pair. |
| pairs.csv, summary.csv, contrasts.csv and breakdown.csv | Playback, aggregate, matched effect and subgroup results. |
| audit.json | Historical frame comparison and coverage of the automatic supervision. |
| manifest.json | SHA-256 checksums of all other archive files. |

The direction, swapped and endpoint columns refer to three prompts over the same evidence. The prediction names original, tracks, with_vector and text correspond to the frozen model, signed visual update, images with estimated displacement and numbers alone. The direct numerical head predicts movement, not an answer letter. For verification we convert the sign on the queried axis to the matching option. The suffix “ok” in pair tables means that both playbacks are right. A repeat means that one answer must be wrong.

## Rescore locally

Use Python with NumPy and markdown-it-py. Install OpenCV for the optional optical flow audit and Node.js for the viewer checks. Run inside the extracted Tracks folder.

```
python score.py
python extra.py
python alignment.py
python sensitivity.py
python viewer.py
python report_html.py
node verify.js
```

The optional command `python audit.py` recomputes the OpenCV baseline and verifies the input archives. Use a copy if you wish to preserve the exact saved OpenCV results. The larger historical comparison in audit.json also used earlier workspace images.

## Train and evaluate in Colab

Use a clean GPU runtime with the PyTorch and Transformers versions in hardware.json, plus Pillow, NumPy, accelerate, safetensors and huggingface_hub. The study used an L4. Run warmup.py and wait for the ready message in /content/weights.log. The file downloads the [pinned Qwen checkpoint](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct/tree/89644892e4d85e24eaac8bacfd4f463576704203).

1. Upload tracks.py and extract learn.zip in /content. Run `python tracks.py`. This saves fit.zip with trained weights, readouts, training log, validation counts and metadata. No test movies should be present at this stage.
2. To reuse the weights instead, place tracks.safetensors, probes.safetensors and hardware.json beside tracks.py in the clean runtime.
3. Extract exam.zip and run `python tracks.py` again. The presence of movies.json selects evaluation. The script loads the frozen checkpoint and validates the learned weights. It writes predictions.jsonl and features.jsonl into test.zip.
4. Keep a copy of this study, extract fit.zip and test.zip into a separate copy and rescore. Numerical precision and software versions may change close choices. Retain the exact training script to satisfy the code hash check.

The first training run completed its validation but encountered a file export error for the linear readouts. The saved experiment reran the same seed and settings after converting the matrices to contiguous storage. All six validation counts matched. We used only the successful run for testing.

## Marker correction and additional checks

An audit before scoring found ten center dots whose centers were outside the resized mask due to rounding at image edges. We padded the reduced mask with a one-pixel background and chose the most interior location on that grid. We reran all six prompts and all readers for each affected object. The supplied exam.zip includes the corrected cases. Use that file directly for evaluation. The corrections.json file contains before and after locations and hashes. The initial predictions and features files preserve the superseded rows. sensitivity.py compares the two passes and excludes the ten cases for a further check. The original labels, clip selection, architecture and weights stayed fixed.

The exploratory alignment.py script checks how well the displacement for a different target in the same scene would work. It rotates vectors in object ID order among retained objects and evaluates on the queried axis. It also tests pairs of different targets moving in opposite directions on the same axis. Such pairs share videos and objects. These are descriptive checks. In the raw predictions, text stores the text-only answer and the prompt fields preserve the full question.

## Rebuilding the inputs

The archives suffice for training and evaluation. Rebuilding from full source recordings also requires the surrounding workspace. tracker.py reads the previous Perception Test development images, generates corner tracks and writes paths.npz. pack.py prepares the training archive. fetch.py downloads the official DAVIS archive. prepare.py creates the test images, binary mask copies, questions and labels. correct.py and merge.py record and apply the geometry correction described below. The supplied scripts assume the same relative project folders when rebuilding.

Video credits go to Google DeepMind [Perception Test](https://github.com/google-deepmind/perception_test), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and the [DAVIS benchmark](https://davischallenge.org/davis2017/dataset.html). Frames were sampled, resized, padded and grouped, and a target dot was added to the middle DAVIS frame. Questions and point metrics were derived here. Source material remains subject to its original usage terms. The archive is for local research.
