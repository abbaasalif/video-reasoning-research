# Results on 36 real videos

[Findings](Findings.md) · [Evidence viewer · local archive](../../evidence/LOCAL.md) · [Methods](Methods.md) · [Every answer](trials.csv)

Each method column counts correct answers. Changes compare Persistent against Previous unless another comparator is named. Intervals are in percentage points. The 36 clips are the sampling units. Within a row, the same clips and checkpoints are used in all conditions.

| Model | Trials per arm | Uniform | Raw | Previous | Short | Persistent | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|
| All models | 432 | 223 | 235 | 234 | 227 | 224 | 26 | 36 | -2.3 | -6.0 to +1.6 |
| Hosted | 216 | 124 | 135 | 131 | 128 | 128 | 22 | 25 | -1.4 | -8.3 to +5.6 |
| Open weights | 216 | 99 | 100 | 103 | 99 | 96 | 4 | 11 | -3.2 | -5.6 to -0.9 |
| GPT-5.4 mini | 36 | 16 | 19 | 15 | 18 | 21 | 10 | 4 | +16.7 | -2.8 to +36.1 |
| GPT-6.3 Astra | 36 | 25 | 28 | 25 | 27 | 26 | 4 | 3 | +2.8 | -11.1 to +16.7 |
| Claude Sonnet 4.6 | 36 | 13 | 14 | 18 | 16 | 15 | 3 | 6 | -8.3 | -22.2 to +8.3 |
| Claude Sonnet 5.6 | 36 | 21 | 22 | 20 | 22 | 17 | 1 | 4 | -8.3 | -19.4 to +2.8 |
| Gemini 3.5 Flash Lite | 36 | 20 | 22 | 22 | 16 | 22 | 4 | 4 | 0.0 | -13.9 to +13.9 |
| Gemini 4 Neon | 36 | 29 | 30 | 31 | 29 | 27 | 0 | 4 | -11.1 | -19.4 to -2.8 |
| Qwen2.5-VL 3B | 36 | 17 | 17 | 18 | 17 | 16 | 0 | 2 | -5.6 | -13.9 to 0.0 |
| Qwen3-VL 2B | 36 | 14 | 17 | 16 | 15 | 16 | 1 | 1 | 0.0 | -5.6 to +5.6 |
| Qwen3.5 4B | 36 | 17 | 15 | 16 | 16 | 16 | 0 | 0 | 0.0 | 0.0 to 0.0 |
| Qwen4 35B-A3B | 36 | 18 | 18 | 19 | 18 | 17 | 2 | 4 | -5.6 | -19.4 to +5.6 |
| SmolVLM2 2.2B | 36 | 16 | 15 | 17 | 17 | 16 | 1 | 2 | -2.8 | -11.1 to +5.6 |
| Muse Glimmer 1.5 30B | 36 | 17 | 18 | 17 | 16 | 15 | 0 | 2 | -5.6 | -13.9 to 0.0 |

## Accuracy and secondary comparisons

| Condition | Overall | Hosted | Open weights | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|
| Uniform | 51.62% | 57.41% | 45.83% | 27 | 26 | +0.2 | -3.2 to +3.7 |
| Raw | 54.4% | 62.5% | 46.3% | 24 | 35 | -2.5 | -6.5 to +1.4 |
| Previous | 54.17% | 60.65% | 47.69% | 26 | 36 | -2.3 | -6.0 to +1.6 |
| Short | 52.55% | 59.26% | 45.83% | 26 | 29 | -0.7 | -4.2 to +2.8 |
| Persistent | 51.85% | 59.26% | 44.44% | — | — | — | — |

## Transfer by question tag

Six distinct clips per tag. Labels overlap across tasks. Selection used one tag per question.

### All models

