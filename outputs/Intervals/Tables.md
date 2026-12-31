# Results by model

Numbers are counts correct. Point uses the earlier shared reference position. Interval expands around it. Tracked adds persistent boxes. Search is the exploratory SigLIP2 pass. Retry uses the named method only after a direct nonanswer, including invalid replies. [Protocol](README.md) · [Primary contrasts](real_scores_effects.csv) · [Search contrasts](search_scores_effects.csv).

## All natural-video questions

| Model | n | Direct | Point | Interval | Tracked | Search | Point retry | Tracked retry | Search retry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet 4.6 | 104 | 75 | 65 | 63 | 63 | 63 | 80 | 78 | 78 |
| Sonnet 5.6 | 104 | 84 | 87 | 83 | 87 | 84 | 87 | 90 | 88 |
| Qwen2.5-VL 3B | 104 | 64 | 70 | 67 | 70 | 63 | 64 | 64 | 64 |
| Qwen3-VL 2B | 104 | 38 | 19 | 20 | 20 | 23 | 38 | 39 | 39 |
| Qwen3.5 4B | 104 | 25 | 46 | 45 | 42 | 45 | 47 | 43 | 48 |
| Qwen4 35B-A3B | 104 | 52 | 53 | 58 | 56 | 62 | 65 | 66 | 69 |
| SmolVLM2 2.2B | 104 | 34 | 41 | 38 | 38 | 38 | 39 | 36 | 38 |
| Muse Glimmer 1.5 30B | 104 | 69 | 69 | 72 | 72 | 69 | 70 | 70 | 70 |
| Pooled | 832 | 441 | 450 | 446 | 448 | 447 | 490 | 486 | 494 |

## Original questions

| Model | n | Direct | Point | Interval | Tracked | Search | Point retry | Tracked retry | Search retry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet 4.6 | 40 | 16 | 18 | 17 | 18 | 17 | 20 | 18 | 18 |
| Sonnet 5.6 | 40 | 27 | 28 | 27 | 29 | 26 | 29 | 31 | 30 |
| Qwen2.5-VL 3B | 40 | 25 | 23 | 24 | 26 | 22 | 25 | 25 | 25 |
| Qwen3-VL 2B | 40 | 19 | 16 | 16 | 16 | 19 | 19 | 19 | 19 |
| Qwen3.5 4B | 40 | 17 | 19 | 19 | 18 | 17 | 20 | 19 | 20 |
| Qwen4 35B-A3B | 40 | 23 | 19 | 22 | 22 | 22 | 24 | 26 | 26 |
| SmolVLM2 2.2B | 40 | 9 | 12 | 12 | 14 | 12 | 9 | 10 | 9 |
| Muse Glimmer 1.5 30B | 40 | 25 | 23 | 24 | 23 | 23 | 25 | 25 | 25 |
| Pooled | 320 | 161 | 158 | 161 | 166 | 158 | 171 | 173 | 172 |

## Paired questions

| Model | n | Direct | Point | Interval | Tracked | Search | Point retry | Tracked retry | Search retry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet 4.6 | 64 | 59 | 47 | 46 | 45 | 46 | 60 | 60 | 60 |
| Sonnet 5.6 | 64 | 57 | 59 | 56 | 58 | 58 | 58 | 59 | 58 |
| Qwen2.5-VL 3B | 64 | 39 | 47 | 43 | 44 | 41 | 39 | 39 | 39 |
| Qwen3-VL 2B | 64 | 19 | 3 | 4 | 4 | 4 | 19 | 20 | 20 |
| Qwen3.5 4B | 64 | 8 | 27 | 26 | 24 | 28 | 27 | 24 | 28 |
| Qwen4 35B-A3B | 64 | 29 | 34 | 36 | 34 | 40 | 41 | 40 | 43 |
| SmolVLM2 2.2B | 64 | 25 | 29 | 26 | 24 | 26 | 30 | 26 | 29 |
| Muse Glimmer 1.5 30B | 64 | 44 | 46 | 48 | 49 | 46 | 45 | 45 | 45 |
| Pooled | 512 | 280 | 292 | 285 | 282 | 289 | 319 | 313 | 322 |

