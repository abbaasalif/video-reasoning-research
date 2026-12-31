# Inquiry study files

[Study viewer · local archive](../../evidence/LOCAL.md) · [Findings](Findings.md) · [Tables](Tables.md) · [Methods](Methods.md) · [Protocol](protocol.md)

Extract the archive before opening Study.html. Select any condition, reader and question. The failure filters compare interactive SSL with uniform. The paired-question button changes the question on the same recording. Timestamps seek in the local video. Browser seeking can round to a nearby frame. The individual JPEG sheets are the original inputs. The viewer sends no requests to answer models.

## Recompute results offline

Work inside a copy of Inquiry. Preserve line endings for verification. Use Python 3.10, NumPy 2.0.1 and markdown-it-py 4. Node is used for the viewer checks. The saved responses need no credentials, accelerator or neural weights.

```
python verify.py --manifest
python score.py
python behavior.py
python tables.py
python report_html.py
node verify_viewer.js
```

The verification code reconstructs every prompt and every route from prior decisions, checks file digests and the distinct source frames, and checks the locked inputs. The viewer test exercises all combinations through a mock DOM. It cannot guarantee codec playback or layout on every device. Findings.md is the narrative for this run. Tables and the viewer use the ten models with complete responses. The coverage files and original JSONL logs include both Gemini endpoints.

## Resuming the unfinished endpoints

The Gemini project reported depleted prepaid credits. Once credits are available, use a copy of this folder with the saved runs intact. The following commands issue paid requests only for missing entries and retain the original prompts and decoding settings. No further GPU work is required.

```
python resume.py gemini
python resume.py neon
python score.py
python behavior.py
python tables.py
node verify_viewer.js
```

Review the new results and update the narrative before regenerating HTML and creating a new archive. The old manifest describes the original snapshot. The original complete-model estimates should remain separately identifiable.

|Files|Contents|
|---|---|
|[accuracy.csv](accuracy.csv), [contrasts.csv](contrasts.csv), [routing.csv](routing.csv)|Totals, paired intervals and action diagnostics|
|[items.csv](items.csv), [trials.csv](trials.csv), [diagnostics.csv](diagnostics.csv)|Question-level totals, every answer with frame order and timings, paired outcomes|
|[all_decisions.csv](all_decisions.csv), [decisions.csv](decisions.csv), [models.csv](models.csv), runs/|All request stages with short output previews, versions and complete JSONL responses|
|[sources.csv](sources.csv), videos/, records/, cache/|Original source IDs, recordings, indexed tracks, frame choices, crop coordinates, predicted utilities and exact media|
|[questions.json](questions.json), [keys.json](keys.json), [boundary.json](boundary.json), [overlap.json](overlap.json)|Question text, official annotations, exclusions and separate near-copy check|
|[training.json](training.json), train/, selector.npz, matcher.npz|Learning history, simulation inputs and both fitted components|
|[inference.json](inference.json), [hardware.json](hardware.json), [manifest.json](manifest.json)|Pre-inference freeze, GPU information and distribution digests|
|[coverage.csv](coverage.csv), [all_outcomes.csv](all_outcomes.csv), [bounds.json](bounds.json)|Every attempted model, missing calls and the range of possible scores for the planned panel|
|[usage.csv](usage.csv), [behavior.csv](behavior.csv), [intervals.csv](intervals.csv)|Token counts as logged, frequent actions and longest gaps in sampled time|
|[transfer.csv](transfer.csv), [transfer.json](transfer.json)|Post hoc coverage diagnostic on full frames using the cached DINOv3 index|

## Try the same reader on a new recording

To reuse an existing menu, run the following and open the listed sheets for each response.

```
python inquire.py . "What changes during the recording?" --clip v00
```

For a new recording, install CPU torch 2.6, torchvision 0.21, timm 1.0.24, SciPy 1.15.3, OpenCV 4.13, NumPy, requests, Pillow, safetensors and huggingface_hub. Use an isolated parent tree. The download writes to ../../work/pulse relative to Inquiry. Set OPENBLAS_NUM_THREADS=1 to reduce oversubscription. The new folder must be unused. The reader requires at least 148 decodable source frames and positive frame rate.

```
python weights.py
python inquire.py review "What changes during the recording?" --video example.mp4
```

Use inquire.prepare(video, folder) once, then inquire.ask(folder, stem, reader) with a callable reader(prompt, image_paths, allowed_letters) returning text. Each invocation takes one, two and three JPEG sheets on successive turns. Supply options as three strings for benchmark-style choices. The terminal uses free text by default. The reported accuracy applies only to the locked multiple-choice study.

## Rebuild components in a separate tree

After downloading weights, run pretrain.py for simulated features and learn.py to fit the selector. The inherited tracker is already provided. If reproducing it, run train.py between pretrain.py and learn.py. The legacy training script writes training.json, so preserve that file separately as matcher-training.json before running learn.py. A rerun may change numerical results and serialized hashes. Each script reads from the study directory. The original source files were built on Windows. Run transfer.py after rebuilding the memory and menu to repeat the real-video coverage diagnostic.

For a new run, keep the code, simulation inputs, source clips, questions, labels, keys, boundary, protocol and trained weights. Start with empty records, cache, runs and a fresh ../../work/inquiry scratch directory. Leave out the earlier inference.json and outputs. Run memory.py, bank.py and stage.py in order. stage.py tests the menu and creates the inference lock. Reconstructing the initial sampling process from scratch additionally needs the original neighboring studies and annotation downloads via source_check.py and fetch.py. The included recordings and question files avoid that dependency. The separate overlap check also requires those previous recordings.

New inference uses credits. Hosted runs use OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY from the environment. Start all six with python start.py or a single endpoint with python start.py astra. Missing requests resume by question and stage. Each endpoint produces 640 logged responses. Keep earlier results in another directory.

Open runs require a fresh compatible Colab GPU with CUDA torch, Transformers, accelerate, huggingface_hub, requests, Pillow, safetensors and enough storage. The runner installs additional decoding dependencies where needed. Upload boot.py and the numbered parts and parts.json from ../../work/inquiry to /content, then execute launch.py once. This validates hashes and starts the process. Download /content/sync.zip into ../../work/inquiry periodically and run sync.py. Verify six open logs with 640 responses each and a successful return code. Release the GPU after verifying. The inference archive excludes raw videos, answer keys, source annotations and credentials.

## Credits

Video material and annotations come from [Perception Test by Pătrăucean et al., Google DeepMind](https://github.com/google-deepmind/perception_test), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Video files have local names. Questions are selected and choices lettered in original order. Sheets are sampled, resized, timestamped and sometimes cropped. Attribution by recording is in [sources.csv](sources.csv). DINOv3 is used under the included [license](DINOv3-LICENSE.md). External foundation model weights, runtime credentials and temporary feature arrays are excluded. Model revisions are recorded in the scripts and response logs.