| Tag | Trials per arm | Uniform | Raw | Previous | Short | Persistent | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|
| Action Counting | 72 | 34 | 35 | 36 | 31 | 32 | 4 | 8 | -5.6 | -18.1 to +4.2 |
| Change Detection | 72 | 46 | 48 | 50 | 48 | 48 | 1 | 3 | -2.8 | -5.6 to 0.0 |
| Collision | 72 | 34 | 36 | 34 | 37 | 32 | 4 | 6 | -2.8 | -9.7 to +4.2 |
| Event Recall | 72 | 32 | 37 | 34 | 30 | 33 | 9 | 10 | -1.4 | -13.9 to +9.7 |
| Object Permanence | 72 | 37 | 36 | 41 | 39 | 40 | 5 | 6 | -1.4 | -11.1 to +13.9 |
| Sequencing | 72 | 40 | 43 | 39 | 42 | 39 | 3 | 3 | 0.0 | -5.6 to +5.6 |

### Hosted

| Tag | Trials per arm | Uniform | Raw | Previous | Short | Persistent | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|
| Action Counting | 36 | 19 | 23 | 21 | 17 | 20 | 3 | 4 | -2.8 | -25.0 to +13.9 |
| Change Detection | 36 | 23 | 26 | 27 | 25 | 26 | 1 | 2 | -2.8 | -8.3 to 0.0 |
| Collision | 36 | 23 | 25 | 23 | 26 | 24 | 4 | 3 | +2.8 | -8.3 to +13.9 |
| Event Recall | 36 | 11 | 15 | 12 | 10 | 11 | 7 | 8 | -2.8 | -25.0 to +13.9 |
| Object Permanence | 36 | 25 | 22 | 26 | 25 | 26 | 5 | 5 | 0.0 | -22.2 to +27.8 |
| Sequencing | 36 | 23 | 24 | 22 | 25 | 21 | 2 | 3 | -2.8 | -11.1 to +5.6 |

### Open weights

| Tag | Trials per arm | Uniform | Raw | Previous | Short | Persistent | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|
| Action Counting | 36 | 15 | 12 | 15 | 14 | 12 | 1 | 4 | -8.3 | -13.9 to -2.8 |
| Change Detection | 36 | 23 | 22 | 23 | 23 | 22 | 0 | 1 | -2.8 | -8.3 to 0.0 |
| Collision | 36 | 11 | 11 | 11 | 11 | 8 | 0 | 3 | -8.3 | -13.9 to -2.8 |
| Event Recall | 36 | 21 | 22 | 22 | 20 | 22 | 2 | 2 | 0.0 | -8.3 to +8.3 |
| Object Permanence | 36 | 12 | 14 | 15 | 14 | 14 | 0 | 1 | -2.8 | -8.3 to 0.0 |
| Sequencing | 36 | 17 | 19 | 17 | 17 | 18 | 1 | 0 | +2.8 | 0.0 to +8.3 |

## Camera subgroups

| Models | Camera | Trials per arm | Uniform | Raw | Previous | Short | Persistent | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|
| All models | moving | 216 | 103 | 113 | 114 | 103 | 103 | 10 | 21 | -5.1 | -10.2 to +0.5 |
| All models | stationary | 216 | 120 | 122 | 120 | 124 | 121 | 16 | 15 | +0.5 | -3.7 to +5.6 |
| Hosted | moving | 108 | 57 | 64 | 66 | 59 | 57 | 7 | 16 | -8.3 | -16.7 to 0.0 |
| Hosted | stationary | 108 | 67 | 71 | 65 | 69 | 71 | 15 | 9 | +5.6 | -2.8 to +14.8 |
| Open weights | moving | 108 | 46 | 49 | 48 | 44 | 46 | 3 | 5 | -1.9 | -5.6 to +1.9 |
| Open weights | stationary | 108 | 53 | 51 | 55 | 55 | 50 | 1 | 6 | -4.6 | -7.4 to -1.9 |

## Where each checkpoint failed

Cells show errors out of six for Persistent. Persistent errors include invalid responses. The last column counts clips where this checkpoint missed under every condition.

