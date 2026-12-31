# What the independent readers checked

This is an internal review of a research record. The reviewers were AI agents working with separate contexts. They did not conduct an external peer review, run the models again or independently label a new set of videos.

## First reader, paper only

The first reader received the original 100-page PDF without the research conversation or project material. They read all pages, inspected example layouts and traced the navigation. They could explain the progression from recovering a picture to tracking objects, choosing evidence, training a reader, and distinguishing the rule from the final answer. They understood why the results leave open whether a different architecture or a different picture budget would work.

The paper was weaker as a hands-on introduction. The two examples needed the actual event names and recording length, readers needed the verbatim earlier and later questions and the original presentation did not explain several labels in the tables. Copying a command from the first PDF changed two hyphens into a single dash.

## Separate evidence review

A second reader checked the same draft against experiment records. They matched 39 study records and all 146 comparisons with the [608 counts](evidence/comparisons.csv). They also checked measurement and training details, independently recounted the 46 reader-by-study comparisons across E27–30 and examined 964 Perception Test source IDs across eleven manifests. They recomputed 61,440 E39 decisions for the two English formats, for separate and prefix requests with matching pictures. The portable research audit passed.

This review checked more than totals. For example, E31 gained answers on each of three choice orders while the meaning of individual replies often changed. Those observations can both be true.

## What changed before release

| Problem a reader could encounter | Revision and evidence |
|---|---|
| The opening example gave the right result for an incorrect rule. Which request produced it? | Included the exact method, values, three wordings and two accepted responses plus a cutoff. Follow [the response examples](paper/research-replies.tex) to the original entries. |
| Was the paired E31 sample new footage? Did accuracy disappear under option shuffling? | Identified it as a subset. Reported [rotated answers](outputs/Reader/rotated_answers.csv) and [order-stable scores](outputs/Reader/order_summary.csv) separately. |
| Did retries explain a gain? | Added [Sonnet and Neon response limits](outputs/Depth/cutoffs.csv), the E12 trial arithmetic, and which E10 and E12 checks were exploratory. |
| Did the added pictures really contain new evidence? | Reconstructed [the plug example](outputs/Resolve-complete/Resolve/trials.csv). The first eight images already showed different states. Clarified the privileged reviewer in [E29](outputs/Branch/Methods.md). |
| Was the data held out? | Disclosed the partly inspected E14 cup panel, the first 12 inspected and first 24 excluded in [E37](outputs/Relations/binding_lock.json), the reused E16 intervals and the unequal E39 groups. |
| Did a first method fail? | Restored the [first sampling result](outputs/Workbench/evaluation/summary.csv) and distinguished the new test of the old policy from the revised policy. |
| How did a result get counted? | Added a [key to the comparisons](paper/research-countkey.tex), [reader-by-reader results](evidence/reader-changes.csv) and separate labels for still images, native video and registered tools. |
| Could a newcomer actually run the commands? | Corrected the dash substitution, included values for both events, and added a direct path from the first pages to the offline exercise. |

## Blind read of the revision

A fresh reader received only the revised 102-page PDF. They solved the opening race and the O001 interval example, including its reverse, and reproduced all four headline comparisons from the table by reader. They checked 698 internal destinations, including every study entry. They could explain why an answer can be right under the wrong calculation and why small changes in one model do not establish a general limit.

That reader also found two timeline drawings that stopped short of their labeled axes, a question that gave away its answer, and two result tables whose reply instructions needed to be distinguished. We redrew each bar from its inclusive frame interval, moved the exercise answers below the problem, explained the E38 denominators and distinguished a reused question from a replay of the full prompt.

The evidence reviewer returned to the 102-page revision. They reconciled the 608 counts, checked the three quoted replies against their original positions in the archived output, and verified 7,680 development and 506,880 test generations for E39. Their final two corrections distinguished the [supplementary copying result](outputs/Fluency/robust/dev_scores.csv) from the primary formats and restored the original CSV spelling for registered tools.

## Release checks

The last pass made the reversal equation easier to read on page 29 and added the [offline exercise](evidence/QUESTIONS.md) to pages 50–51. We unpacked the Overleaf ZIP into a fresh folder, compiled it there and compared it with the repository PDF. The text, destinations, illustrations and all 102 pages rendered at 120 dots per inch matched. All 697 internal links in the release resolved. The link count above refers to the draft that the fresh reader saw.

We checked the offline question page against 56,828 question rows and 30,720 model decisions, including the examples on the first visit. The saved data and JavaScript syntax passed the checks. The in-app browser blocked the local file, so the interactive controls still need a visual check in a browser that allows local pages.

## Live Overleaf check

On December 31, 2026 UTC, we uploaded the 15 TeX files and 12 illustrations to the [Overleaf project](https://www.overleaf.com/project/6b35fb0c286293f5d50af5af) using olcli. We downloaded the source into an empty directory and matched all 27 files byte for byte with the published ZIP. The linked working folder also passed `olcli diff --name-only --exit-code`. Both the default build and the explicit `main.tex` build completed with zero errors and zero warnings reported by the CLI.

Overleaf used pdfTeX and produced 102 pages. All 39 study links reached the expected pages. The live PDF and the local Tectonic build had the same link destinations on every page, the same illustration data and all 146 comparison labels. Different line breaks placed three links across additional clickable regions on pages 2, 15 and 94. This accounts for the live PDF's 700 internal link regions versus the release PDF's 697. We inspected the six tables where these builds changed the order of text extracted across columns. Each page retained its values.

## Repeat the checks

Read [the archive boundaries](evidence/LOCAL.md). Use the commands in the [repository guide](README.md) to verify the portable files and rerun the [saved numerical checks](research/VALIDATION.md). Run `python -B tools/package.py --check` to compare the Overleaf upload with the typeset source. No service credits are needed.

A data file being present does not establish the truth of a supplied label. A correct result from a program does not prove that a reader understood the event. The proposed independent labeling and transfer tests remain future work.
