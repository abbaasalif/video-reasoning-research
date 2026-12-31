# Results for all twelve models

[Findings](Findings.md) · [Inspect a response · local archive](../../evidence/LOCAL.md) · [Download predictions](trials.csv) · [Pre-inference design](design.md)

Each model answered 96 questions under ten conditions. Two questions share each recording. Every model also made 96 requests for more detail. The overview shows eight frames. The other conditions show 16, including the original eight. The two rightmost columns use additional review or annotation information.

## Accuracy

| Model | N | Overview | Uniform | Novelty | Shuffled training | Physics pairs | Edited simulations | Edited real | Reader guided | Reviewer guided | Action timeline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | 1152 | 60.6% | 61.3% | 60.2% | 60.5% | 61.0% | 59.2% | 60.3% | 60.3% | 60.9% | 66.3% |
| GPT-5.4 mini | 96 | 54.2% | 56.2% | 53.1% | 53.1% | 46.9% | 42.7% | 54.2% | 55.2% | 53.1% | 58.3% |
| GPT-6.3 Astra | 96 | 71.9% | 78.1% | 77.1% | 74.0% | 78.1% | 78.1% | 75.0% | 74.0% | 75.0% | 88.5% |
| Claude Sonnet 4.6 | 96 | 55.2% | 64.6% | 61.5% | 56.2% | 60.4% | 59.4% | 59.4% | 60.4% | 60.4% | 63.5% |
| Claude Sonnet 5.6 | 96 | 66.7% | 67.7% | 66.7% | 69.8% | 70.8% | 69.8% | 69.8% | 69.8% | 71.9% | 78.1% |
| Gemini 3.5 Flash Lite | 96 | 67.7% | 64.6% | 68.8% | 70.8% | 67.7% | 65.6% | 68.8% | 63.5% | 66.7% | 75.0% |
| Gemini 4 Neon | 96 | 75.0% | 83.3% | 84.4% | 83.3% | 83.3% | 82.3% | 81.2% | 83.3% | 82.3% | 90.6% |
| Qwen2.5-VL 3B | 96 | 57.3% | 57.3% | 57.3% | 55.2% | 58.3% | 57.3% | 56.2% | 54.2% | 57.3% | 62.5% |
| Qwen3-VL 2B | 96 | 60.4% | 50.0% | 49.0% | 45.8% | 50.0% | 46.9% | 51.0% | 51.0% | 53.1% | 57.3% |
| Qwen3.5 4B | 96 | 59.4% | 56.2% | 52.1% | 53.1% | 56.2% | 55.2% | 54.2% | 55.2% | 55.2% | 60.4% |
| Qwen4 35B-A3B | 96 | 61.5% | 56.2% | 52.1% | 58.3% | 55.2% | 53.1% | 50.0% | 57.3% | 55.2% | 60.4% |
| SmolVLM2 2.2B | 96 | 47.9% | 51.0% | 52.1% | 52.1% | 53.1% | 51.0% | 51.0% | 50.0% | 50.0% | 45.8% |
| Muse Glimmer 1.5 30B | 96 | 50.0% | 50.0% | 49.0% | 54.2% | 52.1% | 49.0% | 53.1% | 50.0% | 50.0% | 55.2% |

[Counts by model](accuracy.csv) · [Results per question](per_question.csv) · [Results per video](per_clip.csv)

## Paired comparisons

A fix changes an incorrect answer to a correct one. A loss changes a correct answer to an incorrect one. Changes are percentage points. The intervals come from 20,000 bootstrap samples of recordings. The first three rows are the primary tests. Other rows are exploratory and have no correction for multiple comparisons.

