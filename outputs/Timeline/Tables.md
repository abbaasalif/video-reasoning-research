# Accuracy and response validity

All main controlled cells share the same 256 questions. The last column of each count table lists invalid answers in the same order as the four conditions. Invalid replies count as errors. Read the one-letter tables for open checkpoints with many cutoffs.

## Main comparison

Hosted checkpoints include cutoff retries. Open checkpoints use single-letter decoding. Compare conditions within rows. The [paired changes](main_effects.csv) include gains, losses and schedule bootstrap intervals.

| Checkpoint | N | Frames | Ordered | Shuffled | Lookup | Invalid per arm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 256 | 64 | 104 | 78 | 252 | 0 / 0 / 0 / 0 |
| GPT-6.3 Astra | 256 | 254 | 256 | 256 | 256 | 0 / 0 / 0 / 0 |
| Sonnet 4.6 | 256 | 127 | 248 | 254 | 256 | 1 / 0 / 0 / 0 |
| Sonnet 5.6 | 256 | 255 | 256 | 256 | 256 | 0 / 0 / 0 / 0 |
| Gemini 3.5 Flash-Lite | 256 | 88 | 202 | 238 | 256 | 7 / 0 / 0 / 0 |
| Gemini 4 Neon | 256 | 256 | 256 | 256 | 256 | 0 / 0 / 0 / 0 |
| Qwen2.5-VL 3B | 256 | 63 | 90 | 63 | 232 | 0 / 0 / 0 / 0 |
| Qwen3-VL 2B | 256 | 58 | 65 | 67 | 198 | 0 / 0 / 0 / 0 |
| Qwen3.5 4B | 256 | 65 | 83 | 77 | 205 | 0 / 0 / 0 / 0 |
| Qwen4 35B-A3B | 256 | 82 | 71 | 59 | 247 | 0 / 0 / 0 / 0 |
| SmolVLM2 2.2B | 256 | 54 | 73 | 68 | 113 | 0 / 0 / 0 / 0 |
| Muse Glimmer 1.5 30B | 256 | 55 | 112 | 83 | 256 | 0 / 0 / 0 / 0 |

| Checkpoint | N | Frames | Ordered | Shuffled | Lookup |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 256 | 25.0% | 40.6% | 30.5% | 98.4% |
| GPT-6.3 Astra | 256 | 99.2% | 100.0% | 100.0% | 100.0% |
| Sonnet 4.6 | 256 | 49.6% | 96.9% | 99.2% | 100.0% |
| Sonnet 5.6 | 256 | 99.6% | 100.0% | 100.0% | 100.0% |
| Gemini 3.5 Flash-Lite | 256 | 34.4% | 78.9% | 93.0% | 100.0% |
| Gemini 4 Neon | 256 | 100.0% | 100.0% | 100.0% | 100.0% |
| Qwen2.5-VL 3B | 256 | 24.6% | 35.2% | 24.6% | 90.6% |
| Qwen3-VL 2B | 256 | 22.7% | 25.4% | 26.2% | 77.3% |
| Qwen3.5 4B | 256 | 25.4% | 32.4% | 30.1% | 80.1% |
| Qwen4 35B-A3B | 256 | 32.0% | 27.7% | 23.0% | 96.5% |
| SmolVLM2 2.2B | 256 | 21.1% | 28.5% | 26.6% | 44.1% |
| Muse Glimmer 1.5 30B | 256 | 21.5% | 43.8% | 32.4% | 100.0% |

### Ordered timelines by operation

Each operation has 64 questions.

| Checkpoint | Before | After | Between | Repeat |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 22 | 23 | 24 | 35 |
| GPT-6.3 Astra | 64 | 64 | 64 | 64 |
| Sonnet 4.6 | 57 | 63 | 64 | 64 |
| Sonnet 5.6 | 64 | 64 | 64 | 64 |
| Gemini 3.5 Flash-Lite | 37 | 54 | 55 | 56 |
| Gemini 4 Neon | 64 | 64 | 64 | 64 |
| Qwen2.5-VL 3B | 15 | 24 | 26 | 25 |
| Qwen3-VL 2B | 18 | 16 | 16 | 15 |
| Qwen3.5 4B | 21 | 17 | 23 | 22 |
| Qwen4 35B-A3B | 10 | 20 | 21 | 20 |
| SmolVLM2 2.2B | 15 | 21 | 16 | 21 |
| Muse Glimmer 1.5 30B | 18 | 25 | 30 | 39 |

