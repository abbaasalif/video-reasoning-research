# E37 · Reproduce the event selection study

Open [the interactive report · local archive](../../evidence/LOCAL.md) for the result, or [read it as Markdown](Findings.md). The [case viewer · local archive](../../evidence/LOCAL.md) runs offline with JavaScript. Keep the `sheets` directory beside the page. It contains images from real recordings. Keep this research package local.

## Check one decision

Open [R001, earlier start · local archive](../../evidence/LOCAL.md). Find the two IDs named in the question. Z starts at frame 62 and M at 436. Ignore the third action S. The correct earlier event can be reported as Z, row 2 or choice B. The table shows the scores after each answer is decoded to an event. Select an answer to see its exact prompt, legal alternatives, raw next-token scores and unrestricted first token. A star marks an exact score tie. The question can also have a real equality, for which X is correct.

Switch to the later start, reverse the same 15 sampled views or exchange the two IDs. A reversal changes the correct start winner here. A rename changes its ID while preserving its identity. The viewer shows the used images, summaries and source ranges. The model saw separate images and the prompt in the inspection panel. It never saw the viewer’s colors, time bars, correctness marks or reference columns.

## Replay without a GPU

Extract the archive with its directory structure intact. Use Python 3.10 or newer with NumPy and markdown-it-py. The checked environment used Python 3.10.9, NumPy 2.0.1 and markdown-it-py 4.0.0. The short check uses only the Python standard library. Run from `outputs/Relations`.

```sh
python -B replay.py --check-only
python -B replay.py
```

The short command verifies the release digests and runs the independent recount in `research/relations_check.py`. It derives reference quantities from published timestamps, reads the actual prompts, checks the randomized code maps and recomputes primary outcomes, changes and adjusted tests. It imports no experiment scripts and makes no requests to a model.

The full command additionally creates a fresh temporary study directory. It starts with the original compressed Colab records, rebuilds `predictions.jsonl` and the analysis, regenerates both HTML pages and compares all file digests with `manifest.json` from the release. It leaves the release untouched. Allow a few hundred MB of temporary space. Keep Python assertions enabled. [Replay code](replay.py) · [Packaging code](bundle.py)

For an independent manual check, use [choices.csv](choices.csv) and [programs.csv](programs.csv). Group by `id, mode, field, request`. Select the maximum logit among the legal tokens, taking the first on a tie. Interpret a code using the table in that exact request. A pair gets one point only if both `min` and `max` pass. Count one recording once per presentation and relationship. The four core presentations contribute 12 such pairs per video.

## What is in the data

