# Counts and controls

Direct, Focus and Strict are standalone conditions. Retry, Recheck, Guess and Focus guess keep any substantive direct answer, using new evidence or instructions only when the initial reply was unusable or declined to answer. Guess removes the abstention option. Hybrid also uses unambiguous timestamp overrides on the paired questions. See [protocol](README.md).

## Original questions

| Checkpoint | n | Direct | Focus | Strict | Retry | Hybrid | Recheck | Guess | Focus guess |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet 4.6 | 40 | 16 | 18 | 11 | 20 | 20 | 19 | 26 | 25 |
| Sonnet 5.6 | 40 | 27 | 27 | 15 | 29 | 29 | 28 | 31 | 31 |
| Qwen2.5-VL 3B | 40 | 25 | 23 | 3 | 25 | 25 | 25 | 25 | 25 |
| Qwen3-VL 2B | 40 | 19 | 16 | 5 | 19 | 19 | 19 | 20 | 20 |
| Qwen3.5 4B | 40 | 17 | 19 | 0 | 20 | 20 | 17 | 21 | 21 |
| Qwen4 35B-A3B | 40 | 24 | 22 | 5 | 28 | 28 | 26 | 26 | 27 |
| SmolVLM2 2.2B | 40 | 9 | 12 | 0 | 9 | 9 | 9 | 12 | 12 |
| Muse Glimmer 1.5 30B | 40 | 22 | 26 | 0 | 23 | 23 | 23 | 23 | 23 |
| Pooled | 320 | 159 | 163 | 39 | 173 | 173 | 166 | 184 | 184 |

## Authored direction pairs, question level

| Checkpoint | n | Direct | Focus | Strict | Retry | Hybrid | Recheck | Guess | Focus guess |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet 4.6 | 64 | 57 | 46 | 40 | 58 | 60 | 58 | 58 | 59 |
| Sonnet 5.6 | 64 | 57 | 59 | 49 | 58 | 56 | 57 | 58 | 61 |
| Qwen2.5-VL 3B | 64 | 39 | 46 | 3 | 39 | 39 | 39 | 39 | 39 |
| Qwen3-VL 2B | 64 | 19 | 3 | 4 | 19 | 19 | 19 | 33 | 35 |
| Qwen3.5 4B | 64 | 10 | 27 | 0 | 28 | 28 | 11 | 40 | 51 |
| Qwen4 35B-A3B | 64 | 33 | 28 | 25 | 39 | 47 | 38 | 54 | 54 |
| SmolVLM2 2.2B | 64 | 25 | 29 | 0 | 30 | 30 | 25 | 28 | 27 |
| Muse Glimmer 1.5 30B | 64 | 43 | 44 | 2 | 44 | 45 | 43 | 45 | 44 |
| Pooled | 512 | 283 | 282 | 123 | 315 | 324 | 290 | 355 | 370 |

## Both directions correct on the same video

| Checkpoint | n | Direct | Focus | Strict | Retry | Hybrid | Recheck | Guess | Focus guess |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet 4.6 | 32 | 25 | 15 | 18 | 26 | 28 | 26 | 26 | 27 |
| Sonnet 5.6 | 32 | 27 | 28 | 22 | 27 | 26 | 27 | 28 | 29 |
| Qwen2.5-VL 3B | 32 | 8 | 15 | 0 | 8 | 8 | 8 | 8 | 8 |
| Qwen3-VL 2B | 32 | 2 | 0 | 0 | 2 | 2 | 2 | 5 | 5 |
| Qwen3.5 4B | 32 | 2 | 5 | 0 | 6 | 6 | 2 | 12 | 19 |
| Qwen4 35B-A3B | 32 | 9 | 6 | 9 | 12 | 17 | 13 | 24 | 22 |
| SmolVLM2 2.2B | 32 | 1 | 7 | 0 | 4 | 4 | 1 | 2 | 1 |
| Muse Glimmer 1.5 30B | 32 | 12 | 13 | 1 | 12 | 13 | 12 | 13 | 12 |
| Pooled | 256 | 86 | 89 | 50 | 97 | 104 | 91 | 118 | 123 |

