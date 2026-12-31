# Tracking and before/after reasoning

Open **Study.html** for the offline viewer or **Findings.md** for the compact results. Use the model and outcome filters to inspect changes. The direction switch shows a matched question on the same clip. The selected model and the letter key are shown above the actual inputs. The dark green tracking strips show retained boxes, not independently verified identities. The results and input archives include sampled views of people, including children. Keep them private.

## Run on a new clip

Use Python 3.10 or later with the packages in requirements.txt. Run from this directory. Supply a new output directory, a clip with at least 128 decodable frames, and four or five possible answers. Do not include option letters or the abstention choice. The program appends those automatically. The basic command stays offline.

    python -m pip install -r requirements.txt
    python predict.py example.mp4 new_run --question "What did the rider do after passing the flag?" --reference "the rider passes the flag" --options "stop" "turn left" "turn right" "wave"

The two sheets, request text and sampling trace appear in the specified directory. Times are encoded clip times. Add --boundary if the reference is the start of the clip. Optional paid modes send selected pictures and text to the chosen providers.

- **--locate** runs GPT-5.4 mini to search, verify and initialize the boxes. The local OpenCV tracker then produces the actor and tracked sheets plus tracks.json. Add **--api sonnet** to answer all three arms with Sonnet 5.6.
- **--retry --api sonnet** first asks Sonnet for the wide answer. Only an abstention or invalid answer triggers the three locator calls and the tracked second answer. The same approach works for any of the six hosted tags. The generated responses are in answers.jsonl. This mode gives Sonnet 4.6 and Neon the larger budget from the start. In the study, they received extensions only after unparseable length stops.
- Set OPENAI_API_KEY for the locator and for **gpt** or **astra**, ANTHROPIC_API_KEY for **claude** or **sonnet**, and GEMINI_API_KEY for **gemini** or **neon**. Store secrets outside the study. API use and Colab compute may incur charges.

## Reproduce and inspect

In a fresh copy, place the two frozen archives Actor-inputs.zip and Actor-video.zip next to the Actor directory. The viewer alone needs no extra files. These commands verify and score completed checkpoints without network access, from within Actor.

    python score.py --partial
    python route.py
    python control.py
    python video_score.py
    python tests.py
    python report.py

The --partial option skips a checkpoint without a full response file. Omit it to require all 12 image checkpoints and the additional Qwen4 video arm. Automated analysis includes paired bootstrap intervals, routing simulations, timing diagnostics and cost estimates. The prose in report.py includes case examples and the recorded retry-control numbers from this run. Review those manually for new experiments. The original input ZIPs are pinned in Colab.ipynb.

- **Colab-GGUF.ipynb** contains the high-RAM T4 runs for [Qwen4](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF) and [Muse](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-GGUF). These use the CUDA build b13681 of llama.cpp with CPU offload. The first attempted Muse run on T4 with Transformers FP16 and partial NF4 offload produced only replacement characters on 56 requests. It was stopped before scoring. Its outputs are preserved separately in failed/muse_fp16.jsonl. The script muse_low.py documents the attempted configuration. The initial GGUF formatting test also emitted internal recipient markers before a letter could be read, so the final Muse run uses the same direct assistant-to-user prefix as the smaller Transformers pilot design and returns raw output. See failed/muse_format.jsonl for the preflight. Do not combine this incomplete pilot with valid runs.
- **Colab.ipynb** runs public weights on the frozen stimuli, with no answer labels. Use a private session, select checkpoints in the first code cell, then download the resulting ZIP. Put its JSONL files in runs in a fresh copy. Open models use greedy generation and a cap of eight tokens. Checkpoint revisions, device, precision and library versions are recorded in each log. Model comparisons also reflect different image resizing, decoding, reasoning budgets and model scales.
- For a fresh hosted run, start with a separate clean copy containing the scripts, manifests and labels but no prior runs, repeat, extensions, events or pilot directories. Unzip Actor-inputs.zip to an input directory. Run **python api.py TAG path/to/cache** with the folder containing the JPEGs. The original pilot requests are excluded from accuracy. Rerunning resumes missing IDs. Run the same command with **--extend** to retry unparseable length stops once. Run **python second.py TAG path/to/cache** for the identical-image abstention control. Perform those steps for all six API tags before running control.py. Do not mix outputs across input versions.
- For dataset assembly, **python dataset.py** regenerates the 104 tasks and labels from the 40 original items and annotations.psv. The original answer letters come from the supplied data. New targets are balanced over A–D per source and direction, with two unrelated foils and E for insufficient evidence. Example slots are 1-based global views, not exact event boundaries. New clips are disjoint from original clips in this study. Prior inspection during development and machine-authored labels limit external validity.
- sources.json lists the [Drive sources · local archive](../../evidence/LOCAL.md) and digests. source_clips.jsonl and new_clips.jsonl identify selected video members. Use **python restore_data.py source_folder cache_folder** with both original video ZIPs to rebuild whole views and 128-slot banks. Run **python make.py cache_folder cache_folder cache_folder** to reconstruct the replays from frozen locator outputs. Run from a scratch copy with a separate parent directory, as this writes new archives there. Codec or OpenCV differences can affect hashes. To conduct new locator inference, use a scratch copy without the locator directory and run **python locate.py original_refs.jsonl cache_folder** then **python locate.py paired_refs.jsonl cache_folder** before make.py. This uses the OpenAI API. The answer sheets have no locator text, boxes or labels.