| Model | Action Counting | Change Detection | Collision | Event Recall | Object Permanence | Sequencing | Invalid | Always wrong |
|---|---|---|---|---|---|---|---|---|
| GPT-5.4 mini | 2 | 1 | 2 | 3 | 3 | 4 | 0 | 6 |
| GPT-6.3 Astra | 1 | 1 | 0 | 4 | 1 | 3 | 0 | 4 |
| Claude Sonnet 4.6 | 3 | 4 | 4 | 4 | 3 | 3 | 0 | 14 |
| Claude Sonnet 5.6 | 4 | 3 | 2 | 6 | 1 | 3 | 0 | 10 |
| Gemini 3.5 Flash Lite | 3 | 0 | 4 | 4 | 1 | 2 | 0 | 6 |
| Gemini 4 Neon | 3 | 1 | 0 | 4 | 1 | 0 | 0 | 5 |
| Qwen2.5-VL 3B | 4 | 2 | 5 | 2 | 5 | 2 | 0 | 15 |
| Qwen3-VL 2B | 5 | 2 | 5 | 1 | 3 | 4 | 0 | 18 |
| Qwen3.5 4B | 4 | 1 | 5 | 2 | 4 | 4 | 0 | 19 |
| Qwen4 35B-A3B | 3 | 4 | 4 | 3 | 4 | 1 | 0 | 14 |
| SmolVLM2 2.2B | 4 | 4 | 4 | 3 | 2 | 3 | 0 | 18 |
| Muse Glimmer 1.5 30B | 4 | 1 | 5 | 3 | 4 | 4 | 0 | 18 |

## Every recording

Click an ID for the exact evidence, replays and predictions. Sorted by persistent score, then by net change. The last column counts exact frame indices shared by Persistent and Previous.

