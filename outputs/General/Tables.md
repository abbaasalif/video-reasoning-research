# Measured results across held-out families

Read [the interpretation](Findings.md), [study protocol](protocol.md) or [interactive evidence · local archive](../../evidence/LOCAL.md). Each model answered the same 24 four-option questions, four per family. All changes compare matched model and video pairs. Invalid output counts as an error in the primary scores.

## Conditions

Each row includes one final answer for each model and clip. The audit column includes extra explicit choices recovered with a second parser. Frames are the average number of distinct source indices marked on the final sheets. Total input tokens sum all turns of the arm, using the token counts in the logs. They are a rough indicator of input size across different tokenizers and pricing schemes.

| Condition | Correct | Accuracy | Invalid | Audit correct | Frames | Calls | Input tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blind | 111/288 | 38.5% | 18 | 112 | 0.0 | 288 | 42,248 |
| Direct | 127/288 | 44.1% | 7 | 131 | 12.0 | 288 | 216,488 |
| Adaptive | 131/288 | 45.5% | 7 | 134 | 12.0 | 288 | 216,488 |
| Uniform 36 | 148/288 | 51.4% | 4 | 149 | 36.0 | 288 | 556,520 |
| Python | 127/288 | 44.1% | 7 | 131 | 19.22 | 576 | 631,127 |
| Tools | 136/288 | 47.2% | 1 | 137 | 30.32 | 864 | 1,203,939 |
| Memory | 144/288 | 50.0% | 2 | 144 | 31.33 | 1152 | 1,861,317 |
| Evolved | 137/288 | 47.6% | 3 | 138 | 30.22 | 1152 | 1,866,482 |

Development adds 12 calls per model. Blind sees only the question and options. Direct and adaptive use 12 panels. Python can return a second sheet. Uniform 36, Tools, Memory and Evolved have 36 final panels. Tools and memory conditions also consume earlier inspection turns.

## Paired changes

### All models

| From → to | Fixed | Lost | Δ pp | 95% range | Omit one | Audit Δ | Both valid Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct → Evolved | 41 | 31 | 3.47 | -2.43 to 9.38 | 1.2 to 5.4 | 2.43 | 2.15 |
| Direct → Memory | 45 | 28 | 5.9 | 0.35 to 12.85 | 2.9 to 7.9 | 4.51 | 5.02 |
| Direct → Uniform 36 | 42 | 21 | 7.29 | 5.21 to 10.42 | 5.8 to 7.9 | 6.25 | 6.47 |
| Direct → Adaptive | 26 | 22 | 1.39 | -2.08 to 4.17 | 0.4 to 2.9 | 1.04 | 1.81 |
| Direct → Python | 33 | 33 | 0.0 | -4.51 to 3.82 | -1.2 to 2.1 | 0.0 | -0.36 |
| Direct → Tools | 42 | 33 | 3.12 | -2.78 to 9.03 | 0.8 to 5.4 | 2.08 | 2.14 |
| Uniform 36 → Tools | 28 | 40 | -4.17 | -9.72 to 2.08 | -6.7 to -2.1 | -4.17 | -3.89 |
| Uniform 36 → Memory | 26 | 30 | -1.39 | -7.29 to 5.56 | -4.6 to 0.4 | -1.74 | -1.06 |
| Uniform 36 → Evolved | 25 | 36 | -3.82 | -8.33 to 1.39 | -6.2 to -2.5 | -3.82 | -4.27 |
| Tools → Memory | 30 | 22 | 2.78 | 0.0 to 5.56 | 2.1 to 3.8 | 2.43 | 2.46 |
| Memory → Evolved | 21 | 28 | -2.43 | -6.25 to 1.04 | -3.8 to -0.8 | -2.08 | -2.47 |
| Blind → Direct | 48 | 32 | 5.56 | -1.39 to 13.54 | 2.1 to 7.1 | 6.6 | 2.65 |
| Blind → Evolved | 54 | 28 | 9.03 | -0.35 to 19.1 | 5.0 to 12.5 | 9.03 | 5.62 |

### Hosted

