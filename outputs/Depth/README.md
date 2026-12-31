# Temporal reasoning with overlapping intervals and persistent identities

[Results](Findings.md) · [Interactive trial viewer · local archive](../../evidence/LOCAL.md) · [Tables](Tables.md) · [Completion by checkpoint](completion.csv)

## Scope

This is a synthetic text-only diagnostic. Every call supplies the complete timestamped log. No images, external tools, prior conversation or model-generated annotations enter the prompts. The experiment asks how well models execute temporal operations when perception is removed. Results are specific to the tested templates, checkpoints and decoding settings. They are unrelated to official video benchmark scores.

The main set has 24 independently generated scenarios. Each yields a 32-row prefix and a 96-row extended log. Each 32-row block contains 24 signals and eight exchanges. The same four people remain present. Each person has exactly one key, and each key has one holder at any instant. A signal interval includes its start and excludes its end. Swaps apply at their timestamp. Signals from the same sender can overlap. Swapping while a signal is active does not change its sender.

The generator samples until all queries can be constructed. This conditions the set on having nontrivial chains, intersecting intervals and ambiguity controls. The two lengths of a scenario are dependent. For the main questions the target events, reference times and reasoning burden may differ with length. We also tested a separate fixed-question extension to estimate the impact of irrelevant context. We did not optimize questions against model responses.

## Trial counts per checkpoint

| Group | Count | Design |
| --- | ---: | --- |
| Primary | 480 | Ten operations × 24 scenarios × two lengths |
| Edited exchange | 48 | One exchange partner changes, so the final holder must change |
| Irrelevant suffix | 48 | Original before and after questions with 64 later records appended |
| Assistance | 144 | Three interventions on each of 48 joint questions |
| Separate follow-up | 120 | Five questions × 24 fresh 192-row scenarios |
| **Total** | **840** | **10,080 unique checkpoint trials across 12 models** |

Each prompt supplies five shuffled options including undetermined. Uniform guessing scores 20%. Ignoring undetermined and guessing a person uniformly scores 22.5% in expectation on the primary set, where one in ten questions is actually unresolved. Option order is held fixed inside matched comparisons. Explicit answer choices, repeated templates and chances of selecting the right person through a different route limit interpretation.

## Ten primary operations

* **Lookup** reads the sender directly at one start time.
* **Before** selects the fourth latest end at or before a reference start. **After** selects the fourth earliest start at or after a reference end.
* **Between** ranks only signals fully contained between two derived boundaries.
* **Overlap** maximizes intersection duration, with ties broken by earliest start. Every reference has at least three positive overlaps.
* **Identity** follows one key through eight or 24 exchanges among all participants. The queried key changes hands at least four or eleven times respectively. The edited partner probe holds the initial state, question and choices fixed and requires a different answer.
* **Nested** locates the third or tenth occurrence of one signal type, finds the second event of another type after it ends and selects the last-ending signal of the third type with positive overlap.
* **Joint** locates two events and tracks the key held by the first sender at the first start through the second end. The second event is the third or eighth eligible occurrence. The queried key must change hands at least three or six times and must finish with a different person.
* **Same answer** and **ambiguous** give exactly two possible signal references. In the first, both imply the same final owner. In the second, two different final owners remain possible, so abstaining is required. Half of each group has the same sender for both candidates. This prevents sender equality alone from deciding answerability.

The joint probes provide verified times of the two selected signals, the owner state after every exchange, or both. They do not mark the key to follow or explicitly name the answer. The state annotation can lengthen the prompt. The times are computed from the query program, so this tests the value of accurate intermediate information. It does not measure a trained retrieval system.

## Exploratory 192-row follow-up

We added this set after noticing equal-duration mistakes during the initial run. It uses fresh logs containing 144 signals and 48 exchanges. We selected one exact tie and one one-unit margin among the top two overlapping signals, with different senders and at least six overlaps. Ties use the earlier start. The two references can differ in other properties.

Each scenario also tests a 400-unit time window. **Active time** takes the union of each sender's signal intervals within the window. **Live key** accumulates one point per time unit for the key held by each active sender at that instant. A swap can change the scoring key in the middle of a signal. Repeated overlapping signals from the same sender contribute once. The assisted variant gives scores per key in four disjoint 100-unit blocks. It leaves addition, comparison and tie handling to the model. A tie for the highest total requires undetermined. The aid is a deterministic partial calculation using the known task structure.

## Independent verification

The generator uses direct interval filtering, forward exchange simulation and integer time stepping. A second implementation reads only the rendered prompts. It uses SQL for event selection, discrete set intersections for durations and reverse traversal for ownership. On the follow-up it partitions time at all boundaries and swaps, then multiplies each active segment by its duration. Both implementations agreed on all 840 answers. We also checked the times, key annotations, subtotal hints and matched controls. This is independent algorithmic verification against a defined simulator. No human timeline annotation is claimed.

