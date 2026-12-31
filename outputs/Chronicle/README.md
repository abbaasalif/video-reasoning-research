# Chronicle study files

[Interactive evidence · local archive](../../evidence/LOCAL.md) · [Findings](Findings.md) · [Tables](Tables.md) · [Methods](Methods.md) · [Locked protocol](protocol.md)

Extract the archive before opening Study.html. The viewer is local and needs no credentials. Select a question tag and clip. The five timelines seek to the stored observations. The tabs switch between actual model inputs. Replay a gap or an annotated action. To inspect an estimated return, choose an ID and enable Selected ID only. Overlays represent the persistent tracker regardless of the chosen sheet. A number reappearing on a different physical object is a tracking error. Check the source before treating a region ID as ground truth.

## Reproduce with saved responses

Work inside the extracted Chronicle folder. Keep an untouched copy. Exact file bytes, including line endings, matter to the integrity checks. The original local environment used Python with NumPy 2.0.1, OpenCV 4.13, SciPy 1.15.3, PyTorch 2.6.0 CPU, requests and markdown-it-py. Node runs the viewer smoke test. No API calls are needed for these commands. The first line verifies the archive before any regeneration.

```
python verify.py --manifest
python verify.py --replay
python evaluate_tracking.py
python analyze_ids.py
python probe.py
python actions.py
python finish.py
python sensitivity.py
python tables.py
python findings.py
python report_html.py
node verify_viewer.js
```

The replay test uses a renamed copy of r01, compares all selected frame numbers and JPEG hashes and checks that a mismatched record is rejected. Different decoder or numerical builds can change image hashes. The full tracking attribution pass decodes all source videos and can take several minutes. For score-only replay keep the included tracking CSVs and run finish.py and tables.py. The Node smoke test runs viewer behavior with a mock DOM. Browser video decoding and rendering are separate. The interpretation in findings.py is specific to the original study. Review it before applying it to different inputs or new predictions.

## Use on another video

```
python chronicle.py example.mp4 --out inspection
python recall.py example.mp4 inspection/records/example.json --at 6 --xy 0.45 0.5 --out review
python recall.py videos/r00.mp4 records/r00.json --id 0 --out review
```

The index JSON lists five sets of source frame numbers and content hashes of the sheets under cache. Record files store frame IDs, seconds, camera transforms, track observations, gap events, signals and weights. Track coordinates are center x, center y, width, height at 192 × 128. ID numbers start at zero within a clip. XY query coordinates are fractions of width and height. The retrieval output pairs full context with crops near track endpoints and gaps. A history file records video, track, observation and artifact hashes. Retrieval does not feed extra views to the completed evaluation. Use a fresh destination for another source with the same filename stem.

## Rebuild in a separate study directory

1. Copy the scripts, protocol.md, train, videos, annotations, labels.json, questions.json, boundary.json, intervals.json and the previous learned.pt checkpoint. Start with no existing locks, weights for the new matcher, index, cache, scratch data or responses. For the original previous-selector checkpoint use the supplied learned.pt. To separately retrain that older model, run traces.py then learner.py in its own directory. It uses different scratch files and its own training.json.
2. Run `python fit_tracks.py` and `python fit_tracks.py --fit` to create the association weights and training record from the 48 provided simulation MP4s. The code reads only training videos for optimization. The simulated inputs were rendered in the preceding Continuity study with MuJoCo 3.3.7 and Mitsuba 3.10.0. The rendered videos are the training source here.
3. Run `python run_index.py 3` then `python sources.py`. The launcher freezes a fresh study, indexes three shards, combines the bank and stages the 180 requests. The staging directory is ../../work/chronicle relative to the current directory, so use an isolated parent tree. To inspect the original artifacts without regeneration, use the offline steps above.
4. **New inference uses paid resources.** The hosted launcher `python start.py` uses OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY from the process environment. Use `python start.py gpt` for a single tag. Other tags are astra, claude, sonnet, gemini and neon. Each fresh tag sends 180 image prompts. Existing rows are skipped. Do not reuse a response directory after changing inputs.
5. For the open checkpoints use a clean Colab GPU with sufficient disk, CUDA PyTorch, Transformers, accelerate, Pillow, huggingface_hub, safetensors, requests and bitsandbytes. The runner can install missing num2words. Upload the staged part binaries, parts.json, boot.py and launch.py to /content. Execute launch.py once. The launcher checks hashes before the worker starts. The staged inputs exclude labels, tracking annotations and training data. Exact revisions are in prepare_gguf.py and open_vl.py. Fetch /content/sync.zip into ../../work/chronicle/sync.zip and run `python sync.py` periodically. Check progress.jsonl for exit code zero and verify 180 unique rows for every checkpoint before releasing the GPU. A zero exit status alone is insufficient.
6. Run the offline commands starting with verify.py without --manifest. Review and update the interpretation for a new run. Run `python bundle.py` to make a checked archive. Provider versions, libraries, GPU kernels and sampling can change results. Use the saved logs for the reported outcomes.

## Data and records

The real videos, questions and localized annotations are from [Perception Test by Pătrăucean et al., Google DeepMind](https://github.com/google-deepmind/perception_test), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Sources](sources.csv) lists original archive members, source IDs, frame counts, hashes, attribution and changes. We renamed the original videos and extracted selected annotation records. Frame sheets are resized, labeled and tiled. Viewer overlays are derived independently. The supplied question text and answer order are preserved, with option letters added.

The original selection scripts source_check.py, curate.py and fetch.py require the network, the authors’ hosted archives and the earlier project tree to recreate the historical boundary. These are provenance scripts. No redownload is needed. The included annotations and intervals.json were extracted from [the validation annotations](https://storage.googleapis.com/dm-perception-test/zip_data/valid_annotations.zip) by boxes.py and actions.py --extract. The all_valid.json SHA-256 was 05445b4a14a0d893017ffa2bf8ba530eb8874f27c6031ea45642818878a861e9. The original input models and the new association weights are frozen in [the lock](freeze.json). Third-party VLM weights and credentials are excluded.

| File | Contents |
| --- | --- |
| [Trials](trials.csv) · [Failures](failures.csv) · [Answer text and alternatives](mistakes.csv) · [Usage](usage.csv) | Predictions, truth, response validity, input hashes, changes against controls and available usage metadata. Original response records are in runs. |
| [Scores](scores.csv) · [Contrasts](paired.csv) · [Camera results](subgroups.csv) | Checkpoint and tag accuracy, paired changes, bootstrap intervals and explorations by camera. |
| [Clips](clips.csv) · [Exclusions](sensitivity.csv) · [Stability](stability.csv) · [Tag omissions](excluded.csv) | Gains, losses and robustness. |
| [Tracking](tracking.csv) · [Summary](tracking_summary.csv) | Detection, identity and controlled gap diagnostics by clip and camera. |
| [Link errors](id_errors.csv) · [Dense checks](dense.csv) · [Static check](probe.csv) | Additional diagnosis of expired or reassigned identities on the locked recordings. |
| [Actions](actions.csv) · [Coverage](coverage.csv) | Number of selected frames inside each annotated action. |
| [Training](training.json) · [Evidence](bank.json) · [Requests](requests.json) | Source digests, optimization trace, media hashes, frame numbers and exact prompts. |



