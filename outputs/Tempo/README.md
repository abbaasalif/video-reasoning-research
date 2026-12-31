# Tempo study files

[Findings](Findings.md) · [View exact inputs · local archive](../../evidence/LOCAL.md) · [All results](Tables.md) · [Training](Methods.md) · [Reconstruction](Transfer.md) · [Fine-tuning](Tuning.md)

Extract the entire folder and open Study.html. Select a reader, a question and a method. The viewer pairs the temporal adapter with the frozen physics selector. Selecting guided adapter shows the guided physics comparison. Amber timestamps mark additional images beyond the common eight anchors. Select a time to seek in the original video. Browser playback can round seeks. The JPEG sheets are the actual requests.

## Reproduce the scored comparison offline

Use a copy with the original file contents and line endings. The scoring workflow uses Python 3.10 and NumPy 2.0.1. HTML rendering uses markdown-it-py. The simulated viewer test uses Node. Saved response logs require no GPU, inference APIs or provider keys.

```
python verify.py
python score.py
python tables.py
python audit.py
python transfer.py
python effects.py
python diagnostics.py
python illustrate.py
python report_html.py
node verify_viewer.js
```

verify.py checks file hashes against [manifest.json](manifest.json). score.py verifies [the inference freeze](inference.json), rebuilds every prompt and image sequence and runs the stratified bootstrap. tables.py independently checks paired counts from the exported CSV. audit.py compares frame overlap and identifies consistent errors. The viewer test exercises all questions, model selections, methods, filters, exact image references and navigation in a simulated document. The interpretation and illustrated examples are written for these runs.

## Reproduce training

Run in a separate copy. The trained weights are [adapter.pt · local archive](../../evidence/LOCAL.md) and [permuted.pt · local archive](../../evidence/LOCAL.md). The prior selector is [head_simulation.npz · local archive](../../evidence/LOCAL.md). The features folder contains the 208 group tensors used for fitting and validation. The audit folder contains compact tensors from the new recordings, used only for the reconstruction test. The training script reads only features. The files contain no answer labels.

With CPU PyTorch 2.6 and NumPy, run evaluation.py to check the saved models. To refit, start with fit.py, temporal.py, history.py, head_simulation.npz and features in a clean folder without training.json. Run python fit.py. Keep the original training files and frozen results intact. For evaluation of the refit, copy evaluation.py, audit, score.py, stage.py, policy.py and trial.py to that folder. Numerical differences across software versions or CPUs can change weight hashes.

## Apply the frozen adapter to a new recording

The standalone application needs PyTorch, torchvision, timm 1.0.24, OpenCV, requests, Pillow and safetensors. Use a folder under outputs alongside a writable work folder two levels above this directory. The encoder uses the pinned DINOv3 weights in ../../work/pulse. The optional downloader weights.py also downloads an older SSD checkpoint that is unused here.

```
python weights.py
python ask.py fresh_memory example.mp4
python test_ask.py
```

The first application command expects a new folder and a video with at least 128 decodable frames and a valid frame rate. It creates a copy of the input video and an index. Use ask.ask(folder, question, choices, reader, method) with three choices and a reader callback that accepts a prompt, image paths and the allowed response characters. Return text from the callback. The default method is adapter. The methods guided and adaptguide additionally ask for a segment. See test_ask.py for local examples using simulated callbacks. The preparation routine changes the working directory temporarily and should run in its own process. It sends no data to a service.

## Repeat inference separately

1. Keep the saved requests.json and cache folder to replay exact inputs. For a fresh run use a copy with empty runs and events folders. Create ../../work/tempo for scratch files. For a full input rebuild with original source videos, use indexer.py and bank.py with fresh records and cache folders, then stage.py without a pre-existing inference.json. The original sampling, overlap and interval scripts require previous studies and the original Perception Test metadata in ../../work/chronicle.
2. The hosted runner uses environment variables OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY. Running start.py submits billable requests for the chosen tags or all six hosted models by default. One completed model uses 1,024 successful calls. It reuses existing responses for the same study. Never mix logs from different input freezes.
3. For Colab, upload the numbered parts produced by stage.py, parts.json and boot.py to /content. Run launch.py once. The open inference path uses CUDA PyTorch, Transformers, bitsandbytes for Muse on the L4, and llama.cpp for Qwen4. Collect sync.zip in ../../work/tempo and run sync.py to checkpoint output. Confirm the final return code and all counts before releasing the GPU. The inference package contains code, image sheets and questions. It excludes answer keys, training labels and interval annotations.

## Data and attribution

[Perception Test](https://github.com/google-deepmind/perception_test) by Pătrăucean and colleagues at Google DeepMind supplies the original recordings, questions and annotations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The local names differ from original video IDs. We selected questions, lettered the existing choices and created resized, timestamped images. [Source mapping](sources.csv) · [DINOv3 license](DINOv3-LICENSE.md)

[Model inventory](inventory.csv) · [Calls](calls.csv) · [Scored answers](trials.csv) · [All methods by model and question](examples.csv) · [Segment requests](plans.csv) · [Per-clip outcomes](recordings.csv) · [Paired comparisons](paired.csv) · [Hardware](hardware.json)

The runs directory contains raw replies and input hashes. The records directory contains timestamps and each possible frame selection. The archive excludes credentials, original model downloads and dense encoder grids.
