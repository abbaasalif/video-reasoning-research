# Results on fresh recordings

Open the [viewer · local archive](../../../evidence/LOCAL.md) to inspect the actual inputs. Read the [findings](Findings.md) for interpretation. The score counts invalid answers as incorrect. No incomplete model contributes to a method average.

## Accuracy by reader

| Reader | Answers | Overview | Even spacing | Coverage | Blind gain | Interactive gain | Relabeled gain | Partner replay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All complete | 768 | 65.5% | 63.7% | 62.6% | 62.5% | 63.4% | 63.8% | 62.2% |
| GPT-5.4 mini | 64 | 54.7% | 48.4% | 51.6% | 51.6% | 56.2% | 50.0% | 50.0% |
| GPT-6.3 Astra | 64 | 78.1% | 84.4% | 79.7% | 84.4% | 90.6% | 85.9% | 81.2% |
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
| Interactive gain | Even spacing | 49 | 51 | -0.26 | -3.52 to +2.73 |
| Interactive gain | Partner replay | 42 | 33 | +1.17 | -0.78 to +3.12 |
| Interactive gain | Coverage | 39 | 33 | +0.78 | -1.43 to +3.12 |
| Interactive gain | Blind gain | 45 | 38 | +0.91 | -2.08 to +3.78 |
| Interactive gain | Relabeled gain | 38 | 41 | -0.39 | -2.47 to +1.56 |
| Interactive gain | Overview | 64 | 80 | -2.08 | -5.08 to +0.91 |
| Even spacing | Overview | 67 | 81 | -1.82 | -4.43 to +1.04 |
| Coverage | Overview | 61 | 83 | -2.86 | -5.47 to -0.26 |
| Blind gain | Overview | 63 | 86 | -2.99 | -6.64 to +0.52 |
| Relabeled gain | Overview | 67 | 80 | -1.69 | -4.43 to +1.04 |
| Partner replay | Overview | 62 | 87 | -3.26 | -6.12 to -0.39 |
| Blind gain | Even spacing | 37 | 46 | -1.17 | -3.91 to +1.56 |
| Coverage | Even spacing | 37 | 45 | -1.04 | -2.99 to +0.91 |

### Interactive gain versus even spacing

| Reader | Wins | Losses | Difference | 95% interval |
| --- | --- | --- | --- | --- |
| All complete | 49 | 51 | -0.26 | -3.52 to +2.73 |
| GPT-5.4 mini | 12 | 7 | +7.81 | -4.69 to +20.31 |
| GPT-6.3 Astra | 7 | 3 | +6.25 | -4.69 to +17.19 |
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
| All complete | 39 | 33 | +0.78 | -1.43 to +3.12 |
| GPT-5.4 mini | 8 | 5 | +4.69 | -6.25 to +15.62 |
| GPT-6.3 Astra | 8 | 1 | +10.94 | +3.12 to +18.75 |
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
| All complete | 42 | 33 | +1.17 | -0.78 to +3.12 |
| GPT-5.4 mini | 9 | 5 | +6.25 | -4.69 to +17.19 |
| GPT-6.3 Astra | 7 | 1 | +9.38 | +3.12 to +17.19 |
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
| All questions | 64 | 65.5% | 63.7% | 62.6% | 62.5% | 63.4% | 63.8% | 62.2% |
| Disputed | 38 | 50.9% | 52.2% | 50.9% | 51.5% | 51.5% | 52.0% | 50.2% |
| Other | 26 | 86.9% | 80.4% | 79.8% | 78.5% | 80.8% | 81.1% | 79.8% |
| Shared local interval | 23 | 62.7% | 61.6% | 60.9% | 57.2% | 60.9% | 62.3% | 62.3% |
| Local interval missed by overview | 9 | 63.9% | 62.0% | 58.3% | 56.5% | 57.4% | 60.2% | 59.3% |

| Measure | Overview | Even spacing | Coverage | Blind gain | Interactive gain | Relabeled gain | Partner replay |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mean vote entropy in bits | 0.915 | 0.979 | 0.984 | 0.985 | 0.979 | 0.965 | 0.986 |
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
| Even spacing | 216 / 276 | 48 | 80.6% | 40.9% |
| Coverage | 204 / 276 | 36 | 71.3% | 38.3% |
| Blind gain | 168 / 276 | 0 | 65.8% | 25.0% |
| Interactive gain | 197 / 276 | 29 | 66.7% | 30.4% |
| Relabeled gain | 196 / 276 | 28 | 66.6% | 30.6% |
| Partner replay | 193 / 276 | 25 | 66.7% | 30.4% |

[Blinded annotations](audit.csv) · [Published intervals](actions.csv) · [Coverage and accuracy](evidence.csv)

### Where did retrieval miss the interval?

Use only shared intervals missed by the eight overview frames. Count one path per reader and question. An index miss means the dense index never reached the interval. A window miss means neither chosen action could have reached it using that step’s allowed frames. A selection miss means at least one eligible frame existed but the returned frames missed it. These categories describe the observed path. A different first pick could also change the second request. Cropping is ignored here.

| Method | Paths | Index misses | Window misses | Selection misses | Hits | Correct on hits | Correct on misses |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Even spacing | 108 | 0 | 0 | 60 | 48 | 31 | 36 |
| Coverage | 108 | 0 | 59 | 13 | 36 | 24 | 39 |
| Blind gain | 108 | 0 | 0 | 108 | 0 | 0 | 61 |
| Interactive gain | 108 | 0 | 58 | 21 | 29 | 24 | 38 |
| Relabeled gain | 108 | 0 | 55 | 25 | 28 | 24 | 41 |
| Partner replay | 108 | 0 | 53 | 30 | 25 | 16 | 48 |

[Individual paths](opportunities.csv) · [By model](opportunity_summary.csv)

## Does the menu change the decision?

First three percentages use only valid first-action triples. Repeat measures agreement with an identical menu. Same location and same letter compare the original and relabeled menu. Because every label changes, those last two outcomes are mutually exclusive. The other columns use every question. Partner match requires all three sheets to be byte-identical.

| Reader | Valid | Repeat | Same location | Same letter | Partner match | Detail requested |
| --- | --- | --- | --- | --- | --- | --- |
| All complete | 768 | 86.6% | 46.7% | 13.0% | 22.9% | 46.2% |
| GPT-5.4 mini | 64 | 37.5% | 32.8% | 14.1% | 9.4% | 48.4% |
| GPT-6.3 Astra | 64 | 92.2% | 79.7% | 1.6% | 15.6% | 42.2% |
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
| GPT-5.4 mini | 832 | 384 | 0 | 0 |  |
| GPT-6.3 Astra | 832 | 384 | 0 | 0 |  |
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

Input and output tokens are [reported by stage](usage.csv). Provider token definitions vary. Gemini candidate counts exclude hidden thinking. Open model timings can be for a batch. The table excludes failed attempts, probes, and reviewer calls.