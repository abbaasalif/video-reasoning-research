# The physics pilot in numbers

[Interpretation](Findings.md) · [Paired replay · local archive](../../evidence/LOCAL.md) · [Design](protocol.md) · [Methods and reproduction](README.md)

Each checkpoint evaluates 24 races, organized as 12 pairs. A single race changes a checkpoint’s accuracy by 4.17 percentage points. Both variants in a pair ask the same question with different correct answers. ID 12 adds color initials to Event 12. Timeline contains eight ordered measurements.

## Full panel

### All models

| Condition | Correct | Accuracy | Invalid | Audit correct | Both correct | Same choice | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blind | 69/288 | 23.96% | 16 | 70 | 1/144 | 111 | — |
| Direct 12 | 135/288 | 46.88% | 7 | 138 | 39/144 | 80 | 15.6% |
| Adaptive 12 | 135/288 | 46.88% | 5 | 138 | 38/144 | 78 | 32.8% |
| Uniform 36 | 136/288 | 47.22% | 5 | 138 | 43/144 | 70 | 62.5% |
| Event 12 | 141/288 | 48.96% | 5 | 144 | 43/144 | 78 | 100.0% |
| ID 12 | 134/288 | 46.53% | 8 | 137 | 42/144 | 69 | 100.0% |
| Timeline | 198/288 | 68.75% | 0 | 198 | 76/144 | 52 | — |
| Memory | 135/288 | 46.88% | 0 | 135 | 41/144 | 76 | 52.7% |

### Hosted

| Condition | Correct | Accuracy | Invalid | Audit correct | Both correct | Same choice | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blind | 33/144 | 22.92% | 16 | 34 | 1/72 | 39 | — |
| Direct 12 | 94/144 | 65.28% | 7 | 97 | 39/72 | 13 | 15.6% |
| Adaptive 12 | 94/144 | 65.28% | 5 | 97 | 38/72 | 14 | 32.8% |
| Uniform 36 | 96/144 | 66.67% | 5 | 98 | 43/72 | 7 | 62.5% |
| Event 12 | 99/144 | 68.75% | 5 | 102 | 43/72 | 14 | 100.0% |
| ID 12 | 96/144 | 66.67% | 8 | 99 | 40/72 | 11 | 100.0% |
| Timeline | 133/144 | 92.36% | 0 | 133 | 62/72 | 6 | — |
| Memory | 91/144 | 63.19% | 0 | 91 | 40/72 | 13 | 54.5% |

### Open weights

| Condition | Correct | Accuracy | Invalid | Audit correct | Both correct | Same choice | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blind | 36/144 | 25.0% | 0 | 36 | 0/72 | 72 | — |
| Direct 12 | 41/144 | 28.47% | 0 | 41 | 0/72 | 67 | 15.6% |
| Adaptive 12 | 41/144 | 28.47% | 0 | 41 | 0/72 | 64 | 32.8% |
| Uniform 36 | 40/144 | 27.78% | 0 | 40 | 0/72 | 63 | 62.5% |
| Event 12 | 42/144 | 29.17% | 0 | 42 | 0/72 | 64 | 100.0% |
| ID 12 | 38/144 | 26.39% | 0 | 38 | 2/72 | 58 | 100.0% |
| Timeline | 65/144 | 45.14% | 0 | 65 | 14/72 | 46 | — |
| Memory | 44/144 | 30.56% | 0 | 44 | 1/72 | 63 | 50.9% |

Same choice counts pairs where a valid letter was repeated. Coverage measures what percentage of the eight crossing times had an indexed image within 25 ms. This does not guarantee visible or readable evidence. The audit parser recovers explicit terminal answers. The primary parser and tool decisions stay unchanged.

## Correct races by model