| Clip | Tag | Camera | Uniform | Raw | Previous | Short | Persistent | Gain | Loss | Overlap /12 |
|---|---|---|---|---|---|---|---|---|---|---|
| [r01 · local archive](../../evidence/LOCAL.md) | action counting | moving | 5 | 5 | 7 | 4 | 3 | 0 | 4 | 2 |
| [r07 · local archive](../../evidence/LOCAL.md) | collision | moving | 4 | 6 | 5 | 5 | 3 | 1 | 3 | 4 |
| [r24 · local archive](../../evidence/LOCAL.md) | event recall | moving | 3 | 5 | 4 | 3 | 3 | 0 | 1 | 3 |
| [r28 · local archive](../../evidence/LOCAL.md) | object permanence | moving | 4 | 3 | 6 | 5 | 4 | 0 | 2 | 3 |
| [r11 · local archive](../../evidence/LOCAL.md) | object permanence | moving | 5 | 5 | 5 | 4 | 4 | 0 | 1 | 6 |
| [r18 · local archive](../../evidence/LOCAL.md) | action counting | moving | 4 | 5 | 5 | 4 | 4 | 0 | 1 | 7 |
| [r20 · local archive](../../evidence/LOCAL.md) | event recall | stationary | 5 | 7 | 5 | 6 | 4 | 0 | 1 | 2 |
| [r15 · local archive](../../evidence/LOCAL.md) | action counting | stationary | 7 | 4 | 4 | 3 | 4 | 1 | 1 | 4 |
| [r06 · local archive](../../evidence/LOCAL.md) | collision | stationary | 3 | 4 | 3 | 3 | 4 | 1 | 0 | 4 |
| [r10 · local archive](../../evidence/LOCAL.md) | sequencing | moving | 2 | 4 | 3 | 2 | 4 | 1 | 0 | 5 |
| [r14 · local archive](../../evidence/LOCAL.md) | collision | moving | 6 | 7 | 6 | 7 | 5 | 0 | 1 | 5 |
| [r22 · local archive](../../evidence/LOCAL.md) | change detection | stationary | 6 | 8 | 6 | 7 | 5 | 0 | 1 | 2 |
| [r26 · local archive](../../evidence/LOCAL.md) | collision | moving | 4 | 4 | 4 | 5 | 5 | 1 | 0 | 2 |
| [r13 · local archive](../../evidence/LOCAL.md) | event recall | moving | 4 | 5 | 3 | 3 | 5 | 3 | 1 | 7 |
| [r08 · local archive](../../evidence/LOCAL.md) | sequencing | moving | 9 | 8 | 7 | 9 | 6 | 0 | 1 | 6 |
| [r17 · local archive](../../evidence/LOCAL.md) | sequencing | stationary | 6 | 7 | 7 | 7 | 6 | 1 | 2 | 6 |
| [r21 · local archive](../../evidence/LOCAL.md) | action counting | stationary | 7 | 6 | 7 | 7 | 6 | 0 | 1 | 8 |
| [r23 · local archive](../../evidence/LOCAL.md) | sequencing | stationary | 6 | 5 | 6 | 6 | 6 | 0 | 0 | 7 |
| [r30 · local archive](../../evidence/LOCAL.md) | sequencing | moving | 6 | 8 | 6 | 7 | 6 | 0 | 0 | 6 |
| [r31 · local archive](../../evidence/LOCAL.md) | change detection | moving | 4 | 5 | 6 | 6 | 6 | 1 | 1 | 5 |
| [r27 · local archive](../../evidence/LOCAL.md) | event recall | stationary | 5 | 8 | 5 | 6 | 6 | 3 | 2 | 3 |
| [r32 · local archive](../../evidence/LOCAL.md) | action counting | stationary | 3 | 5 | 5 | 5 | 6 | 1 | 0 | 2 |
| [r33 · local archive](../../evidence/LOCAL.md) | event recall | moving | 7 | 5 | 10 | 4 | 7 | 1 | 4 | 2 |
| [r04 · local archive](../../evidence/LOCAL.md) | object permanence | stationary | 6 | 7 | 8 | 6 | 7 | 1 | 2 | 8 |
| [r19 · local archive](../../evidence/LOCAL.md) | object permanence | stationary | 7 | 7 | 8 | 8 | 7 | 0 | 1 | 2 |
| [r02 · local archive](../../evidence/LOCAL.md) | collision | stationary | 8 | 8 | 7 | 9 | 7 | 1 | 1 | 5 |
| [r29 · local archive](../../evidence/LOCAL.md) | change detection | moving | 7 | 6 | 7 | 5 | 7 | 0 | 0 | 9 |
| [r03 · local archive](../../evidence/LOCAL.md) | change detection | stationary | 8 | 8 | 9 | 8 | 8 | 0 | 1 | 7 |
| [r05 · local archive](../../evidence/LOCAL.md) | collision | stationary | 9 | 7 | 9 | 8 | 8 | 0 | 1 | 7 |
| [r12 · local archive](../../evidence/LOCAL.md) | event recall | stationary | 8 | 7 | 7 | 8 | 8 | 2 | 1 | 4 |
| [r16 · local archive](../../evidence/LOCAL.md) | object permanence | stationary | 6 | 4 | 4 | 6 | 8 | 4 | 0 | 10 |
| [r09 · local archive](../../evidence/LOCAL.md) | action counting | moving | 8 | 10 | 8 | 8 | 9 | 2 | 1 | 3 |
| [r00 · local archive](../../evidence/LOCAL.md) | object permanence | moving | 9 | 10 | 10 | 10 | 10 | 0 | 0 | 5 |
| [r34 · local archive](../../evidence/LOCAL.md) | change detection | stationary | 9 | 9 | 10 | 10 | 10 | 0 | 0 | 8 |
| [r25 · local archive](../../evidence/LOCAL.md) | sequencing | stationary | 11 | 11 | 10 | 11 | 11 | 1 | 0 | 6 |
| [r35 · local archive](../../evidence/LOCAL.md) | change detection | moving | 12 | 12 | 12 | 12 | 12 | 0 | 0 | 7 |

## Sensitivity

Excluding r01, which has a three-frame metadata discrepancy, gives 221 vs 227 correct out of 420, a change of -1.4 points. This exclusion is a sensitivity check only.

The official cup-game filter missed visible glass shuffles in r00 and r28. The following post-hoc checks leave the locked primary panel intact. The last row drops the entire object-permanence tag.

| Removed clips | Trials per arm | Uniform | Raw | Previous | Short | Persistent | Δ pp |
|---|---|---|---|---|---|---|---|
| none | 432 | 223 | 235 | 234 | 227 | 224 | -2.3 |
| r01 | 420 | 218 | 230 | 227 | 223 | 221 | -1.4 |
| r28 | 420 | 219 | 232 | 228 | 222 | 220 | -1.9 |
| r00 r28 | 408 | 210 | 222 | 218 | 212 | 210 | -2.0 |
| r00 r01 r28 | 396 | 205 | 217 | 211 | 208 | 207 | -1.0 |
| r00 r04 r11 r16 r19 r28 | 360 | 186 | 199 | 193 | 188 | 184 | -2.5 |

