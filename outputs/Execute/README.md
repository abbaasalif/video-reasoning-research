# Execute the temporal relation

The study tests two different problems. A model may struggle to find a scene. It may also find the right scenes and struggle to put them in order. Our operators test the second step separately, while the full system still depends on perception.

Start with **Study.html** offline and **Findings.md** for the interpretation. The local cache contains images of real people, including children. Keep it private. The archive contains no credentials. Running inference again can incur API and Colab charges.

## Evidence and provenance

We continued the existing Actor and Order experiments on the shared masked clips. The real test includes 104 questions over 68 videos from NExT-QA and Video-MME. The original benchmark subset contains 40 questions on 36 clips, including several questions about reactions and causes. The other 32 clips each have two machine-authored questions with the same four substantive options and opposite directions. The 32 clips are disjoint from the original clips. Each source contributes 16 pairs. Positions A through D are balanced within each source and direction. These clips have been used in development. The matched tasks and masked-video conditions are research diagnostics.

OpenCV reconstructed missing strips with nearby observed pixels, then indexed 128 views of each selected video. The builder checked each array against the Actor study SHA-256 digest. The study uses those cached reconstructions. Source frame neighborhoods may overlap across the reference. The time constraint applies to sample centers, so the views can contain content from the opposite side. All real inputs are silent JPEG sheets. Native video and audio performance may differ.

The system receives question text and options. The shared focus window uses a frozen estimate from GPT-5.4 mini, which previously searched 64 views and checked 16 nearby views without choices or keys. The focus arm therefore uses an external locator even for open-weight answerers. It reuses that stage of the earlier actor harness. It preserves full scenes and adds no box crops. The strict program uses only the evaluated model's own locations. Written reference phrases are supplied for both interventions. Question parsing is limited to a before or after cue, with an explicit clip-start flag for N057-8.

## How execution works

* **Direct** uses one call with 32 chronological samples in two numbered 4×4 sheets. Each tile has 224×126 image pixels. All answerers get the same JPEGs, with internal scaling determined by the model.
* **Focus** keeps 16 global samples and executes a strict before or after filter on the 128-view timeline. It selects eight nearest neighbors and spreads the other eight over the remaining eligible interval. It repeats eligible views at short boundaries and reports the number of distinct samples. The second sheet restarts time. Five questions have fewer than 16 distinct focused views. Global sampling, the prompt and the second sheet change together.
* **Strict** asks for the reference view and one view per substantive option on the original 32 samples. No direction is supplied in this prompt. Zero means absent. One map serves both questions of each pair. The executor chooses the closest positive candidate strictly on the requested side. It returns unresolved for a missing reference, no eligible candidate, an earliest tie or an invalid map. A clip-start query uses time zero. Single points cannot capture long events well. Why questions can have nonvisual choices. The strict arm is a diagnostic across all questions.
* **Selective** uses an unambiguous single eligible candidate for a matched ordering question. It can also use the nearest unambiguous event to fill a nonanswer on a matched question. It leaves original questions alone.
* **Retry** keeps the direct answer if it was a substantive letter. Otherwise it uses focus. **Hybrid** uses the sole eligible event on a matched ordering question, falling back to retry in all other cases. This makes hybrid and retry identical by design on original questions. **Backup** additionally tries an executable answer when hybrid is unresolved, excluding questions starting with why.
* **Controls** were added after seeing the Claude results. For every initial nonanswer, recheck uses the original images and a reminder to inspect them carefully. Forced and force_focus use that reminder, drop the cannot-answer option and request a best guess on the original or focused sheets. All methods retain the initial substantive answer. These controls test coverage and are exploratory. No correctness label triggers a retry.
* **Historical replay** uses the earlier Actor global32 answers for hosted models and Pro L4 global32 answers for open models. Those runs had a different sheet layout and prompt. Shared applies the selective rule with fresh Sonnet 5.6 event maps. Shared_rescue fills historical nonanswers on non-why questions from those same maps. This is a mixed system and uses no new inference from the historical answerer.

One main pass per checkpoint has 104 direct, 104 focused, 72 locator and 48 synthetic calls. Retry and hybrid are offline policies applied to these responses. A deployed retry could skip most second calls. Counting paid work also requires the locator and any controls. The primary and control usage is in usage.csv. Six additional Sonnet verification responses have separate usage records in long_sonnet.jsonl. Per-batch latency is repeated on each local batch row. Do not sum it to estimate GPU runtime.

## Scoring and uncertainty

All keyed real answers are substantive options. The extra cannot-answer option, a malformed response and an unresolved program all receive zero. API failures are separately recorded and never counted as model errors. The direct parser accepts a letter, a terminal answer line or a letter introducing an explanation. The original map parser accepts a numeric line of exactly the required length within 0 to 32. The secondary parser accepts a complete set of labeled rows in sequence. Both checks are recorded. The secondary parsing check is in formats.py. Failure categories describe outputs relative to answer keys. They do not establish a human-verified error in the video's reference time.