## File guide

| Files | Contents |
|---|---|
| tasks, labels, original, paired_refs, annotations | Question text, answer keys, reference phrases and example slots |
| requests.jsonl, native.jsonl | Prompt, arm, ID, ordered SHA-256 image hashes and valid choices |
| locator, tracks.jsonl, trace.jsonl | Locator prompts and outputs, candidate times, boxes, crop windows, tracking exits, decoded-frame provenance |
| runs, extensions, repeat, events, pilot | Raw answer records, budget retries, second wide pass, transport errors and connectivity checks |
| decisions.csv, scores.csv, effects.csv | Final choices, subgroup totals, changes in percentage points and clip bootstrap intervals |
| initial.csv, first_pass.csv | Initial outcomes before budget extensions |
| cases.csv, direction.csv, pairs.csv | Per-question transitions, direction-specific errors, both-correct, repeated letters and swapped answers |
| versions.csv | Within-family differences at fixed input. The model column here denotes the image arm, base and arm denote checkpoint tags |
| coverage.csv, localization.csv | Retained track samples and comparison with authored example slots |
| policies.csv, routing.csv | Offline simulations with the same observed answers. The full-track rule requires 16 magnified tiles |
| retry_control.csv, retry_effects.csv | Prospective repeat requests on the six hosted models after wide abstentions, compared with already collected actor and tracked responses |
| video_attempts.csv, video_changes.csv, video_pairs.csv | Coverage and paired changes for Qwen4 video versus wide sheets |
| usage.csv | Logged usage and approximate hosted cost. Colab charges are separate |

## Evaluation details

The study extends the [paper's cross-frame setting](https://arxiv.org/pdf/2602.11244#page=24) on a subset. The first global sheet is held fixed by hash. The wide replay samples dense indices 2, 10, …, 122, offset from the first grid. It is not an evenly spaced 32-frame stream. The phrase replay uses prior verified centers, rebuilt with the current prompts. The actor replay uses role-aware context from the question or a shared paired reference. It uses consecutive dense views for a visible match and stride two for a partial match. An absent reference falls back to wide. Tracking uses forward and backward Lucas–Kanade checks, motion consensus and patch correlation. Failed tracks are not linked across cuts. Each magnified tile contains the visible boxes plus context. No biometric identification is used.

The [Qwen4 video path](https://huggingface.co/blog/qwen4) uses the Q4_K_M GGUF plus the Q8_0 projector. The Qwen4 runner joins the frozen JPEGs in an MP4 container without re-encoding them, verifies the count with ffprobe and provides the file through the runtime's video input. The separate Transformers runner qwen4.py for the official FP8 model is an untested alternative for a larger GPU and is excluded from the results. The input consists of the ordered 32 restored 224 × 126 frames at indices 2, 6, …, 126, without audio. The GGUF runtime controls internal video sampling. The separate Transformers runner checks for 16 temporal pairs. This tests a video encoder on a normalized sample sequence. It does not test unmodified MP4 playback, original duration or audio.

Scoring accepts a standalone answer letter, a terminal explicit answer, a leading option with punctuation, or an exact option on a completed final line. It counts invalid and abstaining outputs as incorrect. All contrasts pair question IDs and sample clips with replacement 5,000 times, keeping related questions and all models together. No labels are provided to the retrieval stages. No model is trained. Comparisons with public leaderboard scores would be misleading.

The estimated USD rates per million ordinary input, cached input and output tokens are 0.75 / 0.075 / 4.5 for GPT-5.4 mini, 8 / 0.40 / 40 for [Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) with an extra 2 per million written cache tokens, 3 / 0.30 / 15 and 2 / 0.10 / 10 for [Sonnet 4.6 and 5.6](https://platform.claude.com/docs/en/about-claude/pricing), and 0.30 / 0.03 / 2.50 and 3 / 0.15 / 15 for [Gemini Flash-Lite and Neon](https://ai.google.dev/gemini-api/docs/pricing). Estimates use logged tokens. They do not include unlogged timeouts, taxes or credits. No credentials are included.


