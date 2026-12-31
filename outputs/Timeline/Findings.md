# What models can do with an exact event timeline

**GPT-6.3 Astra, Gemini 4 Neon and Sonnet 5.6 answered every controlled timeline question correctly, even with the rows shuffled.** Their visual scores were already 254, 256 and 255 out of 256. Harder sequences will be needed to measure improvements for these checkpoints.

The clearest evidence of a temporal reasoning difficulty came from models that could read a row yet missed the operation that selects it. GPT-5.4 mini got the matched lookup right on 151 of its 152 ordered-log misses. Gemini 3.5 Flash-Lite did so on all 54 of its misses.

[Inspect individual questions · local archive](../../evidence/LOCAL.md) · [Model tables](Tables.md) · [Design and replication](README.md) · [Completion](completion.csv) · [Matched errors](main_residuals.csv)

All 12 checkpoints completed the same 1,310 distinct trials each, including **5,240 new GPT and Gemini responses**. We reused the original media and labels. We did not rerun completed Claude or open checkpoints. The 15,720 distinct model trials exclude annotation calls, cutoff retries, decoding controls and the small response-budget experiment.

## What changed when perception was removed?

Each model received the same 256 questions in four separate conditions. The original image sheet showed all 20 frames. The chronological log gave every crossing and flash, independently recovered from pixels and matched to the original schedule. A shuffled version kept the timestamps intact. A lookup control asked for the same color at the exact target timestamp. All four shared the same choices and correct letter. Uniform guessing scores 25%.

| Checkpoint | Frames | Ordered log | Shuffled log | Lookup |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 64 | 104 | 78 | 252 |
| GPT-6.3 Astra | 254 | 256 | 256 | 256 |
| Sonnet 4.6 | 127 | 248 | 254 | 256 |
| Sonnet 5.6 | 255 | 256 | 256 | 256 |
| Gemini 3.5 Flash-Lite | 88 | 202 | 238 | 256 |
| Gemini 4 Neon | 256 | 256 | 256 | 256 |
| Qwen2.5-VL 3B | 63 | 90 | 63 | 232 |
| Qwen3-VL 2B | 58 | 65 | 67 | 198 |
| Qwen3.5 4B | 65 | 83 | 77 | 205 |
| Qwen4 35B-A3B | 82 | 71 | 59 | 247 |
| SmolVLM2 2.2B | 54 | 73 | 68 | 113 |
| Muse Glimmer 1.5 30B | 55 | 112 | 83 | 256 |

Each cell is correct out of 256. Compare conditions within rows. Hosted models could generate text freely, including a longer retry for provider-reported cutoffs. Open models used constrained single-letter decoding on a Colab NVIDIA L4. Model-specific inference budgets and reasoning settings limit cross-model comparisons. [First-pass scores](scores.csv) and [main scores](main_scores.csv) are separate.

### What happened to the same questions?

| Checkpoint | Fixed | Lost | Change (pp) | 95% interval | Log misses | Invalid log | Valid miss, lookup right |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 74 | 34 | +15.6 | +6.2 to +25.0 | 152 | 0 | 151 |
| GPT-6.3 Astra | 2 | 0 | +0.8 | +0.0 to +1.9 | 0 | 0 | 0 |
| Sonnet 4.6 | 123 | 2 | +47.3 | +40.2 to +53.9 | 8 | 0 | 8 |
| Sonnet 5.6 | 1 | 0 | +0.4 | +0.0 to +1.2 | 0 | 0 | 0 |
| Gemini 3.5 Flash-Lite | 130 | 16 | +44.5 | +36.3 to +52.7 | 54 | 0 | 54 |
| Gemini 4 Neon | 0 | 0 | +0.0 | +0.0 to +0.0 | 0 | 0 | 0 |

Fixed and lost count changes from frames to ordered logs. The last column counts wrong, parseable ordered answers with a correct matched lookup. Invalid outputs count as misses in accuracy. Schedule bootstrap intervals are in percentage points (pp). Each resample keeps time reversals and related questions together.

* **GPT-5.4 mini** scored 25.0% on frames, 40.6% on the ordered log and 98.4% on lookup. It still missed 117 questions on both frames and ordered logs that it got right on lookup. Shuffling dropped accuracy by 10.2 percentage points (95% interval 2.3 to 17.6 points lower).
* **Gemini 3.5 Flash-Lite** scored 34.4% on frames, 78.9% on ordered logs and 93.0% on shuffled logs. Shuffling fixed 46 errors and introduced ten, a net gain of 14.1 points (95% interval 7.8 to 20.3). This shows sensitivity to presentation. It does not establish which strategy the model used. Half of its ordered misses were before questions.
* **GPT-6.3 Astra and Gemini 4 Neon** missed zero ordered and shuffled questions under these settings. The image condition left two possible improvements for Astra and none for Neon.

