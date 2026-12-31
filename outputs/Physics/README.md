# Reproducing the physics pilot

Open [Study.html · local archive](../../evidence/LOCAL.md) after extracting the archive. Choose a pair and play both clips with the shared controls. Step frame by frame for close events. A pair consists of two different races with the same question. A response only earns a pair success when both answers are correct. Switching the model changes the exact evidence shown in the lower section. [Races.mp4 · local archive](../../evidence/LOCAL.md) is a side-by-side, half-speed human preview. It includes answer reveals and was excluded from inference.

Read the [findings](Findings.md), [complete results](Tables.md) and [original comparison design](protocol.md). The simulator provides controlled observations for a behavioral experiment. There is no model training. The offline viewer makes no API calls. No API keys, model weights or third-party video assets are included.

## The physical setup

A sloped board has a 1.20 × 0.70 m interior, rails, staggered pins of radius 12 mm, and four solid spheres of radius 24 mm and mass 85 g. They start at rest with the same longitudinal coordinate. Gravity in board coordinates is (3.03, 0, −9.3303) m/s², equivalent to about an 18° slope. The first stripe and finish are at x = −0.305 m and +0.424 m. One marble moves by 8–48 mm across the board at initialization between variants. The shared initial setup and time integration determine later changes.

[MuJoCo](https://mujoco.readthedocs.io/en/stable/computation/index.html) 3.3.7 integrates free translations and rotations, contact forces and sliding, torsional and rolling resistance. The board and pins are static. No paths, speeds or impacts are animated by hand. The XML files contain exact geometry and contact parameters. Model parameters are illustrative, with no calibration to a real track. Contact onsets include brief repeated contact at rest. They should not be counted as distinct bounces without grouping.

`world.py` samples the initial layouts, runs physics and selects answer-changing pairs. Selection requires both races to finish, excludes close finishes, and checks that the answers agree at half the step size. Release positions, angles, pin locations and trajectories are available in `worlds.json`, `xml/` and `truth/`. The truth format contains a position and quaternion per marble for each of 112 video frames. The body order is red, blue, yellow, white. Time is frame index divided by 40. First crossings are interpolated at the 1,600 Hz physics rate. Half-step values come from a separate 3,200 Hz run. Actual evaluation labels always correspond to the rendered 1,600 Hz run.

[Mitsuba 3](https://mitsuba.readthedocs.io/en/stable/src/key_topics/variants.html) 3.10.0 rendered the recorded poses with its CUDA RGB backend, 24 samples per pixel, path depth four and OptiX denoising on an RTX 4070 Laptop GPU. The scene includes three area lights, textured cloth, wooden rails, brass pin surfaces and glossy colored spheres. The camera is fixed, with 42° horizontal field of view. Appearance is procedural. The spheres are unpatterned, so a sphere's rotation is visually immaterial. The renderer uses the physical positions with small decorative surface details. FFmpeg encodes 768 × 480 H.264 MP4 at 40 fps. Playback is silent.

### Validation

`record.py` checks pose bounds, crossings and agreement of the answer at the finer timestep. `stageworld.py` verifies option balance, changed starts, unchanged pins and projected center color support. `verify.py` uses decoded video and camera geometry to estimate positions from color, using no trajectory during detection. It determines first crossings and compares the result to the physics trace. It uses known ball colors, camera and gate coordinates and shares the definition of the answer. This is a rendering sanity check, separate from model inference. It does not establish physical accuracy against a real experiment. Interpolation estimates can agree to fractions of one video frame, which lasts 25 ms.

### Inputs and test conditions

* `cases.json` and `cache/` hold questions, image references, timestamps and sensor logs. `labels.json` includes pair assignments and reference answers, for scoring. The GPU input archive excluded labels and trajectories. Each provider received only the prompt and images selected for its particular arm.
* `prepare.py`, `sampling.py` and `vision.py` construct the visual evidence. Within an arm, frame selection is independent of answer correctness. Event and ID conditions use privileged crossing information. ID adds color initials and a legend. The sensor log is sorted in time and does not contain a computed winner, explicit rank or elapsed duration.
* `policy.py` constructs model requests and interprets actions. Memory uses an adaptive overview, two model-selected inspections and a review. Revising an inspection retrieves nearby full frames. The two current records and overview go to the final decision. Earlier turns appear in the viewer. Invalid choices choose a deterministic fallback, or keep both records on a failed edit. The 13-operation menu, sampling rules and memory policy come from the prior general harness. Differences here include the new evidence conditions, 264 × 166 panel areas and millisecond labels.
* Nominal coverage counts a gate time when a displayed source index lies within 25 ms. The statistic ignores whether a crop contains that marble or a rendered difference shows the crossing. It also ignores implicit comparison frames. It is a timing diagnostic only.
* Hosted APIs returned text. Open checkpoints used constrained one-token letter choices, including actions. Provider settings, quantization, tokenization and image resampling vary. Discrete interface failures count as errors in primary accuracy. `audit.py` and `diagnose.py` report a separate parsing sensitivity and error patterns without changing any actions. No paid request is needed to reconstruct the analysis.
* `endpoints.py` is a supplemental, post hoc control for three checkpoints scoring 24/24 with uniform frames. It retains only the first and last panels of the Direct 12 sheet, or blanks all 12, then re-encodes the sheet. Prompts are unchanged. The controls use additional calls, excluded from the primary tables.

## Replay and inspect results

Python 3.10 with NumPy, OpenCV and markdown-it-py suffices for offline analysis. Node.js is used for a control-flow test of the viewer. Preserve the exact bytes of files listed in `freeze.json`, including CRLF line endings. Execute from this directory.

```sh
python verify.py
python score.py
python diagnose.py
python tables.py
python report_html.py
node verify_viewer.js
```

Scoring checks the pre-inference source and question hashes, source movie digests, model input digests and a replay of every decision path. It processes complete checkpoints only. Every evaluated request can be found under `runs/`. The full viewer can be rebuilt from those records, the original input bank and the static HTML and JavaScript. The UI test exercises both scoring modes, cohort filters and evidence references using a simulated DOM. Playback support depends on the browser's H.264 decoder.

### Regenerate simulation assets

Use a separate directory for fresh work. Regeneration can overwrite files and invalidate the frozen evidence. Keep the original archive unchanged. The experiment used Linux under WSL for physics with Python 3.10, NumPy 2.2.6 and MuJoCo 3.3.7. The Windows engine build failed to load this scene. Rendering ran on Windows with Python 3.10, NumPy 2.0.1, OpenCV 4.13.0, Mitsuba 3.10.0, Dr.Jit 1.6.0 and an NVIDIA CUDA device. FFmpeg with libx264 must be on PATH. Exact floating point results, JPEG bytes and GPU noise may differ by platform.

```sh
python world.py
python record.py
python film.py
python stageworld.py
python verify.py
python compare.py
```

To keep the selected layout and skip the search, reuse `worlds.json` and start at `record.py`. To reuse the actual simulated trajectories, keep `labels.json` and `truth/` and start at `film.py` in a copy with empty `videos/`. Existing final movies are skipped.

### Fresh inference

Use a fresh copy with empty `runs/`, `events/`, `errors/` and `controls/` to avoid mixing observations. Keep the cached bank and `cases.json`. Running model commands contacts providers or downloads model weights and may incur fees.

* `python policy.py gpt` runs one checkpoint. Use `gpt` or `astra` with OPENAI_API_KEY, `claude` or `sonnet` with ANTHROPIC_API_KEY, and `gemini` or `neon` with GEMINI_API_KEY. `python endpoints.py` separately repeats the supplemental controls.
* For an empty Colab GPU runtime, place `cases.json`, `cache/` and the Python files listed in `package_inputs.py` under `/content` along with `gpu_info.py`. The L4 used Torch 2.14.1+cu130, Transformers 5.24.1, Pillow, huggingface_hub, safetensors, requests, NumPy and OpenCV. The runner stages num2words and bitsandbytes 0.51.0. Create `runs/`, then execute `python gpu_info.py` and `python pro.py`. This stages the pinned llama.cpp release, Qwen4 GGUF Q4_K_M and five Transformers checkpoints. Muse uses 4-bit NF4 on the L4. GPU network access and storage for external weights are required. Confirm 264 records per model before scoring. Copy only the resulting model logs into the scoring copy.
* `package_inputs.py` and `launch.py` support the original chunked Colab upload. `boot.py` supervises the GPU process, and `sync.py` collects monotonically growing checkpoints from the transfer folder. These scripts assume the original workspace layout. They are not required for manual staging or offline analysis.

## Data dictionary

| File | Purpose |
|---|---|
| `summary.csv` | Condition totals by model, cohort and question, including pair success and nominal coverage |
| `paired_changes.csv` | Matched improvements and regressions with pair bootstrap intervals |
| `pairs.csv` | Answers to both variants, reference letters and response invariance |
| `trials.csv` and `failures.csv` | Per-answer outcomes, displayed indices, operations, revisions and defaults |
| `error_types.csv` | Behavioral error categories and secondary parsing |
| `cross_method.csv` | Persistent errors across the six visual conditions and sensor-log outcomes |
| `sensitivity.csv` | Scores after recovering explicit terminal choices |
| `control_trials.csv` and `control_scores.csv` | Supplemental endpoint and masked controls. Raw outputs and sheets are in `controls/` |
| `crossings.csv` | Recorded, higher-rate and pixel-estimated times for all crossings |
| `usage.csv` | Provider IDs, weight revisions, quantization and reported tokens for the eight primary conditions |
| `freeze.json` and `manifest.json` | Input freeze and final file digests |