| Removed tag | Trials per arm | Uniform | Raw | Previous | Short | Persistent | Δ pp |
|---|---|---|---|---|---|---|---|
| action counting | 360 | 189 | 200 | 198 | 196 | 192 | -1.7 |
| change detection | 360 | 177 | 187 | 184 | 179 | 176 | -2.2 |
| collision | 360 | 189 | 199 | 200 | 190 | 192 | -2.2 |
| event recall | 360 | 191 | 198 | 200 | 197 | 191 | -2.5 |
| object permanence | 360 | 186 | 199 | 193 | 188 | 184 | -2.5 |
| sequencing | 360 | 183 | 192 | 195 | 185 | 185 | -2.8 |

| Models | Cases | Same answer across five | Changed vs previous | A | B | C |
|---|---|---|---|---|---|---|
| All models | 432 | 302 | 81 | 114 | 169 | 149 |
| Hosted | 216 | 123 | 60 | 76 | 72 | 68 |
| Open weights | 216 | 179 | 21 | 38 | 97 | 81 |
| GPT-5.4 mini | 36 | 13 | 17 | 9 | 19 | 8 |
| GPT-6.3 Astra | 36 | 22 | 12 | 13 | 12 | 11 |
| Claude Sonnet 4.6 | 36 | 22 | 10 | 11 | 15 | 10 |
| Claude Sonnet 5.6 | 36 | 22 | 6 | 20 | 8 | 8 |
| Gemini 3.5 Flash Lite | 36 | 14 | 11 | 8 | 11 | 17 |
| Gemini 4 Neon | 36 | 30 | 4 | 15 | 7 | 14 |
| Qwen2.5-VL 3B | 36 | 29 | 6 | 9 | 13 | 14 |
| Qwen3-VL 2B | 36 | 29 | 3 | 8 | 13 | 15 |
| Qwen3.5 4B | 36 | 34 | 1 | 11 | 18 | 7 |
| Qwen4 35B-A3B | 36 | 26 | 6 | 5 | 12 | 19 |
| SmolVLM2 2.2B | 36 | 30 | 3 | 0 | 14 | 22 |
| Muse Glimmer 1.5 30B | 36 | 31 | 2 | 5 | 27 | 4 |

A, B and C count predictions in the persistent arm. Each correct position occurs twelve times per checkpoint. Response stability can reflect strong visual evidence, prompt priors or persistent mistakes.

## How much of the action was sampled?

Selected frames inside each of 227 official action intervals in 33 clips. Short is under one second, medium is one to under three seconds, long is at least three seconds. Intervals are pooled and may overlap.

| Length | Policy | Intervals | Missed | One frame | Two or more | Hit rate |
|---|---|---|---|---|---|---|
| all | Uniform | 227 | 81 | 106 | 40 | 64.32% |
| all | Raw | 227 | 80 | 105 | 42 | 64.76% |
| all | Previous | 227 | 88 | 94 | 45 | 61.23% |
| all | Short | 227 | 83 | 103 | 41 | 63.44% |
| all | Persistent | 227 | 85 | 98 | 44 | 62.56% |
| short | Uniform | 81 | 50 | 31 | 0 | 38.27% |
| short | Raw | 81 | 50 | 30 | 1 | 38.27% |
| short | Previous | 81 | 50 | 31 | 0 | 38.27% |
| short | Short | 81 | 48 | 33 | 0 | 40.74% |
| short | Persistent | 81 | 50 | 30 | 1 | 38.27% |
| medium | Uniform | 104 | 31 | 64 | 9 | 70.19% |
| medium | Raw | 104 | 29 | 62 | 13 | 72.12% |
| medium | Previous | 104 | 37 | 51 | 16 | 64.42% |
| medium | Short | 104 | 33 | 58 | 13 | 68.27% |
| medium | Persistent | 104 | 34 | 57 | 13 | 67.31% |
| long | Uniform | 42 | 0 | 11 | 31 | 100.0% |
| long | Raw | 42 | 1 | 13 | 28 | 97.62% |
| long | Previous | 42 | 1 | 12 | 29 | 97.62% |
| long | Short | 42 | 2 | 12 | 28 | 95.24% |
| long | Persistent | 42 | 1 | 11 | 30 | 97.62% |

