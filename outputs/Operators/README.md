# E38 · Reading and replaying the Qwen comparison

Open [the study report · local archive](../../evidence/LOCAL.md) or [read the Markdown version](Findings.md). Use the [case viewer · local archive](../../evidence/LOCAL.md) to inspect the intervals, images and choices for one question. The pages run locally. Keep the sheets beside the viewer. The package contains images of real people and is intended for private research use.

## Check the task by hand

Start at [O001 · local archive](../../evidence/LOCAL.md). Here J has a single occurrence at 197–327 and N has two with a combined duration of 181 frames. N begins at 52 and finishes at 457. J begins later, ends earlier and lasts 131 frames. If a reader chooses maximum length for the later start it will get N. If it chooses minimum length it will get J for the wrong reason. The only operation that receives exact credit is maximum start. The answer J receives event credit.

A **question** asks one of two opposite things, such as earlier and later start. A **pair** requires both answers for the same recording, playback, wording, field and mapping. An **exact pair** requires the correct quantity and comparison on both. A **strict pass** for one recording and one quantity covers all applicable pairs. A **fix** means the baseline failed and the alternative passed. A **loss** means the baseline passed and the alternative failed. All rows use both correct event IDs, including the direct ID question. We never infer a hidden program from the direct answer.

## Reading the evidence

| Question | Files | What to look for |
|---|---|---|
| What was fixed in advance? | [Protocol](protocol.md), [diagnostic plan](interpretation.md), [lock](preflight.json) | Hypotheses, budgets, endpoints, exclusions, timing and the exact prompt digest |
| Are the videos new to this project? | [Screen](screen.md), [recording IDs](sources.csv), [earlier IDs](prior.csv), [closest matches](overlap.csv) | The disjoint panel uses an existing public dataset. Settings and actors can recur. |
| What was given to Qwen? | [Inputs](inputs.json), [event table](events.csv), [response mappings](mappings.csv), [questions](questions.py) | An event ID names an action type in a single recording. All occurrences count, across objects. |
| Where are the timing references? | [Published labels](selected.json), [samples](samples.json), [reference code](references.py), [extra timing check](timing.json) | Endpoints are inclusive. Reversal mirrors intervals. Total duration excludes time between occurrences. |
| What did Qwen return? | [Predictions](predictions.jsonl.gz), [decoded tokens](tokens.csv), [token summaries](tokens_summary.csv) | Join the recording ID and zero-based slot. Scores are restricted next-token logits. Each branch prefix is recorded. |
| What happened on a particular question? | [Program traces](routes.csv), [opposite pairs](pairs.csv), [single questions](singles.csv) | A route lists the raw slots used. The two supplied IDs never come from a model choice. Direct ID has empty program fields. |
| What are the main results? | [Contrasts](primary.csv), [paired counts](results.csv), [all variants](strict.csv), [decision rule](decision.csv) | Read the before and after values, fixed and lost pairs and the recording-level interval. A zero decision means insufficient evidence for replacing the baseline. |
| Where does the effect change? | [Start splits](start_splits.csv), [agreement and conflict](conflict.csv), [paired changes](pair_changes.csv), [alternative decoders](secondary.csv) | Distinguish descriptive splits from the planned comparisons. The same 256 recordings recur across interfaces. |
| Which errors matter? | [Polarity](polarity.csv), [confusion](confusion.csv), [supplied component](conditional.csv), [conditional pairs](conditional_pairs.csv), [letter changes](recoding.csv) | The supplied component is a diagnostic cue. A returned ID can be correct with an incorrect operation. |
| Which word changed the outcome? | [Supplementary design](word_diagnostic.md), [recombined choices](word_paths.csv), [matched differences](word_steps.csv), [pair transitions](transitions.csv), [slot traces](word_traces.csv) | Descriptive only. The two middle paths combine independent and conditional decisions from the same question. No correct prefix is provided. |
| Does Qwen prefer an allowed token? | [First choices](top_choices.csv), [per probe](format_tokens.csv), [pairs](format_pairs.csv), [letter subsets](letter_subsets.csv), [check](format_check.py) | The study records the top token over the full vocabulary as well as legal scores. An off-menu token could begin a valid free response. The rest of that response is unknown. |
| How robust are the scores? | [Both tie rules](tie_check.csv), [sensitivity](sensitivity.csv), [IDs omitted](exclusions.json), [recordings](by_video.csv) | Alternative tie-breaking reverses priority at every decision. Subsets omit visually similar clips or records with metadata length differences. |
| How much computation was used? | [Run record](run_record.json), [runtime](runtime.json), [progress · local archive](../../evidence/LOCAL.md), [verification](verification.json) | The runner evaluated all legal continuations. A path that uses two choices did not need the other branches to make its selection. |

## Method keys