| Checkpoint | Blind | Direct 12 | Adaptive 12 | Uniform 36 | Event 12 | ID 12 | Timeline | Memory | Out of |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 5 | 6 | 6 | 5 | 7 | 9 | 13 | 4 | 24 |
| GPT-6.3 Astra | 7 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| Claude Sonnet 4.6 | 6 | 5 | 3 | 5 | 4 | 6 | 24 | 4 | 24 |
| Claude Sonnet 5.6 | 3 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| Gemini 3.5 Flash Lite | 8 | 11 | 13 | 14 | 16 | 9 | 24 | 11 | 24 |
| Gemini 4 Neon | 4 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| Qwen2.5-VL 3B | 7 | 9 | 7 | 7 | 9 | 8 | 10 | 7 | 24 |
| Qwen3-VL 2B | 2 | 7 | 7 | 6 | 7 | 6 | 6 | 8 | 24 |
| Qwen3.5 4B | 7 | 7 | 7 | 6 | 8 | 7 | 8 | 6 | 24 |
| Qwen4 35B-A3B | 7 | 6 | 7 | 7 | 7 | 9 | 16 | 9 | 24 |
| SmolVLM2 2.2B | 5 | 7 | 8 | 7 | 7 | 3 | 7 | 6 | 24 |
| Muse Glimmer 1.5 30B | 8 | 5 | 5 | 7 | 4 | 5 | 18 | 8 | 24 |
| All models | 69 | 135 | 135 | 136 | 141 | 134 | 198 | 135 | 288 |
| Hosted | 33 | 94 | 94 | 96 | 99 | 96 | 133 | 91 | 144 |
| Open weights | 36 | 41 | 41 | 40 | 42 | 38 | 65 | 44 | 144 |

## Correct races by question

| Cohort | Question | Blind | Direct 12 | Adaptive 12 | Uniform 36 | Event 12 | ID 12 | Timeline | Memory | Out of |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All models | before | 25 | 47 | 49 | 46 | 50 | 46 | 66 | 48 | 96 |
| All models | after | 26 | 43 | 43 | 40 | 43 | 46 | 70 | 43 | 96 |
| All models | duration | 18 | 45 | 43 | 50 | 48 | 42 | 62 | 44 | 96 |
| Hosted | before | 11 | 31 | 33 | 32 | 35 | 32 | 44 | 30 | 48 |
| Hosted | after | 15 | 30 | 30 | 28 | 30 | 33 | 45 | 30 | 48 |
| Hosted | duration | 7 | 33 | 31 | 36 | 34 | 31 | 44 | 31 | 48 |
| Open weights | before | 14 | 16 | 16 | 14 | 15 | 14 | 22 | 18 | 48 |
| Open weights | after | 11 | 13 | 13 | 12 | 13 | 13 | 25 | 13 | 48 |
| Open weights | duration | 11 | 12 | 12 | 14 | 14 | 11 | 18 | 13 | 48 |

## Pairs with both correct by model

| Checkpoint | Blind | Direct 12 | Adaptive 12 | Uniform 36 | Event 12 | ID 12 | Timeline | Memory | Out of |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 12 |
| GPT-6.3 Astra | 0 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 |
| Claude Sonnet 4.6 | 0 | 1 | 0 | 1 | 0 | 2 | 12 | 2 | 12 |
| Claude Sonnet 5.6 | 0 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 |
| Gemini 3.5 Flash Lite | 1 | 2 | 2 | 6 | 7 | 1 | 12 | 2 | 12 |
| Gemini 4 Neon | 0 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 |
| Qwen2.5-VL 3B | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 12 |
| Qwen3-VL 2B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 |
| Qwen3.5 4B | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 12 |
| Qwen4 35B-A3B | 0 | 0 | 0 | 0 | 0 | 1 | 6 | 1 | 12 |
| SmolVLM2 2.2B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 |
| Muse Glimmer 1.5 30B | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 12 |
| All models | 1 | 39 | 38 | 43 | 43 | 42 | 76 | 41 | 144 |
| Hosted | 1 | 39 | 38 | 43 | 43 | 40 | 62 | 40 | 72 |
| Open weights | 0 | 0 | 0 | 0 | 0 | 2 | 14 | 1 | 72 |

## Pairs with both correct by question

| Cohort | Question | Blind | Direct 12 | Adaptive 12 | Uniform 36 | Event 12 | ID 12 | Timeline | Memory | Out of |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All models | before | 0 | 12 | 13 | 14 | 15 | 14 | 24 | 14 | 48 |
| All models | after | 1 | 12 | 12 | 13 | 13 | 15 | 28 | 14 | 48 |
| All models | duration | 0 | 15 | 13 | 16 | 15 | 13 | 24 | 13 | 48 |
| Hosted | before | 0 | 12 | 13 | 14 | 15 | 12 | 20 | 13 | 24 |
| Hosted | after | 1 | 12 | 12 | 13 | 13 | 15 | 21 | 14 | 24 |
| Hosted | duration | 0 | 15 | 13 | 16 | 15 | 13 | 21 | 13 | 24 |
| Open weights | before | 0 | 0 | 0 | 0 | 0 | 2 | 4 | 1 | 24 |
| Open weights | after | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 24 |
| Open weights | duration | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 24 |