## Both directions correct on one video

| Model | n | Direct | Point | Interval | Tracked | Search | Point retry | Tracked retry | Search retry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet 4.6 | 32 | 27 | 16 | 17 | 16 | 17 | 28 | 28 | 28 |
| Sonnet 5.6 | 32 | 27 | 27 | 25 | 27 | 26 | 27 | 28 | 27 |
| Qwen2.5-VL 3B | 32 | 8 | 16 | 13 | 14 | 11 | 8 | 8 | 8 |
| Qwen3-VL 2B | 32 | 2 | 0 | 0 | 0 | 0 | 2 | 2 | 2 |
| Qwen3.5 4B | 32 | 1 | 5 | 5 | 4 | 4 | 5 | 4 | 4 |
| Qwen4 35B-A3B | 32 | 8 | 10 | 9 | 8 | 12 | 14 | 12 | 14 |
| SmolVLM2 2.2B | 32 | 1 | 7 | 6 | 4 | 6 | 4 | 1 | 3 |
| Muse Glimmer 1.5 30B | 32 | 14 | 14 | 17 | 17 | 14 | 14 | 14 | 14 |
| Pooled | 256 | 88 | 95 | 92 | 90 | 90 | 102 | 97 | 100 |

## Dataset and direction

| Split | n | Direct | Point | Interval | Tracked | Search | Point retry | Tracked retry | Search retry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 832 | 441 | 450 | 446 | 448 | 447 | 490 | 486 | 494 |
| original | 320 | 161 | 158 | 161 | 166 | 158 | 171 | 173 | 172 |
| authored | 512 | 280 | 292 | 285 | 282 | 289 | 319 | 313 | 322 |
| NExT-QA | 544 | 290 | 285 | 277 | 278 | 283 | 315 | 311 | 317 |
| Video-MME | 288 | 151 | 165 | 169 | 170 | 164 | 175 | 175 | 177 |
| before | 288 | 159 | 159 | 156 | 157 | 161 | 178 | 176 | 179 |
| after | 544 | 282 | 291 | 290 | 291 | 286 | 312 | 310 | 315 |
| original before | 32 | 10 | 14 | 15 | 15 | 11 | 11 | 12 | 10 |
| original after | 288 | 151 | 144 | 146 | 151 | 147 | 160 | 161 | 162 |
| original NExT-QA | 288 | 147 | 144 | 144 | 148 | 144 | 157 | 159 | 158 |
| original Video-MME | 32 | 14 | 14 | 17 | 18 | 14 | 14 | 14 | 14 |
| authored NExT-QA | 256 | 143 | 141 | 133 | 130 | 139 | 158 | 152 | 159 |
| authored Video-MME | 256 | 137 | 151 | 152 | 152 | 150 | 161 | 161 | 163 |

## Paired changes in percentage points

Each 95% interval resamples video IDs 5,000 times with replacement. The models stay fixed.

