# Model results on new recordings

[Findings](Findings.md) · [Interactive evidence · local archive](../../evidence/LOCAL.md) · [Per-question data](per_question.csv) · [All answers](trials.csv)

## Accuracy with 16 frames

The two guided methods use the same segment request for a model and question. All methods use 16 distinct source frames in chronological order. The evaluation gives no credit for unparseable answers.

| Reader | Answers | Uniform | Frozen physics | Raw coverage | Shuffled time | Temporal adapter | Guided physics | Guided adapter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All models | 1536 | 52.4% | 52.1% | 52.9% | 51.8% | 52.1% | 52.5% | 51.5% |
| Hosted | 768 | 64.8% | 65.0% | 65.8% | 64.1% | 65.4% | 65.1% | 63.7% |
| Open weights | 768 | 40.0% | 39.2% | 40.0% | 39.6% | 38.9% | 39.8% | 39.3% |
| GPT-5.4 mini | 128 | 43.8% | 43.8% | 43.0% | 44.5% | 47.7% | 44.5% | 49.2% |
| GPT-6.3 Astra | 128 | 85.2% | 82.8% | 85.9% | 82.8% | 81.2% | 81.2% | 78.9% |
| Claude Sonnet 4.6 | 128 | 50.8% | 52.3% | 48.4% | 50.8% | 49.2% | 52.3% | 49.2% |
| Claude Sonnet 5.6 | 128 | 72.7% | 71.1% | 76.6% | 70.3% | 71.1% | 73.4% | 68.8% |
| Gemini 3.5 Flash Lite | 128 | 49.2% | 57.0% | 52.3% | 53.1% | 53.9% | 53.1% | 50.8% |
| Gemini 4 Neon | 128 | 87.5% | 82.8% | 88.3% | 82.8% | 89.1% | 85.9% | 85.2% |
| Qwen2.5-VL 3B | 128 | 42.2% | 43.0% | 43.8% | 43.8% | 40.6% | 40.6% | 40.6% |
| Qwen3-VL 2B | 128 | 36.7% | 34.4% | 36.7% | 35.9% | 34.4% | 35.2% | 35.9% |
| Qwen3.5 4B | 128 | 39.8% | 38.3% | 39.8% | 41.4% | 37.5% | 44.5% | 38.3% |
| Qwen4 35B-A3B | 128 | 47.7% | 45.3% | 45.3% | 43.0% | 45.3% | 45.3% | 43.8% |
| SmolVLM2 2.2B | 128 | 35.2% | 35.2% | 36.7% | 35.2% | 35.9% | 35.2% | 37.5% |
| Muse Glimmer 1.5 30B | 128 | 38.3% | 39.1% | 37.5% | 38.3% | 39.8% | 38.3% | 39.8% |

[Raw correct counts](accuracy.csv) · [Model revisions and invalid replies](inventory.csv)

## Paired changes in percentage points

Each change compares the first method with the second on the same model and question. A fix changes an error into a correct answer. A loss changes a correct answer into an error. We drew 20,000 stratified bootstrap samples of recordings. Intervals describe recording sampling for this fixed panel and training seed. Secondary contrasts have no correction for multiple comparisons.

| Method | Reference | Fixes | Losses | Change | 95% interval | Identical inputs | Correctness flips on identical inputs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Temporal adapter | Frozen physics | 75 | 74 | +0.07 | -1.69 to +1.89 | 0 | 0 |
| Temporal adapter | Uniform | 65 | 69 | -0.26 | -1.50 to +0.98 | 0 | 0 |
| Temporal adapter | Raw coverage | 71 | 82 | -0.72 | -2.21 to +0.85 | 0 | 0 |
| Temporal adapter | Shuffled time | 81 | 76 | +0.33 | -1.50 to +2.41 | 0 | 0 |
| Guided adapter | Guided physics | 70 | 85 | -0.98 | -2.93 to +0.78 | 0 | 0 |
| Guided adapter | Temporal adapter | 78 | 88 | -0.65 | -2.80 to +1.17 | 128 | 0 |
| Guided adapter | Uniform | 83 | 97 | -0.91 | -3.12 to +1.11 | 0 | 0 |
| Guided physics | Frozen physics | 87 | 81 | +0.39 | -1.30 to +2.08 | 128 | 0 |
| Frozen physics | Uniform | 75 | 80 | -0.33 | -1.95 to +1.24 | 0 | 0 |
| Raw coverage | Uniform | 76 | 69 | +0.46 | -1.11 to +2.02 | 0 | 0 |
| Shuffled time | Uniform | 79 | 88 | -0.59 | -2.67 to +1.30 | 0 | 0 |