The 144 videos come from the validation split of [Google DeepMind’s Perception Test](https://github.com/google-deepmind/perception_test), distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected and resized frames, reversed playback in designated trials, recomputed the timing summaries, assigned labels and wrote new questions. This is a study on a selected subset. It does not report the dataset’s official task score.

- [Census](census.json), [eligible videos](eligible.csv) and [selection code](panel.py) cover the selection rule. All 388 [earlier project recordings](prior.csv) from the same dataset were excluded. [Source checks](source_check.json) verify the original MP4s against 965 prior digests. [Screening notes](screen.md) explain near matches, including two videos from a similar kitchen setting. Familiar settings and pretraining exposure remain possible.
- [Sources](sources.csv) lists the recording identifiers, hashes and credits. [Selected records](selected.json) contains the source action annotations and original frame rates. Counts are intervals of a given action **type** across objects. They are not counts of unique people, objects or tracked identities.
- [Samples](samples.json) gives the 15 source frame indices, timestamps and JPEG hash for each video. [Frame preparation](material.py) places images in a 5 by 3 sheet in forward order. The reader crops the sheet back into individual 192 × 128 frames. The sample includes the endpoints and the midpoint of each selected occurrence. It therefore uses privileged annotation information even when the numeric log is absent.
- [Code assignment](assign.py), [original codes](codes.csv) and [reader inputs](inputs.json) map the action names, IDs, rows and letters. `repeat` denotes the repeated action, `single` its main comparison and `other` the third action. The equal-count questions compare `single` and `other`. The ID identifies a type within a recording. Using the row asks for a table position, which is randomized independently of chronology.
- [Reference code](references.py) reconstructs the frame sets of all occurrences. [Preflight](preflight.json) records the SHA-256 digests of the 94,464 scheduled requests and source files before reader inference. [Original plan](protocol.md) · [Secondary checks](diagnostics.md) · [Timing and code checks](preflight.py)

The original 144 MP4s, source archive, prior project banks, Colab login and model weights are external to the release. [Retrieval](fetch.py) uses the recorded member offsets in the official validation archive. [Original inventory check](inventory.py) additionally uses the earlier project banks. Run these source checks in a full project copy. The offline recount and replay have no such dependency.

## Request and output keys

| Key | Meaning |
|---|---|
| `id` in the first column | Anonymous recording R001 through R144 |
| `mode` | `forward`, `reverse`, `renamed` and `reverse_renamed` are primary. `rows`, `letters`, `paraphrase`, `mentions` each change one feature of the forward reference. `tie` and `tie_reverse` are separate count checks. |
| `field` | `start` is the first frame starting from zero. `length` sums inclusive frame counts across intervals. `count` is the number of intervals. |
| `request` | `min` asks earlier, shorter or fewer. `max` asks later, longer or more. |
| `stage` | One independent call. `id`, `row` and `letter` ask directly. `given_` supplies the correct title. `recipe` specifies the calculation. `text_` removes images. `visual_` removes the numbers. `wrong_id` supplies the opposite title. |
| `field`, `operator`, `input1`, `input2` as stages | Qwen selects the quantity and min or max, then copies each argument in separate calls. `args` accepts either order. `ordered` requires the requested order. `exact` requires the correct field, operator and unordered pair. |
| `program` | Result of executing all four choices. The same valid result can be converted deterministically to ID, row or letter. Invalid duplicate IDs fail. A correct result may still use an incorrect program. |
| `fix_` and `reference` | Post-inference substitutions of true components. These are diagnostic ceilings with privileged information. They cost no additional model calls. A single substitution can lose a previously correct answer. |
| `agreement` and `all_forms` | The three direct outputs decode to the same value, or all three are correct, respectively. `given_agreement` and `all_given` are the analogous results when the title is supplied. |
| `correct`, `both`, `strict` | Counts of correct individual answers, both polarities correct and all presentations correct for a recording and relationship within a scope. The core strict measure requires all eight answers. |

The primary `core` scope contains 3,456 individual questions or 1,728 opposite pairs. There are 432 recording and relationship combinations. `standard` uses the two playbacks with unchanged IDs and has 864 pairs for matched controls. `main_all` includes four additional edits and has 3,456 pairs. `tie` has 288 pairs. These scopes overlap. A question can lead to 11 or 18 decisions.

## Evidence and analysis

| Start with | What it checks |
|---|---|
| [Prompts](questions.py) · [reader](reader.py) · [runtime](runtime.json) · [run record](run_record.json) | The pinned model, image order, prompts, answer vocabulary, device, elapsed time and resource use |
| [Predictions](predictions.jsonl.gz) · [receipt](receipt.json) · [original first archive](raw/block01.zip) | Full input templates, logits of all legal tokens, unrestricted first token, sequence length and a digest for each original recording. There are 12 ordered archives under `raw`. |
| [Choice records](choices.csv) · [question scores](questions.csv) · [pair scores](pairs.csv) | A zero-based `slot` joins each choice to its prediction within a recording. `margin` is the correct logit minus the best other legal logit. Empty cells mean the control was absent. |
| [Executed programs](programs.csv) · [interpreter](execute.py) · [scoring](score.py) | Arguments, values, predicted components, raw tokens and decoded meanings. `pattern` has three bits in field, operator, argument order. Preserve leading zeroes when reading spreadsheets. |
| [Results](results.csv) · [primary comparisons](primary.csv) · [paired statistics](statistics37.py) | Primary comparisons A through E use direct ID as the baseline. A changes to row, B to letter, C reveals the title, D reveals the operation and E executes four model choices. Positive changes favor the comparison. |
| [Sensitivity](sensitivity.csv) · [alternative scores](results_alt.csv) · [secondary comparisons](secondary.csv) | Reverse the exact-score tie rule, omit both same-kitchen recordings or inspect descriptive changes including component substitutions. Only the five planned contrasts share the primary Holm correction. |
| [Per recording](by_video.csv) · [subgroups](subgroups.csv) · [summary code](summaries.py) | Descriptive checks for the four sampling cells, camera motion and count of the repeated action |
| [Program errors](component_errors.csv) · [patterns](operation_patterns.csv) · [component choices](component_choices.csv) | Which part failed, whether execution was nevertheless right and which inputs were duplicated |
| [Agreement](semantic_agreement.csv) · [cue changes](cue_effects.csv) · [code combinations](format_patterns.csv) · [pathways](pathways.csv) | Agreement after decoding, fixes and losses when the answer is named, and descriptive combinations of direct ID, supplied operation, supplied name and exact program |
| [Changes](changes.csv) · [by question](changes_by_query.csv) · [implementation](changes.py) | Invariance under rewording or a code swap and expected flips on reversal. A consistent response can be wrong. |
| [First tokens](first_token.csv) · [unrestricted pieces](unrestricted.csv) · [token counts](response_tokens.csv) | Exact ties, first-token compliance, token identity and response bias. No full unrestricted generations were collected. |
| [Positions](positions.csv) · [position changes](position_changes.csv) · [repeated IDs](duplicate_ids.csv) · [implementation](positions.py) | Exploratory comparison of question order, row, sorted ID and answer letter. These are descriptions of the fixed calls. |
| [Exploratory plan](binding_plan.md) · [time and hash](binding_lock.json) · [decoder](binding.py) · [choices](binding_choices.csv) · [counts](binding_results.csv) · [intervals](binding_effects.csv) | After inspecting the first checkpoint, require the two IDs to differ and take their highest joint score. Use R025–R144 separately. These results reuse existing logits. The original four-call method and all five primary tests remain unchanged. |
| [Additional breakdown](binding_breakdown.csv) · [polarity and wording](polarity.csv) · [cross-check](binding_audit.py) | Post-analysis comparison of start and duration agreement, all eight answers, and word-level changes in the selected operation. Also reconstructs all 40 reserve-sample bootstrap intervals under both score tie rules. |
| [Case index](case_notes.csv) · [case labels](case_flags.csv) · [implementation](examples.py) | The first match in the stored order for each pattern, with counts and eligibility. R001 was specified before inference. Most additional filters describe the primary questions only. |
| [Verification](verification.json) · [verification code](verify.py) · [viewer checks](check_view.py) | Independent frame-set references, all decisions and controls, both tie rules, paired changes and a round trip from the offline viewer back to every original call. The viewer check writes `view_check.json`. |

## Model run

The experiment used frozen `Qwen/Qwen3-VL-2B-Instruct` at revision `89644892e4d85e24eaac8bacfd4f463576704203` on a Colab NVIDIA L4. The [environment](runtime.json) pins the reader dependencies. [Warmup](warmup.py) downloads the checkpoint, [packaging](ship.py) selects the 149 inputs, [launch](launch.py) verifies the archive, [transfer](transfer.py) fetches checkpoints and [receive](receive.py) reconciles them. These scripts describe the original allocation and are separate from offline replay.

A fresh inference replication can use a clean directory containing `questions.py`, `reader.py`, `inputs.json`, `protocol.md` and `preflight.json`. Copy each `sheets/R###.jpg` under its `sheet` digest followed by `.jpg` in that directory. Cache the pinned public checkpoint and run `python -B reader.py` with the recorded dependencies on a compatible GPU. Reserve the released directory for the original results. The model uses one-token restricted choices and BF16 computation. Other hardware, kernels or processor versions can affect scores near a tie. Label a new inference run as a replication.

The original plan links to E36 in the larger project log. The study evidence and analysis are otherwise self-contained. Subsequent training on these recordings would change their status to development material.
