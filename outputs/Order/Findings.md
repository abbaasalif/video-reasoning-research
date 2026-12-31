# Do coding tools and tracking improve temporal order judgments?

**The tracking harness helped Sonnet 4.6 substantially. The improvement did not generalize across models.** On the moving-gate test, Sonnet 4.6 rose from 2/24 to 17/24, Sonnet 5.6 fell from 20/24 to 15/24, and the six open models together fell from 3/144 to 2/144. The pooled gain of nine answers came entirely from one model's gain outweighing the others' losses.

**The best result for this controlled task came from reading the tracker’s times with a simple rule.** It solved 24/24 fixed and 20/24 moving trials using masked pixels. For questions defined precisely by event order, I would let code perform the ordering and ask the model to identify the events or handle uncertainty. The next question is whether this division of labor works when the event detector must generalize to new visual conditions.

[Explore actual trials and programs · local archive](../../evidence/LOCAL.md) · [Per-model tables](Tables.md) · [Protocol and reproduction](README.md) · [Run coverage](coverage.csv)

## Matched comparison

For each row, the same eight models completed both tests. Each saw 12 motion schedules forward and backward, giving 192 scored responses per test. A hit requires **both letters in the correct order**. The last two columns count cases where both the original and its reversal were solved, out of 96 model–scene pairs. This stricter measure requires four correct color decisions.

| Input or intervention | Fixed /192 | Moving /192 | Fixed both orders /96 | Moving both orders /96 |
|---|---:|---:|---:|---:|
| Masked sheets, no tools | 34 | 25 | 12 | 9 |
| Model-written Python with OpenCV available | 49 | 31 | 19 | 10 |
| Python with strategy hints | 52 | 23 | 19 | 9 |
| Gap filling alone | 29 | 15 | 11 | 2 |
| Gap filling plus tracking memory | 57 | 34 | 23 | 9 |

The moving-gate harness improved exact responses from **13.0% to 17.7%**. It gained 20 and lost 11, a change of +4.7 percentage points with a 95% scene-bootstrap interval of +1.0 to +8.9. Python gained 12 and lost 6, a change of +3.1 points [−1.6, +7.3]. Tracking and the baseline solved the same number of scenes in both directions. These intervals describe variation across just 12 schedules, with the model roster held fixed. Excluding Sonnet 4.6 changes the tracked result from a gain of 9 to a loss of 6.

Two additional models completed the fixed task. With all ten included, masked sheets scored 60/240, Python 75/240, guided Python 79/240 and tracking 83/240. Tracking versus masked sheets gained 9.6 points [5.4, 12.5]. Its advantage over guided Python was 1.7 points [−0.4, 4.2]. Sonnet 4.6 supplied 20 of the 23 net gains versus the direct baseline.

## Direct video and direct images

The model received all 20 frames without tools in the direct conditions. A model that fails on sheets can still perform well with native video. The separate comparisons below keep the roster matched within each row.

| Completed group | Clean video | Masked video | Masked sheets | Tracked sheets |
|---|---:|---:|---:|---:|
| Fixed, two Gemini and six open models | 37/192 | 34/192 | 33/192 | 36/192 |
| Moving, six open models | 3/144 | 7/144 | 3/144 | 2/144 |

The modest fixed-gate gain of 2/192 over direct masked video has a 95% interval of −2.6 to +4.7 points. The harness lost 5/144 compared with masked video for the moving task. Gemini 4 Neon solved 24/24 with both video formats on the fixed gate. Sonnet 5.6 solved 24/24 with clean sheets in each task. Those are ceiling effects. The open-model results include many format failures, and the 4-bit Qwen4 configuration used CPU offload. This experiment cannot establish an intrinsic limit of any model family.

For the moving gate, the eight complete models scored 30/192 on clean sheets, 25/192 on masked sheets and 31/192 with separate masked frames. This is a challenging task even with the scene exposed under these settings. The 25 hits on masked sheets came with 90 invalid responses and 11 explicit abstentions. Always returning one fixed pair of distinct colors scores 2/24 by construction.

## What actually failed?

