# Following a key through time\n\n## Scope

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

## Files

Use requests.jsonl for 720 base and control prompts and stress_jobs.jsonl for the 120 follow-up prompts. Feed only the prompt field to a model. Join on id to labels.jsonl or stress_labels.jsonl after predictions are frozen. The order array maps letters A through E to the four people or colors and the special value ? for undetermined. The target is the correct letter. logs.jsonl and stress_logs.jsonl contain interval and exchange rows for custom analysis. The edit field contains the altered log only used by the edit query.

The main kinds are lookup, before, after, between, overlap, identity, nested, joint, invariant and ambiguous. The matched probes are edit, times, states, both, suffix_before and suffix_after. The follow-up kinds are tie, near, union, live and blocks. Keep all requests from one scenario in the same data split. Use separate scenario IDs for the main and follow-up sets. For evaluation this published set is a development benchmark, since the follow-up was motivated by the initial results.

The frozen files require no API or video assets. Run python verify.py and python -c "import stress; stress.check()" in this folder to verify the two sets offline. The Python standard library suffices. The stress module also contains an optional runner used in the full study, which is not required for checking these inputs.
