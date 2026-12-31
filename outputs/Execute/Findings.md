# Does executing before and after improve video reasoning?

**It helped models answer more questions. Evidence for better reasoning on questions they already attempted is weak.** Across eight freshly evaluated checkpoints, the hybrid system improved real-video accuracy from **53.1% to 59.7%**. It recovered 56 nonanswers, corrected three wrong choices and replaced four correct answers with wrong ones. There was a net loss of one correct answer among the 650 initially attempted questions.

[Inspect the exact frames and decisions · local archive](../../evidence/LOCAL.md) · [Per-model tables](Tables.md) · [Protocol and reproduction](README.md) · [All paired contrasts](contrasts.csv)

## Real video

The 104 questions cover 68 masked real videos. We scored every model on the same questions. The original questions belong to a selected subset of NExT-QA and Video-MME. The 64 additional questions form 32 matched before/after pairs on other videos from the same sources. This is a development evaluation. All figures below count model–question responses, except the last row, which counts model–video pairs.

| Test | Direct | Focused views only | Hybrid | Best guess on original views | Best guess on focused views |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original questions | 159/320 | 163/320 | **173/320** | 184/320 | 184/320 |
| Matched questions | 283/512 | 282/512 | **324/512** | 355/512 | 370/512 |
| All before | 157/288 | 155/288 | 180/288 | 199/288 | 202/288 |
| All after | 285/544 | 290/544 | 317/544 | 340/544 | 352/544 |
| Both directions right on the same clip | 86/256 | 89/256 | **104/256** | 118/256 | 123/256 |

Direct uses 32 global views without tools. Focus uses 16 global views and 16 on the requested side of a reference estimated previously by GPT-5.4 mini. The hybrid keeps substantive direct answers on original questions and uses focus after a nonanswer. On matched questions it can also replace an answer when the model's event map leaves exactly one option on the requested side. Each best-guess control changes only initial nonanswers. It requests a choice among substantive options, using either the original or focused views.

### What explains the gain?

1. **A second opportunity to answer matters.** On original questions the direct score was 49.7%. Merely rechecking the original images reached 51.9%. Retrying with focused evidence reached 54.1%. Requiring a best guess reached 57.5% with either set of images. Five gains and five losses canceled in that last comparison. All keyed questions have a substantive answer, so this setup rewards guessing. It cannot establish that suppressing abstention would help when evidence really is insufficient.
2. **Changing the frames for everyone was unreliable.** Focus alone gained 92 answers and lost 89 across all 832 responses, a change of +0.36 percentage points (95% clip bootstrap interval −3.15 to +3.97). The hybrid gained +6.61 points (+4.66 to +8.65), of which +5.53 points came from the focused retry rule. Adding the map override to that retry gained +1.08 points (−0.12 to +2.26).
3. **The best evidence for targeted retrieval comes from the authored pairs.** With the same best-guess policy, focus beat the global views by 15/512, or +2.93 points (+0.59 to +5.66). Qwen3.5 accounts for 11 of those 15 net gains. The corresponding difference on original questions was 0.00 points (−1.92 to +2.03). The controls were added after inspecting Claude's initial outcomes. Treat these as exploratory comparisons.
4. **The two datasets need separate interpretation.** For the original NExT-QA questions, hybrid improved 145/288 to 159/288. Original Video-MME stayed at 14/32. Only four original Video-MME questions and four original before questions were available. Original before went from 8/32 to 10/32, and original after went from 151/288 to 163/288. The stronger Video-MME result on authored questions, 141/256 to 167/256, should stay separate.

## Where execution fails

The model first locates a reference and each possible event without being told the direction. Python then orders times, ignores absent events and rejects ties. This removes the need for a model to sort the events itself. It also makes missing evidence explicit.

The standalone executor got **162/832** correct. It could select an answer in 247 cases. In 342 question-level cases the original parser could not read the map. In another 162 the reference was missing. Repeated events, long actions and questions about feelings or causes fit a single timestamp poorly. A missing location cannot establish the absence of an event.