## Paired differences

All changes are in percentage points. Fixed and lost count changes in correctness for the same model on the same clip. Intervals use 20,000 resamples of four whole pairs within each question type, carrying all model responses with them. They describe this small panel. Model variation, repeated generation, task selection and multiplicity are outside the interval.

### All models

| Baseline → alternative | Fixed | Lost | Change | 95% range |
| --- | ---: | ---: | ---: | ---: |
| Direct 12 → Event 12 | 18 | 12 | 2.08 | -1.39 to 5.9 |
| Event 12 → ID 12 | 23 | 30 | -2.43 | -8.68 to 4.17 |
| ID 12 → Timeline | 85 | 21 | 22.22 | 13.89 to 29.51 |
| Direct 12 → Uniform 36 | 19 | 18 | 0.35 | -1.74 to 2.43 |
| Uniform 36 → Memory | 22 | 23 | -0.35 | -4.86 to 4.86 |
| Direct 12 → Memory | 24 | 24 | 0.0 | -4.51 to 4.86 |
| Direct 12 → Adaptive 12 | 10 | 10 | 0.0 | -3.12 to 3.47 |
| Blind → Direct 12 | 99 | 33 | 22.92 | 17.01 to 29.17 |
| Direct 12 → Timeline | 83 | 20 | 21.88 | 16.32 to 27.78 |
| Uniform 36 → Event 12 | 22 | 17 | 1.74 | -1.74 to 4.86 |
| Uniform 36 → Timeline | 82 | 20 | 21.53 | 15.28 to 27.43 |

### Hosted

| Baseline → alternative | Fixed | Lost | Change | 95% range |
| --- | ---: | ---: | ---: | ---: |
| Direct 12 → Event 12 | 13 | 8 | 3.47 | -3.47 to 10.42 |
| Event 12 → ID 12 | 12 | 15 | -2.08 | -9.72 to 6.25 |
| ID 12 → Timeline | 40 | 3 | 25.69 | 17.36 to 32.64 |
| Direct 12 → Uniform 36 | 11 | 9 | 1.39 | -2.08 to 4.86 |
| Uniform 36 → Memory | 9 | 14 | -3.47 | -7.64 to 1.39 |
| Direct 12 → Memory | 8 | 11 | -2.08 | -6.94 to 2.78 |
| Direct 12 → Adaptive 12 | 8 | 8 | 0.0 | -6.25 to 6.94 |
| Blind → Direct 12 | 76 | 15 | 42.36 | 35.42 to 50.0 |
| Direct 12 → Timeline | 41 | 2 | 27.08 | 22.92 to 30.56 |
| Uniform 36 → Event 12 | 11 | 8 | 2.08 | -2.78 to 6.94 |
| Uniform 36 → Timeline | 38 | 1 | 25.69 | 20.83 to 30.56 |

### Open weights

| Baseline → alternative | Fixed | Lost | Change | 95% range |
| --- | ---: | ---: | ---: | ---: |
| Direct 12 → Event 12 | 5 | 4 | 0.69 | -2.78 to 3.47 |
| Event 12 → ID 12 | 11 | 15 | -2.78 | -9.72 to 4.17 |
| ID 12 → Timeline | 45 | 18 | 18.75 | 7.64 to 29.86 |
| Direct 12 → Uniform 36 | 8 | 9 | -0.69 | -4.17 to 2.78 |
| Uniform 36 → Memory | 13 | 9 | 2.78 | -3.47 to 9.03 |
| Direct 12 → Memory | 16 | 13 | 2.08 | -4.86 to 8.33 |
| Direct 12 → Adaptive 12 | 2 | 2 | 0.0 | -2.78 to 2.78 |
| Blind → Direct 12 | 23 | 18 | 3.47 | -3.47 to 10.42 |
| Direct 12 → Timeline | 42 | 18 | 16.67 | 6.94 to 27.08 |
| Uniform 36 → Event 12 | 11 | 9 | 1.39 | -2.08 to 4.86 |
| Uniform 36 → Timeline | 44 | 19 | 17.36 | 6.94 to 28.47 |

## Persistent failure

The six visual conditions include uniform 12 and 36, adaptive 12, both privileged image conditions and memory. “Rescued” means every visual condition missed but the verified sensor log enabled a correct answer. “Persistent” means the timeline missed too. This classification is descriptive.