| Subset | Method | Compared with | Wins | Losses | Change | 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| all | focus | direct | 93 | 84 | 1.08 | -2.29 to 4.52 |
| all | extent | focus | 25 | 29 | -0.48 | -2.42 to 1.53 |
| all | persist | extent | 23 | 21 | 0.24 | -1.72 to 2.27 |
| all | persist | direct | 92 | 85 | 0.84 | -2.48 to 4.25 |
| all | persist | focus | 32 | 34 | -0.24 | -2.18 to 1.67 |
| all | retry_persist | direct | 45 | 0 | 5.41 | 3.97 to 6.92 |
| all | retry_persist | retry_focus | 10 | 14 | -0.48 | -1.62 to 0.64 |
| original | focus | direct | 25 | 28 | -0.94 | -5.21 to 3.29 |
| original | extent | focus | 12 | 9 | 0.94 | -1.64 to 3.75 |
| original | persist | extent | 12 | 7 | 1.56 | -1.04 to 4.36 |
| original | persist | direct | 30 | 25 | 1.56 | -2.7 to 5.79 |
| original | persist | focus | 18 | 10 | 2.5 | -0.62 to 5.52 |
| original | retry_persist | direct | 12 | 0 | 3.75 | 1.69 to 5.94 |
| original | retry_persist | retry_focus | 5 | 3 | 0.62 | -1.04 to 2.22 |
| authored | focus | direct | 68 | 56 | 2.34 | -2.34 to 7.23 |
| authored | extent | focus | 13 | 20 | -1.37 | -4.1 to 1.37 |
| authored | persist | extent | 11 | 14 | -0.59 | -3.12 to 2.15 |
| authored | persist | direct | 62 | 60 | 0.39 | -4.1 to 5.27 |
| authored | persist | focus | 14 | 24 | -1.95 | -4.49 to 0.2 |
| authored | retry_persist | direct | 33 | 0 | 6.45 | 4.49 to 8.4 |
| authored | retry_persist | retry_focus | 5 | 11 | -1.17 | -2.54 to 0.2 |
| all | semantic | direct | 93 | 87 | 0.72 | -2.5 to 4.08 |
| all | semantic | persist | 36 | 37 | -0.12 | -2.3 to 2.16 |
| all | semantic | focus | 32 | 35 | -0.36 | -2.45 to 1.84 |
| all | retry_semantic | direct | 53 | 0 | 6.37 | 4.72 to 8.05 |
| all | retry_semantic | retry_focus | 14 | 10 | 0.48 | -0.51 to 1.58 |
| original | semantic | direct | 24 | 27 | -0.94 | -5.49 to 3.53 |
| original | semantic | persist | 15 | 23 | -2.5 | -6.25 to 1.22 |
| original | semantic | focus | 15 | 15 | 0.0 | -3.75 to 3.75 |
| original | retry_semantic | direct | 11 | 0 | 3.44 | 1.35 to 5.65 |
| original | retry_semantic | retry_focus | 5 | 4 | 0.31 | -1.32 to 1.88 |
| authored | semantic | direct | 69 | 60 | 1.76 | -2.54 to 6.45 |
| authored | semantic | persist | 21 | 14 | 1.37 | -1.17 to 4.1 |
| authored | semantic | focus | 17 | 20 | -0.59 | -3.12 to 1.95 |
| authored | retry_semantic | direct | 42 | 0 | 8.2 | 6.05 to 10.36 |
| authored | retry_semantic | retry_focus | 9 | 6 | 0.59 | -0.78 to 1.95 |

## Hidden-shot experiment

Each model answers 32 visible and 32 unknowable questions. Both requires one right answer and one justified abstention on the same timeline. The visibility rule forces E only for a missing requested tile. The separate pixel solver knows the grid layout and scores 64/64. It runs once.

| Checkpoint | Direct visible | Direct unknown | Direct both | Hint visible | Hint unknown | Hint both | Guarded both |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet 4.6 | 24 | 12 | 9 | 25 | 30 | 24 | 25 |
| Sonnet 5.6 | 32 | 32 | 32 | 32 | 32 | 32 | 32 |
| Qwen2.5-VL 3B | 3 | 15 | 3 | 14 | 11 | 5 | 14 |
| Qwen3-VL 2B | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.5 4B | 0 | 26 | 0 | 0 | 26 | 0 | 0 |
| Qwen4 35B-A3B | 1 | 24 | 0 | 0 | 32 | 0 | 0 |
| SmolVLM2 2.2B | 0 | 30 | 0 | 0 | 0 | 0 | 0 |
| Muse Glimmer 1.5 30B | 0 | 32 | 0 | 11 | 32 | 11 | 11 |
| Pooled | 60 | 171 | 44 | 82 | 163 | 72 | 82 |

## Motion verification

Each tier contains 24 trials, from 12 schedules and their reversals. The independent pixel program scored 24/24 on each tier. Verify requires the final model response to contain two correct letters. Invalid counts include empty responses.