| Method | Reference | Fixes | Losses | Change | 95% interval |
| --- | --- | --- | --- | --- | --- |
| Physics pairs | Uniform | 57 | 60 | -0.26 | -2.69 to +2.08 |
| Physics pairs | Shuffled training | 64 | 58 | +0.52 | -1.48 to +2.60 |
| Physics pairs | Novelty | 68 | 59 | +0.78 | -1.65 to +3.21 |
| Physics pairs | Edited simulations | 65 | 44 | +1.82 | -0.26 to +3.99 |
| Physics pairs | Edited real | 52 | 44 | +0.69 | -1.39 to +2.86 |
| Physics pairs | Overview | 91 | 86 | +0.43 | -2.17 to +3.21 |
| Edited simulations | Edited real | 50 | 63 | -1.13 | -3.47 to +1.22 |
| Edited real | Uniform | 67 | 78 | -0.95 | -3.39 to +1.48 |
| Reader guided | Physics pairs | 51 | 59 | -0.69 | -2.52 to +1.04 |
| Reader guided | Uniform | 68 | 79 | -0.95 | -3.56 to +1.65 |
| Reviewer guided | Uniform | 52 | 57 | -0.43 | -2.52 to +1.82 |
| Action timeline | Uniform | 117 | 59 | +5.03 | +1.91 to +8.42 |
| Uniform | Overview | 96 | 88 | +0.69 | -1.48 to +2.95 |

## Who benefited from the physical pairs?

| Model | Fixes vs uniform | Losses | Change | 95% interval |
| --- | --- | --- | --- | --- |
| All | 57 | 60 | -0.26 | -2.69 to +2.08 |
| GPT-5.4 mini | 7 | 16 | -9.38 | -18.75 to +0.00 |
| GPT-6.3 Astra | 6 | 6 | +0.00 | -8.33 to +7.29 |
| Claude Sonnet 4.6 | 2 | 6 | -4.17 | -9.38 to +0.00 |
| Claude Sonnet 5.6 | 10 | 7 | +3.12 | -5.21 to +12.50 |
| Gemini 3.5 Flash Lite | 10 | 7 | +3.12 | -4.17 to +10.42 |
| Gemini 4 Neon | 3 | 3 | +0.00 | -5.21 to +5.21 |
| Qwen2.5-VL 3B | 4 | 3 | +1.04 | -4.17 to +6.25 |
| Qwen3-VL 2B | 3 | 3 | +0.00 | -5.21 to +5.21 |
| Qwen3.5 4B | 3 | 3 | +0.00 | -5.21 to +5.21 |
| Qwen4 35B-A3B | 3 | 4 | -1.04 | -6.25 to +4.17 |
| SmolVLM2 2.2B | 3 | 1 | +2.08 | -2.08 to +6.25 |
| Muse Glimmer 1.5 30B | 3 | 1 | +2.08 | -2.08 to +6.25 |

[All paired changes and identical-image checks](paired.csv)

## Hosted and open models

| Method | Hosted | Change vs uniform | 95% interval | Open | Change vs uniform | 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| Overview | 65.1% | -3.99 | -7.64 to -0.52 | 56.1% | +2.60 | -0.69 to +5.90 |
| Uniform | 69.1% | +0.00 | +0.00 to +0.00 | 53.5% | +0.00 | +0.00 to +0.00 |
| Novelty | 68.6% | -0.52 | -3.99 to +2.78 | 51.9% | -1.56 | -3.47 to +0.17 |
| Shuffled training | 67.9% | -1.22 | -4.86 to +2.43 | 53.1% | -0.35 | -2.08 to +1.56 |
| Physics pairs | 67.9% | -1.22 | -4.86 to +2.43 | 54.2% | +0.69 | -1.04 to +2.43 |
| Edited simulations | 66.3% | -2.78 | -6.42 to +0.87 | 52.1% | -1.39 | -3.12 to +0.35 |
| Edited real | 68.1% | -1.04 | -4.86 to +2.78 | 52.6% | -0.87 | -3.30 to +1.74 |
| Reader guided | 67.7% | -1.39 | -5.90 to +3.30 | 53.0% | -0.52 | -2.78 to +1.74 |
| Reviewer guided | 68.2% | -0.87 | -3.99 to +2.43 | 53.5% | -0.00 | -2.08 to +2.08 |
| Action timeline | 75.7% | +6.60 | +1.91 to +11.46 | 56.9% | +3.47 | +0.17 to +6.94 |