### Real-video pilot

Each checkpoint answered ten questions on five selected clips.

| Checkpoint | N | Frames | Ordered | Shuffled |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 10 | 80.0% | 100.0% | 90.0% |
| GPT-6.3 Astra | 10 | 100.0% | 100.0% | 100.0% |
| Sonnet 4.6 | 10 | 70.0% | 100.0% | 100.0% |
| Sonnet 5.6 | 10 | 100.0% | 100.0% | 100.0% |
| Gemini 3.5 Flash-Lite | 10 | 90.0% | 100.0% | 100.0% |
| Gemini 4 Neon | 10 | 100.0% | 100.0% | 100.0% |
| Qwen2.5-VL 3B | 10 | 60.0% | 100.0% | 90.0% |
| Qwen3-VL 2B | 10 | 30.0% | 60.0% | 30.0% |
| Qwen3.5 4B | 10 | 30.0% | 100.0% | 70.0% |
| Qwen4 35B-A3B | 10 | 50.0% | 100.0% | 40.0% |
| SmolVLM2 2.2B | 10 | 20.0% | 90.0% | 50.0% |
| Muse Glimmer 1.5 30B | 10 | 70.0% | 100.0% | 70.0% |

## First pass

| Checkpoint | N | Frames | Ordered | Shuffled | Lookup | Invalid per arm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 256 | 64 | 104 | 78 | 252 | 0 / 0 / 0 / 0 |
| GPT-6.3 Astra | 256 | 254 | 256 | 256 | 256 | 0 / 0 / 0 / 0 |
| Sonnet 4.6 | 256 | 117 | 247 | 254 | 256 | 36 / 1 / 0 / 0 |
| Sonnet 5.6 | 256 | 255 | 256 | 256 | 256 | 0 / 0 / 0 / 0 |
| Gemini 3.5 Flash-Lite | 256 | 1 | 32 | 0 | 256 | 255 / 210 / 254 / 0 |
| Gemini 4 Neon | 256 | 256 | 256 | 256 | 256 | 0 / 0 / 0 / 0 |
| Qwen2.5-VL 3B | 256 | 63 | 90 | 63 | 232 | 0 / 0 / 0 / 0 |
| Qwen3-VL 2B | 256 | 14 | 0 | 0 | 188 | 186 / 256 / 256 / 55 |
| Qwen3.5 4B | 256 | 0 | 83 | 77 | 205 | 256 / 0 / 0 / 0 |
| Qwen4 35B-A3B | 256 | 82 | 60 | 43 | 247 | 0 / 64 / 66 / 0 |
| SmolVLM2 2.2B | 256 | 60 | 73 | 69 | 132 | 0 / 0 / 0 / 0 |
| Muse Glimmer 1.5 30B | 256 | 55 | 112 | 83 | 256 | 0 / 0 / 0 / 0 |

| Checkpoint | N | Frames | Ordered | Shuffled | Lookup |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 256 | 25.0% | 40.6% | 30.5% | 98.4% |
| GPT-6.3 Astra | 256 | 99.2% | 100.0% | 100.0% | 100.0% |
| Sonnet 4.6 | 256 | 45.7% | 96.5% | 99.2% | 100.0% |
| Sonnet 5.6 | 256 | 99.6% | 100.0% | 100.0% | 100.0% |
| Gemini 3.5 Flash-Lite | 256 | 0.4% | 12.5% | 0.0% | 100.0% |
| Gemini 4 Neon | 256 | 100.0% | 100.0% | 100.0% | 100.0% |
| Qwen2.5-VL 3B | 256 | 24.6% | 35.2% | 24.6% | 90.6% |
| Qwen3-VL 2B | 256 | 5.5% | 0.0% | 0.0% | 73.4% |
| Qwen3.5 4B | 256 | 0.0% | 32.4% | 30.1% | 80.1% |
| Qwen4 35B-A3B | 256 | 32.0% | 23.4% | 16.8% | 96.5% |
| SmolVLM2 2.2B | 256 | 23.4% | 28.5% | 27.0% | 51.6% |
| Muse Glimmer 1.5 30B | 256 | 21.5% | 43.8% | 32.4% | 100.0% |

