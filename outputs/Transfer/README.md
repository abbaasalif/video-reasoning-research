# Reproduce the transfer study

[Results](Findings.md) · [Interactive evidence · local archive](../../evidence/LOCAL.md) · [Method and tables](Tables.md) · [Protocol before indexing](protocol.md)

Open Study.html locally after extracting the archive. No server, API key or model download is required to inspect it. The viewer lets you pause a video, jump to a stored time and compare every contact sheet with the recorded answers. Simulation examples have diagnostics only.

## Use the memory on a new video

Run these in this directory with Python, NumPy and OpenCV. The first command writes the three sets of timestamps. The other commands create and revise visual evidence. All frames and slots use zero-based indices. The example clip is one of the excluded scenarios.

```
python indexer.py test/rotor0.mp4 --k 12 --out example.json
python memory.py test/rotor0.mp4 demo --mode learned
python memory.py test/rotor0.mp4 demo --mode learned --find 30
python memory.py test/rotor0.mp4 demo --mode learned --window 10 55 --k 6
python memory.py test/rotor0.mp4 demo --mode learned --edit 4 30 --box 0.2 0.1 0.9 0.8
python memory.py test/rotor0.mp4 demo --mode learned --restore 0
```

Every edit adds a JPEG and a record in journal.jsonl. Boxes are left, top, right and bottom as fractions of the frame. An edit keeps its slot, so revised sheets can be out of time order. Use the printed frame numbers. A directory is tied to its source hash, policy and weights. Use a different directory for a fresh budget. The default CLI mode is raw, chosen for its higher observed QA score. The learned alternative remains selectable. The frozen comparison used unedited sheets only. The search, window and edit commands are separate reusable operations.

This is an offline, constant-frame-rate prototype. It decodes the full clip into RAM at 192 × 128. The optimizer uses at most 120 evenly spaced candidates for the tested budget. Very short events can be missed. At 12 frames the first and last are always included. The index expects at least two frames and k of at least two. Full-frame search returns temporally separated visual matches using the query frame as an example. Similarity alone gives no guarantee of persistent identity. The encoder estimates a distance between two images and has no internal language representation.

## Offline verification

Run commands in an extracted copy. The scripts write local derived files. Use Python 3.10 or later with NumPy and OpenCV. The original training process used PyTorch 2.6.0 CPU, NumPy 2.0.1 and OpenCV 4.13.0. File hashes require the exact supplied bytes including line endings.

```
python verify.py
python quality.py
python state_probe.py
python score.py
python stability.py
python tables.py
python report_html.py
node verify_viewer.js
```

The first script checks the dynamic program against exhaustive solutions on small inputs, file renaming, media replay, search, edits, restore, invalid frames and mismatched sources. The quality step re-decodes all videos, including long portrait clips. Scoring checks the original requests against the log fields, hashes and answer keys. The viewer test exercises the JavaScript with a minimal mock DOM. Rendering reports needs markdown-it-py and the viewer test needs Node. The CSVs bundled with the study are already computed.

## Rebuild a separate experiment

1. For new simulations, run `simulate.py` with MuJoCo 3.3.7 and NumPy. These five scene types use rigid bodies, gravity, contact dynamics and hinge or free joints at 1 ms steps. The two test families were chosen before training. Each scene has 80 recorded samples 40 ms apart. Geometry poses are saved in scenes. The renderer uses Mitsuba 3.10.0 with CUDA, OptiX denoising, a perspective camera, textured surfaces, rough plastics, area lighting and 8 samples per pixel. Run `render.py` with FFmpeg on PATH in a new output directory containing the scripts and scenes. It skips existing MP4s. Some objects leave the field of view and the simulations do not approximate the variety of real cameras or people.
2. For a new fit, use a separate working copy. `python train.py` reads only train/*.mp4 and hashes the code and protocol. It writes encoder.npz and freeze.json. The training seed is 140531. There is no model selection on QA. The checkpoint is the final epoch. The supplied checkpoint is the reference because replay can vary across hardware or software.
3. Run `python prepare.py` to create bank.json, cache and index-lock.json. This step accepts the videos with no labels. `python stage.py` attaches questions after the bank is locked and creates inference.json, requests.json and upload parts in ../../work/transfer. Ground truths are excluded from that archive. Keep source files separate from new runs. The API scripts resume by ID and method, so always start with an empty runs directory when changing any evidence or settings.
4. **New inference consumes credits.** With the provider keys in the process environment, run `python policy.py gpt` or substitute astra, claude, sonnet, gemini or neon. The variables are OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY. The inference clients use requests. The open run used a Colab NVIDIA L4. Copy boot.py, launch.py, parts.json and the part files into an empty /content directory, then run launch.py there. The runner requires the Colab CUDA stack, Torch, Transformers, huggingface_hub, accelerate, safetensors, Pillow and requests. It installs missing num2words and uses bitsandbytes on the L4. It downloads the weights pinned in open_vl.py and prepare_gguf.py. Retrieve /content/sync.zip to ../../work/transfer/sync.zip and run sync.py for the open logs. Confirm 72 records per checkpoint before scoring. Raw logs are included for offline use.
5. `race_diagnostic.csv` is a separate historical check. Regeneration with race_check.py needs the original sibling SelfSupervised workspace and is optional. It is never read by training, indexing or scoring the main experiment.

## Data and credit

The six QA families are the existing 24-video panel from [VSTAT by Sihyun Yu et al.](https://huggingface.co/datasets/nyu-visionx/vstat), included under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [per-video credit, original URLs and hashes](sources.csv). We renamed files and sampled, scaled, tiled and captioned frames. The training set and the two held-out simulation sets were generated for this project. The labels and source names reside in separate files from the model evidence. No model weights from the hosted or open vision-language models are packaged.


For the historical comparison, reference.py imported the original General runs after indexing and checked all 24 baseline image hashes. The included historical.csv is sufficient for offline analysis. Run stability.py after score.py to regenerate stability.csv and clips.csv. Run bundle.py to rebuild the portable archive after all reports have been rendered.