Each group contains six models. Model size, compression, inference settings and image processing vary. These groups describe this panel. The experiment does not estimate an effect of making weights public.

## Where results differ

| Group | Questions | Overview | Uniform | Novelty | Shuffled training | Physics pairs | Edited simulations | Edited real | Reader guided | Reviewer guided | Action timeline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Abstraction | 26 | 48.7% | 48.4% | 43.6% | 45.8% | 45.2% | 44.2% | 45.5% | 44.2% | 48.1% | 56.7% |
| Reviewer intervals overlap | 30 | 50.6% | 51.9% | 53.3% | 49.2% | 50.6% | 48.6% | 53.3% | 51.4% | 55.6% | 56.4% |
| Counterfactual | 1 | 50.0% | 41.7% | 41.7% | 50.0% | 41.7% | 41.7% | 50.0% | 66.7% | 41.7% | 50.0% |
| Descriptive | 79 | 61.5% | 63.5% | 62.1% | 62.2% | 62.9% | 61.8% | 62.3% | 62.4% | 63.3% | 68.1% |
| Explanatory | 11 | 50.0% | 46.2% | 48.5% | 48.5% | 48.5% | 43.9% | 47.0% | 44.7% | 45.5% | 58.3% |
| Farther from simulation | 48 | 61.1% | 62.3% | 59.9% | 61.3% | 60.8% | 59.0% | 58.9% | 58.9% | 60.6% | 66.8% |
| Gemini gave an interval | 62 | 57.4% | 58.9% | 58.7% | 57.9% | 58.3% | 56.6% | 57.8% | 58.3% | 59.3% | 63.2% |
| Memory | 2 | 70.8% | 79.2% | 79.2% | 79.2% | 83.3% | 83.3% | 79.2% | 83.3% | 79.2% | 79.2% |
| Overview missed it | 12 | 54.9% | 51.4% | 54.2% | 53.5% | 54.2% | 49.3% | 56.9% | 58.3% | 60.4% | 54.2% |
| Moving camera | 22 | 59.5% | 62.5% | 61.7% | 58.7% | 60.6% | 59.8% | 62.5% | 63.3% | 63.6% | 61.0% |
| Closer to simulation | 48 | 60.1% | 60.2% | 60.6% | 59.7% | 61.3% | 59.4% | 61.8% | 61.8% | 61.1% | 65.8% |
| Physics | 38 | 61.0% | 60.3% | 62.3% | 61.0% | 60.1% | 59.4% | 59.9% | 60.5% | 58.8% | 66.7% |
| Predictive | 5 | 71.7% | 63.3% | 60.0% | 61.7% | 63.3% | 55.0% | 60.0% | 60.0% | 60.0% | 58.3% |
| Claude gave an interval | 60 | 57.2% | 58.2% | 57.9% | 58.1% | 58.2% | 54.9% | 58.3% | 57.9% | 58.3% | 63.3% |
| Semantics | 30 | 69.7% | 72.5% | 70.8% | 71.4% | 74.4% | 70.3% | 72.5% | 72.5% | 73.3% | 73.3% |
| Static camera | 74 | 60.9% | 60.9% | 59.8% | 61.0% | 61.1% | 59.0% | 59.7% | 59.5% | 60.0% | 67.9% |
| Unclear | 2 | 45.8% | 45.8% | 45.8% | 50.0% | 54.2% | 50.0% | 58.3% | 45.8% | 41.7% | 50.0% |
| Overview hit that interval | 50 | 58.0% | 60.7% | 59.8% | 59.0% | 59.3% | 58.3% | 58.0% | 58.3% | 59.0% | 65.3% |