### Image by operation

Each cell counts correct answers out of 64.

| Checkpoint | Before | After | Between | Repeat |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 8 | 17 | 15 | 24 |
| GPT-6.3 Astra | 63 | 64 | 63 | 64 |
| Sonnet 4.6 | 24 | 35 | 28 | 30 |
| Sonnet 5.6 | 64 | 64 | 63 | 64 |
| Gemini 3.5 Flash-Lite | 0 | 0 | 0 | 1 |
| Gemini 4 Neon | 64 | 64 | 64 | 64 |
| Qwen2.5-VL 3B | 11 | 20 | 15 | 17 |
| Qwen3-VL 2B | 3 | 5 | 1 | 5 |
| Qwen3.5 4B | 0 | 0 | 0 | 0 |
| Qwen4 35B-A3B | 17 | 19 | 23 | 23 |
| SmolVLM2 2.2B | 15 | 14 | 16 | 15 |
| Muse Glimmer 1.5 30B | 8 | 15 | 16 | 16 |

### Ordered by operation

Each cell counts correct answers out of 64.

| Checkpoint | Before | After | Between | Repeat |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 22 | 23 | 24 | 35 |
| GPT-6.3 Astra | 64 | 64 | 64 | 64 |
| Sonnet 4.6 | 56 | 63 | 64 | 64 |
| Sonnet 5.6 | 64 | 64 | 64 | 64 |
| Gemini 3.5 Flash-Lite | 4 | 3 | 2 | 23 |
| Gemini 4 Neon | 64 | 64 | 64 | 64 |
| Qwen2.5-VL 3B | 15 | 24 | 26 | 25 |
| Qwen3-VL 2B | 0 | 0 | 0 | 0 |
| Qwen3.5 4B | 21 | 17 | 23 | 22 |
| Qwen4 35B-A3B | 9 | 19 | 16 | 16 |
| SmolVLM2 2.2B | 19 | 16 | 19 | 19 |
| Muse Glimmer 1.5 30B | 18 | 25 | 30 | 39 |

### Shuffled by operation

Each cell counts correct answers out of 64.

| Checkpoint | Before | After | Between | Repeat |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 16 | 18 | 18 | 26 |
| GPT-6.3 Astra | 64 | 64 | 64 | 64 |
| Sonnet 4.6 | 63 | 64 | 63 | 64 |
| Sonnet 5.6 | 64 | 64 | 64 | 64 |
| Gemini 3.5 Flash-Lite | 0 | 0 | 0 | 0 |
| Gemini 4 Neon | 64 | 64 | 64 | 64 |
| Qwen2.5-VL 3B | 15 | 16 | 15 | 17 |
| Qwen3-VL 2B | 0 | 0 | 0 | 0 |
| Qwen3.5 4B | 17 | 21 | 18 | 21 |
| Qwen4 35B-A3B | 10 | 10 | 16 | 7 |
| SmolVLM2 2.2B | 17 | 19 | 23 | 10 |
| Muse Glimmer 1.5 30B | 18 | 25 | 18 | 22 |

### Real pilot

| Checkpoint | N | Frames | Ordered | Shuffled |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 10 | 80.0% | 100.0% | 90.0% |
| GPT-6.3 Astra | 10 | 100.0% | 100.0% | 100.0% |
| Sonnet 4.6 | 10 | 70.0% | 100.0% | 100.0% |
| Sonnet 5.6 | 10 | 100.0% | 100.0% | 100.0% |
| Gemini 3.5 Flash-Lite | 10 | 40.0% | 100.0% | 80.0% |
| Gemini 4 Neon | 10 | 100.0% | 100.0% | 100.0% |
| Qwen2.5-VL 3B | 10 | 60.0% | 100.0% | 90.0% |
| Qwen3-VL 2B | 10 | 20.0% | 0.0% | 0.0% |
| Qwen3.5 4B | 10 | 20.0% | 100.0% | 70.0% |
| Qwen4 35B-A3B | 10 | 50.0% | 100.0% | 40.0% |
| SmolVLM2 2.2B | 10 | 30.0% | 100.0% | 70.0% |
| Muse Glimmer 1.5 30B | 10 | 70.0% | 100.0% | 70.0% |

## Longer retries for hosted responses that reached the token limit

