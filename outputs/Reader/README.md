# Qwen3-VL on new video recordings

[Main findings](Findings.md) · [View each prediction · local archive](../../evidence/LOCAL.md) · [Study plan](design.md)

Open Findings.html after extracting the archive. Study.html works offline. Select a frame method and a group of questions, then use Previous or Next. The green option is the annotated answer. The two images are the actual JPEGs supplied to Qwen. Choose the paired event questions to see the separate text-only check.

## What the files contain

- comparisons.csv gives the paired scores, gains, losses, changed answers and video-level intervals. The left and right columns compare the original reader and the tuned reader unless the contrast explicitly names two selectors. The final contrast changes both at once.
- items.csv gives one row per question with all six answers. failures.csv filters to mistakes from the tuned model with the external temporal adapter. The 26 additional questions are marked separately. Each selection has 16 frames. records gives exact indices and times. cache contains the input images.
- predictions.jsonl, timelines.jsonl and rotations.jsonl include the raw A/B/C logits, choices, visual token counts and prompts. Each row holds both readers. The logits describe three constrained responses. They do not measure calibrated confidence.
- pairs.csv and event_audit.csv distinguish answers from interval coverage. rotated_answers.csv maps each reordered choice back to its original meaning. order_summary.csv summarizes answer stability.
- split.json identifies the 196 development sources. ssl.json records the proxy prompts, source indices and labels computed from order. The proxy JPEGs are in train.zip. No benchmark question or key was used to fit the reader. The files hardware.json, steps.jsonl and validation.jsonl preserve the run settings, training and the proxy check. The learned low-rank weights are lora.safetensors. The older adapter.pt file belongs to the independent frame selector.
- sources.csv maps the 64 test videos to public source IDs. The local video files are omitted from the portable archive. The original visual memory, image encoder and question runner are in the Python sources. The online access scripts do not contain access tokens.

## Rescore offline

Run these commands in the extracted Reader folder. The first three use Python and NumPy. The last two rebuild the HTML and require markdown-it-py. Verification uses the saved video hashes when source MP4 files are absent.

```
python score.py
python audit.py
python position.py
python viewer.py
python report_html.py
```

## Reproduce the model run

Use a clean working directory on an L4 or larger supported GPU with the PyTorch and Transformers versions in hardware.json, plus Pillow, accelerate, huggingface_hub and safetensors. Keep the extracted research archive intact in a separate directory. In a Colab runtime, run warmup.py and wait for the ready line in /content/weights.log. The checkpoint is [Qwen3-VL-2B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct/tree/89644892e4d85e24eaac8bacfd4f463576704203).

1. To use the existing checkpoint, copy reader.py, hardware.json and lora.safetensors into the clean directory. Extract testin.zip there. It contains only the inference requests, evidence and the deliberate timeline control. Run python reader.py. The script validates the weights, attaches the rank-8 modules and computes both answers on the same input tensors.
2. To retrain, start in a separate clean directory without lora.safetensors or hardware.json. Extract train.zip alongside reader.py and run python reader.py. It trains for one pass and checks the separate validation sources. Extract testin.zip there only after training, then rerun python reader.py. The saved adapter is restored automatically for inference. Small numerical differences can affect close logits across hardware or software versions.
3. The custom low-rank state dictionary uses the original Qwen module paths followed by .A and .B. Each active layer computes the frozen linear map plus 2 times B applied to A applied to its input. This checkpoint is specific to the pinned model. It is not a merged model. Scoring the original bypasses each low-rank branch entirely.

## Sources and changes

The real recordings, reference questions and action intervals come from [Google DeepMind Perception Test](https://github.com/google-deepmind/perception_test), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We sampled and resized video frames, added timestamps for evaluation and composed image sheets. The additional probes use first onsets from published interval labels. We also rotated option order for a separate diagnostic. The DINOv3 weights are external and subject to their own license.

For full data preparation, use the original workspace with the historical studies and the shared work directory. sample.py defines the fixed split. fetch.py retrieves the selected members of the official archive. intervals.py and events.py build the secondary questions. training.py reads only development pixels and source IDs. With the pinned DINOv3 encoder, run indexer.py, bank.py and stage.py in order. The offline bundle already contains the resulting evaluation inputs and the training exercises. Rebuilding the image index requires the external encoder and raw media. Repeating the novelty audit also requires the earlier study files.