Rows overlap. Categories come from the benchmark. Distance is measured against the simulation appearance centroid. Only one question carries the counterfactual tag and two carry the memory tag. They cannot support subgroup conclusions.

## Time coverage and remaining errors

Gemini gave a local interval on a subset. A hit requires one sampled time inside it. Multiple observations may be needed and either reviewer can be wrong. Counts below include each reader separately.

| Method | Local trials | Hit | Correct if hit | Correct if missed | Errors with hit | Errors with miss |
| --- | --- | --- | --- | --- | --- | --- |
| Overview | 744 | 80.6% | 58.0% | 54.9% | 252 | 65 |
| Uniform | 744 | 96.8% | 59.7% | 33.3% | 290 | 16 |
| Novelty | 744 | 90.3% | 59.8% | 48.6% | 270 | 37 |
| Shuffled training | 744 | 95.2% | 58.3% | 50.0% | 295 | 18 |
| Physics pairs | 744 | 95.2% | 58.5% | 55.6% | 294 | 16 |
| Edited simulations | 744 | 91.9% | 57.5% | 46.7% | 291 | 32 |
| Edited real | 744 | 96.8% | 57.5% | 66.7% | 306 | 8 |
| Reader guided | 744 | 93.3% | 58.2% | 60.0% | 290 | 20 |
| Reviewer guided | 744 | 95.2% | 59.5% | 55.6% | 287 | 16 |
| Action timeline | 744 | 96.8% | 64.2% | 33.3% | 258 | 16 |

[Coverage by subgroup](slices.csv) · [Errors by model and interval](misses.csv)

## Failure across conditions

| Model | Decisions | All 9 visual conditions wrong | Only timeline right | All 10 wrong | Uniform and timeline wrong | Any matched visual right |
| --- | --- | --- | --- | --- | --- | --- |
| All | 1152 | 259 | 35 | 224 | 329 | 859 |
| GPT-5.4 mini | 96 | 16 | 1 | 15 | 31 | 78 |
| GPT-6.3 Astra | 96 | 7 | 3 | 4 | 8 | 88 |
| Claude Sonnet 4.6 | 96 | 22 | 3 | 19 | 27 | 71 |
| Claude Sonnet 5.6 | 96 | 13 | 3 | 10 | 19 | 82 |
| Gemini 3.5 Flash Lite | 96 | 10 | 2 | 8 | 18 | 85 |
| Gemini 4 Neon | 96 | 6 | 2 | 4 | 7 | 90 |
| Qwen2.5-VL 3B | 96 | 34 | 4 | 30 | 34 | 61 |
| Qwen3-VL 2B | 96 | 25 | 2 | 23 | 38 | 60 |
| Qwen3.5 4B | 96 | 29 | 2 | 27 | 35 | 62 |
| Qwen4 35B-A3B | 96 | 23 | 6 | 17 | 29 | 69 |
| SmolVLM2 2.2B | 96 | 38 | 3 | 35 | 43 | 53 |
| Muse Glimmer 1.5 30B | 96 | 36 | 4 | 32 | 40 | 60 |

The last column asks whether at least one of eight 16-frame visual answers was correct. It uses hindsight, includes the reviewer and can reward lucky guesses. It cannot be implemented by a selector without knowing which answer is right.

## Request validity

| Model | Responses | Answers | Invalid answers | Invalid segment requests |
| --- | --- | --- | --- | --- |
| GPT-5.4 mini | 1056 | 960 | 0 | 0 |
| GPT-6.3 Astra | 1056 | 960 | 0 | 0 |
| Claude Sonnet 4.6 | 1056 | 960 | 1 | 96 |
| Claude Sonnet 5.6 | 1056 | 960 | 0 | 0 |
| Gemini 3.5 Flash Lite | 1056 | 960 | 0 | 0 |
| Gemini 4 Neon | 1056 | 960 | 0 | 0 |
| Qwen2.5-VL 3B | 1056 | 960 | 0 | 0 |
| Qwen3-VL 2B | 1056 | 960 | 0 | 0 |
| Qwen3.5 4B | 1056 | 960 | 0 | 0 |
| Qwen4 35B-A3B | 1056 | 960 | 0 | 0 |
| SmolVLM2 2.2B | 1056 | 960 | 0 | 0 |
| Muse Glimmer 1.5 30B | 1056 | 960 | 0 | 0 |

