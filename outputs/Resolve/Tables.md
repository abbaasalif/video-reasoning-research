# Results on fresh recordings

Open the [viewer · local archive](../../evidence/LOCAL.md) to inspect the actual inputs. Read the [findings](Findings.md) for interpretation. The score counts invalid answers as incorrect. No incomplete model contributes to a method average.

## Accuracy by reader

| Reader | Answers | Overview | Even spacing | Coverage | Blind gain | Interactive gain | Relabeled gain | Partner replay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All complete | 640 | 65.3% | 63.1% | 62.0% | 61.4% | 61.4% | 63.0% | 61.6% |
| Claude Sonnet 4.6 | 64 | 60.9% | 64.1% | 60.9% | 65.6% | 65.6% | 65.6% | 64.1% |
| Claude Sonnet 5.6 | 64 | 81.2% | 84.4% | 87.5% | 81.2% | 87.5% | 82.8% | 82.8% |
| Gemini 3.5 Flash Lite | 64 | 65.6% | 64.1% | 59.4% | 57.8% | 57.8% | 60.9% | 62.5% |
| Gemini 4 Neon | 64 | 87.5% | 89.1% | 89.1% | 82.8% | 87.5% | 85.9% | 84.4% |
| Qwen2.5-VL 3B | 64 | 62.5% | 57.8% | 57.8% | 59.4% | 59.4% | 60.9% | 59.4% |
| Qwen3-VL 2B | 64 | 60.9% | 56.2% | 54.7% | 51.6% | 53.1% | 57.8% | 51.6% |
| Qwen3.5 4B | 64 | 70.3% | 57.8% | 54.7% | 54.7% | 53.1% | 56.2% | 56.2% |
| Qwen4 35B-A3B | 64 | 57.8% | 59.4% | 60.9% | 59.4% | 50.0% | 60.9% | 57.8% |
| SmolVLM2 2.2B | 64 | 40.6% | 42.2% | 42.2% | 45.3% | 45.3% | 43.8% | 42.2% |
| Muse Glimmer 1.5 30B | 64 | 65.6% | 56.2% | 53.1% | 56.2% | 54.7% | 54.7% | 54.7% |

Overview uses eight frames. All six other columns use 16. [Raw counts](accuracy.csv) · [Per-answer data](trials.csv)

## Paired changes

A win means that the test method repaired an error. A loss means it replaced a correct answer with an error. Intervals resample whole recordings. Effects are percentage points.

| Test | Control | Wins | Losses | Difference | 95% interval |
| --- | --- | --- | --- | --- | --- |
| Interactive gain | Even spacing | 30 | 41 | -1.72 | -4.53 to +1.09 |
| Interactive gain | Partner replay | 26 | 27 | -0.16 | -2.19 to +1.88 |
| Interactive gain | Coverage | 23 | 27 | -0.62 | -2.97 to +1.72 |
| Interactive gain | Blind gain | 27 | 27 | +0.00 | -2.66 to +2.66 |
| Interactive gain | Relabeled gain | 23 | 33 | -1.56 | -4.06 to +0.78 |
| Interactive gain | Overview | 46 | 71 | -3.91 | -6.72 to -0.94 |
| Even spacing | Overview | 52 | 66 | -2.19 | -5.00 to +0.62 |
| Coverage | Overview | 49 | 70 | -3.28 | -5.94 to -0.62 |
| Blind gain | Overview | 47 | 72 | -3.91 | -7.19 to -0.62 |
| Relabeled gain | Overview | 50 | 65 | -2.34 | -5.16 to +0.62 |
| Partner replay | Overview | 49 | 73 | -3.75 | -6.56 to -0.94 |
| Blind gain | Even spacing | 28 | 39 | -1.72 | -4.53 to +1.09 |
| Coverage | Even spacing | 25 | 32 | -1.09 | -3.12 to +0.78 |

### Interactive gain versus even spacing

