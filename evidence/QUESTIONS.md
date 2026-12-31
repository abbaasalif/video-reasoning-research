# What did we ask?

The [question register](questions.csv) is a searchable index of **56,828 tasks, screens, controls and presentations** across all 39 study entries. It contains the saved question or a labeled stem, the available choices or facts, the key, and the paths to the underlying records. The original files in [outputs](../outputs/) give the exact input construction. The model often saw additional evidence, instructions and image references.

**Do not treat rows as independent examples or API calls.** One recording can contribute different questions, wordings, displays, models and retries. The index intentionally retains different uses of the same source. Some entries are diagnostic tests without a reader. The [comparison register](comparisons.csv) is the right place for scoring denominators.

## Explore the results offline

Open [Questions.html](Questions.html) from the extracted repository in a web browser. If GitHub shows code, open the saved file locally. The index and scores are inside the page. Its links and the illustrations for M01 and the two races use the neighboring folders. There is no server to start. Your choices are not stored.

Try **A lucky answer** and **A failed rule**. In either recording you can select an action, see the reference calculation, change the wording, ask the opposite question or play the interval table backward. For E37–39, the displayed numbers come from the event records. The original pictures are not shown in these exercises. You can also search the other studies. Clear the filters to search across all 39.

For all 7,680 E39 test questions the browser shows the two readers under separate and prefix requests. That makes 30,720 scored decisions. It reads the original English prompts with matching evidence and the main reply interpreter. It omits the alternative format, other evidence and other methods. The table reports the interpreted rules, not fabricated explanations of how a model arrived at them. A cutoff and an unrecognized format are both unusable and are marked separately.

[The generator](../tools/question_browser.py) verifies every displayed rule against the event table and expected answer. It reassembles the start pairs and checks the four published totals. Run `python -B tools/question_browser.py --check` from the repository root to compare the saved page with this reconstruction. The page is generated from [this template](../tools/question_browser.html.in).

## Find a case in the raw files

1. Open the CSV locally. It is large enough that a web preview may stop early. Filter `study` to E39 and `case` to F007.
2. Select `forward/short/start/max` in `variant`. The question asks which event starts later. The target is V. The facts are calculated from the [input intervals](../outputs/Fluency/inputs.json). Both event IDs were given.
3. Compare F001. The action with fewer occurrences no longer starts later. Run `python -B tools/try_case.py F001` to see the arithmetic.
4. The key is the expected answer. For the reader's actual outputs, see [E39 examples](../outputs/Fluency/examples.csv), [score breakdown](../outputs/Fluency/scores.csv) and [explanation](../outputs/Fluency/Findings.md). Where a procedure uses a rule, inspect both the operation and the ID it returns.

## Column guide

| Column | Meaning |
|---|---|
| study, case | Study identifier and case key. A key is local to the study. Combine with variant for a unique row. |
| source_or_clip | Local reference, clip, schedule or recording. Follow the task or source table to find the original dataset ID. Many studies deliberately reuse IDs from other studies. |
| origin | Source or purpose, such as a published benchmark, a constructed question, a diagnostic or the E20 prototype. |
| variant | What changes on this presentation. In E37–39 the last two parts specify the correct quantity and whether its smaller or larger value wins. |
| wording | Saved means the stored question field. Stem keeps the operative question without every instruction. Template comes from a prompt generator. Diagnostic is a description of a measurement, not a question put to a model. |
| question, choices_or_facts | Question or task and extra context. Literal `\n` represents a line break in plain text. Structured fields use JSON. For a specific prompt, the saved request or generating function takes precedence. |
| expected | Key in the units given in the source. It can be a letter, a name, a measured interval or a group of four letters. It is never the prediction column. |
| task_file, key_file | Paths relative to the repository root. For a template, also use its case ID and the condition in the study's request or prediction file. |
| notes | Variant-specific limitations, grouping and whether a row was used for screening. |

## How many rows belong to each study?