Invalid answers count as errors. Invalid segment requests use the physics-pair selection. The open models used constrained generation. The API settings differ by provider. Gemini used an explicit set of allowed responses. Prompt compliance therefore depends on the interface as well as the model.

| Method | Reference | Identical sheets | Trials | Answer changes | Fixes | Losses |
| --- | --- | --- | --- | --- | --- | --- |
| Reviewer guided | Uniform | True | 432 | 22 | 7 | 13 |
| Reviewer guided | Uniform | False | 720 | 108 | 45 | 44 |
| Reader guided | Physics pairs | True | 96 | 0 | 0 | 0 |
| Reader guided | Physics pairs | False | 1056 | 140 | 51 | 59 |

These two comparisons have identical answer prompts. Changes on the same images measure instability across calls. The subset with identical sheets differs from the subset with different sheets. [Per-reader fallbacks](fallbacks.csv) · [Segment requests](plans.csv) · [Endpoint IDs](inventory.csv) · [All calls](calls.csv)

## Can several views compensate for a weak selector?

In a post-hoc check each model voted across its own six 16-frame answers from the question-independent visual methods. We used the most frequent valid choice. Ties went to the first tied answer in the original order, beginning with uniform. This costs six answer calls, can expose more distinct frames and has no matched repeat-call baseline. It uses no reviewer, plan or action text.

| Reader | Uniform | Vote | Change | 95% interval | Fixes | Losses | Unanimous | Unanimous errors | Any right |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | 61.3% | 60.9% | -0.43 | -1.91 to +0.95 | 29 | 34 | 831 | 275 | 833 |
| GPT-5.4 mini | 56.2% | 51.0% | -5.21 | -12.50 to +2.08 | 4 | 9 | 40 | 12 | 73 |
| GPT-6.3 Astra | 78.1% | 80.2% | +2.08 | -2.08 to +6.25 | 3 | 1 | 68 | 9 | 86 |
| Claude Sonnet 4.6 | 64.6% | 61.5% | -3.12 | -7.29 to +1.04 | 1 | 4 | 63 | 19 | 71 |
| Claude Sonnet 5.6 | 67.7% | 70.8% | +3.12 | -2.08 to +9.38 | 5 | 2 | 68 | 16 | 77 |
| Gemini 3.5 Flash Lite | 64.6% | 69.8% | +5.21 | -1.04 to +11.46 | 7 | 2 | 51 | 10 | 85 |
| Gemini 4 Neon | 83.3% | 80.2% | -3.12 | -7.29 to +1.04 | 1 | 4 | 78 | 7 | 89 |
| Qwen2.5-VL 3B | 57.3% | 56.2% | -1.04 | -5.21 to +2.08 | 1 | 2 | 82 | 34 | 61 |
| Qwen3-VL 2B | 50.0% | 47.9% | -2.08 | -6.25 to +2.08 | 1 | 3 | 77 | 37 | 56 |
| Qwen3.5 4B | 56.2% | 55.2% | -1.04 | -4.17 to +2.08 | 1 | 2 | 79 | 33 | 58 |
| Qwen4 35B-A3B | 56.2% | 54.2% | -2.08 | -7.29 to +3.12 | 2 | 4 | 62 | 22 | 66 |
| SmolVLM2 2.2B | 51.0% | 53.1% | +2.08 | +0.00 to +5.21 | 2 | 0 | 86 | 41 | 52 |
| Muse Glimmer 1.5 30B | 50.0% | 50.0% | +0.00 | -3.12 to +3.12 | 1 | 1 | 77 | 35 | 59 |