| From → to | Fixed | Lost | Δ pp | 95% range | Omit one | Audit Δ | Both valid Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct → Evolved | 27 | 15 | 8.33 | -0.69 to 16.67 | 5.8 to 11.7 | 6.25 | 5.93 |
| Direct → Memory | 33 | 14 | 13.19 | 6.94 to 20.83 | 10.0 to 15.0 | 10.42 | 11.85 |
| Direct → Uniform 36 | 26 | 11 | 10.42 | 6.94 to 13.89 | 9.2 to 11.7 | 8.33 | 8.96 |
| Direct → Adaptive | 23 | 16 | 4.86 | 1.39 to 8.33 | 3.3 to 5.8 | 4.17 | 6.06 |
| Direct → Python | 22 | 19 | 2.08 | -2.78 to 5.56 | 0.8 to 4.2 | 2.08 | 1.5 |
| Direct → Tools | 29 | 15 | 9.72 | 6.25 to 13.19 | 8.3 to 10.8 | 7.64 | 8.03 |
| Uniform 36 → Tools | 20 | 21 | -0.69 | -6.25 to 5.56 | -3.3 to 0.8 | -0.69 | 0.0 |
| Uniform 36 → Memory | 17 | 13 | 2.78 | -4.86 to 12.5 | -1.7 to 5.0 | 2.08 | 3.62 |
| Uniform 36 → Evolved | 17 | 20 | -2.08 | -13.19 to 8.33 | -5.8 to 1.7 | -2.08 | -2.92 |
| Tools → Memory | 17 | 12 | 3.47 | -2.78 to 9.72 | 1.7 to 5.8 | 2.78 | 2.84 |
| Memory → Evolved | 13 | 20 | -4.86 | -11.11 to 1.39 | -7.5 to -2.5 | -4.17 | -5.04 |
| Blind → Direct | 31 | 21 | 6.94 | -6.25 to 22.92 | 0.0 to 10.8 | 9.03 | 0.83 |
| Blind → Evolved | 36 | 14 | 15.28 | 1.39 to 29.86 | 10.0 to 20.0 | 15.28 | 8.94 |

### Open weights

| From → to | Fixed | Lost | Δ pp | 95% range | Omit one | Audit Δ | Both valid Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct → Evolved | 14 | 16 | -1.39 | -6.94 to 4.17 | -3.3 to 0.0 | -1.39 | -1.39 |
| Direct → Memory | 12 | 14 | -1.39 | -9.03 to 6.25 | -4.2 to 0.8 | -1.39 | -1.39 |
| Direct → Uniform 36 | 16 | 10 | 4.17 | -2.08 to 11.81 | 0.8 to 5.8 | 4.17 | 4.17 |
| Direct → Adaptive | 3 | 6 | -2.08 | -6.25 to 1.39 | -3.3 to 0.0 | -2.08 | -2.08 |
| Direct → Python | 11 | 14 | -2.08 | -7.64 to 3.47 | -4.2 to 0.0 | -2.08 | -2.08 |
| Direct → Tools | 13 | 18 | -3.47 | -12.5 to 4.86 | -6.7 to -0.0 | -3.47 | -3.47 |
| Uniform 36 → Tools | 8 | 19 | -7.64 | -15.28 to 0.0 | -10.0 to -5.0 | -7.64 | -7.64 |
| Uniform 36 → Memory | 9 | 17 | -5.56 | -11.11 to 0.0 | -7.5 to -4.2 | -5.56 | -5.56 |
| Uniform 36 → Evolved | 8 | 16 | -5.56 | -9.72 to -1.39 | -6.7 to -4.2 | -5.56 | -5.56 |
| Tools → Memory | 13 | 10 | 2.08 | 0.0 to 4.86 | 0.8 to 2.5 | 2.08 | 2.08 |
| Memory → Evolved | 8 | 8 | 0.0 | -3.47 to 4.17 | -1.7 to 0.8 | 0.0 | 0.0 |
| Blind → Direct | 17 | 11 | 4.17 | 0.0 to 7.64 | 3.3 to 5.8 | 4.17 | 4.17 |
| Blind → Evolved | 18 | 14 | 2.78 | -2.78 to 9.72 | 0.0 to 5.0 | 2.78 | 2.78 |

Δ is the change in percentage points. The 95% range uses 20,000 bootstrap draws of six whole families, sampled with replacement, keeping their model and clip pairings intact. Omit one gives the range across six leave-one-family-out estimates. Both valid restricts the comparison to pairs with two parseable answers and can introduce selection bias. These small-sample summaries do not cover model selection, pretraining exposure, multiple testing or variability across repeated generations.

## Correct answers by checkpoint