| Studies | Rows in study order | What one row represents |
|---|---|---|
| [E01–03](../records/01-recovery.md) | 32, 32, 64 | A mosaic case or a motion presentation. E02 repeats E01. E03 includes 16 added controls. |
| E04–06 | 50, 251, 40 | A published item or probe. E05 has 219 published questions plus 32 paired probes. E06 revisits 40 published event questions. |
| [E07–08](../records/02-memory.md) | 104, 104 | The same original and authored prompts in two tests. Only the balanced 72 are used for some analyses. |
| [E09–11](../records/03-execution.md) | 48, 152, 216 | Fixed and moving gate cases. E10 and E11 also include 104 real questions. E11 adds 64 hidden-neighbor controls. E means undetermined on those controls. |
| E12 | 458 | 256 controlled cases, 64 real screening items, ten uses retained after screening and 128 separate row-order checks. The retained ten overlap the screening pool. |
| E13 | 840 | 480 main signal-log questions, 240 controls and 120 questions from 24 additional long logs. |
| [E14–16](../records/04-tracking.md) | 160, 60, 171 | A VSTAT source item, a cup-game tracking case, or a timing diagnostic. E14 includes development and non-reader cases. E16 has 144 generated flash windows, four VSTAT source examples and [23 reused E11 reference intervals](../outputs/Workbench/interval_check.csv) for checking which frames the sampler kept. Each interval is counted once across 12 conditions. |
| E17–19 | 14, 60, 24 | E17 includes two development and twelve evaluated games. E18 also includes 46 additional tracker checks. E19 has four clips in each of six different families. |
| [E20–24](../records/05-simulation.md) | 24 each | E20 has no reader evaluation. E21 and E22 are matched races. E23 repeats E19. E24 changes task families. |
| [E25–30](../records/06-retrieval.md) | 36, 48, 64, 64, 96, 128 | A published Perception Test question. E27 onward uses two questions per recording here. E28 uses the completed edition. |
| [E31–32](../records/07-training.md) | 154, 156 | Each includes 128 published questions and additional paired questions from action intervals. Training exercises are separate, in the individual study folders. |
| E33 | 1,526 | 946 published items plus both versions of 290 pairs. The 118-source screen and the full set overlap. |
| E34–35 | 804, 3,584 | One presentation per object, axis or rewording, playback and order. E34 uses the final corrected markers. E35 includes opposing targets. |
| [E36](../records/08-interpretation.md) | 23,680 | One block of four presentations for one task, axis and evidence condition. The four target letters follow the ordering in [questions.py](../outputs/Axes/questions.py). |
| E37 | 7,488 | Two directions of comparison, three quantities and eight transformations, plus four count-tie controls per recording. X means equal. Different reply mechanisms share the same underlying task. |
| E38 | 8,192 | Two playback orders, two wordings, four quantities and two comparisons on each of 256 records. The separate menu codes and reply controls are in the [request generator](../outputs/Operators/questions.py). |
| E39 | 7,808 | On 160 test recordings, three wordings, two playbacks, four quantities and two comparisons yield 7,680 task presentations. The 16 development recordings add 128 supplied-rule copying instructions. D001 to D016 never enter the evaluation. |

## Things the index does not count again

Each scoring condition, alternate menu, assistant prefix, given-answer copying control or bootstrap draw is not a new task. The [reader file map](reader-files.csv) points to individual comparisons. For example, E39 stores the complete language requests and outputs in its compressed run blocks. For E37 and E38, output decisions appear in the raw folders and compressed prediction streams. For the learning exercises, follow the [training appendix](../paper/research-training.tex) to the exercise files and run histories.

The [index generator](../tools/question_bank.py) reads data and parses literal question strings without executing archived experiments. It checks E38 and E39 forward event metrics against their original event tables, transforms reverse intervals and recomputes the expected ID. Rebuild in an editing copy with `python -B tools/question_bank.py`. Use `--check` for a read-only comparison.