In 275 reader–question pairs all six answers agreed on the wrong option. An answer selector restricted to these six outputs has no correct candidate in 319 pairs. A different representation, higher resolution or a new inference pass could still change the answer. [All votes](votes.csv) · [Summary](consensus.csv)

## Benchmark skill tags

Each question may have multiple tags. Counts are question counts before multiplying by the number of readers. Small groups make these descriptive results sensitive to individual recordings.

| Tag | Questions | Overview | Uniform | Novelty | Shuffled training | Physics pairs | Edited simulations | Edited real | Reader guided | Reviewer guided | Action timeline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spatial relations | 21 | 66.3% | 64.3% | 62.3% | 65.9% | 64.7% | 64.3% | 63.9% | 63.9% | 61.5% | 69.8% |
| motion | 17 | 61.8% | 64.2% | 66.7% | 62.3% | 61.8% | 60.3% | 61.8% | 63.7% | 63.2% | 66.7% |
| object recognition | 15 | 74.4% | 73.3% | 73.9% | 72.8% | 77.8% | 70.6% | 76.7% | 74.4% | 77.8% | 71.7% |
| object counting | 15 | 44.4% | 44.4% | 39.4% | 42.8% | 41.1% | 43.3% | 44.4% | 42.2% | 46.7% | 54.4% |
| sequencing | 12 | 57.6% | 55.6% | 59.0% | 55.6% | 54.2% | 54.2% | 52.1% | 52.1% | 56.2% | 63.9% |
| action recognition | 12 | 69.4% | 69.4% | 66.7% | 68.1% | 71.5% | 67.4% | 68.8% | 70.1% | 69.4% | 68.1% |
| task completion | 11 | 61.4% | 60.6% | 59.1% | 62.1% | 62.9% | 60.6% | 59.8% | 61.4% | 58.3% | 67.4% |
| action counting | 7 | 42.9% | 47.6% | 40.5% | 39.3% | 41.7% | 41.7% | 39.3% | 39.3% | 45.2% | 59.5% |
| place recognition | 7 | 91.7% | 94.0% | 91.7% | 94.0% | 95.2% | 92.9% | 91.7% | 89.3% | 92.9% | 92.9% |
| adversarial action | 6 | 41.7% | 41.7% | 40.3% | 36.1% | 47.2% | 43.1% | 38.9% | 43.1% | 38.9% | 45.8% |
| state recognition | 6 | 55.6% | 47.2% | 54.2% | 54.2% | 51.4% | 52.8% | 55.6% | 51.4% | 52.8% | 73.6% |
| pattern discovery | 5 | 71.7% | 63.3% | 60.0% | 61.7% | 63.3% | 55.0% | 60.0% | 60.0% | 60.0% | 58.3% |
| general knowledge | 5 | 56.7% | 48.3% | 51.7% | 46.7% | 46.7% | 45.0% | 43.3% | 46.7% | 51.7% | 50.0% |
| object attributes | 4 | 54.2% | 54.2% | 56.2% | 60.4% | 56.2% | 58.3% | 56.2% | 58.3% | 54.2% | 60.4% |
| distractor action | 4 | 75.0% | 79.2% | 77.1% | 83.3% | 79.2% | 79.2% | 79.2% | 83.3% | 79.2% | 81.2% |
| part recognition | 3 | 55.6% | 63.9% | 58.3% | 61.1% | 58.3% | 47.2% | 55.6% | 55.6% | 47.2% | 66.7% |
| feature matching | 3 | 55.6% | 58.3% | 58.3% | 61.1% | 63.9% | 52.8% | 58.3% | 55.6% | 47.2% | 66.7% |
| distractor object | 3 | 83.3% | 91.7% | 88.9% | 94.4% | 91.7% | 91.7% | 88.9% | 88.9% | 91.7% | 91.7% |
| quantity | 3 | 30.6% | 36.1% | 33.3% | 36.1% | 38.9% | 30.6% | 41.7% | 38.9% | 33.3% | 38.9% |
| change detection | 3 | 63.9% | 69.4% | 69.4% | 72.2% | 69.4% | 75.0% | 72.2% | 75.0% | 72.2% | 75.0% |
| containment | 2 | 16.7% | 16.7% | 25.0% | 20.8% | 45.8% | 20.8% | 58.3% | 50.0% | 58.3% | 25.0% |
| conservation | 2 | 8.3% | 16.7% | 12.5% | 16.7% | 20.8% | 12.5% | 20.8% | 25.0% | 12.5% | 20.8% |
| occlusion | 1 | 25.0% | 25.0% | 33.3% | 41.7% | 25.0% | 16.7% | 25.0% | 25.0% | 25.0% | 66.7% |
| object permanence | 1 | 25.0% | 25.0% | 33.3% | 41.7% | 25.0% | 16.7% | 25.0% | 25.0% | 25.0% | 66.7% |
| language | 1 | 91.7% | 91.7% | 83.3% | 91.7% | 83.3% | 91.7% | 83.3% | 83.3% | 83.3% | 91.7% |
| pattern breaking | 1 | 25.0% | 25.0% | 33.3% | 41.7% | 41.7% | 25.0% | 25.0% | 33.3% | 25.0% | 41.7% |

