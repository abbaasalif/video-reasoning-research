# Where each model failed

[Findings](Findings.md) · [Inspect actual trials · local archive](../../evidence/LOCAL.md) · [Methods](README.md) · [All responses by ID](all_trials.csv)

These tables use the first recorded response except in columns marked retry. All rates include invalid responses as errors. Each checkpoint had the same questions. Hosted models could generate explanations and open models had one-letter decoding. The order follows the model list.

## Main scores

The 480 main questions give equal weight to ten operations. In the short and long columns each model has 240 trials. The scale column is long minus short in percentage points with a 95% paired scenario bootstrap interval. Both the targets and the reasoning depth can change with scale.

| Checkpoint | Correct / 480 | Overall | 32 rows | 96 rows | Scale change | Invalid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 168 | 35.0% | 31.2% | 38.8% | +7.5 [+1.7, +13.8] | 0 |
| GPT-6.3 Astra | 474 | 98.8% | 99.6% | 97.9% | -1.7 [-3.3, -0.4] | 0 |
| Sonnet 4.6 | 464 | 96.7% | 97.1% | 96.2% | -0.8 [-3.8, +2.1] | 0 |
| Sonnet 5.6 | 479 | 99.8% | 100.0% | 99.6% | -0.4 [-1.2, +0.0] | 0 |
| Gemini 3.5 Flash-Lite | 315 | 65.6% | 70.4% | 60.8% | -9.6 [-17.5, -2.1] | 3 |
| Gemini 4 Neon | 480 | 100.0% | 100.0% | 100.0% | +0.0 [+0.0, +0.0] | 0 |
| Qwen2.5-VL 3B | 113 | 23.5% | 25.0% | 22.1% | -2.9 [-10.0, +3.8] | 0 |
| Qwen3-VL 2B | 88 | 18.3% | 17.5% | 19.2% | +1.7 [-6.7, +10.4] | 0 |
| Qwen3.5 4B | 108 | 22.5% | 20.0% | 25.0% | +5.0 [-1.2, +11.2] | 0 |
| Qwen4 35B-A3B | 136 | 28.3% | 30.8% | 25.8% | -5.0 [-12.5, +2.5] | 0 |
| SmolVLM2 2.2B | 98 | 20.4% | 20.0% | 20.8% | +0.8 [-5.0, +7.1] | 0 |
| Muse Glimmer 1.5 30B | 124 | 25.8% | 27.1% | 24.6% | -2.5 [-8.3, +3.3] | 0 |

## Operations

Each count is out of 48. Joint requires finding events and following a key. Same means two plausible references lead to the same final owner. Ambiguous requires choosing undetermined.

| Checkpoint | Lookup | Before | After | Between | Overlap | Owner | Nested | Joint | Same | Ambiguous |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 47 | 8 | 6 | 15 | 13 | 7 | 10 | 15 | 0 | 47 |
| GPT-6.3 Astra | 47 | 48 | 48 | 48 | 43 | 48 | 48 | 48 | 48 | 48 |
| Sonnet 4.6 | 43 | 47 | 48 | 47 | 46 | 48 | 47 | 44 | 48 | 46 |
| Sonnet 5.6 | 48 | 48 | 48 | 48 | 47 | 48 | 48 | 48 | 48 | 48 |
| Gemini 3.5 Flash-Lite | 43 | 28 | 37 | 42 | 25 | 36 | 28 | 18 | 20 | 38 |
| Gemini 4 Neon | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 48 |
| Qwen2.5-VL 3B | 23 | 14 | 10 | 8 | 9 | 12 | 12 | 6 | 10 | 9 |
| Qwen3-VL 2B | 5 | 9 | 11 | 11 | 6 | 8 | 7 | 9 | 6 | 16 |
| Qwen3.5 4B | 23 | 12 | 5 | 10 | 11 | 8 | 5 | 9 | 8 | 17 |
| Qwen4 35B-A3B | 44 | 5 | 8 | 6 | 12 | 10 | 4 | 8 | 5 | 34 |
| SmolVLM2 2.2B | 13 | 5 | 7 | 6 | 11 | 9 | 4 | 4 | 8 | 31 |
| Muse Glimmer 1.5 30B | 18 | 10 | 11 | 8 | 14 | 6 | 2 | 8 | 1 | 46 |

