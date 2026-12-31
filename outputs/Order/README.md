# Crossing order study

Open **Study.html** in a browser for the offline experiment viewer. It includes the complete model runs, both test sets, all playback directions, ground truth, exact replies and interpreted programs. **Findings.md** reports the measured effects and caveats. The primary outcome is one correct ordered pair per clip. A model must get both the before and after question right in one response. A stricter test requires both replies on the forward and reversed versions to be completely correct.

## Design

The files in this directory cover the fixed gate. **Challenge/** uses the same analysis interface for the harder moving gate. They are separate experiments. IDs are local to a test set. An ID such as V07 has different meanings across the two directories. No preexisting study was overwritten.

Both sets use 12 independent motion schedules rendered at 160 × 144 pixels, 20 frames at 2 fps. Each has a clean video and a masked version plus exact reversals of each. There are 24 scored orientations per set. The four randomly assigned colors have all 12 possible ordered pairs with distinct answers once in the forward direction and once in reverse. The questions do not tell models that the two answers always differ. Always producing a fixed distinct pair yields 2/24 correct. Each ID maps to a lossless video in **clips/** and a compact array file. Arrays are BGR uint8, frames 0 through 19. The synthetic data contain no private source video or human images. OpenCV round-trip decoding and color-centroid checks verify the labels. The keys include the event lists, mask settings, pixel hashes and reference times.

- **Fixed.** Six gate contacts, four horizontally moving disks, distractors and a single reference flash. The target is the closest crossing on each side of the flash. Randomly hidden tiles, columns or rows have nominal hidden fractions of 40% and 60%. There are four scenes per pattern. Visibility overlaps between adjacent frames.
- **Moving.** The gray gate moves sideways. Ten contacts and three brief flashes are present. The task asks for the second-to-last crossing before and second crossing after the middle flash. The nearest crossing on each side must be skipped. Nominal masking is 55% or 72%. A six-pixel-wide patch over the indicator remains visible throughout all frames so that a reference flash cannot disappear completely. The generator applies this change to every frame. It was made during dataset validation, before sending these items to answer models. The moving test followed the first hosted pilot, so it is exploratory. It changes several sources of difficulty together.
- **H, reversal.** All accepted conditions are run in both directions. A question about the reversed sequence has the same wording and the two target letters swap. The model does not see the partner ID, answer, ground truth or mask seed. Reversing alone can leave other visual cues, so this is a paired diagnostic rather than a demonstration of general temporal understanding.

## Input and intervention map

| Arm | What the model receives | Model calls |
|---|---|---:|
| A | Original clean video | 1 |
| B | Same movie with randomized masks | 1 |
| C | Twenty separate ordered masked images | 1 |
| X | Clean images in two chronological sheets | 1 |
| Y | Masked images in two chronological sheets | 1 |
| D | Y with a requested Python program, then Y with its code and output or error | 2 |
| E | D with a strategy hint about localization and tracking | 2 |
| F | Two sheets after OpenCV and NumPy temporal gap filling | 1 |
| G | F plus an estimated flash and gate-event list for each color | 1 |

X and Y make a matched reference across all tested interfaces. Native A and B apply to Gemini and the six open checkpoints. GPT and Claude use the image arms only in this implementation. The GPU runner supplies Qwen4 with a lossless AVI through llama.cpp. Other open processors receive all ordered video frames with explicit metadata and internal temporal sampling disabled. Gemini receives an AVI and a 2 fps request. Downstream tokenization and effective frame sampling can still differ. C always uses the exact masked frame order. It has a different token cost from sheets.

D and E test writing a program on request. They do not measure whether the model independently decides to invoke a tool. The interpreter supplies a copy of the masked frame tensor, including all 20 original masked frames. It handles an explicit subset of Python syntax and allows listed NumPy and OpenCV functions. It does not give models a normal operating-system shell, external packages, arbitrary imports, network access or an unrestricted notebook. It never passes generated text to Python exec or eval. Look at **guarded.py** and the exact prompt in **protocol.py** for limitations. Do not repurpose the interpreter as a security boundary for arbitrary untrusted software. The program may print up to 1,800 characters for the answer step. The model gets no repair turn and can still answer after an error. A printed result can be empty of useful measurements. Models receive the original sheets again with the program excerpt and feedback. All arms use independent requests. No model training occurred.

F fills black pixels with the first visible sample at offsets −1, +1, −2, +2 in that order. Observed pixels stay unchanged. This is a simple local reconstruction for these masks. Fast motion can create ghosts. G estimates each color's position from image moments of visible pixels, with fallback to the restored view for tiny fragments. It detects gate contacts near the estimated line and some crossings from changes in sign. The moving gate is estimated from gray pixels and interpolated through missing observations. The tracker detects the white cue from pixels. It does not receive answer keys. G supplies estimated times, not the final pair. A separate deterministic readout in **tracking.csv** orders those estimated times around the flash. It has no learned component. The tracker uses known rendering conventions. These controlled experiments do not measure tracking of people, identity changes, natural clips or general code-writing ability.

## Scoring

The parser accepts the two letters on the terminal line, tolerating spaces, common separators, Markdown emphasis and an answer prefix. An invalid answer scores zero. An explicit question mark counts as abstention, receives zero exact credit and can retain credit for the known side in direction-specific scoring. **strict** checks the entire trimmed, uppercased reply against the target. **both_orders** counts scenes correct on both playbacks. Exact-match changes in **effects.csv** resample all 12 independent scenes together with their paired reversals and model outputs, 10,000 percentile bootstrap draws with seed 714. Intervals are descriptive and do not account for multiple testing, model choice or repeated inference. Group scores use complete models only. A/B contrasts use only models with that format. Partial API replies appear in decisions.csv and partial.csv and are not used to rank models. A hosted answer can reach a provider output limit even on a short question because reasoning tokens can count against the budget.

The first hosted pilots tested answer limits. They are archived separately in pilot/. The initial tool interpreter rejected positional NumPy dtype arguments, starred unpacking, some allocations and string joining. After fixing the interpreter we replayed cached programs unchanged and repeated only the answer step when the returned feedback changed. **corrections/** supersedes those specific initial responses in **final/**. **tool_replay.csv** reports both outcomes. **Challenge/budget/** contains the separate higher-cap check for unparseable Sonnet 5.6 length stops. Its results never overwrite the primary study.

## Files

- **completion.csv**, **models.csv** and **usage.csv** document coverage, exact checkpoint revisions and provider token counts from logged successful requests. Counts include pilots, corrections and sensitivity checks. These are not invoices.
- **summary.csv**, **totals.csv**, **effects.csv**, **strata.csv** and **reversal.csv** contain aggregate, paired and condition-specific results. **decisions.csv** keeps every individual graded answer. **tracking.csv** compares the pixel-only tracker with known events.
- **programs.csv**, **tool_errors.csv**, **tool_changes.csv**, **tool_replay.csv** and **answer_format.csv** summarize program results, errors, gains and losses. **budget_sensitivity.csv** is present when applicable. The cv2 reference column is a source-text indicator, not an execution trace.
- **calls/** records hosted replies and usage, including responses before any interrupted multi-call trial. **events/** records provider errors. **final/** includes original decisions with raw model outputs and prompts. **corrections/** and **budget/** are keyed by arm and ID. **hardware.json** and **telemetry.jsonl** document GPU evidence. No keys or raw authentication headers are required for analysis.

## Reproduce

Use Python 3.10 or later, NumPy and OpenCV. The scoring scripts read existing files without calling providers or re-executing generated programs. Run these in the extracted Order directory.

    python score.py
    python audit.py
    python forced_score.py
    cd Challenge
    python score.py
    python audit.py
    python forced_score.py
    cd ..
    python overview.py
    python viewer.py

Regenerating data with generate.py is optional. Do so in a fresh directory and check pixel hashes before comparing. Use the included arrays for exact replay. The input ZIPs contain the synthetic media and public inference scripts without the labels. **Colab.ipynb** runs both test sets. Only the L4 configuration was used here. An L4, A100, G4 or H100 is required by the guard. A GPU run consumes compute units. Extract new outputs into a clean study copy. Use import_gpu.py in each directory to check raw GPU archives.

For a fresh hosted study use a clean copy with no final, corrections, calls, budget or pilot folders. Store OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY in the process environment as required. Run **python hosted.py TAG** separately in each test directory for the desired tag. This incurs API charges. The tags are gpt, astra, claude, sonnet, gemini and neon. Existing complete decisions are skipped, so an interrupted study can resume without repeating them. A partially completed two-call trial may need to restart. Do not reuse results with changed prompts. Changing which models have completed changes the pooled scores. The static findings document describes the archived snapshot only.


## Supplemental checks

The three open models with frequent malformed or partial fixed-gate replies were evaluated separately using force.py. For these two-token trials the prompt requests a best guess. Each generation step permits only the token for one of R, G, B or Y. Repeated letters are allowed. The diagnostic uses the saved model-written program and output on D and E. The model's answer is regenerated. Run python force.py TAG for each of qwen25, qwen3 and qwen35 on a suitable GPU with the corresponding model weights cached and the primary logs present. Run python forced_score.py in each directory to score the diagnostic. The default Colab notebook covers primary trials. Scores from the supplemental code are separate.

To reproduce the moving answer-budget check, run python hosted.py sonnet budget inside Challenge on a copy that has the primary logs but no budget directory. This makes metered calls. The original interpreter source is in pilot/guarded_initial.py. To verify existing corrected decisions without new calls, use the offline scoring commands above. The main table uses the corrected interpreter, and all moving and open trials used that same correction from the start.

The initial Colab session ended before its second tier was backed up. Challenge/interrupted_session.jsonl contains only partial progress observations for that abandoned run. Telemetry is sampled with gaps. Analysis uses the successful second runtime's moving predictions only. Operating-system diagnostics can differ across the local OpenCV 4.13 and Colab OpenCV 4.14 environments. Each program's actual feedback appears alongside its saved source.