### Temporal adapter compared with frozen physics

| Panel | Sample | Fixes | Losses | Change | 95% interval |
| --- | --- | --- | --- | --- | --- |
| All models | all | 75 | 74 | +0.07 | -1.69 to +1.89 |
| All models | random | 38 | 38 | +0.00 | -2.34 to +2.47 |
| All models | temporal | 37 | 36 | +0.13 | -2.60 to +2.73 |
| Hosted | all | 51 | 48 | +0.39 | -2.34 to +3.12 |
| Open weights | all | 24 | 26 | -0.26 | -1.95 to +1.43 |
| GPT-5.4 mini | all | 18 | 13 | +3.91 | -3.91 to +11.72 |
| GPT-6.3 Astra | all | 5 | 7 | -1.56 | -6.25 to +3.12 |
| Claude Sonnet 4.6 | all | 4 | 8 | -3.12 | -7.81 to +1.56 |
| Claude Sonnet 5.6 | all | 7 | 7 | +0.00 | -5.47 to +5.47 |
| Gemini 3.5 Flash Lite | all | 8 | 12 | -3.12 | -9.38 to +3.12 |
| Gemini 4 Neon | all | 9 | 1 | +6.25 | +1.56 to +10.94 |
| Qwen2.5-VL 3B | all | 3 | 6 | -2.34 | -7.03 to +2.34 |
| Qwen3-VL 2B | all | 1 | 1 | +0.00 | -2.34 to +2.34 |
| Qwen3.5 4B | all | 6 | 7 | -0.78 | -6.25 to +4.69 |
| Qwen4 35B-A3B | all | 7 | 7 | +0.00 | -5.47 to +5.47 |
| SmolVLM2 2.2B | all | 3 | 2 | +0.78 | -2.34 to +3.91 |
| Muse Glimmer 1.5 30B | all | 4 | 3 | +0.78 | -3.12 to +4.69 |

### Guided adapter compared with guided physics

| Panel | Sample | Fixes | Losses | Change | 95% interval |
| --- | --- | --- | --- | --- | --- |
| All models | all | 70 | 85 | -0.98 | -2.93 to +0.78 |
| All models | random | 41 | 46 | -0.65 | -2.99 to +1.69 |
| All models | temporal | 29 | 39 | -1.30 | -4.56 to +1.43 |
| Hosted | all | 48 | 59 | -1.43 | -3.91 to +0.91 |
| Open weights | all | 22 | 26 | -0.52 | -2.86 to +1.69 |
| GPT-5.4 mini | all | 13 | 7 | +4.69 | -2.34 to +11.72 |
| GPT-6.3 Astra | all | 5 | 8 | -2.34 | -7.03 to +2.34 |
| Claude Sonnet 4.6 | all | 4 | 8 | -3.12 | -7.81 to +1.56 |
| Claude Sonnet 5.6 | all | 6 | 12 | -4.69 | -11.72 to +2.34 |
| Gemini 3.5 Flash Lite | all | 16 | 19 | -2.34 | -10.16 to +5.47 |
| Gemini 4 Neon | all | 4 | 5 | -0.78 | -5.47 to +3.91 |
| Qwen2.5-VL 3B | all | 6 | 6 | +0.00 | -5.47 to +5.47 |
| Qwen3-VL 2B | all | 3 | 2 | +0.78 | -2.34 to +3.91 |
| Qwen3.5 4B | all | 1 | 9 | -6.25 | -10.94 to -2.34 |
| Qwen4 35B-A3B | all | 7 | 9 | -1.56 | -7.81 to +4.69 |
| SmolVLM2 2.2B | all | 3 | 0 | +2.34 | +0.00 to +4.69 |
| Muse Glimmer 1.5 30B | all | 2 | 0 | +1.56 | +0.00 to +3.91 |

[All comparisons by model and sample](paired.csv)

## Where readers fail