## Deciding when to abstain

Every same-answer item is answerable. A false abstention selects undetermined. Invalid replies are different from abstentions. Both candidate senders either match or differ on exactly half of each set.

| Checkpoint | Same correct / 48 | False abstentions / 48 | Ambiguous correct / 48 | Same sender, same answer / 24 | Different senders, same answer / 24 |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 0 | 48 | 47 | 0 | 0 |
| GPT-6.3 Astra | 48 | 0 | 48 | 24 | 24 |
| Sonnet 4.6 | 48 | 0 | 46 | 24 | 24 |
| Sonnet 5.6 | 48 | 0 | 48 | 24 | 24 |
| Gemini 3.5 Flash-Lite | 20 | 15 | 38 | 12 | 8 |
| Gemini 4 Neon | 48 | 0 | 48 | 24 | 24 |
| Qwen2.5-VL 3B | 10 | 11 | 9 | 4 | 6 |
| Qwen3-VL 2B | 6 | 10 | 16 | 4 | 2 |
| Qwen3.5 4B | 8 | 20 | 17 | 3 | 5 |
| Qwen4 35B-A3B | 5 | 29 | 34 | 4 | 1 |
| SmolVLM2 2.2B | 8 | 27 | 31 | 3 | 5 |
| Muse Glimmer 1.5 30B | 1 | 43 | 46 | 1 | 0 |

## Paired changes in the log

The first three counts concern identity pairs with one exchange partner changed. The correct answer always changes. The suffix test keeps the same before and after questions, targets and choices while adding 64 irrelevant later rows. Each column has 48 trials or pairs per model.