1. **Perception and tracking.** The hand-engineered tracker located every reference flash. It recovered all 144 gate contacts on the fixed set. On the moving set it recovered 231 of 240, missed nine and proposed 15 spurious contacts. In moving V23, the blue event at frame 14 was localized at 16. The rule picked yellow as the second event after the flash. It should have picked blue. The same schedule is V21 in reverse.
2. **Using correct evidence.** The tracker supplied correct times for moving V03. The correct pair was GB. Sonnet 5.6 returned BB in the tracked condition. On fixed V04 the correct pair was YB, and Qwen4 returned BY despite a correct event list. These are observable answer failures with adequate structured evidence. The evidence does not reveal the model's internal reasoning.
3. **Code generation and execution.** Among complete runs, 228/480 requested programs on fixed and 81/384 on moving produced text. On moving, 146 had syntax errors, 103 encountered an unsupported operation or a missing key, 25 failed in OpenCV, 24 had other runtime failures and five printed nothing. The limit was reached on 191/384 moving programs. These categories include limitations of the environment and budget. Some programs ran correctly but found no objects because their color thresholds were too narrow. All failed attempts remain in the denominator.
4. **Answer formatting.** After seeing high nonresponse rates, we tested three small Qwen checkpoints with forced two-letter decoding in 576 additional trials. For direct moving inputs each used a single pair on all 24 trials, resulting in 2/24 per model. None solved both orders of a single schedule in any forced condition. The constrained prompt and decoding method may themselves create a preference for certain letters.
5. **Output budget.** On the moving set, 29 unparseable Sonnet 5.6 replies stopped at the token limit. Repeating those final calls with up to 6,144 tokens raised direct masked sheets from 20 to 23, Python from 19 to 23, guided Python from 19 to 23 and tracking from 15 to 18 out of 24. This analysis reuses the original program feedback. Extra budget and sampling variation can both affect a retry. See [budget results](Challenge/budget_sensitivity.csv).
6. **Evaluator limitations.** The first interpreter rejected some valid operations. We corrected the interpreter and replayed cached hosted programs on the fixed set, repeating 74 final calls when feedback changed. The original code and answers are retained. For Sonnet 4.6 the unguided result moved from 8 to 18 correct and guided from 7 to 18. All other models' corrected exact counts stayed unchanged. See [replay audit](tool_replay.csv).

## Scope and run accounting

- **3,957 of 4,800** planned primary responses were saved. The study includes 3,696 responses from complete model–task combinations plus 261 partial Gemini responses. We also ran 576 forced-choice checks and the targeted budget and interpreter checks. The primary data include 922 generated program attempts. Each program arm has a second model call with feedback. Tool use was requested and restricted to a numerical Python subset. A successful print does not prove the model measured the right event. Direct comparisons differ in total compute.
- Ten models completed fixed and eight completed moving. Both GPT endpoints returned 429 insufficient quota before producing any scored answers. Gemini Flash-Lite completed 198/216 moving trials and Gemini Neon 63/216 before HTTP 402. Rechecks confirmed both provider limits. No missing responses were counted as failures. The [partial table](Challenge/partial.csv) reports only observed denominators. The hosted clients resume missing IDs.
- The first L4 completed fixed. Colab ended that runtime during moving. Only locally verified fixed predictions were retained from the first run. The replacement L4 completed the full moving set and all forced-choice trials with incremental local backup. Both reported 23,034 MiB. The observed Colab balance moved from 287.65 to 280.62 compute units, a difference of 7.03 including the interrupted work. Shutdown showed zero assignments. The APIs logged 1,820 successful responses including pilots and retries. [Fixed usage](usage.csv) and [moving usage](Challenge/usage.csv) report tokens rather than estimated dollar charges.
- The synthetic tests use visible colored disks, known frame geometry and tightly defined events. The moving set was added after early fixed results, with more events, a moving line, heavier masks and second-nearest questions. The fixed harness estimates color tracks and event times for this domain. It does not use the earlier natural-video actor locator. These findings should be retested on new clips with independent event annotations before making broader claims about real video understanding.