| Reader | Decisions | Both unguided methods wrong | All seven wrong | Same wrong answer throughout | Only adapter correct | All seven correct |
| --- | --- | --- | --- | --- | --- | --- |
| All models | 1536 | 661 | 540 | 464 | 7 | 591 |
| Hosted | 768 | 218 | 144 | 107 | 4 | 357 |
| Open weights | 768 | 443 | 396 | 357 | 3 | 234 |
| GPT-5.4 mini | 128 | 54 | 29 | 17 | 3 | 23 |
| GPT-6.3 Astra | 128 | 17 | 9 | 6 | 0 | 82 |
| Claude Sonnet 4.6 | 128 | 57 | 50 | 39 | 0 | 49 |
| Claude Sonnet 5.6 | 128 | 30 | 18 | 16 | 0 | 72 |
| Gemini 3.5 Flash Lite | 128 | 47 | 27 | 20 | 1 | 37 |
| Gemini 4 Neon | 128 | 13 | 11 | 9 | 0 | 94 |
| Qwen2.5-VL 3B | 128 | 70 | 62 | 58 | 0 | 40 |
| Qwen3-VL 2B | 128 | 83 | 71 | 67 | 0 | 38 |
| Qwen3.5 4B | 128 | 73 | 66 | 57 | 0 | 37 |
| Qwen4 35B-A3B | 128 | 63 | 50 | 36 | 2 | 39 |
| SmolVLM2 2.2B | 128 | 80 | 76 | 71 | 1 | 38 |
| Muse Glimmer 1.5 30B | 128 | 74 | 71 | 68 | 0 | 42 |

The two unguided methods here are the frozen physics selector and the chronological adapter. These are reader–question counts. Several readers can fail on the same question. [Per-question results](per_question.csv)

## Performance by question type

The two halves of the panel contain 32 recordings each. The temporal half guarantees at least one question with a temporal tag per recording. The second question can be of any type. Tags overlap, and a question can belong to several groups. Small groups are descriptive.

| Group | Questions | Uniform | Frozen physics | Raw coverage | Shuffled time | Temporal adapter | Guided physics | Guided adapter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| abstraction | 44 | 49.8% | 48.1% | 49.6% | 47.3% | 48.5% | 47.5% | 47.3% |
| descriptive | 110 | 54.6% | 54.2% | 54.8% | 53.8% | 54.5% | 54.1% | 53.4% |
| explanatory | 14 | 41.7% | 44.6% | 45.2% | 45.2% | 42.3% | 46.4% | 44.0% |
| memory | 8 | 40.6% | 39.6% | 38.5% | 34.4% | 39.6% | 39.6% | 34.4% |
| moving camera | 22 | 43.9% | 46.6% | 48.9% | 47.3% | 45.8% | 45.8% | 47.0% |
| physics | 46 | 48.0% | 49.1% | 50.0% | 48.6% | 47.6% | 51.1% | 48.9% |
| predictive | 4 | 29.2% | 20.8% | 25.0% | 20.8% | 22.9% | 29.2% | 25.0% |
| random | 64 | 53.9% | 52.9% | 53.1% | 52.7% | 52.9% | 52.7% | 52.1% |
| semantics | 30 | 66.1% | 65.8% | 65.8% | 68.1% | 67.8% | 65.3% | 66.1% |
| static camera | 106 | 54.2% | 53.2% | 53.7% | 52.8% | 53.5% | 53.9% | 52.4% |
| tag action counting | 22 | 44.7% | 43.6% | 45.8% | 42.0% | 44.7% | 44.7% | 43.9% |
| tag action recognition | 14 | 50.0% | 47.0% | 48.8% | 52.4% | 48.8% | 50.0% | 50.0% |
| tag adversarial action | 8 | 56.2% | 55.2% | 54.2% | 54.2% | 55.2% | 55.2% | 52.1% |
| tag change detection | 3 | 22.2% | 16.7% | 19.4% | 19.4% | 16.7% | 19.4% | 13.9% |
| tag collision | 2 | 45.8% | 54.2% | 50.0% | 45.8% | 45.8% | 54.2% | 62.5% |
| tag conservation | 1 | 25.0% | 16.7% | 33.3% | 25.0% | 25.0% | 25.0% | 33.3% |
| tag containment | 2 | 45.8% | 50.0% | 50.0% | 50.0% | 50.0% | 45.8% | 41.7% |
| tag distractor action | 3 | 61.1% | 61.1% | 63.9% | 72.2% | 63.9% | 61.1% | 69.4% |
| tag distractor object | 4 | 52.1% | 56.2% | 56.2% | 62.5% | 56.2% | 58.3% | 58.3% |
| tag event counting | 1 | 58.3% | 58.3% | 58.3% | 58.3% | 66.7% | 58.3% | 50.0% |
| tag event recall | 2 | 75.0% | 75.0% | 75.0% | 75.0% | 70.8% | 79.2% | 75.0% |
| tag feature matching | 4 | 72.9% | 70.8% | 68.8% | 79.2% | 75.0% | 77.1% | 75.0% |
| tag general knowledge | 8 | 56.2% | 57.3% | 53.1% | 50.0% | 57.3% | 55.2% | 52.1% |
| tag language | 4 | 54.2% | 56.2% | 52.1% | 43.8% | 56.2% | 54.2% | 45.8% |
| tag motion | 21 | 50.8% | 50.4% | 53.6% | 52.0% | 50.0% | 54.0% | 51.6% |
| tag object attributes | 12 | 52.1% | 52.1% | 50.0% | 49.3% | 50.0% | 51.4% | 47.2% |
| tag object counting | 21 | 51.6% | 52.0% | 51.6% | 50.8% | 50.8% | 46.4% | 49.6% |
| tag object permanence | 6 | 47.2% | 45.8% | 52.8% | 50.0% | 45.8% | 50.0% | 47.2% |
| tag object recognition | 20 | 55.0% | 55.4% | 53.8% | 54.2% | 55.8% | 53.8% | 54.6% |
| tag occlusion | 6 | 47.2% | 45.8% | 52.8% | 50.0% | 45.8% | 50.0% | 47.2% |
| tag pattern discovery | 4 | 29.2% | 20.8% | 25.0% | 20.8% | 22.9% | 29.2% | 25.0% |
| tag place recognition | 5 | 90.0% | 85.0% | 93.3% | 88.3% | 88.3% | 90.0% | 90.0% |
| tag quantity | 3 | 44.4% | 44.4% | 47.2% | 44.4% | 44.4% | 47.2% | 50.0% |
| tag sequencing | 33 | 53.0% | 55.6% | 53.0% | 52.3% | 54.3% | 55.1% | 54.8% |
| tag spatial relations | 30 | 49.7% | 49.7% | 51.4% | 51.4% | 49.4% | 50.3% | 49.2% |
| tag state recognition | 7 | 44.0% | 46.4% | 47.6% | 44.0% | 44.0% | 46.4% | 44.0% |
| tag task completion | 17 | 53.4% | 54.9% | 51.5% | 52.0% | 52.5% | 53.9% | 52.0% |
| tag visual discrimination | 4 | 45.8% | 50.0% | 47.9% | 37.5% | 50.0% | 47.9% | 33.3% |
| temporal | 64 | 50.9% | 51.3% | 52.6% | 50.9% | 51.4% | 52.2% | 50.9% |

