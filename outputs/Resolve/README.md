# Resolve study files

[Findings](Findings.md) · [Interactive viewer · local archive](../../evidence/LOCAL.md) · [Results](Tables.md) · [Methods](Methods.md) · [Protocol](protocol.md)

Extract the complete archive, then open Study.html in a browser. Select a model, question and method. The filters highlight repairs, regressions and evidence changes. Select a time to seek in the original recording. Decoding can round a seek. The JPEG sheets show the exact pixels provided to the reader. The viewer and report work offline.

## Reproduce the scored comparison

Work in a copy of this directory, preserving file contents and line endings. The saved responses require no keys, accelerator or external model downloads. The analysis uses Python 3.10, NumPy 2.0.1, OpenCV, requests and markdown-it-py. The viewer smoke test uses Node.

```
python verify.py
python checks.py
python analysis_run.py
python audit_results.py
python opportunity.py
python tables.py
python report_html.py
node verify_viewer.js
```

Verification checks archived file hashes. The analysis rebuilds every prompt and sheet sequence from the logged decisions. It verifies the input freeze and partner replay before computing the bootstrap. Viewer tests check the selected question, answer matrix, playback link, images, navigation and filters in a simulated DOM. Findings.md is a written interpretation of this run. Tables.md and data.js regenerate from the logs.

## Resume missing hosted runs

Both Gemini readers, both Claude readers and all six open models are complete. The updated package includes the 506 resumed Neon requests. The audit checks the [original log hashes](neon_resume.json) against the first 326 Neon responses and the other nine complete logs. Only the two GPT readers remain unavailable.

To run them in a separate copy once billing allows, set OPENAI_API_KEY in the environment. The following commands submit billable requests only for missing GPT decisions and refresh the comparison.

```
python start.py gpt astra
python analysis_run.py
python audit_results.py
python opportunity.py
python tables.py
python report_html.py
node verify_viewer.js
```

The script writes progress logs in ../../work/resolve. Create that directory first after extraction. The original study stays valid only with its original manifest. Recompute tables in a separate copy and update the written interpretation and effects figure before redistributing. The original study includes one archived interpretation in findings.py, with assertions specific to its outcomes. For the exploratory real-video timing check use transfer.py after rebuilding the dense index in memory.py.

## Ask about a different recording

Run from the Resolve directory. For a new recording install CPU PyTorch 2.6, torchvision 0.21, timm 1.0.24, SciPy 1.15.3, OpenCV 4.13, NumPy, requests, Pillow, safetensors and huggingface_hub. Use an isolated parent tree. Downloaded encoder and proposal weights go to ../../work/pulse. The recording must have at least 148 decodable frames and positive frame rate. Use a fresh output folder.

```
python weights.py
python resolve.py new_recording "What changed between the two views?" --video example.mp4
```

Use resolve.ask(folder, stem, reader) with a function reader(prompt, image_paths, allowed_letters) that returns response text. The interactive methods use one, two and three sheets in successive calls. Pass options as three strings for multiple choice. The terminal supports open questions but the measured results apply only to the original multiple-choice task.

## Rebuild training and inference in a separate tree

1. Keep the supplied 48 simulation inputs. Run weights.py, then pretrain.py to compute features. Use the saved association metric or regenerate it with train.py. The latter writes training.json, so save its output as matcher-training.json before proceeding. Run learn.py for the original coverage score and fit_gain.py for the new uncertainty score. The latter stores the fit and held-out checks in [gain_training.json](gain_training.json). Slight numerical or serialization differences can change hashes.
2. Keep the source MP4s, questions, labels, keys, protocol, boundary and training files. Start with empty records, cache, runs and a new ../../work/resolve directory. Leave out the old inference.json. Run memory.py, bank.py and stage.py in order. The last script audits every route, freezes the input hashes and exports an archive of questions, code and JPEGs without keys or reviews. Repeating the original eligibility and overlap checks requires the earlier studies and the original Perception Test metadata. The archived files include the chosen sample, exclusions and match distances.
3. Each hosted reader uses 832 calls. Use start.py to run them with valid credentials. The separate annotation pass uses review.py. Published action intervals are copied into intervals.json. To extract them again, use intervals.py with the original valid_annotations.zip in ../../work/chronicle.
4. For open models use a compatible Colab GPU with CUDA PyTorch, Transformers, accelerate, huggingface_hub, requests, Pillow and safetensors. Upload boot.py, the numbered parts and parts.json from ../../work/resolve into /content. Execute launch.py once. Collect /content/sync.zip into ../../work/resolve and run sync.py until the process exits. Confirm 832 logged responses per open model, then disconnect the runtime. Model revisions and decoding details are saved in each response.

## Evidence and attribution

- [Model completion](inventory.csv), [answer records](trials.csv), [all calls](decisions.csv), [individual questions](items.csv), [paired comparisons](contrasts.csv) and [coverage](evidence.csv) expose the denominators.
- runs contains unedited response text and input hashes. records contains the visual memory, tracks and all routes. cache contains each unique JPEG. review contains the separate annotation sheets and replies. The data package excludes credentials, external model weights and temporary dense feature arrays.
- [Perception Test by Pătrăucean et al., Google DeepMind](https://github.com/google-deepmind/perception_test) provides the videos and original annotations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The videos have local names. The original choices are lettered in order. Images were sampled, labelled, resized and sometimes cropped. See [source IDs and credits](sources.csv). DINOv3 is used under the included [license](DINOv3-LICENSE.md).