| Model | Tier | Verify | Invalid | Both versions / 12 |
| --- | --- | --- | --- | --- |
| Sonnet 4.6 | fixed | 24 | 0 | 12 |
| Sonnet 4.6 | moving | 24 | 0 | 12 |
| Sonnet 5.6 | fixed | 24 | 0 | 12 |
| Sonnet 5.6 | moving | 24 | 0 | 12 |
| Qwen2.5-VL 3B | fixed | 4 | 9 | 0 |
| Qwen2.5-VL 3B | moving | 1 | 22 | 0 |
| Qwen3-VL 2B | fixed | 0 | 24 | 0 |
| Qwen3-VL 2B | moving | 0 | 24 | 0 |
| Qwen3.5 4B | fixed | 0 | 22 | 0 |
| Qwen3.5 4B | moving | 0 | 23 | 0 |
| Qwen4 35B-A3B | fixed | 2 | 0 | 0 |
| Qwen4 35B-A3B | moving | 4 | 0 | 0 |
| SmolVLM2 2.2B | fixed | 1 | 4 | 0 |
| SmolVLM2 2.2B | moving | 1 | 23 | 0 |
| Muse Glimmer 1.5 30B | fixed | 18 | 0 | 6 |
| Muse Glimmer 1.5 30B | moving | 23 | 0 | 11 |

## Interval quality

Inside counts a predicted center within a marked interval. The overlap column is the mean temporal intersection over union. The last column averages the absolute errors of the start and end times in seconds. The first two annotations use different eligible event counts because absence was allowed.

| Annotation | Method | Events | Inside | Overlap | Overlap ≥ 0.5 | Endpoint error (s) |
| --- | --- | --- | --- | --- | --- | --- |
| claude | point | 68 | 20 | 0.0421 | 0 | 10.446 |
| claude | fixed | 68 | 20 | 0.2013 | 12 | 10.309 |
| claude | adaptive | 68 | 20 | 0.1997 | 13 | 10.207 |
| claude | semantic | 68 | 25 | 0.2741 | 21 | 9.22 |
| sonnet | point | 66 | 27 | 0.0524 | 0 | 10.652 |
| sonnet | fixed | 66 | 27 | 0.2096 | 15 | 10.392 |
| sonnet | adaptive | 66 | 27 | 0.2372 | 13 | 10.31 |
| sonnet | semantic | 66 | 26 | 0.3054 | 20 | 8.779 |
| agreed | point | 23 | 17 | 0.1119 | 0 | 5.613 |
| agreed | fixed | 23 | 17 | 0.4096 | 11 | 5.374 |
| agreed | adaptive | 23 | 17 | 0.4038 | 9 | 5.323 |
| agreed | semantic | 23 | 17 | 0.5727 | 14 | 3.458 |
| review | point | 31 | 12 | 0.0547 | 0 | 6.69 |
| review | fixed | 31 | 12 | 0.2894 | 6 | 6.513 |
| review | adaptive | 31 | 12 | 0.3029 | 9 | 6.243 |
| review | semantic | 31 | 17 | 0.3603 | 14 | 4.828 |

## Endpoint coverage

| Checkpoint | Primary | Follow-up | Primary error |
| --- | --- | --- | --- |
| GPT-5.4 mini | 0 | 0 | insufficient_quota |
| GPT-6.3 Astra | 0 | 0 | insufficient_quota |
| Sonnet 4.6 | 592 | 104 | — |
| Sonnet 5.6 | 592 | 104 | — |
| Gemini 3.5 Flash-Lite | 0 | 0 | RESOURCE_EXHAUSTED |
| Gemini 4 Neon | 0 | 0 | RESOURCE_EXHAUSTED |
| Qwen2.5-VL 3B | 592 | 104 | — |
| Qwen3-VL 2B | 592 | 104 | — |
| Qwen3.5 4B | 592 | 104 | — |
| Qwen4 35B-A3B | 592 | 104 | — |
| SmolVLM2 2.2B | 592 | 104 | — |
| Muse Glimmer 1.5 30B | 592 | 104 | — |