[Tag counts](tags.csv)

## Does the requested segment locate evidence?

A request hits when that segment contains at least one indexed frame other than its retained view inside Gemini's review interval. This tests whether the reader directed the search to a plausible place. It does not say whether the final frames used that opportunity. We permuted the segment requests across videos 10,000 times, keeping the two questions together in their original order. This preserves each reader's preferred segments. A random reassignment can leave some pairs in place.

| Reader | Top segment × count | Same request / 48 pairs | Hits | Shuffled hits | Lift in points | Overview missed, hits | Shuffled hits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 6 × 29 | 14 | 33 / 62 | 27.53 | +8.83 | 3 / 12 | 2.46 |
| GPT-6.3 Astra | 8 × 21 | 5 | 42 / 62 | 25.86 | +26.03 | 8 / 12 | 2.53 |
| Claude Sonnet 5.6 | 7 × 18 | 14 | 43 / 62 | 26.51 | +26.60 | 8 / 12 | 2.53 |
| Gemini 3.5 Flash Lite | 3 × 18 | 14 | 35 / 62 | 25.27 | +15.69 | 5 / 12 | 2.17 |
| Gemini 4 Neon | 8 × 22 | 13 | 39 / 62 | 26.03 | +20.93 | 7 / 12 | 2.54 |
| Qwen2.5-VL 3B | 2 × 69 | 31 | 22 / 62 | 22.46 | -0.74 | 3 / 12 | 2.36 |
| Qwen3-VL 2B | 1 × 92 | 44 | 21 / 62 | 19.06 | +3.12 | 0 / 12 | 0.21 |
| Qwen3.5 4B | 1 × 62 | 22 | 24 / 62 | 20.69 | +5.34 | 1 / 12 | 0.44 |
| Qwen4 35B-A3B | 8 × 53 | 24 | 32 / 62 | 25.83 | +9.95 | 4 / 12 | 3.5 |
| SmolVLM2 2.2B | 1 × 89 | 41 | 19 / 62 | 19.43 | -0.69 | 0 / 12 | 0.0 |
| Muse Glimmer 1.5 30B | 4 × 36 | 18 | 31 / 62 | 22.87 | +13.11 | 2 / 12 | 1.27 |

Lift is the observed hit rate minus the mean under reassignment. The two rightmost columns restrict the test to localized items missed by the overview. Claude Sonnet 4.6 had no valid plans under the frozen parser. No fallback was scored as a segment choice. This is a post-hoc check against model-estimated spans. Timing alone can depend on the wording of the question, and same-segment requests can be appropriate for two questions. [Permutation details](localization.csv)
