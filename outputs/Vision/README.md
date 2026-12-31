# Reproducing the visual fine-tune

[Read the findings](Findings.md) · [Inspect answers and frames · local archive](../../evidence/LOCAL.md) · [Read the design](design.md)

Extract the study archive and open Findings.html. The local pages require no server. In Study.html, switch between frame selectors, then filter for corrections, regressions or persistent failures. On the temporal adapter setting the viewer also shows what happens if only one of the two jointly trained layers is enabled.

## Files and interpretation

| File | Contents |
| --- | --- |
| visual.safetensors | The two updated linear maps including biases. All four tensors use their full Qwen module names. |
| hardware.json and steps.jsonl | Checkpoint revision, weight changes, software, time, training losses and gradients. |
| ssl.json and train.zip | Frame positions, split membership, checksums and actual training images. The archive includes its own copy of ssl.json. |
| matching.csv and proxy.csv | Held-out ranking scores, pixel comparison, loss, and paired video-level intervals. |
| validation.jsonl | Scores for each candidate on 216 validation exercises. The target is a zero-based position derived from time. |
| motion.csv and motion.jsonl | Direction tests on 64 new recordings at one- and two-tile strides. Stride 0 in the summary pools both. |
| comparisons.csv | Matched changes in video QA, including selector and component controls. Left is the original reader unless named otherwise. |
| items.csv and failures.csv | Published questions and separate action-pair questions, six reader and selector answers and two component controls. The failure list filters to tuned errors on the latest harness. |
| pairs.csv and event_audit.csv | Whether both directions were correct, response repetition and annotated interval coverage. |
| predictions.jsonl and rotations.jsonl | Prompts, exact image hashes, token counts, raw three-choice logits, original answers and reordered answers. |
| sensitivity.csv | Checks for a duplicated distractor, the repeated camera question, and the sequencing subset. |
| behavior.csv and rotated_answers.csv | Predictions with swapped footage, sensitivity to option order, and three-choice log probabilities. |
| components.jsonl and other_video.jsonl | Restoring each layer separately and replacing the real clip with a different video. |
| timelines.jsonl | Text-only diagnostic with annotated event start frames supplied. |
| records and cache | The exact selected frame numbers, time stamps and JPEG evidence for the readers. |
| testin.zip | Model inputs including the deliberate timeline control. The original answer key stays outside. |
| sources.csv, split.json and boundary.json | Public sources, development recordings, previously used IDs and video hash inventory. |
| manifest.json | SHA-256 of each study file in the archive except the manifest itself. |

## Rescore saved results

Use Python 3 with NumPy, Pillow and markdown-it-py. Run in the extracted Vision directory. The first command verifies the training inputs and gradients. The next nine regenerate the result tables and viewer. The last two render the written reports and check local links and viewer navigation.

```
python integrity.py
python score.py
python audit.py
python position.py
python motion.py
python proxy.py
python behavior.py
python sensitivity.py
python uncertainty.py
python viewer.py
python report_html.py
node verify.js
```

The raw MP4 files are omitted from the portable package. Video hashes are checked against records when only those records are present. The full local workspace additionally checks the actual MP4s.

## Reuse the trained weights

The model is [Qwen3-VL-2B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct/tree/89644892e4d85e24eaac8bacfd4f463576704203) in bfloat16. This file stores replacement parameters. Loading it into a different checkpoint, adding it as a delta or treating it as LoRA would be incorrect.

```python
from safetensors.torch import load_file
from transformers import AutoModelForImageTextToText
import torch

model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-2B-Instruct",
    revision="89644892e4d85e24eaac8bacfd4f463576704203",
    dtype=torch.bfloat16, device_map={"": "cuda:0"}, attn_implementation="sdpa"
).eval()
weights = load_file("visual.safetensors")
assert len(weights) == 4
params = dict(model.named_parameters())
with torch.no_grad():
    for name, weight in weights.items():
        assert name.startswith("model.visual.") and params[name].shape == weight.shape
        params[name].copy_(weight)
```

For the paired comparison, reader.py loads the original once and switches the two maps in place. The language weights are identical throughout. The merger sends visual features into the language model. Its final linear layer is the multimodal projection studied here. Earlier merger layers and the auxiliary deep visual connections are fixed.

## Repeat in Colab

Use a clean NVIDIA L4 runtime and the recorded versions of PyTorch and Transformers, plus accelerate, huggingface_hub, Pillow, safetensors and NumPy. Keep the extracted archive safe outside the working directory. Run warmup.py in Colab. Wait for the ready line in /content/weights.log.

1. To retrain, place reader.py and the contents of train.zip in an otherwise empty /content working directory. Run python reader.py. The training branch uses images and timing metadata and exits before the question-answering branch. Confirm that hardware.json, visual.safetensors and validation.jsonl have been written.
2. To skip training, copy reader.py, hardware.json and visual.safetensors to the clean working directory instead.
3. Extract testin.zip into that directory only after the training branch has finished. Run python reader.py again. It verifies the checkpoint hash and evaluates both models. The last test.zip contains the completed evaluation logs. Use the offline scoring commands with the matching study metadata. Small numerical differences can alter close choices across hardware and versions.

## Source preparation

The historical workspace is needed only to rebuild the source split or frame selections. The scripts sample.py, fetch.py, intervals.py and events.py use the public Perception Test validation material. The script prepare.py extracts only the earlier crops and timing data into a clean archive. The original language experiment's prompts and keys are discarded. Run index.py 0 and index.py 1 for even and odd video IDs with the local DINOv3 encoder. Stage the image sheets with stage.py once all 64 records exist. The archive includes all resulting inputs. The file adapter.pt is the frozen external selector. It is separate from the Qwen replacement weights.

Google DeepMind [Perception Test](https://github.com/google-deepmind/perception_test) provided videos, benchmark questions and event annotations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We sampled, resized and grouped frames, added time strips for QA, removed those strips for motion scoring and built additional questions from the annotations. DINOv3 is governed by its own license in the archive. Qwen use remains subject to its checkpoint license.