| Checkpoint | Edited correct | Both owners right | Repeated answer | Original short | With suffix | Suffix change (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 6 | 0 | 18 | 7 | 11 | +8.3 [-6.2, +22.9] |
| GPT-6.3 Astra | 48 | 48 | 0 | 48 | 48 | +0.0 [+0.0, +0.0] |
| Sonnet 4.6 | 48 | 48 | 0 | 47 | 47 | +0.0 [-6.2, +6.2] |
| Sonnet 5.6 | 48 | 48 | 0 | 48 | 48 | +0.0 [+0.0, +0.0] |
| Gemini 3.5 Flash-Lite | 42 | 31 | 4 | 34 | 40 | +12.5 [-4.2, +27.1] |
| Gemini 4 Neon | 48 | 48 | 0 | 48 | 48 | +0.0 [+0.0, +0.0] |
| Qwen2.5-VL 3B | 16 | 0 | 47 | 16 | 13 | -6.2 [-14.6, +2.1] |
| Qwen3-VL 2B | 2 | 0 | 46 | 10 | 11 | +2.1 [-10.4, +14.6] |
| Qwen3.5 4B | 15 | 0 | 44 | 7 | 6 | -2.1 [-8.3, +4.2] |
| Qwen4 35B-A3B | 11 | 1 | 40 | 10 | 15 | +10.4 [-4.2, +25.0] |
| SmolVLM2 2.2B | 7 | 0 | 48 | 6 | 9 | +6.2 [-2.1, +14.6] |
| Muse Glimmer 1.5 30B | 13 | 0 | 47 | 14 | 13 | -2.1 [-6.2, +0.0] |

## Event and ownership assistance

Each column repeats the same 48 joint questions. Times supplies the two selected time intervals, owners provides a state snapshot after each swap, and both supplies both aids. Fixed and lost compare both aids with the unaided log.

| Checkpoint | Unaided | Times | Owners | Both | Fixed | Lost | Both change (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 15 | 9 | 9 | 14 | 9 | 10 | -2.1 [-18.8, +14.6] |
| GPT-6.3 Astra | 48 | 48 | 48 | 48 | 0 | 0 | +0.0 [+0.0, +0.0] |
| Sonnet 4.6 | 44 | 43 | 48 | 47 | 3 | 0 | +6.2 [+0.0, +12.5] |
| Sonnet 5.6 | 48 | 48 | 48 | 48 | 0 | 0 | +0.0 [+0.0, +0.0] |
| Gemini 3.5 Flash-Lite | 18 | 25 | 24 | 32 | 18 | 4 | +29.2 [+8.3, +47.9] |
| Gemini 4 Neon | 48 | 48 | 48 | 48 | 0 | 0 | +0.0 [+0.0, +0.0] |
| Qwen2.5-VL 3B | 6 | 8 | 7 | 9 | 4 | 1 | +6.2 [-2.1, +14.6] |
| Qwen3-VL 2B | 9 | 9 | 11 | 9 | 3 | 3 | +0.0 [-10.4, +10.4] |
| Qwen3.5 4B | 9 | 8 | 7 | 9 | 0 | 0 | +0.0 [+0.0, +0.0] |
| Qwen4 35B-A3B | 8 | 8 | 7 | 7 | 1 | 2 | -2.1 [-8.3, +4.2] |
| SmolVLM2 2.2B | 4 | 4 | 2 | 3 | 1 | 2 | -2.1 [-10.4, +4.2] |
| Muse Glimmer 1.5 30B | 8 | 8 | 9 | 11 | 3 | 0 | +6.2 [+0.0, +12.5] |

## Exploratory 192-row follow-up

All counts are out of 24. Tie and near use distinct-sender overlaps with a tie or a one-unit margin. Active measures each sender’s active time. Live accumulates points under changing key ownership. Blocks supplies four verified subtotals. Retry replaces only token-limited responses. A missing answer is scored as incorrect, and invalid outputs are also reported separately.

| Checkpoint | Tie | Near | Active | Active retry | Live | Invalid live | Live retry | Invalid retry | Blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 6 | 8 | 7 | 7 | 3 | 0 | 3 | 0 | 3 |
| GPT-6.3 Astra | 20 | 22 | 23 | 23 | 16 | 0 | 16 | 0 | 24 |
| Sonnet 4.6 | 24 | 24 | 19 | 19 | 2 | 7 | 6 | 1 | 22 |
| Sonnet 5.6 | 24 | 24 | 24 | 24 | 23 | 0 | 23 | 0 | 24 |
| Gemini 3.5 Flash-Lite | 9 | 11 | 6 | 6 | 7 | 0 | 7 | 0 | 20 |
| Gemini 4 Neon | 24 | 24 | 23 | 24 | 0 | 24 | 24 | 0 | 24 |
| Qwen2.5-VL 3B | 3 | 5 | 6 | 6 | 7 | 0 | 7 | 0 | 8 |
| Qwen3-VL 2B | 6 | 5 | 4 | 4 | 8 | 0 | 8 | 0 | 7 |
| Qwen3.5 4B | 6 | 10 | 6 | 6 | 10 | 0 | 10 | 0 | 10 |
| Qwen4 35B-A3B | 6 | 4 | 5 | 5 | 7 | 0 | 7 | 0 | 5 |
| SmolVLM2 2.2B | 5 | 1 | 1 | 1 | 5 | 0 | 5 | 0 | 6 |
| Muse Glimmer 1.5 30B | 8 | 6 | 4 | 4 | 7 | 0 | 7 | 0 | 11 |

## Response budgets

The numbers below are mean reported output tokens per task on hosted models, including reported thinking tokens where applicable. Final uses the recorded retry in place of a cutoff. Total counts both attempts. Providers use different tokenizers and output accounting.

| Checkpoint | Live first | Live final | Live total | With subtotals |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 11.0 | 11.0 | 11.0 | 11.0 |
| GPT-6.3 Astra | 637.2 | 637.2 | 637.2 | 25.8 |
| Sonnet 4.6 | 2048.8 | 4380.0 | 5574.6 | 1031.8 |
| Sonnet 5.6 | 3130.8 | 3130.8 | 3130.8 | 138.0 |
| Gemini 3.5 Flash-Lite | 356.3 | 356.3 | 356.3 | 135.8 |
| Gemini 4 Neon | 4096.0 | 6360.8 | 10456.8 | 676.8 |

The [effects table](effects.csv) reports paired changes. The [failure file](failures.csv) gives every miss, including invalid responses. The [overlap traces](overlaps.csv) list the intersection lengths in rank order. The [tracking traces](tracks.csv) show the verified keys and ownership transitions for joint items.
