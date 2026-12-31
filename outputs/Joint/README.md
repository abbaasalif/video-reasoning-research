# Reproducing the joint temporal experiment

[Findings](Findings.md) · [Inspect the frames · local archive](../../evidence/LOCAL.md) · [Study design](protocol.md)

Extract the ZIP archive before opening Findings.html. The viewer reads local image sheets. No server is needed. Use the “Joint regressed” and “Joint fixed” filters for matched changes. With the reversal filter the key and all three model predictions appear for both directions. Select any tile to inspect it. All frames shown are the actual evaluation inputs. The reader saw 16 images separately. The viewer arranges them into a grid for inspection.

## Files

| File | Purpose |
| --- | --- |
| joint.safetensors | Trained module including normalization statistics. Requires the pinned Qwen model. |
| joint.py | Architecture, training objective, corruption generator, inference and controls. |
| hardware.json and steps.jsonl | Checkpoint ID, device, software, gradient norms, training loss, seed and weight hash. |
| learn.json and validation.json | Development split, frame numbers, video hashes and masked validation diagnostics. |
| test.json and screen.json | Evaluation sources, frame numbers and live-action screening decisions. |
| keys.json and questions.json | Local answer keys and separate unlabeled inference inputs. Published indices refer to the zero-based row in all.json. |
| predictions.jsonl | Frame sheet hashes, prompts, raw next-token scores and all three predictions. |
| effects.json | Per-video checks of token changes, cross-frame dependence and sensitivity to temporal permutation. |
| answers.csv and failures.csv | Every presentation, plus all published errors made by the joint module in the footage subset. |
| contrasts.csv and summary.csv | Paired changes, exact two-sided tests, intervals and tie handling. Static denotes the repeated frame control. |
| pairs.csv | Forward and backward predictions on each diagnostic pair. |
| previous.json and audit.json | Prior file hashes and approximate comparison of development and test footage. |
| manifest.json | SHA-256 checksums for the rest of the package. |

## Rescore locally

Use Python with NumPy, Pillow and markdown-it-py, plus Node.js for the last check. From inside the Joint folder run the following commands.

```
python audit.py
python score.py
python details.py
python triples.py
python viewer.py
python report_html.py
node verify.js
```

The score script requires that every comparison uses the same ordered frame identifiers, input question and option set, and checks the saved predictions against the scores. The bootstrap samples whole clips 20,000 times. For the exact test, sum within-video differences after swapping the two method names independently for each clip. Count outcomes with absolute total at least the observed absolute total. The swap test assumes exchangeability under the null. A conditional difference over many paraphrases of one clip can have little independent evidence.

## Train or rerun on Colab

Use an L4, A100, H100 or G4 runtime. Install the PyTorch and Transformers versions recorded in hardware.json with Pillow, NumPy, safetensors, huggingface_hub and accelerate. Use a clean working directory. Run warmup.py in Colab and wait for the word “ready” in /content/weights.log. It downloads the [pinned Qwen3-VL-2B-Instruct checkpoint](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct/tree/89644892e4d85e24eaac8bacfd4f463576704203).

1. Put joint.py and the extracted contents of learn.zip in /content. Run `python joint.py` for the 600-step training job. The program uses the vision trunk with gradients disabled. It saves fit.zip. Keep a separate copy of the original study outputs before rerunning.
2. To skip training, put the saved joint.safetensors and hardware.json next to joint.py instead. The weights belong to the additional module and do not replace Qwen model tensors.
3. Extract exam.zip only after training. Run `python joint.py` again. With questions.json present it loads the trained module and performs the three matched runs. The output test.zip contains predictions.jsonl and effects.json. No answer key is required on the GPU.
4. Extract fit.zip and test.zip into a copy of this folder for scoring. Numerical differences across versions and GPUs may affect close answers. Runtime checks verify that the original logits are unchanged after removing the module on the first batch.

For a custom reader, load the Joint class from joint.py. The trained module expects pre-language-model merger outputs from exactly 16 images, each represented by a 4 × 6 grid of 2,048-dimensional tokens. The effect is applied once to the final merger output. The auxiliary swap head is used only for training.

```python
from joint import Joint
from safetensors.torch import load_file
import torch
state = load_file("joint.safetensors", device="cuda:0")
net = Joint(state["mu"], state["sigma"]).cuda()
net.load_state_dict(state)
net.eval()
with torch.no_grad():
    # x is the original Qwen merger output shaped [batch, 16, 24, 2048].
    new_tokens = net.adapt(x)
```

## Sources and limits

The two input ZIPs supply the exact sampled images for rerunning the study. Full-length MP4s and Qwen base weights are omitted. Rebuilding source selection with frames.py and benchmark.py requires the surrounding project workspace, the prior Perception Test split and original MP4s. fetch.py and meta.py retrieve the TempCompass zip and multiple-choice table and decode the table with DuckDB. screen.py records the manual review. inspect_sources.py regenerates the contact sheets for that review. No screened labels are used in training.

Training footage comes from Google DeepMind [Perception Test](https://github.com/google-deepmind/perception_test), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data were sampled, resized, letterboxed and grouped. Evaluation uses [TempCompass](https://github.com/llyx97/TempCompass) by Liu et al. and its [dataset mirror](https://huggingface.co/datasets/lmms-lab/TempCompass). We preserved the source watermarks. The paired questions use a subset of the original answer text. This package is for local research. Check source permissions before redistributing the imagery or checkpoint.

