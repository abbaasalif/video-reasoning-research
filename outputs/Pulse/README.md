# Pulse study files

[Interactive viewer · local archive](../../evidence/LOCAL.md) · [Findings](Findings.md) · [Results](Tables.md) · [Methods](Methods.md) · [Locked protocol](protocol.md)

Extract the archive before opening Study.html. The viewer is fully local. Select any clip to compare six input sheets and twelve sets of answers. Click a timeline mark to seek. The Burst row shows the six global anchors and the two short sequences. Replay a burst, an annotated action, the longest omitted interval or a proposed identity return. Overlays always show DINO tracker hypotheses at the closest indexed candidate. They are never sent to the answer models. Browser seeking may round to nearby frames. The saved sheets are the authoritative inputs.

## Results without inference

Use a working copy. Run commands from inside Pulse with Python 3.10, NumPy 2.0.1, OpenCV 4.13 and markdown-it-py 4.0. Node runs the viewer smoke test. The original files were created on Windows. Keep line endings unchanged for hash verification.

```
python verify.py --manifest
python actions.py
python finish.py
python contrasts.py
python sensitivity.py
python tables.py
python report_html.py
node verify_viewer.js
```

These commands read saved responses, object metrics and official annotation subsets. They require no provider keys or external checkpoints. The first command checks file digests, label balance, sheet hashes, journal consistency and retrieval. The smoke test exercises controls against a mock DOM. It cannot verify playback in every browser. Findings.md is a written interpretation of this run. The renderer converts this file and the generated tables to HTML.

## Regenerate features, train or process a new clip

Additional dependencies include CPU PyTorch 2.6.0, torchvision 0.21.0, timm 1.0.24, SciPy 1.15.3, requests, Pillow, safetensors 0.5.3 and huggingface_hub 0.33.4. The model download uses ../../work/pulse relative to the study. Use an isolated parent tree. For local CPU work set OPENBLAS_NUM_THREADS=1 to avoid thread oversubscription.

```
python weights.py
python probe.py
python evaluate_tracking.py
python object_audit.py
python verify.py --replay
python pulse.py example.mp4 --out inspection
python recall.py example.mp4 inspection/records/example.json --at 6 --xy 0.45 0.5 --out review
```

weights.py downloads the frozen public backbone and detector from pinned sources. encoder.py checks SHA-256. The probe runs a stationary timing test. evaluate_tracking.py uses the downloaded DINOv3 checkpoint and official reference boxes. It caches diagnostic outputs under ../../work/pulse, so use a fresh directory when changing the experiment. The replay test independently processes a renamed input and compares selected frame IDs and JPEG hashes. Numerical libraries or decoder changes can change hashes. To retrieve from an existing record, run `python recall.py videos/r00.mp4 records/r00.json --at 4 --out review`. Query locations are normalized fractions of the image. IDs are scoped to one recording. The retrieval tool returns full frames and crops with an audit record.

For retraining, work in a separate directory containing the scripts, training videos, labels.json, questions.json, boundary.json, protocol.md, annotations, intervals.json, videos, learned.pt and affinity.npz. Start without any new model, locks, logs or caches. The two older checkpoints implement the Chronicle baseline. The 48 training MP4s were originally simulated with MuJoCo 3.3.7 and rendered with Mitsuba 3.10.0. Re-rendering is unnecessary. The included association model can be reused without training.

```
python weights.py
python pretrain.py
python train.py
python cache_features.py
python run_index.py 1
```

The first training stage caches unlabeled augmented clips and DINOv3 features. The second extracts point supervision and fits the two metrics. cache_features.py creates the fixed feature cache and input hashes. run_index.py creates a fresh study lock, indexes the real panel and assembles the evidence and prompts. The launcher skips completed shard records only when the lock matches. For fresh videos outside this study use pulse.py directly. Record coordinates are center x, center y, width and height in a 192 × 128 coordinate system. The DINO and Motion frame lists are inside their mode objects. Chronicle uses the denser top-level frame and seconds lists.