| Model | Blind | Direct | Adaptive | Uniform 36 | Python | Tools | Memory | Evolved | Out of | Fixed | Lost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 7 | 9 | 12 | 9 | 11 | 12 | 12 | 7 | 24 | 0 | 2 |
| GPT-6.3 Astra | 15 | 14 | 16 | 17 | 16 | 18 | 21 | 17 | 24 | 6 | 3 |
| Claude Sonnet 4.6 | 10 | 7 | 8 | 13 | 9 | 10 | 11 | 14 | 24 | 7 | 0 |
| Claude Sonnet 5.6 | 6 | 14 | 15 | 15 | 14 | 14 | 17 | 17 | 24 | 4 | 1 |
| Gemini 3.5 Flash Lite | 8 | 13 | 15 | 15 | 11 | 13 | 12 | 12 | 24 | 4 | 5 |
| Gemini 4 Neon | 16 | 15 | 13 | 18 | 14 | 19 | 18 | 17 | 24 | 6 | 4 |
| Qwen2.5-VL 3B | 8 | 13 | 11 | 12 | 10 | 10 | 10 | 11 | 24 | 3 | 5 |
| Qwen3-VL 2B | 5 | 8 | 7 | 9 | 9 | 6 | 5 | 6 | 24 | 1 | 3 |
| Qwen3.5 4B | 10 | 7 | 7 | 8 | 7 | 9 | 9 | 7 | 24 | 4 | 4 |
| Qwen4 35B-A3B | 10 | 8 | 11 | 12 | 8 | 9 | 12 | 12 | 24 | 4 | 0 |
| SmolVLM2 2.2B | 6 | 7 | 5 | 8 | 7 | 6 | 6 | 6 | 24 | 1 | 2 |
| Muse Glimmer 1.5 30B | 10 | 12 | 11 | 12 | 11 | 10 | 11 | 11 | 24 | 1 | 2 |
| Hosted | 62 | 72 | 79 | 87 | 75 | 86 | 91 | 84 | 144 | 27 | 15 |
| Open | 49 | 55 | 52 | 61 | 52 | 50 | 53 | 53 | 144 | 14 | 16 |
| All | 111 | 127 | 131 | 148 | 127 | 136 | 144 | 137 | 288 | 41 | 31 |

Fixed and lost compare Evolved to Direct. A single clip changes a model’s overall result by 4.17 percentage points. See [all model and family combinations](summary.csv) before interpreting differences as rankings.

## Correct answers by family

### All checkpoints

| Family | Blind | Direct | Adaptive | Uniform 36 | Python | Tools | Memory | Evolved | Out of | All missed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cup stacking | 4 | 11 | 12 | 14 | 11 | 18 | 21 | 18 | 48 | 21 |
| Funnel ball | 13 | 12 | 15 | 14 | 13 | 15 | 14 | 9 | 48 | 19 |
| Keyboard | 23 | 23 | 24 | 30 | 26 | 27 | 26 | 28 | 48 | 11 |
| Morse flashes | 31 | 30 | 31 | 33 | 25 | 29 | 31 | 31 | 48 | 9 |
| Number pad | 19 | 19 | 20 | 22 | 21 | 19 | 22 | 21 | 48 | 10 |
| Shuffle puzzle | 21 | 32 | 29 | 35 | 31 | 28 | 30 | 30 | 48 | 8 |

### Hosted

| Family | Blind | Direct | Adaptive | Uniform 36 | Python | Tools | Memory | Evolved | Out of | All missed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cup stacking | 1 | 6 | 7 | 7 | 6 | 10 | 13 | 11 | 24 | 8 |
| Funnel ball | 4 | 4 | 7 | 7 | 6 | 7 | 6 | 2 | 24 | 7 |
| Keyboard | 16 | 16 | 16 | 18 | 17 | 19 | 17 | 19 | 24 | 2 |
| Morse flashes | 20 | 17 | 18 | 21 | 15 | 19 | 21 | 20 | 24 | 0 |
| Number pad | 11 | 9 | 11 | 11 | 10 | 10 | 13 | 13 | 24 | 1 |
| Shuffle puzzle | 10 | 20 | 20 | 23 | 21 | 21 | 21 | 19 | 24 | 1 |

### Open weights