| Checkpoint | N | Frames | Ordered | Shuffled | Lookup | Invalid per arm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 256 | 64 | 104 | 78 | 252 | 0 / 0 / 0 / 0 |
| GPT-6.3 Astra | 256 | 254 | 256 | 256 | 256 | 0 / 0 / 0 / 0 |
| Sonnet 4.6 | 256 | 127 | 248 | 254 | 256 | 1 / 0 / 0 / 0 |
| Sonnet 5.6 | 256 | 255 | 256 | 256 | 256 | 0 / 0 / 0 / 0 |
| Gemini 3.5 Flash-Lite | 256 | 88 | 202 | 238 | 256 | 7 / 0 / 0 / 0 |
| Gemini 4 Neon | 256 | 256 | 256 | 256 | 256 | 0 / 0 / 0 / 0 |
| Qwen2.5-VL 3B | 256 | 63 | 90 | 63 | 232 | 0 / 0 / 0 / 0 |
| Qwen3-VL 2B | 256 | 14 | 0 | 0 | 188 | 186 / 256 / 256 / 55 |
| Qwen3.5 4B | 256 | 0 | 83 | 77 | 205 | 256 / 0 / 0 / 0 |
| Qwen4 35B-A3B | 256 | 82 | 60 | 43 | 247 | 0 / 64 / 66 / 0 |
| SmolVLM2 2.2B | 256 | 60 | 73 | 69 | 132 | 0 / 0 / 0 / 0 |
| Muse Glimmer 1.5 30B | 256 | 55 | 112 | 83 | 256 | 0 / 0 / 0 / 0 |

| Checkpoint | N | Frames | Ordered | Shuffled | Lookup |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 256 | 25.0% | 40.6% | 30.5% | 98.4% |
| GPT-6.3 Astra | 256 | 99.2% | 100.0% | 100.0% | 100.0% |
| Sonnet 4.6 | 256 | 49.6% | 96.9% | 99.2% | 100.0% |
| Sonnet 5.6 | 256 | 99.6% | 100.0% | 100.0% | 100.0% |
| Gemini 3.5 Flash-Lite | 256 | 34.4% | 78.9% | 93.0% | 100.0% |
| Gemini 4 Neon | 256 | 100.0% | 100.0% | 100.0% | 100.0% |
| Qwen2.5-VL 3B | 256 | 24.6% | 35.2% | 24.6% | 90.6% |
| Qwen3-VL 2B | 256 | 5.5% | 0.0% | 0.0% | 73.4% |
| Qwen3.5 4B | 256 | 0.0% | 32.4% | 30.1% | 80.1% |
| Qwen4 35B-A3B | 256 | 32.0% | 23.4% | 16.8% | 96.5% |
| SmolVLM2 2.2B | 256 | 23.4% | 28.5% | 27.0% | 51.6% |
| Muse Glimmer 1.5 30B | 256 | 21.5% | 43.8% | 32.4% | 100.0% |

### Image by operation

Each cell counts correct answers out of 64.

| Checkpoint | Before | After | Between | Repeat |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 8 | 17 | 15 | 24 |
| GPT-6.3 Astra | 63 | 64 | 63 | 64 |
| Sonnet 4.6 | 29 | 38 | 29 | 31 |
| Sonnet 5.6 | 64 | 64 | 63 | 64 |
| Gemini 3.5 Flash-Lite | 16 | 21 | 27 | 24 |
| Gemini 4 Neon | 64 | 64 | 64 | 64 |
| Qwen2.5-VL 3B | 11 | 20 | 15 | 17 |
| Qwen3-VL 2B | 3 | 5 | 1 | 5 |
| Qwen3.5 4B | 0 | 0 | 0 | 0 |
| Qwen4 35B-A3B | 17 | 19 | 23 | 23 |
| SmolVLM2 2.2B | 15 | 14 | 16 | 15 |
| Muse Glimmer 1.5 30B | 8 | 15 | 16 | 16 |

### Ordered by operation

Each cell counts correct answers out of 64.