## Which segment did readers ask for?

| Model | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Invalid | Same valid choice / 64 videos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 1 | 3 | 8 | 35 | 28 | 41 | 6 | 6 | 0 | 25 |
| GPT-6.3 Astra | 6 | 11 | 9 | 21 | 18 | 22 | 12 | 29 | 0 | 17 |
| Claude Sonnet 4.6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 128 | 0 |
| Claude Sonnet 5.6 | 9 | 10 | 14 | 20 | 18 | 23 | 10 | 24 | 0 | 21 |
| Gemini 3.5 Flash Lite | 9 | 17 | 16 | 22 | 21 | 20 | 15 | 8 | 0 | 18 |
| Gemini 4 Neon | 13 | 9 | 12 | 15 | 18 | 14 | 12 | 35 | 0 | 20 |
| Qwen2.5-VL 3B | 29 | 87 | 6 | 0 | 0 | 4 | 2 | 0 | 0 | 34 |
| Qwen3-VL 2B | 124 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 60 |
| Qwen3.5 4B | 91 | 5 | 2 | 25 | 2 | 1 | 0 | 2 | 0 | 36 |
| Qwen4 35B-A3B | 4 | 4 | 27 | 3 | 1 | 8 | 17 | 64 | 0 | 21 |
| SmolVLM2 2.2B | 112 | 0 | 1 | 11 | 0 | 0 | 4 | 0 | 0 | 51 |
| Muse Glimmer 1.5 30B | 30 | 13 | 10 | 54 | 5 | 12 | 0 | 4 | 0 | 29 |

Planning uses a strict digit response. If parsing fails, each method falls back to its own unguided frames. Each answer still comes from a fresh request. The open checkpoints and Gemini had output constraints. Prompt compliance depends on the interface. [Raw plans](plans.csv) · [Parser audit](segments.csv)

## Published action coverage

We count a hit if any of the 16 source times falls inside an original action interval, using inclusive frame bounds. Short means at most one second. Counts repeat the published intervals for the two questions and each model. They are descriptive. The labels do not identify the evidence needed for a specific question.

| Method | All actions | At most one second |
| --- | --- | --- |
| Uniform | 82.7% | 45.7% |
| Frozen physics | 76.4% | 43.3% |
| Raw coverage | 80.0% | 39.4% |
| Shuffled time | 79.1% | 43.3% |
| Temporal adapter | 80.6% | 41.7% |
| Guided physics | 72.6% | 40.4% |
| Guided adapter | 74.9% | 39.2% |

[Per-model coverage](coverage.csv) · [Trials by group](slices.csv) · [Requests and reported tokens](calls.csv)