## Region detection and identity continuity

Links are consecutive annotation instants with the same reference object. Coverage requires matched boxes at both ends. The last two columns divide the count with retained IDs by covered links and by all links, respectively. Box rows supply shuffled annotated boxes. No such information was used for QA.

| Camera | Tracker | Boxes matched | Links | Covered | ID retained | Conditional | Overall |
|---|---|---|---|---|---|---|---|
| all | reset | 1355/13032 | 9069 | 640 | 443 | 69.219% | 4.885% |
| all | persistent | 1355/13032 | 9069 | 640 | 131 | 20.469% | 1.444% |
| all | boxes_persistent | 13031/13032 | 9069 | 9067 | 409 | 4.511% | 4.51% |
| all | boxes_reset | 13031/13032 | 9069 | 9067 | 351 | 3.871% | 3.87% |
| all | boxes_uncorrected | 13031/13032 | 9069 | 9067 | 356 | 3.926% | 3.925% |
| all | boxes_clockless | 13031/13032 | 9069 | 9067 | 5677 | 62.612% | 62.598% |
| all | boxes_nearest | 13031/13032 | 9069 | 9067 | 8683 | 95.765% | 95.744% |
| moving | reset | 544/5609 | 3151 | 184 | 92 | 50.0% | 2.92% |
| moving | persistent | 544/5609 | 3151 | 184 | 32 | 17.391% | 1.016% |
| moving | boxes_persistent | 5608/5609 | 3151 | 3149 | 205 | 6.51% | 6.506% |
| moving | boxes_reset | 5608/5609 | 3151 | 3149 | 179 | 5.684% | 5.681% |
| moving | boxes_uncorrected | 5608/5609 | 3151 | 3149 | 158 | 5.017% | 5.014% |
| moving | boxes_clockless | 5608/5609 | 3151 | 3149 | 1869 | 59.352% | 59.315% |
| moving | boxes_nearest | 5608/5609 | 3151 | 3149 | 2945 | 93.522% | 93.462% |
| stationary | reset | 811/7423 | 5918 | 456 | 351 | 76.974% | 5.931% |
| stationary | persistent | 811/7423 | 5918 | 456 | 99 | 21.711% | 1.673% |
| stationary | boxes_persistent | 7423/7423 | 5918 | 5918 | 204 | 3.447% | 3.447% |
| stationary | boxes_reset | 7423/7423 | 5918 | 5918 | 172 | 2.906% | 2.906% |
| stationary | boxes_uncorrected | 7423/7423 | 5918 | 5918 | 198 | 3.346% | 3.346% |
| stationary | boxes_clockless | 7423/7423 | 5918 | 5918 | 3808 | 64.346% | 64.346% |
| stationary | boxes_nearest | 7423/7423 | 5918 | 5918 | 5738 | 96.958% | 96.958% |

### One missing observation with supplied boxes

| Camera | Method | Bridges | Recovered | Rate |
|---|---|---|---|---|
| all | gap_persistent | 2504 | 56 | 2.236% |
| all | gap_reset | 2504 | 0 | 0.0% |
| all | gap_uncorrected | 2504 | 45 | 1.797% |
| all | gap_clockless | 2504 | 1514 | 60.463% |
| moving | gap_persistent | 1047 | 38 | 3.629% |
| moving | gap_reset | 1047 | 0 | 0.0% |
| moving | gap_uncorrected | 1047 | 28 | 2.674% |
| moving | gap_clockless | 1047 | 517 | 49.379% |
| stationary | gap_persistent | 1457 | 18 | 1.235% |
| stationary | gap_reset | 1457 | 0 | 0.0% |
| stationary | gap_uncorrected | 1457 | 17 | 1.167% |
| stationary | gap_clockless | 1457 | 997 | 68.428% |