One paired unit is the same model and question across methods. Accuracy pools those units with equal weight, including all eight checkpoints for each question. The matched both-correct endpoint requires two different correct answers on the same video. The percentile intervals use 5,000 draws with replacement of whole clip IDs, keeping all questions, directions and model outputs together. The models are fixed. Intervals describe sensitivity to these clips, exclude model sampling uncertainty and have no multiple-comparison correction. Reported differences are percentage points.

The synthetic study reuses two 24-video development sets. Each has 12 schedules and their time reversals. The fixed gate asks for the last and first crossings around one flash. The moving gate asks for the second crossing on each side of the middle flash. The primary program reads the original OpenCV event lists, rejects tied ranks and orders the measurements exactly. Earlier lexical tie-breaking could score differently. The verifier sees restored frames, the tracking memo and the proposed two letters. Prior Y is raw masked sheets, D is model-written Python with OpenCV, E adds a hint, F is restored sheets and G adds the tracking memo. Those reference arms are historical.

The subsequent interpolation experiment estimates color and gate tracks on observed pixels, fills missing positions linearly, and estimates crossing times between opposite signed offsets. No future-frame restriction applies to trajectory fitting. It was developed after examining errors. The 120 new moving schedules use seed 751147 and independent masks starting at seed 9103471. The same generator and visual design limit generalization. Only code runs on those extra videos. The model verifiers saw the original program.

## Reproduce

From this directory, use Python with NumPy, OpenCV, Pillow and requests. The saved responses suffice to rescore. Run the commands in this order.

```
python check.py
python formats.py
python audit.py
python tables.py
python extra.py
python viewer.py
python validate.py
```

The viewer resolves images relative to its cache directory. The additional test regenerates its own clips in memory. Rebuilding the old motion predictions in interpolation.csv needs the sibling Order and Order/Challenge clip folders. The report records this particular run. If you change the study, update the text alongside new tables.

For a new masked video, supply four or five options without letters. Use the output of the earlier Actor locator with --track, or a time in seconds with --seconds. The latter is supplied evidence, unsuitable for a blind comparison if taken from an answer key. The CLI writes evidence only by default. The input needs at least 128 decodable frames.

```
python predict.py clip.mp4 my_run --question "What appears before the boat turns?" --reference "the boat turns" --seconds 12 --options pier lighthouse bridge beach --order-only
```

For offline decisions, add --outputs with a JSON file containing string fields direct, focus and locate. The locate string contains a reference index followed by each option's index. To call a hosted model explicitly, use --api with one of gpt, astra, claude, sonnet, gemini or neon. Keep credentials in environment variables OPENAI_API_KEY, ANTHROPIC_API_KEY or GEMINI_API_KEY. Only use authorized material. The command creates a new directory and refuses to reuse one.

To repeat the full hosted study, work on a copy with empty runs and controls directories. Run **python hosted.py TAG 0** followed by **python controls.py TAG**. Each adapter resumes by job ID and arm. The full Colab run uses the separate Execute-input.zip or a copy built with pack_input.py. Upload it as /content/execute-input.zip in a fresh supported runtime. Run boot.py, then control_gpu.py once six full files exist. Colab.ipynb bundles both steps. The scripts fetch pinned public weights. The original L4 run used torch 2.14.1+cu130 and Transformers 5.24.1. The Colab script installs bitsandbytes 0.51.0 for the smaller GPUs. Qwen4 uses llama.cpp b13681 with Q4_K_M weights and Q8_0 vision projection. Save sync.zip and check.zip before releasing the runtime. Import runs/*.jsonl and controls/*.jsonl respectively without overwriting unrelated files.

## Files

| File | Purpose |
| --- | --- |
| engine.py, policies.py, evidence.py, predict.py | Event operations, answer rules, exact model inputs and single-clip command |
| tasks.jsonl, queries.jsonl, requests.jsonl | Questions, source digests, sample times, reference status and label-free jobs |
| labels.jsonl, synthetic_keys.jsonl | Offline scoring keys kept out of model inputs |
| runs, controls, events | Responses, model revisions and provider error summaries |
| decisions.csv, results.csv, results_pairs.csv | Per-question decisions, subgroup counts and matched endpoints |
| control_decisions.csv, control_results.csv | Exact same-evidence and forced-choice comparisons |
| map_audit.csv, breakdown.csv, formats.csv | Failures, changes to attempted answers and parser sensitivity |
| synthetic_results.csv, synthetic_decisions.csv | Raw masked, Python and tracker comparisons plus verification |
| interpolation.csv, additional.csv | Post-development detector and independent generated schedules |
| replay.csv, historical.csv, historical_pairs.csv | Cross-model simulations with prior baselines |
| hardware.json, progress.jsonl, usage.csv | Device, checkpoint progress, call counts and token usage |
| build.py, freeze.py | Rebuild from sibling Actor, Order, Pro and local source caches. Not needed for saved inputs. |


