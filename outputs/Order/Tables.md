# Scores and paired effects

All primary counts require both colors in order. The two model rosters differ. The second set was designed after observing ceiling scores in the first. See Findings.md and README.md before comparing tiers.

## Fixed gate

Each cell is out of 24. A dash means the interface was tested with image inputs only. The two video columns are clean and masked, respectively.

| Model | Clean | Masked | Frames | Python | Guided | Fill | Track | Video | Masked video |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sonnet 4.6 | 2 | 3 | 5 | 18 | 18 | 1 | 23 | – | – |
| Sonnet 5.6 | 24 | 24 | 24 | 24 | 24 | 21 | 24 | – | – |
| Gemini 3.5 Flash-Lite | 2 | 3 | 1 | 2 | 3 | 2 | 2 | 2 | 2 |
| Gemini 4 Neon | 24 | 23 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| Qwen2.5-VL 3B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3-VL 2B | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.5 4B | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 2 | 3 |
| Qwen4 35B-A3B | 3 | 2 | 1 | 3 | 3 | 2 | 5 | 2 | 1 |
| SmolVLM2 2.2B | 2 | 2 | 1 | 2 | 2 | 2 | 1 | 2 | 1 |
| Muse Glimmer 1.5 30B | 3 | 3 | 5 | 1 | 5 | 3 | 4 | 5 | 3 |

### Both playback orders solved

Each cell counts motion schedules out of 12. All four answers on the same schedule must be correct.

| Model | Clean | Masked | Frames | Python | Guided | Fill | Track | Video | Masked video |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sonnet 4.6 | 0 | 0 | 1 | 7 | 7 | 0 | 11 | – | – |
| Sonnet 5.6 | 12 | 12 | 12 | 12 | 12 | 10 | 12 | – | – |
| Gemini 3.5 Flash-Lite | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Gemini 4 Neon | 12 | 11 | 12 | 12 | 12 | 12 | 12 | 12 | 12 |
| Qwen2.5-VL 3B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3-VL 2B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.5 4B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen4 35B-A3B | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| SmolVLM2 2.2B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Muse Glimmer 1.5 30B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

### Paired changes

The base is masked sheets unless specified. Pooled results include only checkpoints with all requested arms complete. Video comparisons use the smaller native-video roster. Intervals resample schedules with both playback directions and every matched model together.

| Comparison | Trials | Gains | Losses | Change, pp | 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Masked sheets vs Clean sheets | 240 | 8 | 8 | -0.0 | -2.92 to 3.33 |
| Separate masked images vs Masked sheets | 240 | 11 | 8 | 1.25 | -2.08 to 4.58 |
| Python vs Masked sheets | 240 | 23 | 8 | 6.25 | 2.08 to 10.0 |
| Guided Python vs Masked sheets | 240 | 25 | 6 | 7.92 | 3.75 to 11.25 |
| Restored sheets vs Masked sheets | 240 | 6 | 11 | -2.08 | -5.42 to 1.25 |
| Restored + tracks vs Masked sheets | 240 | 28 | 5 | 9.58 | 5.42 to 12.5 |
| Guided Python vs Python | 240 | 14 | 10 | 1.67 | -2.5 to 5.0 |
| Restored + tracks vs Guided Python | 240 | 14 | 10 | 1.67 | -0.42 to 4.17 |
| Restored + tracks vs Restored sheets | 240 | 33 | 5 | 11.67 | 7.92 to 15.42 |
| Masked video vs Clean video | 192 | 4 | 7 | -1.56 | -4.69 to 1.04 |
| Masked sheets vs Masked video | 192 | 8 | 9 | -0.52 | -3.65 to 2.6 |
| Restored + tracks vs Masked video | 192 | 11 | 9 | 1.04 | -2.6 to 4.69 |
| Separate masked images vs Masked video | 192 | 4 | 4 | 0.0 | -3.12 to 3.12 |
| Clean sheets vs Clean video | 192 | 5 | 8 | -1.56 | -4.69 to 1.04 |

### Programs and answer failures

Each Python condition requests 24 programs per model. Printed includes programs that generated an unhelpful measurement. The code cap counts both conditions together. Invalid and withheld refer to direct masked sheets.