* **A genuine correction on Video-MME.** For PM014-after, Muse chose a child unwrapping a box. It located the “Paradise trees” reference at view 18 and the stockings by the fireplace at view 29. The only other located choice was at view 1. Executing after selected A, the correct answer.
* **A failed override on NExT-QA.** For PN037, Sonnet 5.6 directly answered both directions correctly, B and C. Its map put the reference at 21, A at 2 and B at 25, and omitted C. Execution selected A and B, losing both answers. A unique candidate in an incomplete map can create false confidence.
* **A recovery without a usable map.** On N035-10, Qwen4 declined to answer what the rider did after falling. Its map was all zeros. The focused retry chose grabbing the bridge for support, which matched the key.
* **Output format is part of the problem.** Muse returned only 7/72 maps in the initial numeric format. A second parser recognized another 28 complete labeled maps without guessing missing fields. Strict accuracy rose from 2 to 15 correct out of 104 and hybrid from 68 to 71. The published primary scores retain the initial parser. See [parser sensitivity](formats.csv) and [individual errors](map_audit.csv).

Qwen4 was the clearest example of a model benefiting from a selective policy. It solved both directions on 9/32 clips directly and 17/32 with hybrid. A same-frame best-guess retry reached 24/32. Sonnet 5.6 went from 27 to 26 with hybrid. Qwen2.5-VL never abstained, so retry had no effect even though focused evidence helped it on some questions.

## Controlled motion

The synthetic task has an exact answer when the detector supplies correct event times. The fixed-gate program picks the most recent crossing before and first after one flash. The moving-gate program identifies the middle of three flashes, then skips the closest crossing on each side. We count a hit only when both letters are right.

| Pixel-based program | Fixed gate | Moving gate | New moving schedules, including reversals |
| --- | ---: | ---: | ---: |
| Original tracker and strict ordering | 24/24 | 18/24 | 190/240 |
| Interpolated positions and crossing times | 24/24 | 24/24 | **218/240** |

The earlier Order study reported 20/24 on moving trials using its original tie handling. The stricter program abstains at tied ranks. The interpolation change was developed after inspecting these 24 trials. The independent test used 120 new schedules from the same generator, each played forward and backward. It solved both versions of 109/120 schedules, up from 89. The exact-answer gain was 11.7 points (95% schedule bootstrap interval +6.7 to +17.1). No model saw the additional synthetic set.

The model verification arm used the original strict program. On the moving task, Muse went from 1/24 with the earlier tracker memo to 18/24 with the proposal, and Qwen4 went from 1 to 12. Sonnet 4.6 reached 20. Sonnet 5.6 scored 16, with six responses hitting the token cap. A separately saved longer retry recovered three, yielding 19/24. Several small models failed the two-letter output contract frequently. See [the model-by-model comparison](Tables.md) for prior masked, Python/OpenCV and tracker arms. Those reference conditions came from the earlier runs.

## Run coverage and limitations

Two Claude API checkpoints and six open-weight checkpoints completed 2,624 main calls and 546 controls. The six longer Sonnet calls remain separate. The open models ran on an NVIDIA L4. The Colab balance went from 280.38 to 278.05 compute units. The runtime was released and the service reported zero active assignments. [Usage](usage.csv) records checkpoint revisions, request counts and tokens for the primary calls and controls.

Two probes per endpoint failed for GPT-5.4 mini and GPT-6.3 Astra (429 insufficient_quota), and for Gemini 3.5 Flash-Lite and Gemini 4 Neon (402 RESOURCE_EXHAUSTED). There are **no fresh results for those four**. The [historical replay](historical.csv) covers all 12 models by combining earlier answers with new Sonnet 5.6 maps. That replay measures a mixed system. It cannot tell us how well the four unavailable endpoints would generate their own maps.

All comparisons use silent reconstructed sheets. The focus arm has extra locator information, changes the prompt and resamples the global context. These experiments cannot separate all three effects or establish gains on native unmasked video. The uncertainty intervals resample entire clips, keeping directions and models together.

## Recommendation

For constrained motion tasks, let code order measured events and return the answer directly when the measurements support it. For natural video, preserve a substantive direct answer and use retrieval when the model is uncertain. The next evaluation should include genuinely unanswerable questions and independently labeled event intervals on unseen clips. Compare the two policies at the same answer rate and require both directions to be correct. That would test whether better temporal evidence improves decisions without relying on more guesses.

