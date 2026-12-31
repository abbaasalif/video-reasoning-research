# Shell tracking with a visual workbench

Start with **Study.html**. Extract the archive before viewing and keep the cache folder alongside viewer.js. Keep the sibling VSTAT folder for optional review playback. Select a subset in the top controls, choose a model and clip, then use the four tabs to see the actual contact sheets, tracked regions, retrieved anchors and final prompt. The viewer is offline and requires no keys. **Findings.md** is the written analysis.

## Design and boundaries

This is a new four-condition rerun on the same 12 VSTAT shell questions previously selected for the model panel, plus two separate calibration clips. It includes six self-recorded cup shuffles and six synthetic rotating tables. The questions ask for the final screen position of the cup covering the target. They do not test before/after relations or native video decoding. The input is silent. There are no identity tags supplied by an external solver, swap lists or answer keys in the model context. The official question and its original letter-to-position mapping are constant within each clip.

The two calibration videos are synthetic 0001 and real 0002. Real 0001 and rotating 0047 were used as workbench demos in a previous experiment, so the report also shows results excluding those two. All twelve were used in earlier shell studies. The ten-clip subset is a sensitivity check, not an unseen benchmark.

Each checkpoint gets 12 direct answers, 36 tool-assisted answers, 72 tool decisions on test clips and 12 calibration decisions. Each assisted trial has two tool calls and a third model turn for the final answer. The direct baseline gets one model turn. Cost and visual context differ. The tests compare end-to-end configurations, so subtracting two scores cannot isolate the effect of extra frames, memory, guidance or reasoning time. Do not compare the new 12-view direct baseline to a previous 60-view run as if the budgets were identical.

| Condition | Overview | Additional evidence |
|---|---|---|
| Direct | 12 uniform frames with endpoints | None |
| Tools only | The same 12 uniform frames | Two sequential, model-selected OpenCV actions |
| Memory + adaptive | 12 adaptive frames | Same action menu, indexed anchor metadata and a two-row visual recall sheet |
| Self-evolving | 12 frames chosen by the sampler search | Same memory and actions plus model-specific practice selection from calibration |

The agent uses a common constrained interface. A, B and C choose left, center and right screen regions. The first call tracks from the first frame forward, the second from the last frame backward. D, E and F request a denser 12-frame view of the first, middle and last third. The second decision sees the first result. Both results are in the final prompt. Each call is a lookup of a precomputed Workbench operation. Enumerating branches in advance makes the same tool images available to every model and prevents arbitrary code execution. Only selected branches reach inference. A repeated time window returns the exact same bytes. No explicit tool is required by the direct condition. The assisted conditions require two choices even when one would suffice.

This is a restricted workbench configuration. Models choose the region or time window. The harness makes and retrieves cards automatically, with one branch per request and separate clip scopes. It uses the Workbench's remember, fork and recall operations. It does not allow free-form box corrections, unconstrained Python, manual hints from the desk, cross-clip identity transfer or open-ended model-authored tools. Tools-only retains the two raw outputs as ordinary context. Memory adds explicit stored anchors, which can include duplicate crops for a track that died immediately. The displayed evidence count uses distinct source indices across sheets, including recall. Internal tracking computations may inspect many more frames.

## Perception and adaptation

All frames are decoded before model inference and resized to at most 480 pixels wide. The uniform and adaptive overviews use these proxies. The fixed adaptive sampler preserves a time grid and adds local motion, global change and sharpness peaks with temporal separation. The candidate boxes are 21% of the image width and 39.5% of its height, centered horizontally at 25%, 50% and 75%. They are coarse screen regions. Flow at this scale can follow a hand, background, camera motion or the wrong cup. Sparse Lucas–Kanade point tracks use per-step forward/backward checks. At most 180 source frames are followed in one hop. Subsequent hops reseed the last box. Loss stops tracking. A fresh reverse pass checks each complete hop. Review means at least one consistency or point-survival warning. The end-to-end identity has no independent trajectory labels.