| Model | Invalid | Withheld | Python printed | Correct with print | Guided printed | Correct with print | Code cap /48 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sonnet 4.6 | 0 | 0 | 22 | 18 | 19 | 18 | 0 |
| Sonnet 5.6 | 0 | 0 | 21 | 21 | 24 | 24 | 0 |
| Gemini 3.5 Flash-Lite | 0 | 1 | 16 | 1 | 17 | 2 | 6 |
| Gemini 4 Neon | 1 | 0 | 23 | 23 | 22 | 22 | 0 |
| Qwen2.5-VL 3B | 0 | 20 | 2 | 0 | 0 | 0 | 30 |
| Qwen3-VL 2B | 20 | 4 | 0 | 0 | 2 | 0 | 45 |
| Qwen3.5 4B | 2 | 22 | 0 | 0 | 1 | 0 | 45 |
| Qwen4 35B-A3B | 3 | 0 | 15 | 1 | 8 | 1 | 3 |
| SmolVLM2 2.2B | 0 | 0 | 0 | 0 | 0 | 0 | 48 |
| Muse Glimmer 1.5 30B | 0 | 5 | 12 | 1 | 24 | 5 | 6 |

### Forced-choice diagnostic

Three small Qwen checkpoints were selected after high nonresponse on the fixed gate. Each cell shows original → constrained correct pairs out of 24. The program and its feedback are reused for tool conditions.

| Model | Masked | Python | Guided | Track |
| --- | ---: | ---: | ---: | ---: |
| Qwen2.5-VL 3B | 0 → 3 | 0 → 2 | 0 → 2 | 0 → 2 |
| Qwen3-VL 2B | 0 → 2 | 0 → 2 | 0 → 2 | 0 → 2 |
| Qwen3.5 4B | 0 → 2 | 1 → 1 | 0 → 1 | 0 → 2 |

## Moving gate

Each cell is out of 24. A dash means the interface was tested with image inputs only. The two video columns are clean and masked, respectively.

| Model | Clean | Masked | Frames | Python | Guided | Fill | Track | Video | Masked video |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sonnet 4.6 | 1 | 2 | 1 | 6 | 3 | 5 | 17 | – | – |
| Sonnet 5.6 | 24 | 20 | 22 | 19 | 19 | 8 | 15 | – | – |
| Qwen2.5-VL 3B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3-VL 2B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.5 4B | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 1 | 1 |
| Qwen4 35B-A3B | 4 | 2 | 2 | 5 | 1 | 2 | 1 | 0 | 4 |
| SmolVLM2 2.2B | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Muse Glimmer 1.5 30B | 1 | 1 | 3 | 1 | 0 | 0 | 1 | 2 | 2 |

### Both playback orders solved

Each cell counts motion schedules out of 12. All four answers on the same schedule must be correct.

| Model | Clean | Masked | Frames | Python | Guided | Fill | Track | Video | Masked video |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sonnet 4.6 | 0 | 0 | 0 | 1 | 0 | 1 | 6 | – | – |
| Sonnet 5.6 | 12 | 9 | 10 | 9 | 9 | 1 | 3 | – | – |
| Qwen2.5-VL 3B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3-VL 2B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.5 4B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen4 35B-A3B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| SmolVLM2 2.2B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Muse Glimmer 1.5 30B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Paired changes

The base is masked sheets unless specified. Pooled results include only checkpoints with all requested arms complete. Video comparisons use the smaller native-video roster. Intervals resample schedules with both playback directions and every matched model together.

| Comparison | Trials | Gains | Losses | Change, pp | 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Masked sheets vs Clean sheets | 192 | 3 | 8 | -2.6 | -6.25 to 0.52 |
| Separate masked images vs Masked sheets | 192 | 12 | 6 | 3.12 | -0.52 to 6.25 |
| Python vs Masked sheets | 192 | 12 | 6 | 3.12 | -1.56 to 7.29 |
| Guided Python vs Masked sheets | 192 | 3 | 5 | -1.04 | -4.69 to 2.6 |
| Restored sheets vs Masked sheets | 192 | 7 | 17 | -5.21 | -9.9 to 0.0 |
| Restored + tracks vs Masked sheets | 192 | 20 | 11 | 4.69 | 1.04 to 8.85 |
| Guided Python vs Python | 192 | 5 | 13 | -4.17 | -8.33 to 0.0 |
| Restored + tracks vs Guided Python | 192 | 18 | 7 | 5.73 | 3.65 to 7.81 |
| Restored + tracks vs Restored sheets | 192 | 22 | 3 | 9.9 | 5.21 to 14.58 |
| Masked video vs Clean video | 144 | 5 | 1 | 2.78 | 0.0 to 5.56 |
| Masked sheets vs Masked video | 144 | 2 | 6 | -2.78 | -6.94 to 1.39 |
| Restored + tracks vs Masked video | 144 | 1 | 6 | -3.47 | -5.56 to -1.39 |
| Separate masked images vs Masked video | 144 | 6 | 5 | 0.69 | -3.47 to 4.17 |
| Clean sheets vs Clean video | 144 | 4 | 2 | 1.39 | -1.39 to 4.17 |