| Checkpoint | All six missed | Rescued | Persistent | All six correct |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 10 | 3 | 7 | 0 |
| GPT-6.3 Astra | 0 | 0 | 0 | 24 |
| Claude Sonnet 4.6 | 7 | 7 | 0 | 0 |
| Claude Sonnet 5.6 | 0 | 0 | 0 | 24 |
| Gemini 3.5 Flash Lite | 4 | 4 | 0 | 2 |
| Gemini 4 Neon | 0 | 0 | 0 | 24 |
| Qwen2.5-VL 3B | 11 | 4 | 7 | 2 |
| Qwen3-VL 2B | 11 | 0 | 11 | 0 |
| Qwen3.5 4B | 15 | 4 | 11 | 5 |
| Qwen4 35B-A3B | 10 | 6 | 4 | 3 |
| SmolVLM2 2.2B | 15 | 2 | 13 | 2 |
| Muse Glimmer 1.5 30B | 15 | 10 | 5 | 4 |
| All models | 98 | 40 | 58 | 90 |
| Hosted | 21 | 14 | 7 | 74 |
| Open weights | 77 | 26 | 51 | 16 |

## Supplemental control

Three hosted checkpoints reached the ceiling under Direct 12. Each received two additional conditions after primary scores were observed. The direct sheet was re-encoded with only its corner panels or with all panels removed. The same prompt was used. Invalid replies count as misses.

| Checkpoint | Control | Correct | Out of | Invalid |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | endpoints | 13 | 24 | 0 |
| GPT-6.3 Astra | masked | 9 | 24 | 0 |
| Claude Sonnet 5.6 | endpoints | 10 | 24 | 5 |
| Claude Sonnet 5.6 | masked | 0 | 24 | 24 |
| Gemini 4 Neon | endpoints | 14 | 24 | 0 |
| Gemini 4 Neon | masked | 6 | 24 | 0 |

## Paired cases

The values below are numbers of checkpoints that got both variants correct. Select a pair to load it in the viewer.

| Pair | Clips | Changed | mm | Blind | Direct 12 | Adaptive 12 | Uniform 36 | Event 12 | ID 12 | Timeline | Memory |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [after1 · local archive](../../evidence/LOCAL.md) | r22 + r16 | yellow | 40 | 0 | 3 | 3 | 3 | 3 | 4 | 8 | 4 |
| [after2 · local archive](../../evidence/LOCAL.md) | r12 + r11 | yellow | 16 | 1 | 3 | 3 | 3 | 4 | 3 | 8 | 3 |
| [after3 · local archive](../../evidence/LOCAL.md) | r23 + r13 | blue | 48 | 0 | 3 | 3 | 4 | 3 | 5 | 7 | 4 |
| [after4 · local archive](../../evidence/LOCAL.md) | r01 + r20 | red | 32 | 0 | 3 | 3 | 3 | 3 | 3 | 5 | 3 |
| [before1 · local archive](../../evidence/LOCAL.md) | r03 + r10 | blue | 24 | 0 | 3 | 3 | 4 | 4 | 3 | 6 | 3 |
| [before2 · local archive](../../evidence/LOCAL.md) | r05 + r17 | blue | 8 | 0 | 3 | 3 | 3 | 4 | 4 | 7 | 3 |
| [before3 · local archive](../../evidence/LOCAL.md) | r18 + r19 | blue | 8 | 0 | 3 | 4 | 3 | 3 | 4 | 5 | 3 |
| [before4 · local archive](../../evidence/LOCAL.md) | r15 + r02 | yellow | 16 | 0 | 3 | 3 | 4 | 4 | 3 | 6 | 5 |
| [duration1 · local archive](../../evidence/LOCAL.md) | r06 + r21 | blue | 24 | 0 | 3 | 4 | 4 | 4 | 3 | 7 | 3 |
| [duration2 · local archive](../../evidence/LOCAL.md) | r14 + r24 | red | 8 | 0 | 4 | 3 | 5 | 4 | 4 | 5 | 4 |
| [duration3 · local archive](../../evidence/LOCAL.md) | r08 + r07 | blue | 8 | 0 | 4 | 3 | 3 | 3 | 3 | 6 | 3 |
| [duration4 · local archive](../../evidence/LOCAL.md) | r04 + r09 | blue | 32 | 0 | 4 | 3 | 4 | 4 | 3 | 6 | 3 |