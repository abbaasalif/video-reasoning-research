# Four frames, one scene

This package records an independent synthetic pilot of the sequential mosaic test from [REVEAL, Appendix B.3, Figure 12, pp. 24–25](https://arxiv.org/pdf/2602.11244v2#page=24). Open **Mosaic-study.html** in a browser. The report includes all 32 examples and runs offline. **Colab.ipynb** regenerates and runs the open-model portion. The CSV and JSONL files are the archived observations.

## What was measured

* Eight common words, eight invented strings, eight scenes with separated shapes and eight scenes with shapes crossing quadrant boundaries. The two counting tasks share count pairs. A single quadrant sometimes allows a guess. Code strings deliberately share halves. The answer format is an eight-letter string or red circle count followed by blue square count.
* Every example is a static 384 × 384 array split into four lossless masked frames. Labels come from the generator. Spatial quadrants are fixed in top-left, top-right, bottom-left, bottom-right order. Every pixel is revealed exactly once. An FFV1 AVI at 2 frames per second and the four equivalent PNGs are included in data alongside source, grid and recovered stills. Source hashes cover raw BGR pixels.
* OpenCV takes a channelwise maximum over the four decoded arrays. The source is held out of the recovery function. Zero is the background value and every other channel is nonnegative. This particular function cannot restore unseen pixels, and motion or nonblack masks can invalidate the assumption.
* These are task analogues. The original paper's natural-image questions and exact 100-example test set are outside this experiment. Page 24 studies static information distributed over time. No result here demonstrates real-world motion understanding. There is no human score or training split. All examples comprise an exploratory evaluation set used across iterations.

## Runs and provenance

Run date was 2026-12-23. The open-model runs used one Google Colab Tesla T4 with torch 2.14.1+cu130, transformers 5.24.1 and OpenCV 4.14.0. Hardware settings were FP16 and SDPA. The generator and hosted clients ran on Windows with Python 3.10.9, NumPy 2.0.1 and OpenCV 4.13.0. The T4 was released. No Drive mount was needed. The balance before and after was 300.00 and 299.71 compute units. Hosted usage is separate. Token metadata is in the logs where available. Colab used the supplied data files and the CLI. The notebook is a rerun aid, not an executed notebook transcript.

| File | Purpose |
|---|---|
| data/manifest.json | Case IDs, task family, ground truth and raw array hashes |
| gpt.jsonl | GPT-5.4-mini-2026-03-17, Responses API, high detail, no reasoning effort |
| reasoning.jsonl | Same ordered frames and prompts, GPT medium reasoning effort, no tools and a 2,048-token output cap. An exploratory follow-up after observing the Claude token counts. |
| claude.jsonl | Claude Sonnet 4.6 via Claude CLI 2.1.87, tools disabled, one fresh process per request |
| timeouts.jsonl and claude_low.jsonl | Final default-effort timeouts and a separate low-effort sensitivity check on the two slow invented strings. No fallback answer is substituted. |
| qwen.jsonl and qwen3.jsonl | Qwen2.5-VL-3B-Instruct and Qwen3-VL-2B-Instruct, Hugging Face, greedy, maximum 32 new tokens |
| matched2.jsonl and matched3.jsonl | New identical-prompt four-frame Qwen trials, same token counts within every pair |
| boards/ and gemini_boards.txt | Gemini Auto web-app inputs, cell maps and manually transcribed outputs normalized for separators and filenames |
| counts.jsonl | Separate connected-component control for counting only |
| actions.jsonl and functions.jsonl | GPT choices, system outputs, follow-up prompts, usage and operation results |
| programs.jsonl and reviewed/ | GPT retry and guided output, plus reviewed model-written code for all tested hosted systems |
| predictions.csv | Per-example normalized predictions, correctness, strict match and invalid-format flag |
| summary.csv and paired.csv | Counts by family, and within-item gains, losses and exact paired tests |
| program_scores.csv | Pixel errors and exact-match indicators for each code transfer test |
| usage.csv | Token and call totals for the successful logged GPT and Claude responses. These exclude timeouts, probes and unlogged retries. They are not a bill. |

**Input modalities.** For GPT and Claude, video denotes four ordered PNG inputs in one question. For Qwen, video is the model's native video input of all four RGB frames, and images denotes four image inputs in the same call. The video input gets original frame indices 0–3 and fps 2. Qwen2.5 initially received the identical ordered arrays and fps without the explicit index metadata added for Qwen3. The model revisions were not returned by the config. A future unpinned download may differ. Reverse changes the order, single gives only the first quadrant, repeat gives four full frames. The matched repeat condition explicitly uses four copies of the fused array. Original and OpenCV still conditions use identical pixels in independent calls, so any difference there is response variability. The CLI may cache prompt tokens. Timed-out Claude requests were retried with unchanged content, allowing up to 300 seconds on the final attempt. The primary success rate counts a timeout as an unsuccessful attempt, flagged separately from wrong answers. GPT reasoning limits are likewise retained in the budget check. Raw logs contain successful provider responses only, including incomplete responses flagged by the provider.

**Gemini.** Gemini Auto did not expose a fixed model ID. Each file has eight independent cells with a shuffled position map. Video boards are 1576 × 788 H.264 at 8 fps with each of four views held for two seconds. Each individual grid cell was resized to 384 × 384, reducing its spatial resolution. Video and OpenCV used two boards per chat, whole and grid used four. New chats separated conditions. Board answers were transcribed in display order and filenames normalized to match the files. The web app initially reported that it needed its video loader for the second batch. Loading was allowed with no code or image processing requested. Native preprocessing and any backend routing are unobserved. These are grouped exploratory observations and unsuitable for ranking systems.

The base Gemini prompt was

> Each file is a board of eight independent puzzles in 2 rows by 4 columns separated by gray lines. For each cell read the entire eight-letter uppercase string (possibly nonsense) OR count red circles and blue squares once each and give a pair in red,blue order. Return one line per file, beginning with its filename then eight answers separated by | in row-major order. No explanations. Do not use tools.

The video prefix was

> Each 8s video shows four complementary quadrants of a static board over time. Black is masked. Combine them mentally.

The second video follow-up was

> Yes, load and view both videos. The video loader is allowed, please avoid code or image processing. Give the two lines of answers as requested.

The grid prefix was

> Within each cell there is a 2x2 mosaic of complementary masked frames. Black is a mask. Combine them mentally.

## Tool conditions

1. **Fixed preprocessing** always applies the reference recovery function before a fresh still-image call.
2. **Code synthesis** uses hosted.py's coding prompt. The initial GPT response in gpt.jsonl reached the 400-token cap. Its second response and guided variant are in programs.jsonl. The Claude base response is in claude.jsonl. Claude also received the guide from code_test.py. Gemini received the base prompt. The reviewed directory preserves runnable functions with Markdown fences removed. The initial truncated GPT answer was excluded from execution. No generated function was silently fixed. test_programs.py checks them on a fixed permutation of each scene, full-coverage interleaved strips, and a missing quadrant replaced by a duplicate. Strips are a transfer check with 32 visible strips per frame. These are distinct from the paper's 24-visible-strip setting. This is a small code sample, not a reliable ranking.
3. **Text menu** uses an original prompt and a hinted variant. The answer-only instruction in both may discourage choosing a tool. Treat this as a diagnostic.
4. **Function calling** uses the Responses API. Each call may request at most one operation on the four supplied frames. The model can return a direct answer under automatic selection. Required selection forces one of FUSE, GRID, COMPONENTS or SUM. FUSE uses GPT's reviewed guided function. COMPONENTS fuses before counting blobs from red and blue channel differences with a fixed minimum area. SUM counts independently then adds. GRID keeps all four frames. The dispatcher sends the chosen result to a fresh GPT request, so this measures a two-stage system. The matched text_equal and api_equal arms have identical user prompts and accept text tool names. Only api_equal also registers functions with schemas. The schemas and routing are a combined intervention.
5. **Counting control** contrasts separate counts with counts on the recovered array. This hand-engineered color and area heuristic is specific to the stimulus family.

## Analysis and reproducibility

Use the archive in a fresh folder. Keep a separate untouched copy of the logs.

```sh
python -m pip install numpy opencv-python requests
python test_programs.py
python score.py
python audit.py
python report.py
```

These commands check the recovered arrays, rescore the archived model answers and rebuild the report without API calls. The scorer ignores letter case, whitespace, Markdown emphasis, backticks, and terminal periods. It accepts an entire valid response or the last standalone valid answer line when a model added prose. A wrong-length answer is invalid and scores zero. The strict column scores only the normalized full response. Missing calls are excluded. paired.csv compares the named baseline and alternative within an ID. The exact two-sided McNemar statistic uses discordant pairs and no multiplicity correction. With 32 templated, partially dependent observations and batched Gemini calls, p-values are descriptive. The report's retained fraction is both divided by whole-correct. There is no forced-choice chance rate for this open-response task.

For new inference, work in another folder with copies of the Python sources, reviewed functions and data. Existing JSONL records are skipped. Running hosted clients consumes provider quota. No keys are included. The original GPT path uses OPENAI_API_KEY. Claude requires a signed-in Claude CLI. The optional Gemini API adapter requires GEMINI_API_KEY and uses different inputs from the web test. No Gemini API results are included. Keep the web and API trials separate.

```sh
python hosted.py gpt 32 whole video grid opencv single reverse repeat coding
python hosted.py reasoning 32 video
python hosted.py claude 32 whole video grid opencv coding
python hosted.py claude_low 32 video
python agent_trial.py
python functions_trial.py
```

To regenerate media, run python benchmark.py, then python boards.py with FFmpeg available. The latter regenerates Gemini file maps and boards. For the open models run Colab.ipynb on a fresh T4. To use the exact archived pixels instead of regenerating, first copy the supplied data folder into the runtime. The new outputs can replace the corresponding files in a working copy for rescoring. Notebook reruns and hosted inference can vary. Do not execute newly generated model code without review.
