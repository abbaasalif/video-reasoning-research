# What changed when we changed the evidence?

[Findings](Findings.md) · [Inspect any question · local archive](../../evidence/LOCAL.md) · [Illustrated cases](Examples.md)

These checks are descriptive. We chose them after the study design was frozen. The results cannot tell us which error a trained reader would fix.

## Errors that survive every selection

Of the **735 errors** with the temporal adapter, **540** also occurred under every other method. For the other **195**, at least one alternative gave the correct answer. A selector would need to identify the useful alternative before seeing the answer. Some changes could be guesses or decoding variation.

| Panel | Cases | Always right | Sometimes right | Never right | Same wrong letter on all seven |
| --- | --- | --- | --- | --- | --- |
| All readers | 1536 | 591 | 405 | 540 | 464 |
| Hosted | 768 | 357 | 267 | 144 | 107 |
| Open weights | 768 | 234 | 138 | 396 | 357 |
| GPT-5.4 mini | 128 | 23 | 76 | 29 | 17 |
| GPT-6.3 Astra | 128 | 82 | 37 | 9 | 6 |
| Claude Sonnet 4.6 | 128 | 49 | 29 | 50 | 39 |
| Claude Sonnet 5.6 | 128 | 72 | 38 | 18 | 16 |
| Gemini 3.5 Flash Lite | 128 | 37 | 64 | 27 | 20 |
| Gemini 4 Neon | 128 | 94 | 23 | 11 | 9 |
| Qwen2.5-VL 3B | 128 | 40 | 26 | 62 | 58 |
| Qwen3-VL 2B | 128 | 38 | 19 | 71 | 67 |
| Qwen3.5 4B | 128 | 37 | 25 | 66 | 57 |
| Qwen4 35B-A3B | 128 | 39 | 39 | 50 | 36 |
| SmolVLM2 2.2B | 128 | 38 | 14 | 76 | 71 |
| Muse Glimmer 1.5 30B | 128 | 42 | 15 | 71 | 68 |

On **110 of 128 questions**, at least one reader was correct under all seven methods while another was wrong under all seven. All readers saw exactly the same JPEG sheets under each of the five unguided methods. The reader implementations can process those images at different resolutions. Accuracy differences may reflect training, image processing, answer priors or decoding. Correct answers are possible by chance.

[Readers consistently right or wrong on each question](reader_spread.csv) · [Sensitivity by model](sensitivity.csv)

## Do additional action hits help?

An interval is hit when a selected frame lies inside it. We grouped clips by how the number of hits changed from the frozen physics selector to the temporal adapter. Each recording contributes two questions for each reader. The same number of hits can include different actions. Some actions have no bearing on the question.

| Intervals | Adapter hits vs frozen | Recordings | Decisions | Fixes | Losses | Change in points |
| --- | --- | --- | --- | --- | --- | --- |
| All intervals | More | 22 | 528 | 22 | 21 | +0.19 |
| All intervals | Same number | 33 | 792 | 46 | 41 | +0.63 |
| All intervals | Fewer | 9 | 216 | 7 | 12 | -2.31 |
| Up to one second | More | 7 | 168 | 8 | 3 | +2.98 |
| Up to one second | Same number | 47 | 1128 | 54 | 61 | -0.62 |
| Up to one second | Fewer | 10 | 240 | 13 | 10 | +1.25 |

These groups are defined by the selected images. Differences between them cannot establish a causal effect of covering more intervals. [Counts](hit_changes.csv)

## What happens if we drop malformed answers?

The primary scores count every invalid response as wrong. Claude Sonnet 4.6 gave six answers the parser could not read. Qwen2.5-VL emitted an exclamation mark ten times despite the decoding constraint. Those outputs occurred on v46 and v51. The saved logs do not establish why this happened. We kept the original results. Here we exclude a pair when either answer is invalid.

| Method | Reference | Valid pairs | Fixes | Losses | Change in points |
| --- | --- | --- | --- | --- | --- |
| Temporal adapter | Frozen physics | 1533 | 75 | 74 | +0.07 |
| Temporal adapter | Uniform | 1533 | 65 | 69 | -0.26 |
| Temporal adapter | Raw coverage | 1533 | 71 | 82 | -0.72 |
| Temporal adapter | Shuffled time | 1533 | 81 | 76 | +0.33 |
| Guided adapter | Guided physics | 1533 | 69 | 85 | -1.04 |

[Complete pair sensitivity check](valid_pairs.csv) · [Scored trials](trials.csv)

## How often does the reader pick each letter?

The published answer order is fixed. The key has A correct 47 times, B correct 39 times, C correct 42 times. Always choosing the most frequent letter would score 36.7%. That is a descriptive reference computed after seeing the key. A skewed letter distribution can reflect option content as well as a position preference. A randomized option-order test would separate them.

| Temporal adapter | A | B | C | Invalid | Accuracy | Equal key weight |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 34 | 68 | 26 | 0 | 47.66% | 48.52% |
| GPT-6.3 Astra | 48 | 43 | 37 | 0 | 81.25% | 81.05% |
| Claude Sonnet 4.6 | 28 | 52 | 47 | 1 | 49.22% | 49.68% |
| Claude Sonnet 5.6 | 47 | 42 | 39 | 0 | 71.09% | 70.85% |
| Gemini 3.5 Flash Lite | 33 | 48 | 47 | 0 | 53.91% | 54.42% |
| Gemini 4 Neon | 50 | 37 | 41 | 0 | 89.06% | 88.86% |
| Qwen2.5-VL 3B | 37 | 47 | 42 | 2 | 40.62% | 40.75% |
| Qwen3-VL 2B | 26 | 50 | 52 | 0 | 34.38% | 35.26% |
| Qwen3.5 4B | 23 | 55 | 50 | 0 | 37.5% | 38.29% |
| Qwen4 35B-A3B | 18 | 69 | 41 | 0 | 45.31% | 46.84% |
| SmolVLM2 2.2B | 21 | 47 | 60 | 0 | 35.94% | 36.64% |
| Muse Glimmer 1.5 30B | 16 | 69 | 43 | 0 | 39.84% | 40.95% |

The last column gives equal weight to accuracy on A, B and C keys. [All answer frequencies](choice_counts.csv)

## Valid planning requests only

Keeping only the **1408 of 1536** cases with valid segment requests, the guided adapter changed the number of correct answers by **-11** relative to guided physics (-0.78 points). The main analysis includes all requests and uses the original fallback. This sensitivity check changes which readers and questions contribute. No responses were reparsed.

[All segment decisions](plans.csv) · [Per-model segment counts](segments.csv)
