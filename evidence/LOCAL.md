# How the files are stored

This project has two copies for different readers. The private Git repository is the copy you can read, edit and check without sending a video anywhere. The workspace owner also has a local preservation copy. It includes identifiable people, third-party videos, trained weights and old working files. A person with repository access does **not** receive those materials.

## Start here

| If you want to… | Open |
|---|---|
| Inspect a score without running code | [Study register](../records/README.md) and [the 608 counts](comparisons.csv) |
| Inspect the questions or individual saved replies | [Question guide](QUESTIONS.md) and [file map for each study](reader-files.csv) |
| Reproduce the portable checks | [Quick start](../README.md) and [validation report](../research/VALIDATION.md) |
| Locate a historical source file | Find its original path in [studies.csv](studies.csv). Check [export.csv](export.csv) for its repository location or [withheld.csv](withheld.csv) for why it remains local. |
| Find source data and terms | [Sources in the paper](../paper/research-sources.tex) and each study's own source records |

## What was preserved

The owner archived every regular file in `outputs/` and `research/`, plus the original project instructions and study log. The [archive receipt](studies.verified.json) records **35,939 files and 18,960,832,307 bytes**. Each archive member was read back and compared with the size and SHA-256 fingerprint calculated when written. A small restore of the research records was also checked. Reconstruction was done on this local collection. A transient Colab filesystem, unavailable cloud-only files and anything deleted before the snapshot cannot be recovered from this copy.

The Git edition maps **5,188** of those files, including 117 archives of saved text responses. Another **30,751** are listed by path and fingerprint. The twelve original synthetic pictures used in the paper are separately identified in [paper-figures.csv](paper-figures.csv). The listing includes picture source paths even when the portable copy lives under a different name. Additional repository files include the manuscript, study notes, tools and derived indexes.

A second local archive preserves working assets, presentation drafts, local environments and available weights from `work/`. It excludes private billing material and the scratch area used to build this edition. Symbolic links are recorded separately, never followed or recreated during extraction. These working assets are outside the 35,939-file study inventory. The owner's archive directory is a sibling of the repository, called `research-vault`. Its README explains how to restore a fresh folder. The local archives are unencrypted. Keep them private and on controlled storage.

## What changed in the Git edition

| Export type | Count | How to read it |
|---|---:|---|
| `original` | 5,066 | Original path and bytes. |
| `document` | 99 | Historical links to withheld files are marked or redirected. Some machine-local and cloud references were removed. |
| `notebook` | 12 | Source cells retained with cleared outputs and cleaned metadata. A notebook can still contain instructions that request a GPU or call a paid service if run. |
| `portable` | 6 | The study log, offline checks and reading pages were adapted to this edition. |
| `gzip` | 4 | Four large prediction streams for E35–E38 are compressed losslessly. Append `.gz` to their original names. |
| `text` | 1 | A text copy has local details removed. Follow its mapping in the export index. |

The original and portable SHA-256 columns describe different bytes whenever a file was changed. The export index covers the historical material. Newly written study guides, figures, derived tables and the PDF are versioned in Git. The cleaned copy is for research use. A script can still depend on files that only exist in the owner's full workspace.

## What the checks establish

- `python -B tools/check.py` checks all 5,188 file copies and the original file accounting, then checks the local documentation links. A matching digest means the file contains the bytes recorded for this edition.
- `python -B research/audit.py check` recomputes the project's designated numerical checks. It expands large files into temporary storage and checks their original digests. It compares every study, condition, numerator and denominator to [comparisons.csv](comparisons.csv). Some calculations start with trial predictions. Others start with saved summaries. The [audit source](../research/audit.py) defines the level for each study.
- For a file excluded from Git, [edition.py](../research/edition.py) compares two **recorded** fingerprints when checking an old release manifest. The portable checker cannot open the absent bytes. The original local audit and the separate archive read-back were run with access to those bytes.
- The [E28 revision tables](revisions/) keep incomplete and final coverage distinct. The full 768 decisions per condition supersede the earlier 576 and 640. The two [screening originals](original/) preserve exact text needed to compare the old E38 and E39 release fingerprints.

A successful recount is evidence that the saved decisions lead to the printed result. It does not establish that event annotations are always correct, that an external service processed a particular frame, or that a new run will give identical predictions.

## Reuse responsibly

Keep original study folders intact. Store a new test under a new ID and record what it changes in the research log. If completing an interrupted panel, keep the prior ID and label the revision. Before running old code, inspect its paths, dependencies and service calls. Obtain any missing inputs under their original terms. Do not commit provider keys, private links, billing records, source footage or a local restoration.
