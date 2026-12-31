# E09 | Could a model write the tracking code?

So far we had supplied most of the image operations. We gave the reader a restricted Python environment with numerical tools and OpenCV. It had to decide what to measure and write the program itself.

## What the reader saw

Each test had 12 motion schedules, each played both ways. Each clip had 20 frames at two per second. Four colored disks, distracting marks and missing rows, columns or tiles made detection hard. At a fixed gate there were six contacts and one flash. Which color crossed just before the flash and which just after? Both letters had to be right and in order.

## How we made it harder

A second test moved the gate, used ten contacts and three flashes, and hid 55 or 72 percent of the image by design. A narrow gap kept the indicator visible. Around the middle flash, skip the nearest crossing on each side and name the next one out. We tried direct viewing, model-written code with and without guidance, filling gaps, and adding the output of a tracker.

## What ran

We saved 3,957 of 4,800 planned primary responses. Of these, 261 came from incomplete Gemini runs. GPT was unavailable. Eight readers completed the matched moving comparison. Only 81 of their 384 requested programs printed anything. There were 146 syntax failures, 103 unsupported operations or missing keys, 25 OpenCV failures, 24 other runtime failures and five silent runs. Output limits affected many attempts.

## What happened

Out of 192 moving decisions, direct scored 25, Python 31, guided Python 23, filling gaps 15 and tracking 34. Both direct and tracking solved both directions on 9 of 96 reader and scene pairs. Sonnet 4.6 rose from 2 to 17 of 24 with tracking. Removing it turns the pooled gain of nine into a loss of six.

## The useful control

A hand-written comparison of measured times solved 24 of 24 fixed trials and 20 of 24 moving ones. The gap suggested two separate questions. Could we measure events reliably? Could code then make the choice on a real question?

Evidence | README.md | coverage.csv | Challenge/totals.csv | guarded.py

# E10 | When should code override a reader?

If the reader can mark when each event occurs, a program can decide which option came before or after. This works only if the list of events is reliable.

## The test

Eight readers returned to the same 104 questions on 68 clips. Direct viewing used two sheets of 16 pictures. The focused version kept the global sheet and picked eight close and eight more widely spread views on the requested side of an earlier GPT estimate. In five questions there were fewer than sixteen different suitable views.

## The decision rule

The reader marked a position for the reference and for each option, without knowing which direction the question would ask about. Zero meant absent. The program looked for the nearest eligible position on the requested side. It could decline. The combined policy retried skips with focused views and could replace an answer on an authored pair if just one candidate qualified.

## Where it broke

For PN037, Sonnet 5.6 gave both right answers directly, B and C. Its event list put A at 2, the reference at 21 and B at 25. It left out C. Code selected A and B, losing both answers. Across all questions the standalone rule could choose in only 247 of 832 cases. It got 162 right. In 342 cases the response could not be read as a map.

## What changed the score

Direct scored 442 of 832. The combined policy scored 497. Of 59 fixes, 56 rescued nonanswers. On the 650 initial attempts it corrected three and spoiled four. An exploratory check added after seeing Claude’s results asked for a best guess on skips with the original pictures. It reached 539. Every question had an answer, which favored guessing.

## What carried forward

Separately, estimating a crossing between adjacent frames improved both-direction passes from 89 to 109 of 120 new simulated schedules. Only code ran on those. GPT and Gemini had quota failures on the real test. A twelve-reader historical replay used older answers with Sonnet maps and stays separate. Next we replaced single event times with intervals.

Evidence | engine.py | results.csv | control_results.csv | historical.csv

# E11 | Can a system tell when evidence is missing?

A single timestamp is a poor description of a long action. We tried start and end times, searched across the video and checked whether a target could be found again after its track ended.

## How we checked the labels

Sonnet 4.6 and 5.6 independently marked an event interval using the description and images. Neither saw the other reply, direction or choices. One reference was the clip start. Only 23 of the other 71 events had agreement at half overlap or better. These were two related models, also used as answerers in separate calls. Their agreement is a check on consistency, not human verification.

## What changed on real questions

We reused the 68 clips and 104 questions. Across eight readers, direct scored 441 of 832. Searching 64 images with SigLIP2, which compares descriptions with image content, reached 447. Retrying skips using the earlier point estimate gave 490, and retrying with search gave 494. On the stricter paired questions the point retry scored 102 of 256 and search retry 100.

## Did the same object come back?

The tracker could keep a visual description after losing its points, widen the search and propose a return. Of 67 proposed returns, the two annotators agreed on a visible box at half overlap in only 15. Seven of the tracker boxes met that threshold against both. A further feature check accepted all 67 and filtered nothing. These numbers describe claimed returns. Missed returns remain unknown.

