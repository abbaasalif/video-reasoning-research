# Branch study files

[Findings](Findings.md) · [Model results](Tables.md) · [Distribution shift](Transfer.md) · [Design](design.md) · [Methods](Methods.md) · [Examples](Examples.md)

Extract the whole archive and open [Study.html · local archive](../../evidence/LOCAL.md) locally. Choose a model and a question, then select a method or an answer in the matrix. The JPEG sheets are the inputs sent to the model. Playback seeks can round timestamps. The video is for inspection. Readers received silent image sequences.

## Reproduce the scores offline

Use a copy of this folder with the original file bytes and line endings. Python 3.10 and NumPy 2.0.1 suffice for the main analysis. Install markdown-it-py for HTML and Node for the viewer test. No keys, weights or GPU are needed.

```
python verify.py
python score.py
python diagnose.py
python tables.py
python consensus.py
python planning.py
python transfer_report.py
python examples_report.py
python effects.py
python report_html.py
node verify_viewer.js
```

The first check validates [the file manifest](manifest.json). Scoring replays the two phases, reconstructs prompts and image hashes, verifies the [input freeze](inference.json) and frame counts, then applies the original parser. The diagnostic script recomputes all counts and paired wins and losses. The viewer test exercises the navigation, matrix, sheet references and filters in a simulated document. Findings, examples and interpretation are written for this run. CSVs, the tables and the viewer dataset regenerate from the logs.

## Reproduce the training

Use another copy. The four small training heads need CPU PyTorch 2.6 and NumPy. The archived features are enough to train them. The shift diagnostics additionally use OpenCV. Keep the original weights with the original scores. A refit may differ with software, threads and CPU type.

```
python learn.py
python shift.py
python position.py
python robustness.py
```

- The [training log](training.json) lists per-world results, seed, losses, and training file hashes. The first 48 physical pairs enter the fit. The next 16 are evaluated. The other two training sources have 48 groups each.
- The pairs folder contains the two RGB histories per physical scene. To regenerate them use simulate.py in an empty copy with MuJoCo 3.3.7 and working off-screen rendering. The original rendering used Linux and Mesa.
- Features p, s, r and t correspond to new paired simulations, older rendered simulations, older recordings and held-out recordings. Each NPZ includes the source hash. The t files are only used for post-fit diagnostics. Recreating earlier features from scratch needs the prior Pulse, Resolve and Inquiry caches referenced by embed.py. The released compact tensors avoid that dependency. Older real MP4s and external model weights are excluded.
- [Shift summaries](shift.json), [per-video descriptors](domains.csv), [edited-history tests](edit_transfer.csv), [timing controls](positions.csv) and [proxy intervals](proxy_effects.csv) support the transfer analysis.

## Use a new recording

Use a project layout with this folder under outputs and a separate work directory two levels above it. Install PyTorch 2.6, torchvision 0.21, timm 1.0.24, OpenCV, requests, Pillow, safetensors and huggingface_hub. The DINOv3 checkpoint belongs in ../../work/pulse/model.safetensors. The optional weights.py downloader also fetches the earlier SSD weights. This experiment only uses DINOv3. Use a new destination and a decodable recording with at least 128 frames and positive frame rate.

```
python weights.py
python ask.py new_memory example.mp4
```

Call ask.ask(folder, stem, options, reader, method) with a question, three choices and a function reader(prompt, image_paths, legal_characters) returning text. Use simulation for the learned ranking or guided for a reader request followed by a fresh answer. Other options include initial, uniform, novelty, shuffle, real and legacy. No external service is invoked by ask.py itself. The output contains the actual frames, images, prompt and response. test_ask.py checks all 15 routes that need no reviewer on the first recording, plus 72 simulated callback cases.

## Repeat inference in an isolated copy

1. Keep requests.json, cache, code, records and the original freeze. Use empty runs and events directories. Create ../../work/branch. The complete input menu can be replayed without re-encoding videos. To reconstruct the menu instead, run indexer.py and bank.py with the saved review files and a new empty records folder. Then run stage.py without an existing inference.json. Recreating the original sample and overlap checks requires the earlier studies and Perception Test metadata.
2. For billable hosted requests, set OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY privately. Run start.py with the desired tags from [inventory](inventory.csv). Each complete model uses 1,056 successful responses. The reviewer calls were separate and are archived under review.
3. For Colab, stage.py writes parts and parts.json under ../../work/branch. Upload them with boot.py into /content on a supported GPU. Run launch.py once. Download sync.zip to ../../work/branch periodically and run sync.py. Use CUDA PyTorch, Transformers, accelerate, bitsandbytes, huggingface_hub, requests, Pillow and safetensors. The open-model logs include revisions and generation settings. Check all six counts and the exit status before releasing the runtime.

## Inspect the evidence

[Source recordings](sources.csv) · [Questions and review spans](questions.csv) · [Calls](calls.csv) · [Scored trials](trials.csv) · [Reader plans](plans.csv) · [All per-question answers](examples.csv) · [GPU details](hardware.json)

The runs directory holds response logs. For each call, content hashes point to the exact cache files. Records contain the frame indices, all permitted routes and per-frame scores. The inference archive sent to Colab contained the question menu, action text, images and inference code. It omitted answer keys. The study archive includes the keys for local verification.

[Perception Test by Pătrăucean and colleagues, Google DeepMind](https://github.com/google-deepmind/perception_test) supplies original clips and annotations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Recordings have local names. Original answers were lettered in order. Sampled images were resized and given times and frame numbers. The [source table](sources.csv) connects each local name with its original ID. See the included [DINOv3 license](DINOv3-LICENSE.md).
