# Seeing across time · Study 02

Open **Cross-frame-study.html** in a browser for scores, experiment definitions and an offline clip explorer. The package includes all data used in the study, the predictions, the tool choices and the scoring code. Model weights are external. The published study that motivated this independent synthetic extension is [REVEAL, Appendix B.3, pp. 24–25](https://arxiv.org/pdf/2602.11244v2#page=24). These trials do not reproduce the paper's natural-image test set.

## What was measured

The 48 cases are 32 static mask clips and 16 moving clips. Each is a 256 × 256 FFV1 AVI at 4 fps, with exactly the same pixels saved as lossless PNGs. Files use zero-based indices and the crossing prompt uses one-based frame numbers. Experiments run on 23 December 2026. We kept the earlier pilot as a separate archive.

- **Code.** Four deterministic strings of eight uppercase letters. Each is shown under four mask schedules. The answer requires all eight letters in the right order.
- **Count.** Four different spatial arrangements of separated red circles and blue squares under the same four schedules. All objects are already present in the source. A mask may split them into fragments. Both counts must match in red,blue order.
- **Static design.** A 16 by 16 array of square tiles covers the source. A seeded random permutation assigns tiles to 8 or 16 frames, balanced across frames. For the overlap condition, a second random, different frame also reveals each tile. The base assignment stays fixed within a length. A given pixel appears exactly once or twice. This changes the amount of visible evidence. Increasing length spreads it more thinly. All original images are recovered exactly by channelwise maximum. The source hash in the manifest is over raw BGR bytes.
- **Motion.** In each unmasked clip two colored disks move in the same horizontal direction in separate lanes at different speeds, with yellow distractors. The task is to find the first disk center crossing the dashed vertical line at x = 128. Positions come from a known schedule. A separate color-centroid routine checks the generated event frames. Four short and four long trajectories each have a reversed partner containing exactly the same frames in reverse order. Reversal flips the answer. Identical fused images make the order unrecoverable. Sampling variation can still yield a correct pair by chance.
- **Scope.** Movement and mask overlap are separate tasks. This design isolates order from static integration. It does not evaluate moving masked objects, arbitrary occlusion, recognition of natural objects, or tracking through identity switches. The eight static source images and eight trajectories are the units of reuse. Treat the results as descriptive. The two-choice motion task permits guesses. The length groups for motion use different paths, so their difference cannot be attributed solely to duration.

## A control for a motion shortcut

After inspecting the main generator we found that the lower disk always wins when the disks start on the left and the upper disk wins when they start on the right. That rule answers all 16 original motion questions using just the first frame. This is a property of these synthetic paths. It does not establish which cues a model used.

To test sensitivity to the interior frames, twins.py exchanges the horizontal crossing times between colors and holds positions at both endpoints, vertical movement, length, background and distractors fixed. The 16 additional C clips bring the total to **64 clips and 768 frames**. Each C clip has the same first and last pixels as its T partner and the opposite label. With both sets pooled, a deterministic endpoint-only classifier must miss at least one member of each pair. A model could still use a well-chosen intermediate frame. The four-way measure requires both schedules in both directions, with eight trajectory groups as its denominator.

We reused the original T responses, then obtained 192 new no-tool responses on C clips. All models received ordered frames. Gemini and the four open checkpoints also received video. The additional predictions are scored separately. Use the balanced pooled scores for motion comparisons. The original 48-item totals keep the comparison between tool modes consistent, with the shortcut caveat above.

## Where to look

| File or directory | Contents |
|---|---|
| experiments.csv | One row per experiment with visual inputs, accessible operations and objective |
| data/manifest.json | IDs, source group, task, length, repetition, target, BGR hashes and AVI hashes |
| data/S* and data/T* | Static and moving scenes. S01-16-2 is scene 1 with 16 frames and two observations per pixel. T01-1 is trajectory 1 reversed. |
| runs/*.jsonl | One record per model, item and experiment. Includes stage prompts, pixel hashes, selected operations, generated text, timing, version and usage. For video, hashes describe decoded frames. The Gemini clip bytes are checked against the manifest. |
| summary.csv | Main scores by experiment with per-task denominators, both-directions accuracy, strict response matches, parse failures and output limits |
| predictions.csv and failures.csv | All scored trials and the unsuccessful subset, with normalized predictions and outcome labels |
| factors.csv and paired.csv | Length and coverage breakdowns, plus per-task wins, losses and ties when changing conditions |
| partial_static.csv | Exploratory measures for each length and overlap setting. Letters in the right position out of all target positions, with zero for invalid responses. Mean absolute and signed error per color use only parseable counts. Positive signed error means overcounting. |
| pilot_static.csv | Earlier four-frame API and Qwen image-input observations used for context only. Familiar words are excluded from the comparison table. |
| motion_pairs.csv | Forward and reverse target and response, including whether both were right |
| control/ | Matched-motion data, manifest, per-model response logs, predictions, failures and summary. The matched column connects each C item to its T partner. |
| choices.csv | Selection frequency, native function calls and incorrect final answers for each tool and question family |
| timing/ and timing_*.csv | Independent, image-free follow-up with exact tracking results, label order and comparison instruction |
| code/, reviewed/ and program_results.csv | Image-free program prompts, raw source responses, inspected source files and exact tests. Static outputs are represented by pixel hashes. |
| control/program_results.csv | 96 further tests of the six unchanged crossing programs on swapped clips. Run python test_controls.py to reproduce them. |
| fixed_route.csv | Hybrid control using the recorded fused reading response and deterministic count and track post-processing |
| usage.csv | Per-model requests, input and output token counts and hosted cost estimates. For local generation, a request denotes one example in a batch. |
| Colab.ipynb | Open-model reproduction notebook. The notebook is an aid for new runs. The JSONL files are the executed evidence. |

## Trial protocol

See protocol.py for the precise question text and operation descriptions. The primary no-tool baseline is a list of images in temporal order. The first-only control has incomplete evidence. Grid tiles all frames into four columns without scaling the individual frames. Fusion takes the per-channel maximum across the same images. For static clips it equals the original, so we use this condition as the full-image control. For motion the value of a single fused still is only as an order-blind comparison. The repeat-full-image control from the static pilot has no single correct source frame for the moving task and was omitted.

The text menu lets every model emit a direct answer or one exact normalized operation name. The hint supplies a general strategy. Adding native functions keeps the text menu and images unchanged on the hosted models, including support for text operation names. The shorter native prompt omits the menu and either allows a direct answer or requires a call. These are system comparisons because schemas, instructions and token use differ. Only the first operation executes. No generated code runs during the visual trials.

- FUSE returns a pixelwise maximum. GRID returns a contact sheet. Both produce a new image question.
- COMPONENTS uses maximum fusion, signed channel differences over 65 and an area threshold above 80 pixels. It assumes isolated objects of known colors. SUM instead counts connected components in each frame and adds the counts. This can double-count objects.
- TRACK computes the horizontal mean of the red and blue masks in each frame. It reports the first side change for each disk and expects one such change per color. It reports uncertainty if no reliable result exists.
- The second request has no tools or conversation history. It sees the operation output and the task. Numbers are presented in text. We evaluate the model's final reply even when the tool already computed the answer. Name matching, tool execution and final scoring are distinct stages.
- An offline fixed-routing analysis uses the known question family to send code questions to fused model reading, count to COMPONENTS and motion to TRACK followed by a numerical comparison. It is a hybrid reference with privileged task routing. It is not an additional model trial.
- The separate timing follow-up is exploratory. For every moving clip we supplied the verified pair of crossing frames in either red-first or blue-first textual order, with or without a reminder that the smaller number means earlier. Some numbers recur. Four treatments × 16 clips × three hosted models give 192 trials.
- The coding probe sampled one function per task, hint condition and hosted model. We removed Markdown fences, inspected the programs and tested them unchanged. 32 exact image checks plus 16 crossing checks per model and hint give 288 program executions. Timing is indicative only, measured with four concurrent local workers. No code from the visual trials was executed.

We normalize case, whitespace and surrounding Markdown punctuation. The pilot parser checks a complete response, then standalone answer-shaped lines from the end. It does not choose a prediction using the target. The strict column requires the full normalized answer. A question mark denotes no successful parse. Incorrect formatting or a truncated output never removes a trial. Error labels describe observations, not a diagnosis of hidden reasoning. Missing model-condition combinations are untested, never counted as failures.

The supplemental relaxed parser was introduced after seeing SmolVLM2's prose replies. It credits a single distinct uppercase eight-letter token, a red or blue label, or an integer pair found anywhere in an otherwise unparsed reply. It may count a mention as an answer. Headline comparisons keep the original parsing rule.

## Models and reproducibility

GPT-5.4 mini used gpt-5.4-mini-2026-03-17 with high-detail images and reasoning effort none. Claude Sonnet 4.6 used temperature 0 with extended thinking off. Gemini 3.5 Flash-Lite used default temperature and minimal thinking. All three had a 2,048-token maximum. Gemini video used inline FFV1 with [requested 4 fps](https://ai.google.dev/api/generate-content). Google reported 512 and 1,024 video input tokens for 8 and 16 frames respectively. Its internal preprocessing is unobserved.

The open checkpoints are pinned in open_vl.py. The two [Qwen2.5-VL](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct) and [Qwen3-VL](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct) models and [SmolVLM2](https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct) used a Colab T4 in FP16. The video processors receive every frame index, fps and duration with sampling disabled. SmolVLM2 uses a 384-pixel longest edge without image splitting. We used greedy generation and a 32-token maximum for the open checkpoints. Native API function registration was tested only on hosted systems. All checkpoints received the text-based choice task. Time reported for an open response is the elapsed batch time shared by its examples. Different chat templates, visual token counts and response budgets limit cross-model rankings.

[Meta Muse Glimmer 1.5 30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B) was run separately on a Colab NVIDIA L4. The pinned BF16 checkpoint was loaded with bitsandbytes 0.51.0 using 4-bit NF4 and double quantization. Linear layers use BF16 compute. This is a quantized evaluation. The processor used a 256-token image ceiling. The model was placed directly in the user-answer channel by appending the standard recipient header to the low-effort template. This keeps the answer budget comparable with the other open models and tests direct answers rather than extended deliberation. The archived model outputs are the resulting replies. The Qwen and Muse processor settings retain all native frames. For video inputs the actual internal token allocations differ by model.

The Muse run used PyTorch 2.14.1+cu130 and Transformers 5.24.1. Its first attempt stopped before any answers were written. Quantizing the image input projection caused a dtype mismatch. The successful run retained that projection in BF16. The loader includes the fix. The failed startup contributes no scored answers. Open model choices are text operations, so results do not measure their native function-calling support.

## Reproduce locally

Across this study the Colab balance decreased from 299.71 to 298.08 compute units, a difference of 1.63 including setup, model loading and retries. The final usage check showed zero active assignments. The hosted estimate is $4.36 for the logged calls, including the motion follow-up. This uses token counts and is not a billing statement.

Use Python 3.10 with numpy 2.0.1, opencv-python 4.13.0.92 and requests 2.33.1 for the local pipeline. Run from this directory. Offline verification uses the included assets. Running test_programs.py is optional and uses only the static files in reviewed/. It can take several minutes on a laptop.

    python audit.py
    python report.py

For new runs, work in a clean copy without archived response logs. Use the supplied data directory for exact inputs or run python scenes.py to regenerate it. OpenCV and NumPy versions may affect generated hashes. Hosted execution consumes provider credits. Supply OPENAI_API_KEY, ANTHROPIC_API_KEY or GEMINI_API_KEY via environment variables outside the archive.

    python hosted.py gpt
    python hosted.py claude
    python hosted.py gemini

For the matched controls, keep control/data or regenerate it with python twins.py after preparing the main data. Use the same commands with --twins appended. Open checkpoint users can run Colab.ipynb for both phases. If invoking open_vl.py separately, use a local Hugging Face cache with the pinned revisions. Run each tag with and without --twins and execute audit.py after both phases.

The timing.py and coding.py scripts accept the same provider arguments. Each run resumes from saved rows. Inspect new source code independently before preparing reviewed modules. The audit compares archived source to those modules. The report includes editorial observations specific to this run.

Token estimates use [OpenAI](https://developers.openai.com/api/docs/models/gpt-5.4-mini), [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) and [Google](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite) standard rates. In USD per million input, cached input and output tokens these are 0.75 / 0.075 / 4.50 for GPT, 3 / 0.30 / 15 for Claude and 0.30 / 0.03 / 2.50 for Gemini. Prices may change. The reported totals cover logged calls only. Colab compute units are separate. No credentials are included.