* **Sonnet 4.6** fixed 123 of its 129 visual misses on the ordered log and lost two visual successes. The net gain was 47.3 percentage points, with a 95% schedule bootstrap interval of 40.2 to 53.9. All eight ordered misses passed lookup. The image-to-log change also simplifies the representation, so these gains cannot be assigned entirely to perception.
* **Sonnet 5.6** fixed its one visual miss. This test gives little information about its limit on harder sequences.
* **Six open checkpoints** produced 1,536 controlled decisions per condition. They moved from 24.5% on frames to 32.2% on ordered logs, a gain of 7.6 points (95% interval 5.1 to 10.2). Of 1,159 visual misses, 315 were corrected by the log. Another 658 remained wrong with the log but passed lookup. The remaining 186 failed all three. The log also introduced 198 new errors. These are observed response patterns, and correct guesses can move items between groups.
* **The strongest sign of a reasoning problem** is that 828 of 1,042 ordered-log errors across open checkpoints (79.5%) passed the matched lookup. Qwen4 passed lookup on 176 of its 185 ordered misses and Muse on 144 of 144. Smol passed only 53 of 183, leaving substantial uncertainty about basic row reading and mapping colors to choices. The 79.5% is conditional on a log error. It is not an estimate of the fraction of all video errors caused by reasoning.

The open models dropped another 5.0 points with shuffled rows (95% interval 3.0 to 6.9 points lower). On the 20 fresh base schedules alone, the image-to-log gain was 7.1 points. Intervals resample schedules, preserving reversals, query pairs and model dependence.

## Which operations were difficult?

| Ordered log | Before | After | Between | Repeated event |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 22/64 | 23/64 | 24/64 | 35/64 |
| GPT-6.3 Astra | 64/64 | 64/64 | 64/64 | 64/64 |
| Sonnet 4.6 | 57/64 | 63/64 | 64/64 | 64/64 |
| Sonnet 5.6 | 64/64 | 64/64 | 64/64 | 64/64 |
| Gemini 3.5 Flash-Lite | 37/64 | 54/64 | 55/64 | 56/64 |
| Gemini 4 Neon | 64/64 | 64/64 | 64/64 | 64/64 |
| Six open checkpoints | 97/384 | 123/384 | 132/384 | 142/384 |
| Open accuracy | 25.3% | 32.0% | 34.4% | 37.0% |

Before and after require counting one to four crossings from the middle flash. Between uses the first or second crossing within two flashes. Repeated event asks what crosses next after the second or third crossing of a specified color. These templates have different difficulty. Their ranking is specific to this experiment. Of 300 open-model pairs where before and after had different true colors, just 28 had both answers right with the ordered log.

## When does reversing the rows help?

Seven of eight ordered-log errors for Sonnet 4.6 involved counting four crossings backward. All seven were correct on the shuffled log. We tested the pattern again on **64 fresh independently checked schedules**, asking for the fourth crossing before and after the middle flash. Every question was repeated with the timestamp order reversed on the page. Event times and answers stayed fixed.

| Checkpoint | Before ↑ | Before ↓ | After ↑ | After ↓ | Aligned / 128 | Opposed / 128 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 17 | 22 | 23 | 19 | 45 | 36 |
| GPT-6.3 Astra | 64 | 64 | 64 | 64 | 128 | 128 |
| Sonnet 4.6 | 43 | 64 | 64 | 60 | 128 | 103 |
| Sonnet 5.6 | 64 | 64 | 64 | 64 | 128 | 128 |
| Gemini 3.5 Flash-Lite | 22 | 36 | 59 | 45 | 95 | 67 |
| Gemini 4 Neon | 64 | 64 | 64 | 64 | 128 | 128 |
| Qwen2.5-VL 3B | 13 | 19 | 20 | 11 | 39 | 24 |
| Qwen3-VL 2B | 15 | 15 | 20 | 20 | 35 | 35 |
| Qwen3.5 4B | 16 | 18 | 15 | 16 | 33 | 32 |
| Qwen4 35B-A3B | 17 | 16 | 14 | 14 | 30 | 31 |
| SmolVLM2 2.2B | 8 | 17 | 20 | 13 | 37 | 21 |
| Muse Glimmer 1.5 30B | 18 | 18 | 20 | 25 | 38 | 43 |

↑ means earliest first and ↓ means latest first. Each direction column is out of 64. Aligned means latest first for before and earliest first for after. Opposed reverses that policy. For the improvement over a conventional chronological log, compare aligned with the sum of the two ↑ columns.

GPT-6.3 Astra and Gemini 4 Neon answered every follow-up correctly under either display order. **Gemini 3.5 Flash-Lite improved from 81/128 chronological to 95/128 aligned** (+10.9 points, 95% interval +2.3 to +19.5). GPT-5.4 mini went from 40 to 45 (+3.9 points, interval −3.1 to +10.9). The latter result is inconclusive.