| Family | Blind | Direct | Adaptive | Uniform 36 | Python | Tools | Memory | Evolved | Out of | All missed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cup stacking | 3 | 5 | 5 | 7 | 5 | 8 | 8 | 7 | 24 | 13 |
| Funnel ball | 9 | 8 | 8 | 7 | 7 | 8 | 8 | 7 | 24 | 12 |
| Keyboard | 7 | 7 | 8 | 12 | 9 | 8 | 9 | 9 | 24 | 9 |
| Morse flashes | 11 | 13 | 13 | 12 | 10 | 10 | 10 | 11 | 24 | 9 |
| Number pad | 8 | 10 | 9 | 11 | 11 | 9 | 9 | 8 | 24 | 9 |
| Shuffle puzzle | 11 | 12 | 9 | 12 | 10 | 7 | 9 | 11 | 24 | 7 |

All missed counts model and clip pairs with zero correct answers across the seven visual conditions. This includes invalid replies. Different models may miss the same clip.

## Persistent failures and prior agreement

| Model | All 7 miss | All 7 valid misses | Same wrong 7× | Both memory miss | 36 beats both | Both beat 36 | Evolved repeats blind error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 5 | 5 | 0 | 10 | 0 | 1 | 4 |
| GPT-6.3 Astra | 1 | 1 | 0 | 2 | 0 | 4 | 1 |
| Claude Sonnet 4.6 | 6 | 1 | 0 | 9 | 2 | 1 | 2 |
| Claude Sonnet 5.6 | 4 | 4 | 0 | 6 | 1 | 2 | 1 |
| Gemini 3.5 Flash Lite | 1 | 1 | 1 | 9 | 3 | 0 | 2 |
| Gemini 4 Neon | 2 | 2 | 1 | 4 | 1 | 2 | 1 |
| Qwen2.5-VL 3B | 6 | 6 | 2 | 11 | 2 | 2 | 6 |
| Qwen3-VL 2B | 12 | 12 | 8 | 18 | 3 | 0 | 10 |
| Qwen3.5 4B | 8 | 8 | 2 | 12 | 1 | 0 | 7 |
| Qwen4 35B-A3B | 10 | 10 | 1 | 11 | 0 | 0 | 6 |
| SmolVLM2 2.2B | 13 | 13 | 7 | 18 | 4 | 2 | 9 |
| Muse Glimmer 1.5 30B | 10 | 10 | 5 | 13 | 2 | 1 | 5 |
| All | 78 | 73 | 27 | 123 | 19 | 15 | 54 |

“Both” refers to fixed and evolved memory on the same model and clip. Agreement with a wrong blind answer is observable. The available responses cannot establish whether a model ignored the video.

## What the models did

| Checkpoint | Guidance | Code ran | Memory edits | Evolved edits | Memory defaults | Evolved defaults | Most common Evolved choice |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | base | 9 | 1 | 2 | 2 | 4 | D × 9 |
| GPT-6.3 Astra | base | 24 | 11 | 12 | 0 | 0 | B × 8 |
| Claude Sonnet 4.6 | base | 16 | 17 | 18 | 14 | 11 | B × 7 |
| Claude Sonnet 5.6 | explore | 23 | 5 | 9 | 0 | 0 | D × 7 |
| Gemini 3.5 Flash Lite | base | 23 | 6 | 2 | 5 | 5 | C × 11 |
| Gemini 4 Neon | base | 24 | 3 | 7 | 0 | 0 | B × 11 |
| Qwen2.5-VL 3B | base | 20 | 0 | 0 | 0 | 0 | B × 11 |
| Qwen3-VL 2B | base | 13 | 24 | 24 | 0 | 0 | A × 10 |
| Qwen3.5 4B | explore | 11 | 0 | 2 | 0 | 0 | A × 17 |
| Qwen4 35B-A3B | base | 22 | 10 | 7 | 0 | 0 | D × 10 |
| SmolVLM2 2.2B | base | 0 | 24 | 24 | 0 | 0 | C × 14 |
| Muse Glimmer 1.5 30B | base | 24 | 1 | 1 | 0 | 0 | B × 13 |

Edits count questions with at least one revised record. Defaults count unparsed intermediate decisions. The development proxy can improve even when answers worsen. Each letter is correct six times in the test set. Ties for the most common answer use the first letter.

### Program and inspection behavior