| Key | Selection and execution | Next-token evaluations for one answer |
|---|---|---:|
| `separate` | Decode the quantity letter and comparison letter independently | 2 |
| `joint` | Select one letter standing for the full operation | 1 |
| `plain` | Select the quantity word and comparison word independently | 2 |
| `q_first` | Request both words, quantity first. Take the top continuation after the chosen quantity. | 2 |
| `o_first` | Request both words, comparison first. Take the top continuation after the chosen comparison. | 2 |
| `direct` | Return one of the two IDs. No program observed. | 1 |
| `combined` | Add the two letter-map scores for each full operation, then select the highest sum | 2 |
| `marginal` | From one full program distribution, select the most probable quantity and comparison separately | 1 |
| `q_tree` | Normalize over legal tokens at each step and select the most probable entire quantity-first path | 5 |
| `o_tree` | Same search in comparison-first order | 3 |

A and B are two mappings. AB combines them. The words condition has no response mapping. The `short` and `alternate` questions form `main`. Each recording contributes 32 main questions, with two letter encodings and one word encoding. The `copy` condition specifies the correct operation and tests the mapping. The `text` condition keeps the short wording and log, removing the images. Only comparisons within the specified interface are primary. The strict letter score requires both mappings. Use `map_A` for a strict first-mapping check.

“Correct” in the raw token table refers to a single requested component. A forced branch tests the other component, even if the forced prefix is inconsistent with the question. Treat that branch as a probe. The program and answer tables determine overall correctness. For a pair, `accidental` means both executed answers are right while at least one program is wrong. The two individual misses can also cancel within one question. `min` and `max` refer to the smaller and larger numerical value. In the three-way conflict code, signs refer to duration, finish and count in that order. A plus sign means the later-starting type also has the larger comparison value.

## Replay offline

The additional format checks use the saved scores. The letter comparison includes separate descriptive counts when the top vocabulary token is always allowed, when it matches the chosen token, and when none of the six choices in the pair has a tie for the best legal score. These subsets depend on the observed decisions. They do not replace the full test. The two-word routes include a second step after an explicitly supplied prefix. For those routes, agreement on both steps is necessary for an unrestricted greedy prefix to match. A later stop token or explanation was never measured.

Use Python 3.10 or newer with NumPy and markdown-it-py. Run from the extracted `outputs/Operators` folder with assertions enabled. The short command uses the Python standard library only. These commands do not run Qwen or make any network requests.

```sh
python -B replay.py --check-only
python -B replay.py
```

The [short check](../../research/operators_check.py) reads the original Colab blocks, checks the saved prompts against the locked digest, parses the actual tables and answer mappings, and calculates winners from the published microsecond endpoints. It independently reconstructs both tie rules and the paired sign-flip tests. The [full replay](replay.py) builds the scoring tables and pages from those blocks in a temporary directory and compares their hashes to the release. Allow about 1 GB of temporary space. [Release manifest](manifest.json) · [Archive builder](bundle.py)

### Check the interactive pages

Two optional tests use Node.js and its built-in libraries. Run them in the same folder after checking the files. The [chart test](chart_test.cjs) exercises all 250 filter combinations, including the displayed percentages and counts. The [viewer test](viewer_test.cjs) executes the embedded program with an in-memory document. It checks all 16,384 question views, all active pattern filters and 6,528 step displays on the first and last recording. It also verifies a fallback for an unrecognized question. These page tests are separate from the Python score replay.

```sh
node chart_test.cjs
node viewer_test.cjs
```

## Source and inference replication

Google DeepMind's [Perception Test](https://github.com/google-deepmind/perception_test) supplies the real validation videos and action-localisation annotations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected, resized, sampled and reversed views and assigned local event names and new questions. The [source list](sources.csv) maps every sample to its original video and credit. This study does not report an official Perception Test score. No full MP4s, model weights, private credentials or session tokens are included.

The [panel generator](panel.py), [member retrieval](fetch.py), [frame preparation](material.py), [full source check](inventory.py) and [mapping generator](assign.py) use the original project workspace. They require earlier recording banks for overlap checks. Reproduction from the released JPEG sheets and raw model outputs has no such dependency.

The [first runner](reader.py) saved the first recording and then failed when it printed elapsed time. A tokenizer loop had overwritten the timer. The [restart](retry.py) changed only that loop variable. The [restart record](resume.json) identifies both runner digests and the digest of the preserved first recording. The original input manifest and per-recording input hashes identify the original runner throughout. [First attempt · local archive](../../evidence/LOCAL.md) · [Corrected runner](reader_fixed.py)

A new inference run is a replication. Keep the released folder read-only. Use the recorded library versions and pinned checkpoint. In a new directory copy the five inference files named in [ship.py](ship.py). Next to them put [reader_fixed.py](reader_fixed.py). Rename each 15-frame sheet with the SHA-256 digest given in the inputs followed by `.jpg`, cache the checkpoint and run `python -B reader_fixed.py` on an approved GPU. The Colab helpers include [weight preparation](warmup.py), [original launch](launch.py), [transfer](transfer.py) and [verification on receipt](receive.py). They refer to the original session name and local project layout. Numerical ties can depend on hardware, library versions, batch shapes or attention kernels.