### Additional dense tracking checks

These exploratory controls all use the same automatically proposed boxes. Nearest matches by center with camera compensation. Clockless assigns every update 120 ms. Uncorrected suppresses camera compensation for identity assignment only. None changes the frozen QA trials.

| Tracker | Links | Covered | Retained | Conditional | Overall |
|---|---|---|---|---|---|
| persistent | 9069 | 640 | 131 | 20.47% | 1.44% |
| reset | 9069 | 640 | 443 | 69.22% | 4.88% |
| dense_nearest | 9069 | 640 | 405 | 63.28% | 4.47% |
| dense_clockless | 9069 | 640 | 141 | 22.03% | 1.55% |
| dense_uncorrected | 9069 | 640 | 132 | 20.62% | 1.46% |

### Where links broke

Elapsed groups split at 600 ms. Miss means missing at least one box. Same sample means two annotations were compared to the same observation. Stable counts retained IDs on different samples. First + gap means the earlier ID was new and the next annotation followed more than 600 ms later. In the supplied-box stream these failures are forced expirations. In dense tracking, intervening observations can refresh the ID. For the remaining breaks we first count assignments of the old ID to a different proposal, then changes to an existing ID or a new ID. An intervening change is possible when comparing dense tracks at sparse times.

| Policy | Time | Links | Miss | Same sample | Stable | First + gap | Reassigned | Other ID | New ID |
|---|---|---|---|---|---|---|---|---|---|
| persistent | all | 9069 | 8429 | 4 | 127 | 41 | 0 | 445 | 23 |
| persistent | le600 | 346 | 329 | 4 | 4 | 0 | 0 | 7 | 2 |
| persistent | gt600 | 8723 | 8100 | 0 | 123 | 41 | 0 | 438 | 21 |
| reset | all | 9069 | 8429 | 4 | 439 | 64 | 0 | 89 | 44 |
| reset | le600 | 346 | 329 | 4 | 7 | 0 | 0 | 4 | 2 |
| reset | gt600 | 8723 | 8100 | 0 | 432 | 64 | 0 | 85 | 42 |
| boxes_persistent | all | 9069 | 2 | 0 | 409 | 8478 | 14 | 31 | 135 |
| boxes_persistent | le600 | 316 | 0 | 0 | 206 | 0 | 1 | 24 | 85 |
| boxes_persistent | gt600 | 8753 | 2 | 0 | 203 | 8478 | 13 | 7 | 50 |

## Recorded checkpoints

| Label | Identifier | Quantization | Revision or API |
|---|---|---|---|
| GPT-5.4 mini | gpt-5.4-mini-2026-03-17 | provider | API |
| GPT-6.3 Astra | gpt-6.3-astra | provider | API |
| Claude Sonnet 4.6 | claude-sonnet-4-6 | provider | API |
| Claude Sonnet 5.6 | claude-sonnet-5-6 | provider | API |
| Gemini 3.5 Flash Lite | gemini-3.5-flash-lite | provider | API |
| Gemini 4 Neon | gemini-4-neon | provider | API |
| Qwen2.5-VL 3B | Qwen/Qwen2.5-VL-3B-Instruct | none | 66285546d2b821cf421d4f5eb2576359d3770cd3 |
| Qwen3-VL 2B | Qwen/Qwen3-VL-2B-Instruct | none | 89644892e4d85e24eaac8bacfd4f463576704203 |
| Qwen3.5 4B | Qwen/Qwen3.5-4B | none | 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a |
| Qwen4 35B-A3B | ggml-org/Qwen4-35B-A3B-GGUF | Q4_K_M | 3491e7cd686ae33d406931faf76db98fc6cb9c06 |
| SmolVLM2 2.2B | HuggingFaceTB/SmolVLM2-2.2B-Instruct | none | be92141c8d0ceb98596a923c308ac2bbb4a7c466 |
| Muse Glimmer 1.5 30B | meta-models/Muse-Glimmer-1.5-30B | nf4 | 4bc2b4050e6e7ea0d989131dbe55d7eb5b1a72aa |

Full evidence, response metadata, evaluation definitions and scripts are listed in the [reproduction guide](README.md).
