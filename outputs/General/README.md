# General visual reasoning workbench

Open [Study.html · local archive](../../evidence/LOCAL.md) from the extracted folder in a desktop browser. The viewer reads local files, with no server, API access or model download. Pick a model and clip, compare the eight conditions, and use **Find regression** to visit cases that went from correct under Direct to wrong under the selected method. Select an earlier turn to see each prompt, reply and evidence sheet. Click the sheet for its native size. The source video is available for human review and was never a native video input in this experiment.

Read [the findings](Findings.md) and [the frozen design](protocol.md). The originating questions were how far a common visual workspace can take models on new tasks and what remains hard even after extra inspection. See [VSTAT](https://arxiv.org/abs/2606.03920) and [the earlier study of visual reasoning](https://arxiv.org/abs/2602.11244). This is an independent experiment on a small balanced VSTAT panel.

## Use it on a new video

Use Python 3.10 or newer with NumPy and OpenCV. The hosted adapter also needs requests. Rebuilding the report HTML uses markdown-it-py. The control test needs Node.js. The local study used Python 3.10.9, NumPy 2.0.1 and OpenCV 4.13.0. Run these commands from this directory. The test uses a mock model.

```sh
python test_session.py
```

For a new hosted call, set the corresponding environment variable in the calling process. The hosted tags are `gpt` and `astra` for OPENAI_API_KEY, `claude` and `sonnet` for ANTHROPIC_API_KEY, and `gemini` and `neon` for GEMINI_API_KEY. The following sends images and question text to the selected provider and incurs its normal charges.

```sh
python session.py clip.mp4 "What changed first? Cite the visual evidence." --workspace example_session --hosted gpt --method memory --open-answer
```

Use one workspace per video, prompt, model and condition. Repeating a finished session replays its journal. Keep separate processes for concurrent work. For a fresh multiple-choice task, supply the question with A–D options and omit `--open-answer`. The free response option has an offline integration test only. The study scored four-option questions.

To attach a different model locally, implement a callback that returns text. The callback gets the job and ordered JPEG byte strings. The `allowed` field contains the legal one-letter actions when applicable. For an open answer or a program, the field is absent.

```python
from session import session

def run_local(job, images):
    return my_model.generate(prompt=job["prompt"], images=images,
                             choices=job.get("allowed"))

answer = session("clip.mp4", "What changed first?", "local_run",
                 run_local, method="memory", free=True)
```

Here `my_model` is the caller's multimodal adapter. `session.py` uses the same policy and evidence primitives that the model runners call. Its evolved mode uses the stored sampling parameters and accepts a preselected development hint via `practice`. The hosted CLI loads that model's original hint automatically. No new test-time answer labels are needed.

### What the harness does

1. `prepare.py` decodes a silent video and scans changes without seeing the question. Each record carries source indices, and spatial details come from the same frames. The current implementation loads resized frames into RAM, assumes a usable constant frame rate and requires at least 96 decoded frames. Variable frame rates can make nominal seconds inaccurate.
2. `sampling.py` implements uniform, change-aware and development-selected views. The four development videos and two action probes are separate from evaluation. `development.json` and `decisions/` retain the sampler and model-specific guidance choices. The bounded search rewards evidence coverage. It never trains model weights or uses evaluation answers.
3. `policy.py` presents the model with a persistent overview and a shared menu of 13 operations. Each question has its own evidence history. A model can zoom into regions, inspect a time window, retrieve motion peaks and neighboring frames, or view differences and Lucas–Kanade motion arrows. The two saved inspection records can be revised once. Earlier versions remain auditable in the log. This is short, source-scoped visual memory. There is no learned identity tracker, task-specific event detector, answer calculator, or cross-question lookup.
4. In a separate code condition, `program.py` interprets model-generated syntax over 96 sampled views. Supported operations include frames, crop, gray, motion, cv2.absdiff, cv2.flip, cv2.Canny and cv2.convertScaleAbs. The interpreter parses a restricted syntax tree. It does not run arbitrary Python or grant filesystem access. A rejected expression leaves the original 12 frames available.
5. Each request is self-contained. Older turns influence the next request through the evidence and journal. Model text is never treated as verified visual state. Calling the final model with three sheets is different from viewing the complete video.

## Reproduce the measurements offline

```sh
python sources.py
python score.py
python check_code.py
python diagnostics.py
python tables.py
python render.py
python report_html.py
node verify_ui.js
```

`score.py` checks the frozen file hashes, recreates the sequence of requests from logged earlier actions, verifies image digests, and recomputes the scores and uncertainty intervals. It loads completed checkpoints only. `check_code.py` separately re-executes programs in temporary storage, checks their operations and frame indices, and records byte agreement. Minor image differences across OpenCV builds can change digests. The archived evidence defines the actual input. `verify_ui.js` uses a mocked DOM to exercise browser controls and file references. It does not test browser-specific video codecs. Keep the original line endings when copying frozen sources.

### Running fresh inference

Work in a **separate copy** with empty output folders. Leave the published logs and frozen sources intact. Use `fresh_run.py` to stage just the unlabeled inputs, adapters and cached evidence in a new directory. These steps do not send requests until the inference commands run.

```sh
python fresh_run.py ../fresh
```

* Hosted inference runs from that directory with `python policy.py gpt`, replacing the tag for each desired provider model. A completed checkpoint has 420 responses. The runner resumes existing request IDs and performs no accuracy-based retries.
* For a new GPU run, stage the contents of the new directory in an empty Colab runtime under `/content`. Use a compatible CUDA environment. The original L4 ran Torch 2.14.1+cu130 and Transformers 5.24.1 with huggingface_hub, safetensors, Pillow, OpenCV, NumPy, requests and num2words. `run8.py` stages bitsandbytes 0.51.0 on this GPU class. First run `python gpu_info.py` to record the actual hardware. Run `python run8.py qwen3 smol qwen25 qwen35 muse`. For Qwen4 run `python prepare_gguf.py` then `python gguf.py` on the same GPU with no other loaded model. This downloads external dependencies and large pinned weights. Check all six output counts, as a subprocess failure may leave other models running. Copy `runs/`, `decisions/` and `derived/` into an independent scoring copy with the original data and unmodified frozen files.
* `freeze.json` records the original sources before inference. Two early GPU runners looked only in the original image cache when requesting model-generated images. The first Qwen4 and Qwen3 processes stopped after 132 and 136 responses respectively. `repair_io.py` switches both loaders to the existing checksum-verified lookup in `policy.py`. `fresh_run.py` applies this fix to staged copies. `resume.py` documents recovery with earlier responses retained. This correction changed no sampling, prompts, action choices, code execution rules or labels. The old launch scripts are provenance, not required for offline use.
* The six hosted models returned provider text. The open-weight runs constrained discrete generation to a legal letter, and generated inspection code freely up to 64 tokens. Qwen4 used llama.cpp b13681 with Q4_K_M weights. Muse used 4-bit NF4 with the original vision input projection. Input resizing, quantization, reasoning settings, output budgets and provider versioning vary. Replication can yield different responses. The model list covers the 12 checkpoints of this project.

## Locate the evidence

| Files | Contents |
|---|---|
| `summary.csv`, `paired.csv`, `leave_one_out.csv` | Scores, changes in percentage points and sensitivity to omitting each family |
| `trials.csv`, `failures.csv`, `by_clip.csv` | One row per final answer, all errors and per-clip totals. Pattern tags describe observations, without establishing causes |
| `cross_method.csv`, `persistence.csv` | Paired responses and errors that survive every visual condition |
| `programs.csv`, `program_replay.csv`, `repertoire.csv`, `inspection.csv` | Executed normalized code, replay checks and accuracy by inspection behavior. Raw proposals including rejected syntax are in the viewer and run logs |
| `answer_audit.csv`, `audit.py` | Invalid final replies and a secondary rule to recover explicit terminal choices |
| `action_counts.csv`, `calibration.csv`, `decisions/` | Actions including deterministic fallbacks, development probe scores and guidance |
| `usage.csv`, `hardware.json`, `progress.jsonl` | Checkpoint IDs, usage as available, runtime and incremental GPU counts. Token counts differ in meaning across providers |
| `runs/`, `cases.json`, `cache/`, `bank/`, `derived/` | Raw model outputs, source indices and views, program inputs and generated images |
| `questions.json`, `labels.json`, `sources.csv`, `videos/`, `development/` | Evaluation text, scoring key, attribution, source hashes and original clips |

The primary metric is exact option accuracy. Invalid replies count as misses. A failed intermediate selection receives a deterministic alternative or retains both records on an invalid edit. The sensitivity parser never changes the action history. Indexed times count explicit source references and omit implicit comparison frames used to render flow or differences. Use the step view to inspect the actual panels.

### Attribution

The 28 renamed videos and evaluation questions come from [VSTAT by Sihyun Yu and colleagues](https://huggingface.co/datasets/nyu-visionx/vstat), restricted to self-recorded and synthetic footage, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The study selects and reorders examples. Derived views resize, sample, label, crop and transform source frames. See [sources.csv](sources.csv) for original paths and SHA-256 digests. Model weights and credentials are excluded.