The self-evolving condition uses the bounded propose, probe and compose approach in the [Google Research Harness² project](https://github.com/google-research/harness2/). This implementation searches a fixed family of editable parameters and guidance strings. No model weights change and no arbitrary code is generated.

1. Start from the workbench's synthetic sampler history at version 8, before its shell-game model probes. Calibrate on the two development clips, and save the resulting prior. On each test video probe a prior, six edits and a composition using the same 12-frame budget and no labels. A new setting needs a 2% gain on the visual reconstruction and transient proxy plus a gap check. The test-time result stays local to that clip. The final selections are in cases.json and calibration.json.
2. For each model separately, run two decisions per calibration clip with baseline instructions, tracking guidance, then a composition adding recovery guidance to the better previous practice. The score adds the fraction of newly covered time bins out of 12 and 0.25 per consistent track, subtracts 0.20 per lost track and 0.40 for an identical repeated sheet. An invalid decision scores −2 for that trial. The best mean must improve by at least 0.05 to change instructions. Earlier candidates win ties. Save and freeze the winner before any assisted evaluation. No scored test output feeds this search. A model can retain the original instructions while the sampler changes.
3. Call-level repeatability is imperfect. Some memory and evolved prompts and image hashes match exactly. paired.csv identifies those same-input comparisons and how often the answers differ. This is useful for interpreting small changes.

## Files

* **trials.csv**, **failures.csv** and **changes.csv** give scored responses, all misses, corrections, regressions and persistent failures. R means real, S means synthetic. **summary.csv** contains denominators, positions, lost tracks and duplicate windows. A lost count refers to individual actions, while duplicate counts refer to trials.
* **paired.csv** compares all pairs of conditions. Scores include incorrect and invalid answers in the denominator. Intervals resample 12 clip IDs with replacement 20,000 times while retaining all model results for each sampled clip. They describe sensitivity to this small clip panel under an exchangeable-clip assumption. There is only one primary run per item, and repeated models on one clip are correlated.
* **per_clip.csv**, **diagnostics.csv**, **positions.csv** and **bias.csv** provide scene, action, error and prediction breakdowns. Equal-position accuracy averages recall across the three correct spatial positions. The most frequent predicted letter and predicted position are separate quantities because the option order changes.
* **cases.json** holds all label-free questions, source hashes, sampling proposals, permitted operations and retrieval links. **cache/** stores the exact JPEG inputs keyed by SHA-256. **gold.json** is a separate scoring file. **probes.csv** and **decisions/** document the per-model search.
* **runs/** contains each first pass. **corrected/** preserves the parser replay for verbose Claude and Gemini responses, including which initial calls were reused byte-for-byte at the request level. **audit/gemini.jsonl** is the final Flash Lite trace after recovering an explicit standalone action followed by explanation. audit/previous.json preserves the previous practice selection. **retries/** contains the extra attempts on token cutoffs. The first pass required a short option. The replay extracts explicit choices, recomputes downstream evidence and reuses a response only when all request fields match. If an action is still invalid the first fallback is D, the second F. Empty token cutoffs get one larger-budget retry with exactly the same evidence. Failed calls are never counted as valid generated answers.
* **usage.csv** counts successful responses by checkpoint, including superseded requests. Input and output token fields are provider-specific. Gemini reports candidate and thought tokens separately. The table is not a bill. **replays.csv** scores snapshots of the interrupted and corrected paths with the same final-answer extractor.
* **hardware.json** and **progress.jsonl** record the open inference runtime. Hosted versions, usage where available, and timings are in each response. The open checkpoints are pinned in open_vl.py and prepare_gguf.py. Qwen4 uses the official GGUF with llama.cpp. Qwen2.5-VL, Qwen3-VL, Qwen3.5, SmolVLM2 and Muse Glimmer use Transformers. Open checkpoints use greedy single-letter decoding constrained to the valid options. The hosted APIs receive the same task and plain-text letter instructions and are parsed afterward. Decoding, quantization and vision preprocessing differ across models.

## Reproduce

For offline replay, use Python 3.10+ with NumPy and Node 18+ for the optional interface test. Run from Compare.

    python score.py
    python report.py
    python audit_calls.py
    python describe.py
    node verify_ui.js

The scorer reconstructs downstream prompts, validates image hashes, checks calibration decisions, and joins the frozen predictions with the key. The report generator validates the question mapping. The text findings describe the frozen run. The source videos are already in the project's VSTAT/videos directory. They are unnecessary for offline scoring.

For a fresh inference run use a separate directory with empty runs, decisions, corrected, retries and events subfolders. Keep cases.json, cache and the Python files. Hosted calls incur charges. Use python policy.py TAG for each hosted model, and run the parser replay with python repair.py claude and python repair.py gemini. Use python robust.py to apply the additional standalone-letter repair for Flash Lite, then python retry.py for cutoffs. Provider variables are OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY. The Windows start.py launcher assumes the project's work/compare directory exists.

For open inference, python pack.py writes the label-free compare-input.zip. Put that archive and boot.py in /content on a fresh approved Colab GPU. Execute launch.py, check progress.py, and retrieve /content/sync.zip. The optional prefetch.py warms the pinned Muse cache in parallel. The sync.py script imports only the expected files from ../../work/compare/sync.zip. A paid GPU consumes units until it is released. For local data preparation, build.py requires the sibling VSTAT and Shell folders and Workbench/policies.json in this project, plus OpenCV. Rebuild in a clean copy to avoid reusing intermediate data.

## Attribution

The source material is [VSTAT](https://huggingface.co/datasets/nyu-visionx/vstat) by Sihyun Yu and colleagues, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected and renamed files, sampled views, computed optical flow, added regions and timestamps, and assembled contact sheets. Source names and digests are in sources.csv. The [paper](https://arxiv.org/abs/2606.03920) motivated the task.

## Execution record

The Colab L4 ran six open checkpoints. We saved and verified all six sets of 132 responses, then terminated that session. The balance check moved from 260.06 to 259.17 units, with zero active assignments after shutdown. Across providers there were 1,744 successful responses including 160 superseded or extra attempts. Of these, 952 came from hosted models and 792 from open checkpoints. The scored denominator is 576 final answers. No private NExT-QA or Video-MME clips are part of this release.