### Programs and answer failures

Each Python condition requests 24 programs per model. Printed includes programs that generated an unhelpful measurement. The code cap counts both conditions together. Invalid and withheld refer to direct masked sheets.

| Model | Invalid | Withheld | Python printed | Correct with print | Guided printed | Correct with print | Code cap /48 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sonnet 4.6 | 0 | 0 | 16 | 6 | 5 | 1 | 0 |
| Sonnet 5.6 | 3 | 0 | 15 | 13 | 15 | 13 | 0 |
| Qwen2.5-VL 3B | 15 | 9 | 0 | 0 | 0 | 0 | 10 |
| Qwen3-VL 2B | 24 | 0 | 0 | 0 | 0 | 0 | 48 |
| Qwen3.5 4B | 24 | 0 | 0 | 0 | 0 | 0 | 48 |
| Qwen4 35B-A3B | 0 | 0 | 5 | 2 | 6 | 0 | 13 |
| SmolVLM2 2.2B | 24 | 0 | 0 | 0 | 0 | 0 | 48 |
| Muse Glimmer 1.5 30B | 0 | 2 | 11 | 1 | 8 | 0 | 24 |

### Forced-choice diagnostic

Three small Qwen checkpoints were selected after high nonresponse on the fixed gate. Each cell shows original → constrained correct pairs out of 24. The program and its feedback are reused for tool conditions.

| Model | Masked | Python | Guided | Track |
| --- | ---: | ---: | ---: | ---: |
| Qwen2.5-VL 3B | 0 → 2 | 0 → 2 | 0 → 2 | 0 → 2 |
| Qwen3-VL 2B | 0 → 2 | 0 → 2 | 0 → 2 | 0 → 2 |
| Qwen3.5 4B | 0 → 2 | 0 → 2 | 0 → 1 | 0 → 2 |

### Incomplete runs

These observed counts are excluded from all group comparisons. Each denominator is the number of responses saved before interruption.

| Model | Input | Observed correct | Received | Invalid |
| --- | ---: | ---: | ---: | ---: |
| Gemini 3.5 Flash-Lite | Clean sheets | 2 | 22 | 0 |
| Gemini 3.5 Flash-Lite | Masked sheets | 3 | 22 | 0 |
| Gemini 3.5 Flash-Lite | Separate masked images | 4 | 24 | 0 |
| Gemini 3.5 Flash-Lite | Python | 2 | 22 | 0 |
| Gemini 3.5 Flash-Lite | Guided Python | 2 | 23 | 2 |
| Gemini 3.5 Flash-Lite | Restored sheets | 0 | 24 | 0 |
| Gemini 3.5 Flash-Lite | Restored + tracks | 2 | 20 | 0 |
| Gemini 3.5 Flash-Lite | Clean video | 4 | 22 | 0 |
| Gemini 3.5 Flash-Lite | Masked video | 1 | 19 | 0 |
| Gemini 4 Neon | Clean sheets | 7 | 7 | 0 |
| Gemini 4 Neon | Masked sheets | 7 | 7 | 0 |
| Gemini 4 Neon | Separate masked images | 7 | 8 | 1 |
| Gemini 4 Neon | Python | 4 | 4 | 0 |
| Gemini 4 Neon | Guided Python | 9 | 9 | 0 |
| Gemini 4 Neon | Restored sheets | 5 | 9 | 3 |
| Gemini 4 Neon | Restored + tracks | 6 | 7 | 0 |
| Gemini 4 Neon | Clean video | 6 | 6 | 0 |
| Gemini 4 Neon | Masked video | 6 | 6 | 0 |

## Same checkpoints in both tasks

This comparison uses 8 complete checkpoints in both tiers. The items and instructions differ.

| Tier | Models | Masked | Python | Guided | Fill | Track |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed | 8 | 34 | 49 | 52 | 29 | 57 |
| Moving | 8 | 25 | 31 | 23 | 15 | 34 |

Each score in the last table is out of 192. See comparisons.csv for before, after, misses, and paired counts for each group.
