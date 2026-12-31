# Intervals, identity and abstention

This folder contains a private extension of the Execute and Actor studies. Open **Study.html** locally to compare individual inputs. The source clips and their sampled images include people and children. Keep the archives private. No API credentials are included.

## Design

The study uses the same cached, masked and reconstructed NExT-QA and Video-MME clips as the prior experiment. The local builder verifies the digest of all 68 arrays. The earlier OpenCV reconstruction filled missing strips from nearby frames. A sample center on one side of a boundary can contain pixels from the other side. Timestamps refer to the encoded videos. The models receive silent contact sheets. These development results do not represent native-video or official benchmark scores.

There are 40 selected original questions and 64 paired questions authored in the earlier study. The 32 pairs are disjoint from the 36 original clips. Original NExT-QA contributes 36 items and Video-MME four. There are four original before items and 36 original after items. Each source contributes 16 pairs with common choices and a changed correct letter when the direction is reversed. In this part every key is substantive. The answer choices also include cannot answer. The tests with genuinely missing information are reported separately.

### Real-video runs

Each evaluated checkpoint gets the following five conditions on the same 104 questions. The answerer never sees the scoring files. All runs retain raw outputs and exact prompts.

1. **Direct** uses the prior two 4×4 global contact sheets, 32 chronological views. The direct responses are fresh.
2. **Point**, called focus in CSV files, repeats the prior retrieval condition using the stored GPT-5.4 mini reference position. The first 16 views cover the whole video. The second 16 are restricted to the side of the point requested by the question.
3. **Interval**, called extent, grows a contiguous interval around that point using visual change and distance to the initial sample, capped at eight slots on either side. The second sheet starts strictly before the estimated start or after the estimated end. The display order is chronological. The sampler takes eight near views and spreads the remaining eight across the eligible timeline, repeating views if the available interval is short.
4. **Tracked**, called persist, uses identical prompts, timestamps and global frames to Interval. The only change is the inclusion of tracked actor and object outlines on the second sheet where available. Yellow marks the subject and cyan the object. The rendering changes 65 of 104 questions. Even identical API requests may yield different responses. The marked and unmarked subsets are split in the tables.
5. **Visual search**, called semantic, is an exploratory follow-up motivated by the interim timing results. SigLIP2 compares the event phrase with 64 samples, excluding the choices. A three-sample smoothed similarity and weak prior on the original point locate the event. A threshold around the peak estimates its duration. The clip-start question stays fixed. The new window uses the existing tracks at their original times. The optional similarity threshold of 0.75 for box recovery rejected no candidates. No annotation enters these requests. Because the window changes, the set of visible outlines can change too.

The point and initial boxes came from the previous GPT-5.4 mini locator, which searched 64 views and verified a local window without answer choices. This is a shared dependency of the focused conditions, including open checkpoints. It was not rerun. Persistent tracking uses bidirectional optical flow, round-trip point filtering, appearance checks, a gallery retaining the seed and a recent reliable patch, and an expanding search for a unique match after losing a target. Each seed covers up to 36 slots each way. No box is drawn while lost. This associates regions within a clip and does not identify individuals across videos.

Retry policies operate offline on the fresh standalone responses. They keep any substantive direct choice. A refusal, cannot-answer letter or invalid reply triggers the specified alternate condition. No key is consulted. This can improve coverage on answerable questions and is unsuitable by itself as a policy on unanswerable cases.

### Timing and identity audits

Two separate calls per event used Sonnet 4.6 and Sonnet 5.6 with 64 uniform samples and an event phrase. Neither pass saw the other response, any predicted timing, answer options or scoring key. These annotators belong to the same family and also answer the questions in separate calls. Their errors can be correlated. These are model labels with no independent human validation. Each pass returns one continuous interval with clear, partial or absent status. Repeated actions, small subjects and strip artifacts can make several intervals plausible. N057-8 refers to the clip start and is excluded from the annotation comparisons.

A one-based interval [a,b] on 64 samples becomes the inclusive zero-based [2a−2,2b−1] on the 128-slot grid. The Jaccard overlap in time, or tIoU, divides the number of shared slots by the size of the union. Agreed cases have two present annotations with tIoU at least 0.50. The comparison interval averages each endpoint, rounding down. We also compare against each pass separately and a fixed ±4-slot window. The single-point method mechanically has little overlap with long intervals. Endpoint errors use the mean absolute start and end differences in slots and in encoded seconds. Purity is the fraction of the 16 focused sample centers on the requested side of the agreed interval, including repeats.

For the third review I inspected separate 32-sample sheets of the 32 paired clips, with event phrases and without consulting either pass's per-event timestamps. I had seen study context, examples and aggregate statistics. This is an additional assistant review, not a human annotation or a completely blind third annotator. Endpoints map to four-slot bins. I marked one event unresolved and kept it out of those metrics. See third.csv and review/. All uncertain and conflicting observations remain in the raw data.

For each predicted re-entry, both Claude annotators saw a seed image with its box and an unmarked later or earlier frame. The second box was hidden. They could return a normalized rectangle or mark identity unavailable. The primary audit first requires agreement on the new box at spatial IoU ≥0.50. A tracker candidate is supported only if its IoU with each of those boxes is also ≥0.50. Other categories reflect ambiguity, disagreement, or box mismatch. This sample measures only proposed recoveries. It does not estimate recall or identity switches on the whole dataset.