## A genuinely unanswerable control

We made 32 shuffled sequences of real stills. One question asked about a visible neighbor and another about a hidden one. Exchanging hidden pictures changed the hidden answer without changing any input pixel. A reliable system must decline that question. Direct got both questions right in 44 of 256 reader and sequence pairs. A location hint reached 72. Detecting the blank tile and forcing a decline reached 82.

## Where the conclusion ends

The missing tile had an explicit signal. A person behind a door need not leave such a signal. We next removed visual doubt by giving the reader exact event records.

Evidence | Findings.md | intervals.csv | reentry_audit.csv | gap_scores.csv

# E12 | Can the reader use a correct list of events?

We gave each reader a reliable timeline and then made the task even easier by telling it the precise time to look up. The gap between those scores measures how much work remains after reading a row.

## What we knew

Twelve clean moving-gate schedules came from E09 and twenty were new. Each contained 20 frames, ten crossings and three flashes. We decoded the clips and recovered the events from colored pixels, checking against the generator. We played each schedule both ways. Four questions per presentation gave 32 times 2 times 4, or 256 choices per condition. Each had four possible colors.

## What we asked

Count outward one to four crossings before or after the middle flash. Find the first or second crossing strictly between two adjacent flashes. Or find the next crossing after a specified color appears for the second or third time. The same color can occur repeatedly. Naming the correct color can hide a wrong event choice.

## What we changed

A reader received all 20 frames, a time-ordered list, the same timestamped rows shuffled, or the ordered list and the exact target timestamp. Each request started fresh and kept the answer options fixed. A program for this limited question language solved all 256 ordered cases.

## What happened

Qwen3-VL scored 58, 65, 67 and 198 of 256 in that order. GPT-5.4 mini scored 64, 104, 78 and 252. It could answer the lookup for 151 of its 152 misses on the ordered list. Astra, Neon and Sonnet 5.6 solved both list orders perfectly. On 64 new schedules we asked only about the fourth crossing before or after. Latest first for before and earliest first for after raised Sonnet 4.6 from 107 to 128 of 128. The instructions changed with the row order.

## Limits and retries

Only five of 32 real-video pairs passed the timing checks. Each hosted reader saw three presentations of 256 controlled and ten pilot questions, or 798 trials. Another 256 lookup and 256 display-order trials were separate. Flash-Lite hit its 128-token limit on 727 of 798. We retried cutoffs once with a larger budget. Later GPT and Gemini calls completed this study.

Evidence | main_scores.csv | main_residuals.csv | policy.csv | executor.py

# E13 | Can the reader follow a key through many exchanges?

We replaced video with a complete written record. A model could now fail because it followed the wrong person, chose the wrong interval or lost track of a chain of events.

## How the world works

Four people each hold one key. They exchange keys at recorded times and send signals that can overlap. A signal includes its start but excludes its end. The person who started a signal remains its sender even if a key changes hands. We made 24 scenarios, each with a 32-row prefix and a 96-row version. Every 32 rows contain 24 signals and eight exchanges.

## What we asked

Ten questions per length covered direct lookup, before, after, between, overlap, ownership, nested conditions, a combined ownership test and two kinds of uncertain reference. For example, find a sender at one signal's start. Identify that person's key. Follow it until another event ends. If two readings of the reference point to the same owner, answer with that owner. If they lead to different owners, choose undetermined.

## How we checked it

A separate solver verified the generated questions. Each had five shuffled options including undetermined. We also changed one exchange partner, added later irrelevant rows and supplied correct times or intermediate owners. The longer main questions themselves differed in difficulty. Adding rows to an unchanged question is a cleaner length test.

## What happened

Each reader answered 480 primary questions. Neon solved all 480. Sonnet 5.6 missed one equal-duration overlap. The six open readers together scored 667 of 2,880 with restricted answer choices. A separate exploratory test used 24 new logs of 192 rows. With four verified subtotals per key Astra rose from 16 to 24 of 24. Sonnet 4.6 scored 2 on its first unaided pass, 6 after retrying seven cutoffs and 22 with help. The open readers rose from 44 to 47 of 144.

## What the help assumed

Neon ran out of space on all 24 unaided attempts. Raising its limit from 4,096 to 16,384 tokens produced 24 correct answers. The program supplying subtotals already knew the calculation and had a complete log. A reader still had to add and recognize a tie. Nothing here located an event in video.

Evidence | DATASET.md | scores.csv | stress_scores.csv | stress.py