For Sonnet 4.6, displaying **latest first for before and earliest first for after** improved the result from 107/128 with chronological display to 128/128. This gain of 16.4 points has a paired 95% interval of 10.9 to 22.7. Sonnet 5.6 was perfect in both directions. The same change ranged from −0.8 to +7.0 points across the open models. See [all order results](order_scores.csv) and [policy comparisons](policy.csv).

On item D02, the middle flash was at 10. The preceding crossings in chronological order were green at 01, blue at 03, green at 05, red at 07 and yellow at 08. Counting backward gives yellow, red, green, **blue**. Sonnet 4.6 chose red with the earlier time first and blue with the later time first. In 17 of 21 earliest-first before errors, the selected color matched the fourth crossing read from the beginning. Repeated colors make this consistent with a counting-direction error without proving the model’s internal procedure.

## Response limits matter

The initial open run allowed 16 generated tokens. Qwen3-VL returned no parseable answers on the 256 chronological trials. Qwen3.5 hit the same problem on every controlled image trial. Qwen4 had 64 invalid chronological answers. Restricting responses to valid letters removes that scoring issue and also limits external intermediate reasoning. Muse showed strong option bias, choosing B on 235/256 visual trials. The true answer was B on 55. [Response distributions](distributions.csv) and [parsed answers](answers.csv) preserve these diagnostics.

| Checkpoint | Retries | Frames, first → retry policy | Ordered, first → retry policy | Shuffled, first → retry policy |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 0 | 64 → 64 | 104 → 104 | 78 → 78 |
| GPT-6.3 Astra | 0 | 254 → 254 | 256 → 256 | 256 → 256 |
| Sonnet 4.6 | 38 | 117 → 127 | 247 → 248 | 254 → 254 |
| Sonnet 5.6 | 0 | 255 → 255 | 256 → 256 | 256 → 256 |
| Gemini 3.5 Flash-Lite | 727 | 1 → 88 | 32 → 202 | 0 → 238 |
| Gemini 4 Neon | 0 | 256 → 256 | 256 → 256 | 256 → 256 |

Retries count all affected main and lookup trials including the real pilot. Scores in this table cover only the 256 controlled questions per condition. We retried based on stop reasons alone. The original response remains in the archive.

Flash-Lite reached the initial 128-token cap on 727 of 798 main trials. All 727 were retried once at 4,096 tokens. No GPT or Neon answer required this retry. Flash-Lite’s first-pass scores reflect heavy truncation. Seven controlled visual answers still failed the original parser after retry. A [sensitivity check](terminal_sensitivity.csv) accepting explicit terminal wording such as “the correct option is D” increased the image score from 88 to 91 out of 256 and the real-video image score from 9 to 10 out of 10. Neither of its timeline scores changed. The main comparison retains the original parser.

We repeated 32 ordered questions per checkpoint with a 1,024-token cap and no letter constraint. There was one question per base schedule and eight per operation. Qwen4 got 9/32 with one-letter decoding and 10/32 under the longer cap with the strict parser. Six completed responses used an unexpected format. A secondary parser that also accepts an explicit leading choice or a final answer followed by a checkmark scored 14/32. Qwen3-VL got 8/32 constrained and 6/32 with the longer cap, with 26 cutoffs. These small checks show how decoding and parsing affect scores. The one-letter results describe immediate choice behavior. They do not bound performance under longer reasoning. [Inspect the budget test](budget_answers.csv).

## Natural-video check

Two independent calls per event description and a visual audit retained five of 32 existing authored pairs, three from Video-MME and two from NExT-QA. The ten questions per checkpoint use the same sampled boards and checked three-view logs.

| Hosted checkpoint | Frames | Ordered | Shuffled |
| --- | ---: | ---: | ---: |
| GPT-5.4 mini | 8 | 10 | 9 |
| GPT-6.3 Astra | 10 | 10 | 10 |
| Sonnet 4.6 | 7 | 10 | 10 |
| Sonnet 5.6 | 10 | 10 | 10 |
| Gemini 3.5 Flash-Lite | 9 | 10 | 10 |
| Gemini 4 Neon | 10 | 10 | 10 |

The six open models went from 26/60 on images to 55/60 on ordered logs and 35/60 on shuffled logs. The selected descriptions overlap the answer options and make distractors easier to eliminate. Related Claude checkpoints assisted verification. This small, selected pilot cannot establish performance on full videos or official benchmark questions.

## Implication for the harness

Use a checked, timestamped log as the interface between video processing and answering. When queries match supported operations, execute selection and counting in code and return the evidence time with the answer. The [prompt-only executor](executor.py) recovered the exact time, color and choice for all 256 ordered, 256 shuffled and 256 lookup prompts. It handles a limited grammar and assumes the logged events are correct. For model-only answers, displaying the log in the requested counting direction is a useful fallback for Sonnet 4.6 and Gemini 3.5 Flash-Lite. Retain the full chronological log for audit. The next end-to-end comparison should swap in extracted logs on the same clips and measure event recall and query accuracy separately.