The evaluation scripts use both learned metrics and fixed geometry. The post-hoc object size and displacement diagnostic is described in the [tracking tables](Tables.md). The three clip IDs in sensitivity.py are specific to this panel.

## Running the answer models again

New inference consumes credits. To repeat hosted runs, the launcher `python start.py` reads OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY from the environment. A single tag can be supplied, for example `python start.py astra`. Each fresh tag makes 288 trials. Existing entries are skipped. A fresh study needs clean result directories. The API endpoints and settings are in hosted.py.

For the open checkpoints, use a fresh Colab GPU with CUDA PyTorch, Transformers, accelerate, huggingface_hub, safetensors, requests, Pillow and sufficient disk. The worker uses bitsandbytes on the L4. Stage launch.py, boot.py, parts.json and all numbered part binaries from the staging directory in /content. Execute launch.py once. It checks part hashes before starting the worker. The staged archive contains inference scripts, prompts and sheets. It excludes the labels and annotations. Download /content/sync.zip to ../../work/pulse/sync.zip and run sync.py periodically. Check the worker return code and all six response counts. The logs record the actual hardware, model revisions and available usage information. Provider versions, decoding, hardware and quantization can influence new results.

Rebuild diagnostics and scoring as above. Use verify.py without --manifest in a fresh directory. Review all written findings and run bundle.py to produce a new archive. Third-party model weights, temporary features, runtime session information and credentials are excluded.

## Credits and data boundary

This study uses [Meta DINOv3 via timm](https://huggingface.co/timm/vit_small_patch16_dinov3.lvd1689m) under the [DINOv3 license](DINOv3-LICENSE.md) and [Torchvision SSDLite](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.detection.ssdlite320_mobilenet_v3_large.html). The real recordings, questions and annotation subsets are from [Perception Test by Pătrăucean et al., Google DeepMind](https://github.com/google-deepmind/perception_test), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We renamed original video files and extracted selected questions and annotations. The frame sheets are resized, time-labeled and tiled. Review overlays are derived independently.

[Sources](sources.csv) contains the archive URL, member path, source IDs, frame counts, hashes, changes and attribution. The original metadata acquisition scripts use ../../work/chronicle for shared public files. curate.py also reads the earlier Chronicle source list and sibling output files to create the historical exclusion list. The supplied labels and boundary are sufficient for reproducing the panel without reconstructing this history. boxes.py and actions.py --extract use [valid_annotations.zip](https://storage.googleapis.com/dm-perception-test/zip_data/valid_annotations.zip). The original all_valid.json SHA-256 is 05445b4a14a0d893017ffa2bf8ba530eb8874f27c6031ea45642818878a861e9.

## Data exports

| Contents | Files |
| --- | --- |
| Every answer and alternative outcomes | [Trials](trials.csv) · [All errors](failures.csv) · [Wrong Burst options](mistakes.csv) · [Usage](usage.csv) |
| Aggregate scores and uncertainty | [Scores](scores.csv) · [Paired comparisons](paired.csv) · [Component comparisons](contrasts.csv) · [Camera results](subgroups.csv) |
| Stability and exclusions | [Identical inputs](repeatability.csv) · [Choice counts](stability.csv) · [Leave-one-tag-out](excluded.csv) · [Sensitivity](sensitivity.csv) |
| Tracking | [Clip diagnostics](tracking.csv) · [Summary](tracking_summary.csv) · [Object size](object_recall.csv) · [Displacement](object_links.csv) · [Stationary probe](probe.csv) |
| Sampling | [Clip results](clips.csv) · [Timing](timing.csv) · [Burst intervals](bursts.csv) · [Action hits](actions.csv) · [Coverage](coverage.csv) |
| Training and inference | [Training record](training.json) · [Evidence bank](bank.json) · [Requests](requests.json) · [Hardware](hardware.json) |