| Condition | Observed subset | Trials | Correct | Fixed | Lost | Mean indices | Mean max gap (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Python | all | 288 | 127 | 33 | 33 | 19.2 | 2.23 |
| Python | OpenCV | 2 | 0 | 0 | 0 | 23 | 1.94 |
| Python | SyntaxError | 67 | 24 | 9 | 2 | 12 | 2.08 |
| Python | ValueError | 12 | 3 | 1 | 2 | 12 | 1.95 |
| Python | copied example | 29 | 13 | 2 | 2 | 21.6 | 2.57 |
| Python | crop | 145 | 74 | 17 | 22 | 22.1 | 2.34 |
| Python | motion | 13 | 8 | 3 | 0 | 21 | 1.9 |
| Python | sampling / grayscale | 20 | 5 | 1 | 5 | 22.2 | 1.91 |
| Tools | all | 288 | 136 | 42 | 33 | 30.3 | 2.16 |
| Tools | retained | 288 | 136 | 42 | 33 | 30.3 | 2.16 |
| Memory | all | 288 | 144 | 45 | 28 | 31.3 | 2.88 |
| Memory | fallback | 18 | 8 | 2 | 0 | 31.4 | 2.87 |
| Memory | retained | 174 | 96 | 31 | 20 | 29.8 | 2.88 |
| Memory | revised | 96 | 40 | 12 | 8 | 34.2 | 2.88 |
| Evolved | all | 288 | 137 | 41 | 31 | 30.2 | 3.01 |
| Evolved | fallback | 18 | 10 | 5 | 1 | 28.9 | 2.65 |
| Evolved | retained | 168 | 81 | 28 | 22 | 28.5 | 3.1 |
| Evolved | revised | 102 | 46 | 8 | 8 | 33.2 | 2.92 |

Subgroups are descriptive. Failed programs still leave the overview visible. Retained means no revision, including Tools where no edit is available. Fallback takes precedence over revision here. The gap metric measures the largest interval between indexed frames including clip boundaries. Neither gap nor index count measures whether decisive evidence was available.

### Program variety

| Checkpoint | Ran | Unique | Example exactly | Example anywhere | Explicit cv2 calls¹ | Most frequent count |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 9 | 7 | 0 | 0 | 0 | 3 |
| GPT-6.3 Astra | 24 | 24 | 0 | 0 | 1 | 1 |
| Claude Sonnet 4.6 | 16 | 14 | 0 | 0 | 0 | 3 |
| Claude Sonnet 5.6 | 23 | 22 | 0 | 0 | 0 | 2 |
| Gemini 3.5 Flash Lite | 23 | 21 | 0 | 0 | 0 | 2 |
| Gemini 4 Neon | 24 | 24 | 0 | 0 | 1 | 1 |
| Qwen2.5-VL 3B | 20 | 3 | 0 | 19 | 0 | 17 |
| Qwen3-VL 2B | 13 | 3 | 11 | 11 | 0 | 11 |
| Qwen3.5 4B | 11 | 2 | 6 | 6 | 0 | 6 |
| Qwen4 35B-A3B | 22 | 20 | 0 | 0 | 0 | 2 |
| SmolVLM2 2.2B | 0 | 0 | 0 | 0 | 0 | 0 |
| Muse Glimmer 1.5 30B | 24 | 5 | 12 | 12 | 0 | 12 |

¹ Counts programs containing an explicit cv2 operation. Wrapper functions like motion and gray also use OpenCV. These counts cover executed programs only. The example is the supplied crop expression. The “anywhere” column includes exact matches and wrappers. Unique counts compare normalized syntax with whitespace removed. See [the most frequent program for each model](repertoire.csv).

### Inspection menu

| Action | Tools | Memory | Evolved |
| --- | ---: | ---: | ---: |
| A · early third | 73 | 52 | 41 |
| B · middle third | 74 | 74 | 80 |
| C · late third | 82 | 77 | 76 |
| D · motion-centered crops | 82 | 96 | 100 |
| E · frame differences | 66 | 66 | 69 |
| F · optical flow vectors | 20 | 17 | 19 |
| G · center zoom | 14 | 33 | 26 |
| H · left detail | 30 | 32 | 31 |
| I · right detail | 27 | 21 | 27 |
| J · upper detail | 9 | 10 | 9 |
| K · lower detail | 17 | 28 | 25 |
| L · transient peaks | 55 | 51 | 51 |
| M · before/after activity samples | 27 | 19 | 22 |

Both inspection slots count. For every raw response, including formatting errors and rejected code, see [the viewer · local archive](../../evidence/LOCAL.md). Decisions and data can be reconstructed using the [reproduction guide](README.md).