| Reader | Wins | Losses | Difference | 95% interval |
| --- | --- | --- | --- | --- |
| All complete | 30 | 41 | -1.72 | -4.53 to +1.09 |
| Claude Sonnet 4.6 | 8 | 7 | +1.56 | -10.94 to +14.06 |
| Claude Sonnet 5.6 | 4 | 2 | +3.12 | -4.69 to +10.94 |
| Gemini 3.5 Flash Lite | 5 | 9 | -6.25 | -17.19 to +4.69 |
| Gemini 4 Neon | 1 | 2 | -1.56 | -7.81 to +3.12 |
| Qwen2.5-VL 3B | 2 | 1 | +1.56 | -3.12 to +6.25 |
| Qwen3-VL 2B | 2 | 4 | -3.12 | -10.94 to +4.69 |
| Qwen3.5 4B | 1 | 4 | -4.69 | -14.06 to +3.12 |
| Qwen4 35B-A3B | 3 | 9 | -9.38 | -18.75 to +0.00 |
| SmolVLM2 2.2B | 2 | 0 | +3.12 | +0.00 to +7.81 |
| Muse Glimmer 1.5 30B | 2 | 3 | -1.56 | -7.81 to +4.69 |

### Interactive gain versus coverage

| Reader | Wins | Losses | Difference | 95% interval |
| --- | --- | --- | --- | --- |
| All complete | 23 | 27 | -0.62 | -2.97 to +1.72 |
| Claude Sonnet 4.6 | 6 | 3 | +4.69 | -4.69 to +15.62 |
| Claude Sonnet 5.6 | 1 | 1 | +0.00 | -4.69 to +4.69 |
| Gemini 3.5 Flash Lite | 6 | 7 | -1.56 | -14.06 to +9.38 |
| Gemini 4 Neon | 1 | 2 | -1.56 | -6.25 to +3.12 |
| Qwen2.5-VL 3B | 1 | 0 | +1.56 | +0.00 to +4.69 |
| Qwen3-VL 2B | 1 | 2 | -1.56 | -6.25 to +3.12 |
| Qwen3.5 4B | 2 | 3 | -1.56 | -7.81 to +4.69 |
| Qwen4 35B-A3B | 1 | 8 | -10.94 | -18.75 to -3.12 |
| SmolVLM2 2.2B | 2 | 0 | +3.12 | +0.00 to +7.81 |
| Muse Glimmer 1.5 30B | 2 | 1 | +1.56 | -3.12 to +6.25 |

### Interactive gain versus partner replay

| Reader | Wins | Losses | Difference | 95% interval |
| --- | --- | --- | --- | --- |
| All complete | 26 | 27 | -0.16 | -2.19 to +1.88 |
| Claude Sonnet 4.6 | 7 | 6 | +1.56 | -7.81 to +10.94 |
| Claude Sonnet 5.6 | 3 | 0 | +4.69 | +0.00 to +10.94 |
| Gemini 3.5 Flash Lite | 5 | 8 | -4.69 | -15.62 to +6.25 |
| Gemini 4 Neon | 3 | 1 | +3.12 | -3.12 to +9.38 |
| Qwen2.5-VL 3B | 0 | 0 | +0.00 | +0.00 to +0.00 |
| Qwen3-VL 2B | 2 | 1 | +1.56 | +0.00 to +4.69 |
| Qwen3.5 4B | 2 | 4 | -3.12 | -10.94 to +4.69 |
| Qwen4 35B-A3B | 1 | 6 | -7.81 | -15.62 to +0.00 |
| SmolVLM2 2.2B | 2 | 0 | +3.12 | +0.00 to +7.81 |
| Muse Glimmer 1.5 30B | 1 | 1 | +0.00 | -4.69 to +4.69 |

[All paired comparisons](contrasts.csv)

## Did new observations settle disagreements?