| Checkpoint | Before | After | Between | Repeat |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 22 | 23 | 24 | 35 |
| GPT-6.3 Astra | 64 | 64 | 64 | 64 |
| Sonnet 4.6 | 57 | 63 | 64 | 64 |
| Sonnet 5.6 | 64 | 64 | 64 | 64 |
| Gemini 3.5 Flash-Lite | 37 | 54 | 55 | 56 |
| Gemini 4 Neon | 64 | 64 | 64 | 64 |
| Qwen2.5-VL 3B | 15 | 24 | 26 | 25 |
| Qwen3-VL 2B | 0 | 0 | 0 | 0 |
| Qwen3.5 4B | 21 | 17 | 23 | 22 |
| Qwen4 35B-A3B | 9 | 19 | 16 | 16 |
| SmolVLM2 2.2B | 19 | 16 | 19 | 19 |
| Muse Glimmer 1.5 30B | 18 | 25 | 30 | 39 |

### Shuffled by operation

Each cell counts correct answers out of 64.

| Checkpoint | Before | After | Between | Repeat |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 16 | 18 | 18 | 26 |
| GPT-6.3 Astra | 64 | 64 | 64 | 64 |
| Sonnet 4.6 | 63 | 64 | 63 | 64 |
| Sonnet 5.6 | 64 | 64 | 64 | 64 |
| Gemini 3.5 Flash-Lite | 52 | 63 | 59 | 64 |
| Gemini 4 Neon | 64 | 64 | 64 | 64 |
| Qwen2.5-VL 3B | 15 | 16 | 15 | 17 |
| Qwen3-VL 2B | 0 | 0 | 0 | 0 |
| Qwen3.5 4B | 17 | 21 | 18 | 21 |
| Qwen4 35B-A3B | 10 | 10 | 16 | 7 |
| SmolVLM2 2.2B | 17 | 19 | 23 | 10 |
| Muse Glimmer 1.5 30B | 18 | 25 | 18 | 22 |

### Real pilot

| Checkpoint | N | Frames | Ordered | Shuffled |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 10 | 80.0% | 100.0% | 90.0% |
| GPT-6.3 Astra | 10 | 100.0% | 100.0% | 100.0% |
| Sonnet 4.6 | 10 | 70.0% | 100.0% | 100.0% |
| Sonnet 5.6 | 10 | 100.0% | 100.0% | 100.0% |
| Gemini 3.5 Flash-Lite | 10 | 90.0% | 100.0% | 100.0% |
| Gemini 4 Neon | 10 | 100.0% | 100.0% | 100.0% |
| Qwen2.5-VL 3B | 10 | 60.0% | 100.0% | 90.0% |
| Qwen3-VL 2B | 10 | 20.0% | 0.0% | 0.0% |
| Qwen3.5 4B | 10 | 20.0% | 100.0% | 70.0% |
| Qwen4 35B-A3B | 10 | 50.0% | 100.0% | 40.0% |
| SmolVLM2 2.2B | 10 | 30.0% | 100.0% | 70.0% |
| Muse Glimmer 1.5 30B | 10 | 70.0% | 100.0% | 70.0% |

## Single-letter decoding for open checkpoints

| Checkpoint | N | Frames | Ordered | Shuffled | Lookup | Invalid per arm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5-VL 3B | 256 | 63 | 90 | 63 | 232 | 0 / 0 / 0 / 0 |
| Qwen3-VL 2B | 256 | 58 | 65 | 67 | 198 | 0 / 0 / 0 / 0 |
| Qwen3.5 4B | 256 | 65 | 83 | 77 | 205 | 0 / 0 / 0 / 0 |
| Qwen4 35B-A3B | 256 | 82 | 71 | 59 | 247 | 0 / 0 / 0 / 0 |
| SmolVLM2 2.2B | 256 | 54 | 73 | 68 | 113 | 0 / 0 / 0 / 0 |
| Muse Glimmer 1.5 30B | 256 | 55 | 112 | 83 | 256 | 0 / 0 / 0 / 0 |

| Checkpoint | N | Frames | Ordered | Shuffled | Lookup |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5-VL 3B | 256 | 24.6% | 35.2% | 24.6% | 90.6% |
| Qwen3-VL 2B | 256 | 22.7% | 25.4% | 26.2% | 77.3% |
| Qwen3.5 4B | 256 | 25.4% | 32.4% | 30.1% | 80.1% |
| Qwen4 35B-A3B | 256 | 32.0% | 27.7% | 23.0% | 96.5% |
| SmolVLM2 2.2B | 256 | 21.1% | 28.5% | 26.6% | 44.1% |
| Muse Glimmer 1.5 30B | 256 | 21.5% | 43.8% | 32.4% | 100.0% |