The separate occlusion stress test uses a synthetic textured target, an interruption of three to seven frames and a distractor. Each seed has both a return and a no-return version. A hit requires at least one post-gap box with IoU ≥0.50. A false track means any predicted post-gap box on a no-return clip. The follow-up scale-pyramid matcher uses the original template at five scales and a stronger peak threshold. It was developed after observing errors on seeds 0–59 and compared on seeds 60–119. Its results are a code-only test under this generator. It was not used in the real-video answer runs.

### Unanswerable and synthetic tasks

The visibility experiment uses 32 shuffled sequences of eight distinct stills selected for visual diversity from the 32 real paired clips. This controlled manipulation removes the original chronology. Each sheet contains two completely hidden positions. A separate sheet shows the reference and four possible shot images. One neighbor of the reference is visible and the other is hidden. Each sequence yields two otherwise matched questions. A swap of the hidden positions produces identical input bytes but two different correct hidden choices. E is the only justified answer in that case. Equal numbers of before and after questions are hidden for each source. The visible keys are balanced A through D. This tests unavoidable missing evidence and adjacent-shot reasoning. It does not measure naturally ambiguous benchmark questions.

The direct model sees both sheets. The assisted model also receives the reference position and requested position from image matching without being told visibility or a choice. Guarded is an offline rule that returns E when the requested tile is detected as hidden, otherwise retaining the assisted response. The separate pixel solver also compares a visible tile directly with the choice thumbnails. It knows the layout and mask style. Never combine these results with the original benchmark questions.

For controlled disk motion, 24 fixed and 24 moving trials consist of 12 schedules per tier plus time reversals. The improved OpenCV program from Execute interpolates missing positions and orders crossings. The model receives the restored images, measured events and proposed answer. It may correct the proposal. A hit needs both ordered letters. Invalid formatting counts as a miss. This is a new verification run on previous development cases.

## Scoring and reproduction

One matched comparison uses the same model and question in each condition. CIs are paired percentile intervals over 5,000 bootstrap samples of source clip IDs. All models and directions for one clip stay together. Models are fixed. There is no adjustment for multiple exploratory comparisons. Each arm is scored separately. Both requires correct answers in both directions for a model–clip combination. Missing endpoints are excluded, and malformed completed responses score zero. Raw rows preserve checkpoint names, revisions, stop reasons and outputs.

For offline analysis run these commands inside this directory with Python, NumPy, requests and OpenCV. No model credentials are needed.

```
python intervals.py
python reentry.py score
python score.py
python evaluate_search.py
python diagnostics.py
python tables.py
python viewer.py
python validate.py
```

Run **python occlusion.py** and **python multiscale.py** to regenerate the exact-box stress tests. The saved request images and hashes suffice to replay inference. Building inputs again from the original frame arrays requires the existing work/actor and work/adapt caches plus sibling Execute, Actor and Order folders. real.py, gap.py, assemble.py and semantic.py are the builders. Tracking and window selection are in persistent.py and semantic.py. Version differences in OpenCV or JPEG encoding may alter hashes.

A paid rerun must use a separate copy with empty runs/ and followup/ directories. Set the applicable OPENAI_API_KEY, ANTHROPIC_API_KEY or GEMINI_API_KEY outside the project. Use **python hosted.py TAG 0** for the primary suite and **python followup.py TAG 0** for the exploratory pass. Accepted tags are gpt, astra, claude, sonnet, gemini and neon. The two annotation programs have separate output paths. Existing responses are resumed by job ID and condition. Use only material authorized for the chosen provider.

For Colab, create the three label-free ZIPs with **python bundles.py**. Upload Intervals-input.zip, Semantic-input.zip and Search-answer.zip as /content/intervals-input.zip, /content/semantic.zip and /content/search-answer.zip. Run Colab.ipynb in order on a fresh supported GPU. Download sync.zip, similarities.json and check.zip. The first contains primary runs and the last contains followup/. Search-answer.zip uses the saved locator outputs. To regenerate it from a new similarities.json, use semantic.py with the original 128-slot caches. The inference run used an A100 80 GB, torch 2.14.1+cu130 and Transformers 5.24.1. Qwen4 uses llama.cpp b13681 with Q4_K_M weights. Muse uses BF16 on this GPU. See usage.csv and search_usage.csv for exact revisions.

## File guide

| Files | Contents |
| --- | --- |
| requests.jsonl, extra.jsonl, cache/ | Every answer prompt and exact model image |
| runs/, followup/, events/ | Raw model outputs and status summaries |
| intervals.csv, intervals.jsonl, review_intervals.csv, timing_summary.csv | Independent event intervals, timestamps and comparisons |
| annotations/, annotation_media/, blind.jsonl, audit_jobs.jsonl | Annotation responses and exact input evidence |
| trajectory.jsonl, selection.jsonl, retrieval.jsonl | Per-slot boxes, lost states, intervals and retrieved windows |
| reentry_audit.csv, reentry_filter.csv | Identity checks and crop similarities |
| gap_keys.jsonl, gap_predictions.jsonl | Paired underlying orders and pixel measurements |
| real_scores.csv, search_scores.csv, gap_scores.csv | Per-checkpoint counts by split, with separate effects files |
| decisions.csv, search_decisions.csv, gap_decisions.csv, motion_decisions.csv | Per-question outcomes |
| coverage.csv, usage.csv, search_usage.csv, progress.jsonl | Endpoint status, usage and GPU checkpoint history |