A question counts as disputed if no more than two thirds of the valid initial votes chose the most common answer. These groups use the same readers for grouping and evaluation. A lower vote entropy means more agreement. Readers can agree on a wrong answer.

| Group | Questions | Overview | Even spacing | Coverage | Blind gain | Interactive gain | Relabeled gain | Partner replay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All questions | 64 | 65.3% | 63.1% | 62.0% | 61.4% | 61.4% | 63.0% | 61.6% |
| Disputed | 27 | 46.7% | 48.9% | 47.4% | 47.4% | 45.9% | 47.4% | 45.6% |
| Other | 37 | 78.9% | 73.5% | 72.7% | 71.6% | 72.7% | 74.3% | 73.2% |
| Shared local interval | 23 | 61.7% | 61.3% | 59.1% | 56.1% | 58.3% | 60.4% | 59.6% |
| Local interval missed by overview | 9 | 62.2% | 60.0% | 56.7% | 53.3% | 54.4% | 58.9% | 55.6% |

| Measure | Overview | Even spacing | Coverage | Blind gain | Interactive gain | Relabeled gain | Partner replay |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mean vote entropy in bits | 0.908 | 0.956 | 0.970 | 0.961 | 0.969 | 0.933 | 0.963 |
| All readers correct | 8 | 7 | 8 | 8 | 8 | 9 | 7 |
| No reader correct | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

[Votes, questions and accuracy](items.csv)

## Evidence coverage

Reviewers were Claude Sonnet 4.6 and Gemini 3.5 Flash Lite. They independently saw the question, options and 48 time steps. The counts below refer to questions. A shared local interval requires overlapping proposed spans. Disjoint spans can reflect alternative evidence. Mixed includes different kinds of judgments.

| Shared local | Disjoint | Both global | Both unclear | Mixed | Both missing |
| --- | --- | --- | --- | --- | --- |
| 23 | 6 | 15 | 3 | 17 | 0 |

Local hits use the intersection. An added hit means the overview missed that interval and a later sheet included it. Action coverage uses all published action intervals, independently of question relevance. Each question and reader counts once for every interval on the recording. Short actions last less than a second.

| Method | Local hits | Added hits | All actions | Short actions |
| --- | --- | --- | --- | --- |
| Even spacing | 180 / 230 | 40 | 80.6% | 40.9% |
| Coverage | 168 / 230 | 28 | 71.4% | 37.7% |
| Blind gain | 140 / 230 | 0 | 65.8% | 25.0% |
| Interactive gain | 160 / 230 | 20 | 66.5% | 29.2% |
| Relabeled gain | 161 / 230 | 21 | 66.6% | 30.7% |
| Partner replay | 158 / 230 | 18 | 66.5% | 29.2% |

[Blinded annotations](audit.csv) · [Published intervals](actions.csv) · [Coverage and accuracy](evidence.csv)

### Where did retrieval miss the interval?

Use only shared intervals missed by the eight overview frames. Count one path per reader and question. An index miss means the dense index never reached the interval. A window miss means neither chosen action could have reached it using that step’s allowed frames. A selection miss means at least one eligible frame existed but the returned frames missed it. These categories describe the observed path. A different first pick could also change the second request. Cropping is ignored here.

| Method | Paths | Index misses | Window misses | Selection misses | Hits | Correct on hits | Correct on misses |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Even spacing | 90 | 0 | 0 | 50 | 40 | 24 | 30 |
| Coverage | 90 | 0 | 50 | 12 | 28 | 19 | 32 |
| Blind gain | 90 | 0 | 0 | 90 | 0 | 0 | 48 |
| Interactive gain | 90 | 0 | 51 | 19 | 20 | 16 | 33 |
| Relabeled gain | 90 | 0 | 45 | 24 | 21 | 17 | 36 |
| Partner replay | 90 | 0 | 45 | 27 | 18 | 11 | 39 |

[Individual paths](opportunities.csv) · [By model](opportunity_summary.csv)

## Does the menu change the decision?