### Image by operation

Each cell counts correct answers out of 64.

| Checkpoint | Before | After | Between | Repeat |
| --- | ---: | ---: | ---: | ---: |
| Qwen2.5-VL 3B | 11 | 20 | 15 | 17 |
| Qwen3-VL 2B | 15 | 18 | 17 | 8 |
| Qwen3.5 4B | 13 | 21 | 17 | 14 |
| Qwen4 35B-A3B | 17 | 19 | 23 | 23 |
| SmolVLM2 2.2B | 9 | 16 | 16 | 13 |
| Muse Glimmer 1.5 30B | 8 | 15 | 16 | 16 |

### Ordered by operation

Each cell counts correct answers out of 64.

| Checkpoint | Before | After | Between | Repeat |
| --- | ---: | ---: | ---: | ---: |
| Qwen2.5-VL 3B | 15 | 24 | 26 | 25 |
| Qwen3-VL 2B | 18 | 16 | 16 | 15 |
| Qwen3.5 4B | 21 | 17 | 23 | 22 |
| Qwen4 35B-A3B | 10 | 20 | 21 | 20 |
| SmolVLM2 2.2B | 15 | 21 | 16 | 21 |
| Muse Glimmer 1.5 30B | 18 | 25 | 30 | 39 |

### Shuffled by operation

Each cell counts correct answers out of 64.

| Checkpoint | Before | After | Between | Repeat |
| --- | ---: | ---: | ---: | ---: |
| Qwen2.5-VL 3B | 15 | 16 | 15 | 17 |
| Qwen3-VL 2B | 18 | 16 | 18 | 15 |
| Qwen3.5 4B | 17 | 21 | 18 | 21 |
| Qwen4 35B-A3B | 10 | 15 | 19 | 15 |
| SmolVLM2 2.2B | 14 | 18 | 18 | 18 |
| Muse Glimmer 1.5 30B | 18 | 25 | 18 | 22 |

### Real pilot

| Checkpoint | N | Frames | Ordered | Shuffled |
| --- | ---: | ---: | ---: | ---: |
| Qwen2.5-VL 3B | 10 | 60.0% | 100.0% | 90.0% |
| Qwen3-VL 2B | 10 | 30.0% | 60.0% | 30.0% |
| Qwen3.5 4B | 10 | 30.0% | 100.0% | 70.0% |
| Qwen4 35B-A3B | 10 | 50.0% | 100.0% | 40.0% |
| SmolVLM2 2.2B | 10 | 20.0% | 90.0% | 50.0% |
| Muse Glimmer 1.5 30B | 10 | 70.0% | 100.0% | 70.0% |

## Fourth-crossing follow-up

Arrows indicate timestamps increasing ↑ or decreasing ↓ down the page. Each direction and display cell counts correct answers out of 64. Aligned means descending for before and ascending for after. The opposite arrangement is called opposed. The hosted checkpoints used free generation. The open checkpoints used restricted decoding.

| Checkpoint | Before ↑ | Before ↓ | After ↑ | After ↓ | Aligned / 128 | Opposed / 128 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | 17 | 22 | 23 | 19 | 45 | 36 |
| GPT-6.3 Astra | 64 | 64 | 64 | 64 | 128 | 128 |
| Sonnet 4.6 | 43 | 64 | 64 | 60 | 128 | 103 |
| Sonnet 5.6 | 64 | 64 | 64 | 64 | 128 | 128 |
| Gemini 3.5 Flash-Lite | 22 | 36 | 59 | 45 | 95 | 67 |
| Gemini 4 Neon | 64 | 64 | 64 | 64 | 128 | 128 |
| Qwen2.5-VL 3B | 13 | 19 | 20 | 11 | 39 | 24 |
| Qwen3-VL 2B | 15 | 15 | 20 | 20 | 35 | 35 |
| Qwen3.5 4B | 16 | 18 | 15 | 16 | 33 | 32 |
| Qwen4 35B-A3B | 17 | 16 | 14 | 14 | 30 | 31 |
| SmolVLM2 2.2B | 8 | 17 | 20 | 13 | 37 | 21 |
| Muse Glimmer 1.5 30B | 18 | 18 | 20 | 25 | 38 | 43 |