## Before, after and source breakdown

| Split | n | Direct | Focus | Strict | Retry | Hybrid | Recheck | Guess | Focus guess |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 832 | 442 | 445 | 162 | 488 | 497 | 456 | 539 | 554 |
| before | 288 | 157 | 155 | 65 | 175 | 180 | 164 | 199 | 202 |
| after | 544 | 285 | 290 | 97 | 313 | 317 | 292 | 340 | 352 |
| NExT-QA | 544 | 287 | 286 | 85 | 314 | 316 | 298 | 350 | 354 |
| Video-MME | 288 | 155 | 159 | 77 | 174 | 181 | 158 | 189 | 200 |
| original before | 32 | 8 | 14 | 7 | 10 | 10 | 9 | 11 | 12 |
| original after | 288 | 151 | 149 | 32 | 163 | 163 | 157 | 173 | 172 |
| original NExT-QA | 288 | 145 | 149 | 32 | 159 | 159 | 152 | 170 | 170 |
| original Video-MME | 32 | 14 | 14 | 7 | 14 | 14 | 14 | 14 | 14 |
| authored before | 256 | 149 | 141 | 58 | 165 | 170 | 155 | 188 | 190 |
| authored after | 256 | 134 | 141 | 65 | 150 | 154 | 135 | 167 | 180 |
| authored NExT-QA | 256 | 142 | 137 | 53 | 155 | 157 | 146 | 180 | 184 |
| authored Video-MME | 256 | 141 | 145 | 70 | 160 | 167 | 144 | 175 | 186 |

## Paired changes

Whole-clip bootstrap intervals are in percentage points. The two guess conditions are secondary checks.

| Set | Method | Comparison | Wins | Losses | Change | 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| all | hybrid | direct | 59 | 4 | 6.61 | 4.66 to 8.65 |
| all | focus | direct | 92 | 89 | 0.36 | -3.15 to 3.97 |
| all | retry | recheck | 40 | 8 | 3.85 | 2.25 to 5.42 |
| all | force_focus | forced | 32 | 17 | 1.8 | 0.12 to 3.67 |
| all | hybrid | forced | 19 | 61 | -5.05 | -7.18 to -2.95 |
| all | hybrid | retry | 14 | 5 | 1.08 | -0.12 to 2.26 |
| all | forced | direct | 97 | 0 | 11.66 | 9.31 to 14.03 |
| original | hybrid | direct | 14 | 0 | 4.38 | 1.97 to 7.27 |
| original | focus | direct | 32 | 28 | 1.25 | -4.39 to 6.55 |
| original | retry | recheck | 10 | 3 | 2.19 | 0.61 to 3.82 |
| original | force_focus | forced | 5 | 5 | 0.0 | -1.92 to 2.03 |
| original | hybrid | forced | 4 | 15 | -3.44 | -5.65 to -1.25 |
| original | hybrid | retry | 0 | 0 | 0.0 | 0.0 to 0.0 |
| original | forced | direct | 25 | 0 | 7.81 | 4.46 to 11.61 |
| authored | hybrid | direct | 45 | 4 | 8.01 | 5.27 to 10.74 |
| authored | focus | direct | 60 | 61 | -0.2 | -4.49 to 4.69 |
| authored | retry | recheck | 30 | 5 | 4.88 | 2.73 to 7.23 |
| authored | force_focus | forced | 27 | 12 | 2.93 | 0.59 to 5.66 |
| authored | hybrid | forced | 15 | 46 | -6.05 | -9.18 to -2.93 |
| authored | hybrid | retry | 14 | 5 | 1.76 | -0.2 to 3.71 |
| authored | forced | direct | 72 | 0 | 14.06 | 11.13 to 16.99 |

## Where the strict program failed

Counts by question, including two uses of the same map for every matched scene. Missing target means the model assigned zero to the correct option. Some original options describe causes, so a visible event may be a poor representation.

