# What happened first?

**Can better software help a video model find the right moment, follow the right object and answer a question about time?** We started with a word shown one piece at a time. We ended by giving a model the two correct actions and their measured times, then checking which rule it chose.

[Read the illustrated paper](paper/main.pdf) · [Open in Overleaf](https://www.overleaf.com/project/6b35fb0c286293f5d50af5af) · [Paper source and editing guide](paper/README.md) · [Study notes](records/README.md) · [Research log](RESEARCH_LOG.md) · [Try a question](evidence/QUESTIONS.md) · [What to test next](research/NOTES.md)

The **reader** is the model that answers. The **harness** is the software around it. A harness can select pictures, remember observations, revisit an object, call an image operation or calculate the answer from a list of events.

## Start with an example

These original pictures come from two races in [E03](records/01-recovery.md). Time runs from left to right. The first and last pictures match across races. Which crossed the dashed line first, the red disk or the blue disk?

| First picture | Middle picture | Last picture |
|---|---|---|
| ![First race, start](paper/figures/T-00.png) | ![First race, middle](paper/figures/T-03.png) | ![First race, finish](paper/figures/T-07.png) |
| ![Second race, start](paper/figures/C-00.png) | ![Second race, middle](paper/figures/C-03.png) | ![Second race, finish](paper/figures/C-07.png) |

Red wins the first race. Blue wins the second. A reader that misses the middle could give the same answer twice. We kept the failed first design, where the starting layout accidentally gave away the winner, and recorded how the matched controls fixed it.

## What we learned

| What we changed | What happened | Why it matters |
|---|---|---|
| Reassembled a static image from four views | GPT-5.4 mini rose from 12 to 29 correct on 32 puzzles. | A simple operation recovered visible information. The order of the pieces did not matter here. |
| Added memory and a tracker for cups | On twelve reused games and twelve readers, E18 rose from 46 to 79 correct out of 144. | Of 33 additional correct answers, 32 came from rendered games. Removing the final position hint cost 15. |
| Chose sixteen frames on fresh recordings | Across E27–30 the main selector changed totals by +5/640, −2/768, −3/1,152 and −4/1,536 against fixed views. | Gains and losses nearly canceled. The four panels and methods differ. |
| Changed small parts of Qwen | E31 improved from 60 to 64 of 128 on one fixed frame set. E32 fell from 66 to 62 on a different panel. E33 solved 14 of 80 reversal pairs both before and after training. | Better practice scores and individual answers did not consistently transfer. |
| Supplied the right events and a checked table | In E39, Qwen returned both correct start IDs on 193 of 960 pairs with a prefix. None had both rules right. SmolVLM2 had no complete readable prefix pairs. | A lucky answer and an unusable reply are different failures. These results concern two small models under specific instructions. |

The [per-reader results](evidence/reader-changes.csv) show both fixes and losses for the four equal-picture tests. The [study map](evidence/reader-files.csv) identifies which saved table covers each reader group. These are retrospective checks of existing measurements. No new training or paid inference was run for this edition.

## Try it without a model

Download the repository ZIP and extract it, or clone it with Git. For a first visit, open [evidence/Questions.html](evidence/Questions.html) from the extracted folder in your browser. GitHub shows its source rather than running it. Try **A lucky answer**. Choose an action, reveal the saved rule and switch to **A failed rule**. Each row separates what the model requested from what the program returned. No information leaves the page.

To check the same examples on the command line, open a terminal in the folder containing this file. Use Python 3.10 or newer with only the standard library. On Windows, `py -3` can replace `python`.

```sh
python -B tools/try_case.py F007
python -B tools/try_case.py F001
python -B tools/try_case.py O001 --reverse
```

On F007, the later start and the smaller count both return V. On F001 those rules give J and T. A scorer that looks only at the event ID cannot tell which rule the reader used. Inspect [the intervals](outputs/Fluency/events.csv) or the [calculation](tools/try_case.py).

## Verify the evidence

```sh
python -B tools/check.py
python -B research/audit.py check
python -B tools/question_bank.py --check
python -B tools/question_browser.py --check
python -B tools/reader_tables.py --check
python -B tools/build_paper.py --check
python -B tools/package.py --check
```

The longer checks can take several minutes. They unpack large saved prediction streams in a temporary directory. They do not use provider keys or network access. Expect **39 registered entries, 38 measured studies, 146 result checks, 608 counts and 964 distinct Perception Test IDs**. E20 was superseded before reader evaluation. The [question index](evidence/questions.csv) includes variants and controls. Its 56,828 rows are not independent observations.

## Where to go deeper

| Reader goal | Starting point |
|---|---|
| Follow why each experiment changed | [Eight chapters of study records](records/README.md) and the [December 28 slide transcript](records/slides.md), which predates E31–39 |
| Check whether a proposed idea has already been tried | [Study log](RESEARCH_LOG.md) and [research notes](research/NOTES.md) or run `python -B research/audit.py find tracking` |
| Find a task, key, condition or recorded output | [Offline browser](evidence/Questions.html), [question guide](evidence/QUESTIONS.md), [count table](evidence/comparisons.csv) and [saved study files](outputs/) |
| Edit or compile the paper | [Overleaf and local build guide](paper/README.md) and [main LaTeX file](paper/main.tex) |
| Understand the archive boundaries | [What is in the repository and what remains local](evidence/LOCAL.md) |
| See what the independent readers checked | [Review and revisions](REVIEW.md) |

## Before reusing the work

This is a private research record. It contains saved code and selected evidence, including historical scripts that may call services or depend on earlier local paths. Run only the offline commands above for a recount. Read the [archive guide](evidence/LOCAL.md) before planning a fresh experiment. The independent study count is never obtained by adding columns across reused panels.

Third-party papers, data, code and model weights retain their respective terms. The paper credits the original resources and identifies project transformations. This repository grants no new redistribution rights to those materials. No live keys are required to read it.
