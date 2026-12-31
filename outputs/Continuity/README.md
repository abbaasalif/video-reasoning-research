# Continuity study files

[Findings](Findings.md) · [Interactive viewer · local archive](../../evidence/LOCAL.md) · [All results](Tables.md) · [Methods](Methods.md) · [Pre-run plan](protocol.md)

Extract the archive before opening Study.html so the frame sheets and videos remain at their relative paths. No service or key is needed to inspect results. Select a family, a clip and a sampling method. Click a timestamp mark or priority curve to seek. For shutter clips, a second video shows the matched-color probe. The number beside each curve counts stored frames replaced when its signal is omitted.

## Data boundaries

Training uses only train/*.mp4. The train directory contains eight videos from each of six types of physics scenes. Scratch arrays can be regenerated. Test contains two groups of eight simulations. The eight videos in challenge are matched rerenders of the shutter group. Only the 24 files in videos are used for downstream questions. All clips are silent.

The study uses [VSTAT by Sihyun Yu et al.](https://huggingface.co/datasets/nyu-visionx/vstat) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Source records](sources.csv) contain the original file URLs, attribution, licenses and SHA-256 hashes. We renamed and sampled clips, resized frames and labeled times. We added choices to the 20 numeric questions. The four original hockey questions retain their option sets. The metadata hash and earlier family manifests are in boundary.json. The script holdout.py records how the curator created the split from the authors’ metadata and previous sibling project manifests. It is not required to replay the included data. The later prior_videos.json audit checked all 329 prior MP4 files including duplicates across experiments.

The scoring pipeline imports labels.json. The video indexer has no label input. A freeze verifier hashes questions and answers as opaque files. It checks their bytes without passing contents to the predictor. The prompts are created in stage.py after the evidence bank is locked. Inference inputs contain one anonymous video ID, a method identifier for the runner, the selected sheet, the question and the allowed alphabet. The models receive only the sheet and prompt. The uploaded input archive excludes answer keys and simulator data.

## Offline replay

Use Python 3.10 or later with NumPy, OpenCV, CPU PyTorch and markdown-it-py, plus Node for the viewer test. Training versions are in training.json. The included files are already scored. Use a working copy to regenerate derived files. Preserve exact bytes and line endings for hash checks.

```
python verify.py
python diagnostics.py
python independent.py
python lookup_test.py
python stride.py
python finish.py
python subgroups.py
python tables.py
python report_html.py
node verify_viewer.js
python bundle.py
```

- verify.py checks the weighted dynamic program against exhaustive solutions, renamed inputs, sheet replay, memory retrieval, edits and restoration.
- diagnostics.py generates objective losses, source links, frame overlap and omission results from bank.json. independent.py uses oracle centers for diagnostic probes only. lookup_test.py and stride.py recompute pixel-derived diagnostics with the original weights.
- finish.py checks hashes, verifies that each checkpoint answered all 96 requests, compares prompt and sheet fields, and produces scores, stability, leave-one-family-out tables, clip-level responses and viewer data. The primary letter parser is in policy.py. audit.py applies an alternative that also recognizes explicit options.
- tables.py creates the results tables. report_html.py formats the Markdown including the written interpretation of this run. verify_viewer.js exercises the JavaScript against a minimal document mock and checks paths. bundle.py rebuilds and verifies the portable archive.

For the fastest offline scoring replay with the supplied diagnostics, run only finish.py. No model calls are made by the verification or replay commands.

## Use the frozen harness on another clip

```
python harness.py test/shutter0.mp4 --out demo_index
python memory.py test/shutter0.mp4 demo
python memory.py test/shutter0.mp4 demo --find 32
python memory.py test/shutter0.mp4 demo --window 8 48 --k 6
python memory.py test/shutter0.mp4 demo --edit 3 30 --box 0.15 0.1 0.88 0.85
python memory.py test/shutter0.mp4 demo --restore 0
```

The harness command writes a JSON time index with all four conditions and an NPZ containing tracked points, validity flags, candidate frame numbers and estimated links. It expects a readable constant-frame-rate video of at least 14 frames. Use a budget between 2 and the smaller of 120 and the clip length. The memory wrapper records a JPEG and a journal entry for each version. Slots and frames are zero-based. Boxes are left, top, right and bottom as normalized fractions. The index can be reopened with the same source and weights. Start with another directory for a different mode or budget.

Interactive visual search uses a spatial grid of local embeddings from the nearest indexed query frame. Interval search resamples the requested region and optimizes locally. Very short intervals use uniform fallback. These are extra tools. The QA runs used only the single automatic summary per method. The quantitative memory probe tests the learned utility head separately.

## Train and run a new study

Use an empty output location or a copy without prior results. Do not reuse old response logs after changing anything. All scripts assume the current directory is the study directory.

1. With MuJoCo 3.3.7 installed, run simulate.py for the original three training scenarios and worlds.py for the remaining three plus spring and shutter tests. Use render.py with Mitsuba 3.10.0, CUDA, OptiX and FFmpeg to create videos from poses. It skips existing MP4s. Run recolor.py only for the supplementary intervention. Pre-rendered clips and recorded positions are included, so rendering is optional.
2. With OpenCV, NumPy and PyTorch, run traces.py and then learner.py. The first uses only training MP4s and writes scratch arrays. The second starts from random weights, saves the initial and trained checkpoints, and writes training.json. Hardware and numerical libraries may affect reproducibility. For the original predictions use the supplied weights.
3. In the new experiment directory, prepare the evaluation panel before creating freeze.json. Then run `python prepare.py --freeze` once, `python prepare.py` and `python stage.py`. The first command refuses to overwrite a lock. Keep original study directories unchanged. The upload parts and their checksums go to ../../work/continuity.
4. **New inference uses paid credits.** With provider credentials in the current environment, run `python policy.py gpt` or replace the tag with astra, claude, sonnet, gemini or neon. The scripts use requests and the variables OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY. Each tag requests 96 responses when started from an empty log.
5. The open models used one Colab L4 with CUDA, PyTorch, Transformers, huggingface_hub, safetensors, accelerate, Pillow and requests. Upload launch.py, boot.py, parts.json and the numbered binaries to a fresh /content directory. Execute launch.py to verify and start the detached worker. It downloads pinned model weights, installs missing num2words and uses bitsandbytes on the L4. The exact model revisions and runner choices are in prepare_gguf.py and open_vl.py. Copy /content/sync.zip to ../../work/continuity/sync.zip and run sync.py repeatedly until the recorded exit code is zero. Verify every response count before releasing the GPU.
6. Repeat the offline replay commands. Raw provider and checkpoint responses are in runs. The distributed files exclude credentials, runtime session state and the large third-party vision-language weights.

## Key exports

[Per-answer results](trials.csv) · [Errors](failures.csv) · [All paired changes](paired.csv) · [Per-video results](clips.csv) · [Model response metadata](usage.csv) · [Exclusion analysis](excluded.csv) · [Temporal spacing](stride_summary.csv) · [Reappearance](reappearance.csv) · [Matched colors](matched_reappearance.csv) · [Physical motion](motion_summary.csv) · [Recall benefit](lookup_summary.csv)