| Status | Original | Authored |
| --- | --- | --- |
| correct | 39 | 123 |
| missing reference | 68 | 94 |
| missing target | 21 | 27 |
| nearer distractor | 29 | 27 |
| same view | 4 | 0 |
| tied first | 1 | 0 |
| unparseable map | 142 | 200 |
| wrong side | 16 | 41 |

## Synthetic exact pairs

Y, D, E, F and G are historical. D gives access to Python and OpenCV, E adds guidance, F restores the frames, and G adds the track memo. Y uses masked sheets. Verify receives the program proposal and the restored sheets with the memo. Each column counts correct two-letter answers out of 24. Invalid counts malformed verification replies, including empty output. A partial ? reply can be well formed and still miss.

### Fixed gate

| Model | Y | D | E | F | G | Verify | Invalid | Both reversals / 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet 4.6 | 3 | 18 | 18 | 1 | 23 | 24 | 0 | 12 |
| Sonnet 5.6 | 24 | 24 | 24 | 21 | 24 | 24 | 0 | 12 |
| Qwen2.5-VL 3B | 0 | 0 | 0 | 0 | 0 | 8 | 6 | 2 |
| Qwen3-VL 2B | 0 | 0 | 0 | 0 | 0 | 0 | 24 | 0 |
| Qwen3.5 4B | 0 | 1 | 0 | 0 | 0 | 0 | 13 | 0 |
| Qwen4 35B-A3B | 2 | 3 | 3 | 2 | 5 | 14 | 1 | 4 |
| SmolVLM2 2.2B | 2 | 2 | 2 | 2 | 1 | 4 | 16 | 0 |
| Muse Glimmer 1.5 30B | 3 | 1 | 5 | 3 | 4 | 24 | 0 | 12 |

### Moving gate

| Model | Y | D | E | F | G | Verify | Invalid | Both reversals / 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet 4.6 | 2 | 6 | 3 | 5 | 17 | 20 | 0 | 9 |
| Sonnet 5.6 | 20 | 19 | 19 | 8 | 15 | 16 | 6 | 6 |
| Qwen2.5-VL 3B | 0 | 0 | 0 | 0 | 0 | 6 | 5 | 1 |
| Qwen3-VL 2B | 0 | 0 | 0 | 0 | 0 | 1 | 21 | 0 |
| Qwen3.5 4B | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 0 |
| Qwen4 35B-A3B | 2 | 5 | 1 | 2 | 1 | 12 | 2 | 3 |
| SmolVLM2 2.2B | 0 | 0 | 0 | 0 | 0 | 7 | 13 | 0 |
| Muse Glimmer 1.5 30B | 1 | 1 | 0 | 0 | 1 | 18 | 0 | 8 |

## Historical replay only

These runs use saved baseline answers, with a single new Sonnet 5.6 event map per reference. Rescue fills historical nonanswers on non-why questions. Selective uses a sole eligible event on the matched questions or a unique nearest event on a nonanswer. The historical prompts and global sheets differ from the current direct arm. No endpoint is credited with generating another model’s timestamps.

| Model | Old direct / 40 | Rescue / 40 | Old direct / 64 | Rescue / 64 | Selective / 64 |
| --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 22 | 23 | 45 | 45 | 55 |
| GPT-6.3 Astra | 33 | 33 | 64 | 64 | 60 |
| Sonnet 4.6 | 18 | 19 | 54 | 54 | 58 |
| Sonnet 5.6 | 25 | 27 | 62 | 62 | 59 |
| Gemini 3.5 Flash-Lite | 23 | 27 | 48 | 49 | 54 |
| Gemini 4 Neon | 27 | 29 | 61 | 61 | 58 |
| Qwen2.5-VL 3B | 26 | 26 | 39 | 39 | 53 |
| Qwen3-VL 2B | 17 | 23 | 20 | 42 | 50 |
| Qwen3.5 4B | 10 | 17 | 8 | 50 | 50 |
| Qwen4 35B-A3B | 10 | 19 | 26 | 51 | 52 |
| SmolVLM2 2.2B | 11 | 16 | 21 | 34 | 51 |
| Muse Glimmer 1.5 30B | 21 | 24 | 48 | 48 | 57 |

