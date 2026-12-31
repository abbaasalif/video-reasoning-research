# VSTAT clip study

Start with Study.html in this directory and Findings.md for detailed results. Keep relative paths intact. All clips are in videos/. Clip names combine the source task with the first four digits of the official ID. Labels, questions, source paths and agent-panel membership are recorded in questions.json. sources.csv records the SHA-256 digests. Data are from [VSTAT](https://huggingface.co/datasets/nyu-visionx/vstat), Sihyun Yu et al., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include renaming and subsetting source clips, making contact sheets and inspection crops, adding track markers and computing logs and predictions. No YouTube files are included.

## Reproduce without paid calls

Use Python with NumPy, opencv-python and requests. Tested with OpenCV 4.13.0 and NumPy 2.0.1. Run commands from the extracted directory.

1. Run `python report.py` for offline scoring and report generation using saved responses. predictions.csv has 184 deterministic decisions and 612 completed model answers. metrics.csv gives counts per task and model. The supplemental 18 responses in examples/ are separate. Six empty responses in runs/ were superseded by the nonempty retries/ records. Both are retained. report.py creates the report from frozen text and recomputes tables for this run. Edit narrative and fixed sample sizes before using it with other data.
2. To replay detector and state logic on saved measurements run `python run.py` and then `python report.py`. The dense features in measure/ come from the full videos. The matched features are regenerated directly from cache/ sheets. tracks/ contains rest indices, tilt sequences, swap events and estimated positions. Frame indices start at zero. Dense real cup indices use every other frame starting at zero. Synthetic cup coordinates are 160×160 and real coordinates 384×216.
3. For fresh measurements, work in a copy without measure/. Use `python prepare.py`, `python features.py`, `python hands.py`, `python run.py`, `python figures.py`, then `python report.py`. The release contains the MP4s. If missing, `python download.py` reads the included manifest and downloads the public files. Compare against sources.csv before recomputing. Frame decoding and JPEG bytes can vary across builds. For diagnostic crops, create a writable ../../work/vstat directory, run `python audit.py` and copy its three check images here.

## Method

Two development clips per category, synthetic 0001 and 0002, real 0002 and 0003. The 24 question panel takes each task’s official agent-test item plus the last five remaining non-development IDs by release order. Eight development, 24 panel and 128 additional clips partition the source subset. Real 0001 was inspected in setup. No random or representative sample is claimed.

Each direct trial receives three 5×4 JPEG grids with 60 frames evenly spaced between endpoints. Sheet cells are 208×208 for synthetic footage and 256×144 for real. Time increases along rows. Each log trial receives only automatically derived text and the original question. No key, numeric score or source identifier is passed to the API. The supplied starting corner, fixed die opposite pairs and synthetic cup initialization are task knowledge. Scoring uses the terminal integer or chosen letter mapped to position, accepting explicit terminal position names. All programs are at the top level.

## Optional metered replication

Use a clean copy with empty runs/, retries/, examples/ and events/ directories. Keep requests.jsonl and examples.jsonl from this snapshot. Set OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY in the process environment. For each tag, run `python hosted.py TAG 0`, then `python figures.py TAG 0`. Run `python retry.py TAG 0` once only for empty token-limited responses. Repeated hosted runs resume by ID and arm. For changed prompts always start in a clean run directory. These calls cost money. Raw responses include model identifiers, stop reasons, usage, timing and prompts. Exact request fields are in hosted.py and transport.py.

| Tag | Requested API ID | Setting |
|---|---|---|
| gpt | gpt-5.4-mini-2026-03-17 | none |
| astra | gpt-6.3-astra | low |
| claude | claude-sonnet-4-6 | temperature 0 |
| sonnet | claude-sonnet-5-6 | low |
| gemini | gemini-3.5-flash-lite | minimal |
| neon | gemini-4-neon | low |

Primary caps were 2,048 for GPT and 4,096 for Claude and Gemini. Empty Neon calls were retried at 16,384. No tools were exposed. The paper's own agent list is available [here](https://huggingface.co/datasets/nyu-visionx/vstat/blob/main/agentic_test_qa_list.json). Only four of those items are used. This is a separate implementation inspired by the paper, with one run per input and different checkpoints and sampling.