## Models and scoring

The same six hosted and six open checkpoints as the previous timeline experiment were used. See usage.csv for exact checkpoint IDs and revisions. The main figures use the original response. Invalid or truncated replies without a final option count as errors. The parser takes the final option letter, including an explicit terminal answer or a letter followed by an option name or color. It never scans intermediate reasoning for a correct choice. The raw generations are retained locally. The measurement does not require generated explanations or correct intermediate timestamps.

GPT-5.4 mini used no reasoning effort and GPT-6.3 Astra used low effort. Both had 2,048 output tokens. Claude Sonnet 4.6 used temperature zero and 5.6 used low effort. Both had 4,096 tokens. Gemini Flash-Lite used minimal thinking and Neon used low thinking, with 4,096 tokens. The Gemini budget includes thinking tokens. Provider-reported cutoffs were rerun for sensitivity only, with 16,384 tokens for Claude and Gemini or 8,192 for GPT. We retained the first completed retry per cutoff. Transport failures may lead to additional API attempts. Raw first-pass scores and the longer response results are reported separately. The token table counts provider-reported tokens of recorded responses, not charges for possible failed attempts.

The open checkpoints used greedy single-letter decoding on the Colab A100. Qwen4 used a llama.cpp grammar with Q4_K_M weights. Muse used NF4 on the 40 GB GPU. Transformers checkpoints allowed only valid next-letter tokens. This limits external computation in the response, as in the earlier open-model comparison. Cross-model rankings mix different budgets, quantization and inference engines. Compare conditions within checkpoints first.

Effects use 10,000 paired bootstrap resamples of the 24 scenarios, preserving all lengths and associated questions inside each cluster. Pooled estimates keep the checkpoint set fixed. The separate follow-up uses its own 24 clusters. Intervals describe variability of this generator only. Small samples, multiple comparisons, chance guesses, template dependence and perfect-score ceilings warrant caution. Observing a wrong letter can identify a failure pattern but cannot establish the model's internal algorithm.

## Files and reproduction

* logs.jsonl, labels.jsonl and requests.jsonl store the main world states, targets, and exact inputs. The stress_* files cover the follow-up. Model calls see the prompt only. The order array maps A through E to people, keys or the question mark for undetermined.
* all_trials.csv and failures.csv link every ID to its answer and stop status. The primary flag selects the 480 main questions. Use the question's kind to isolate the controls. The budget and cutoffs tables distinguish observed accuracy from the longer-retry sensitivity.
* scores.csv and effects.csv cover the first 720 trials. stress_scores.csv and stress_effects.csv cover the last 120. The effects table gives paired corrections, losses, both-correct and unchanged choices. Its scale contrast uses the same scenario but different queries, while suffix repeats the exact same query.
* tracks.csv, overlaps.csv and references.csv contain traceable failure evidence. all_usage.csv and token_use.csv give observed token use. The viewer operates locally and embeds every prompt and parsed decision.
* runs/, stress/ and retries/ preserve raw responses. events/ records provider errors. Distribute the smaller dataset-only archive if raw responses are unnecessary.

Use Python 3.10 or later with NumPy and requests. The following offline commands run from the study directory and use existing predictions.

~~~sh
python verify.py
python -c "import stress; stress.check()"
python score.py
python detail.py
python run_costs.py
python tables.py
python viewer.py
node viewer_test.js
python validate.py
~~~

To regenerate the frozen inputs, use python build.py then python verify.py and python stress.py. The last script also builds the follow-up archive. Input generation uses fixed Python random seeds. Use the saved JSON Lines to avoid differences across library versions.

Fresh inference incurs charges. Use a clean directory for new predictions. Supply the applicable provider key in the environment. Run python hosted.py TAG 0 and python stress.py TAG, using the hosted tags in completion.csv. The optional python retry.py TAG runs unrecorded token cutoffs. For open inference build both archives with python pack.py and python stress.py. Upload to /content/depth-input.zip and /content/depth-stress.zip in the same private Colab GPU runtime. Run boot.py followed by boot_stress.py in that order. Download /content/sync.zip and /content/stress.zip. Run python import_gpu.py followed by the two archive paths. The input archives exclude target files, raw results and credentials.

## Runtime record

The open runs used one NVIDIA A100-SXM4-40GB. Colab reported 265.96 compute units before allocation and 260.98 after release, a balance change of 4.98 units. Zero assignments remained. API usage is listed separately. A Claude retry timed out before returning a result. The worker was stopped and restarted with a longer network timeout. All 33 provider-reported cutoffs have a recorded longer response. One longer response also reached its token limit.