First three percentages use only valid first-action triples. Repeat measures agreement with an identical menu. Same location and same letter compare the original and relabeled menu. Because every label changes, those last two outcomes are mutually exclusive. The other columns use every question. Partner match requires all three sheets to be byte-identical.

| Reader | Valid | Repeat | Same location | Same letter | Partner match | Detail requested |
| --- | --- | --- | --- | --- | --- | --- |
| All complete | 640 | 90.9% | 44.8% | 14.1% | 25.0% | 46.4% |
| Claude Sonnet 4.6 | 64 | 100.0% | 54.7% | 6.2% | 6.2% | 26.6% |
| Claude Sonnet 5.6 | 64 | 70.3% | 73.4% | 3.1% | 3.1% | 32.8% |
| Gemini 3.5 Flash Lite | 64 | 54.7% | 39.1% | 7.8% | 3.1% | 10.9% |
| Gemini 4 Neon | 64 | 84.4% | 87.5% | 1.6% | 12.5% | 32.8% |
| Qwen2.5-VL 3B | 64 | 100.0% | 1.6% | 59.4% | 65.6% | 92.2% |
| Qwen3-VL 2B | 64 | 100.0% | 21.9% | 14.1% | 43.8% | 81.2% |
| Qwen3.5 4B | 64 | 100.0% | 34.4% | 9.4% | 21.9% | 45.3% |
| Qwen4 35B-A3B | 64 | 100.0% | 39.1% | 18.8% | 12.5% | 50.0% |
| SmolVLM2 2.2B | 64 | 100.0% | 40.6% | 10.9% | 28.1% | 64.1% |
| Muse Glimmer 1.5 30B | 64 | 100.0% | 56.2% | 9.4% | 53.1% | 28.1% |

[Route checks](diagnostics.csv) · [Per-model behavior](behavior.csv) · [Choices by physical action](requests_by_action.csv) · [Answer changes on identical or different images](sensitivity.csv)

## Completion and missing outcomes

| Planned model | Calls / 832 | Finals / 384 | Invalid plans | Invalid finals | Last error if incomplete |
| --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 0 | 0 | 0 | 0 | 429 insufficient_quota |
| GPT-6.3 Astra | 0 | 0 | 0 | 0 | 429 insufficient_quota |
| Claude Sonnet 4.6 | 832 | 384 | 0 | 0 |  |
| Claude Sonnet 5.6 | 832 | 384 | 0 | 0 |  |
| Gemini 3.5 Flash Lite | 832 | 384 | 0 | 0 |  |
| Gemini 4 Neon | 832 | 384 | 0 | 0 |  |
| Qwen2.5-VL 3B | 832 | 384 | 0 | 0 |  |
| Qwen3-VL 2B | 832 | 384 | 0 | 0 |  |
| Qwen3.5 4B | 832 | 384 | 0 | 0 |  |
| Qwen4 35B-A3B | 832 | 384 | 0 | 0 |  |
| SmolVLM2 2.2B | 832 | 384 | 0 | 0 |  |
| Muse Glimmer 1.5 30B | 832 | 384 | 0 | 0 |  |

Reader logs contain first responses. A rejected API call is not an incorrect prediction. [Inventory](inventory.csv) · [All recorded decisions](decisions.csv)

For all 12 planned readers, allowing every missing answer to be either right or wrong gives these bounds. These are limits from missing data, separate from the sampling intervals above.

| Comparison | Lowest possible change | Highest possible change |
| --- | --- | --- |
| Interactive gain vs Even spacing | -18.10 | +15.23 |
| Interactive gain vs Coverage | -17.19 | +16.15 |
| Interactive gain vs Partner replay | -16.80 | +16.54 |

Input and output tokens are [reported by stage](usage.csv). Provider token definitions vary. Gemini candidate counts exclude hidden thinking. Open model timings can be for a batch. The table excludes failed attempts, probes, and reviewer calls.