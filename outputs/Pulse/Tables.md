# Pulse results on 48 real recordings

[Findings](Findings.md) · [Evidence viewer · local archive](../../evidence/LOCAL.md) · [Methods](Methods.md) · [Every answer](trials.csv)

Method columns show counts of correct answers unless marked otherwise. The paired comparison is Burst minus Chronicle. Each model sees the same 48 questions under all six conditions. Intervals resample clips and are in percentage points.

| Model | Trials per arm | Uniform | Raw | Chronicle | Motion | DINO | Burst | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|
| All models | 576 | 287 | 296 | 280 | 293 | 292 | 278 | 37 | 39 | -0.3 | -3.3 to +2.6 |
| Hosted | 288 | 165 | 170 | 156 | 175 | 165 | 161 | 27 | 22 | +1.7 | -3.1 to +6.6 |
| Open weights | 288 | 122 | 126 | 124 | 118 | 127 | 117 | 10 | 17 | -2.4 | -5.9 to +1.0 |
| GPT-5.4 mini | 48 | 15 | 18 | 14 | 25 | 17 | 14 | 6 | 6 | 0.0 | -12.5 to +12.5 |
| GPT-6.3 Astra | 48 | 36 | 34 | 31 | 33 | 31 | 32 | 4 | 3 | +2.1 | -6.2 to +12.5 |
| Claude Sonnet 4.6 | 48 | 21 | 23 | 21 | 23 | 22 | 22 | 4 | 3 | +2.1 | -8.3 to +12.5 |
| Claude Sonnet 5.6 | 48 | 28 | 32 | 32 | 31 | 34 | 32 | 2 | 2 | 0.0 | -8.3 to +8.3 |
| Gemini 3.5 Flash Lite | 48 | 30 | 27 | 24 | 27 | 25 | 27 | 9 | 6 | +6.2 | -8.3 to +20.8 |
| Gemini 4 Neon | 48 | 35 | 36 | 34 | 36 | 36 | 34 | 2 | 2 | 0.0 | -8.3 to +8.3 |
| Qwen2.5-VL 3B | 48 | 13 | 15 | 13 | 13 | 15 | 10 | 1 | 4 | -6.2 | -14.6 to +2.1 |
| Qwen3-VL 2B | 48 | 23 | 20 | 22 | 20 | 20 | 17 | 2 | 7 | -10.4 | -20.8 to 0.0 |
| Qwen3.5 4B | 48 | 25 | 27 | 25 | 25 | 27 | 26 | 2 | 1 | +2.1 | -4.2 to +8.3 |
| Qwen4 35B-A3B | 48 | 23 | 27 | 26 | 22 | 25 | 25 | 3 | 4 | -2.1 | -12.5 to +8.3 |
| SmolVLM2 2.2B | 48 | 19 | 18 | 17 | 18 | 19 | 18 | 1 | 0 | +2.1 | 0.0 to +6.2 |
| Muse Glimmer 1.5 30B | 48 | 19 | 19 | 21 | 20 | 21 | 21 | 1 | 1 | 0.0 | -4.2 to +4.2 |

## Accuracy

| Policy | Overall | Hosted | Open weights |
|---|---|---|---|
| Uniform | 49.83% | 57.29% | 42.36% |
| Raw | 51.39% | 59.03% | 43.75% |
| Chronicle | 48.61% | 54.17% | 43.06% |
| Motion | 50.87% | 60.76% | 40.97% |
| DINO | 50.69% | 57.29% | 44.1% |
| Burst | 48.26% | 55.9% | 40.62% |

## What did each change contribute?

DINO versus Motion measures the contribution of the DINOv3 distances and a refitted metric. Burst versus DINO changes temporal selection. Motion versus Chronicle changes both the detector and the tracker. These effects need not transfer to other models or tasks.

| Group | Policy | Comparator | Gains | Losses | Δ pp | 95% interval |
|---|---|---|---|---|---|---|
| All models | Motion | Chronicle | 45 | 32 | +2.3 | -0.9 to +5.4 |
| All models | DINO | Motion | 34 | 35 | -0.2 | -3.1 to +3.0 |
| All models | DINO | Chronicle | 43 | 31 | +2.1 | -0.3 to +4.5 |
| All models | Burst | DINO | 31 | 45 | -2.4 | -5.2 to +0.3 |
| All models | Burst | Chronicle | 37 | 39 | -0.3 | -3.3 to +2.6 |
| All models | Burst | Uniform | 33 | 42 | -1.6 | -4.5 to +1.4 |
| All models | Burst | Raw | 32 | 50 | -3.1 | -6.1 to 0.0 |
| Hosted | Motion | Chronicle | 38 | 19 | +6.6 | +1.7 to +11.5 |
| Hosted | DINO | Motion | 20 | 30 | -3.5 | -7.6 to +0.7 |
| Hosted | DINO | Chronicle | 32 | 23 | +3.1 | -0.7 to +6.9 |
| Hosted | Burst | DINO | 24 | 28 | -1.4 | -5.6 to +3.1 |
| Hosted | Burst | Chronicle | 27 | 22 | +1.7 | -3.1 to +6.6 |
| Hosted | Burst | Uniform | 20 | 24 | -1.4 | -5.6 to +2.8 |
| Hosted | Burst | Raw | 23 | 32 | -3.1 | -7.6 to +1.4 |
| Open weights | Motion | Chronicle | 7 | 13 | -2.1 | -5.2 to +1.0 |
| Open weights | DINO | Motion | 14 | 5 | +3.1 | +0.3 to +6.2 |
| Open weights | DINO | Chronicle | 11 | 8 | +1.0 | -2.1 to +4.2 |
| Open weights | Burst | DINO | 7 | 17 | -3.5 | -6.9 to 0.0 |
| Open weights | Burst | Chronicle | 10 | 17 | -2.4 | -5.9 to +1.0 |
| Open weights | Burst | Uniform | 13 | 18 | -1.7 | -5.2 to +2.1 |
| Open weights | Burst | Raw | 9 | 18 | -3.1 | -6.6 to +0.3 |

## Matched evidence

A repeated sheet has an identical JPEG hash and prompt. A changed prediction in such a pair reflects variation across calls. Overlap counts shared source frames out of twelve.

| Policy | Comparator | Identical | Videos | Trials | Changed answers | Gained | Lost | Mean overlap |
|---|---|---|---|---|---|---|---|---|
| Motion | Chronicle | No | 48 | 576 | 108 | 45 | 32 | 4.938 |
| DINO | Motion | Yes | 2 | 24 | 5 | 1 | 4 | 12.0 |
| DINO | Motion | No | 46 | 552 | 83 | 33 | 31 | 8.239 |
| DINO | Chronicle | No | 48 | 576 | 102 | 43 | 31 | 4.875 |
| Burst | DINO | No | 48 | 576 | 105 | 31 | 45 | 3.375 |
| Burst | Chronicle | No | 48 | 576 | 109 | 37 | 39 | 3.188 |
| Burst | Uniform | No | 48 | 576 | 106 | 33 | 42 | 2.167 |
| Burst | Raw | No | 48 | 576 | 110 | 32 | 50 | 2.792 |

## Transfer by tag

### All models

| Tag | Trials per arm | Uniform | Raw | Chronicle | Motion | DINO | Burst | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Action Counting | 72 | 31 | 38 | 28 | 36 | 34 | 30 | 6 | 4 | +2.8 | -2.8 to +9.7 |
| Action Recognition | 72 | 40 | 41 | 41 | 40 | 39 | 39 | 3 | 5 | -2.8 | -5.6 to 0.0 |
| Change Detection | 72 | 45 | 46 | 45 | 45 | 46 | 43 | 2 | 4 | -2.8 | -9.7 to +4.2 |
| Collision | 72 | 26 | 24 | 24 | 27 | 26 | 24 | 6 | 6 | 0.0 | -9.7 to +9.7 |
| Event Recall | 72 | 18 | 26 | 21 | 20 | 21 | 19 | 6 | 8 | -2.8 | -15.3 to +11.1 |
| Object Permanence | 72 | 31 | 33 | 29 | 33 | 29 | 30 | 2 | 1 | +1.4 | -4.2 to +8.3 |
| Sequencing | 72 | 49 | 49 | 46 | 48 | 52 | 47 | 6 | 5 | +1.4 | -9.7 to +9.8 |
| Spatial Relations | 72 | 47 | 39 | 46 | 44 | 45 | 46 | 6 | 6 | 0.0 | -5.6 to +5.6 |

### Hosted

| Tag | Trials per arm | Uniform | Raw | Chronicle | Motion | DINO | Burst | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Action Counting | 36 | 18 | 23 | 16 | 22 | 20 | 19 | 5 | 2 | +8.3 | 0.0 to +19.4 |
| Action Recognition | 36 | 25 | 26 | 25 | 26 | 25 | 26 | 2 | 1 | +2.8 | 0.0 to +8.3 |
| Change Detection | 36 | 24 | 25 | 24 | 26 | 24 | 24 | 1 | 1 | 0.0 | -8.3 to +8.3 |
| Collision | 36 | 16 | 15 | 12 | 17 | 15 | 12 | 4 | 4 | 0.0 | -11.1 to +11.1 |
| Event Recall | 36 | 10 | 15 | 12 | 12 | 11 | 10 | 5 | 7 | -5.6 | -27.8 to +22.2 |
| Object Permanence | 36 | 21 | 22 | 19 | 24 | 18 | 20 | 2 | 1 | +2.8 | -8.3 to +16.7 |
| Sequencing | 36 | 27 | 28 | 23 | 26 | 28 | 25 | 5 | 3 | +5.6 | -11.1 to +22.2 |
| Spatial Relations | 36 | 24 | 16 | 25 | 22 | 24 | 25 | 3 | 3 | 0.0 | -11.1 to +11.1 |

### Open weights

| Tag | Trials per arm | Uniform | Raw | Chronicle | Motion | DINO | Burst | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Action Counting | 36 | 13 | 15 | 12 | 14 | 14 | 11 | 1 | 2 | -2.8 | -11.1 to +5.6 |
| Action Recognition | 36 | 15 | 15 | 16 | 14 | 14 | 13 | 1 | 4 | -8.3 | -13.9 to -2.8 |
| Change Detection | 36 | 21 | 21 | 21 | 19 | 22 | 19 | 1 | 3 | -5.6 | -19.4 to +5.6 |
| Collision | 36 | 10 | 9 | 12 | 10 | 11 | 12 | 2 | 2 | 0.0 | -13.9 to +11.1 |
| Event Recall | 36 | 8 | 11 | 9 | 8 | 10 | 9 | 1 | 1 | 0.0 | -8.3 to +8.3 |
| Object Permanence | 36 | 10 | 11 | 10 | 9 | 11 | 10 | 0 | 0 | 0.0 | 0.0 to 0.0 |
| Sequencing | 36 | 22 | 21 | 23 | 22 | 24 | 22 | 1 | 2 | -2.8 | -11.1 to +5.6 |
| Spatial Relations | 36 | 23 | 23 | 21 | 22 | 21 | 21 | 3 | 3 | 0.0 | -11.1 to +11.1 |

## Camera subgroups

| Group | Camera | Trials per arm | Uniform | Raw | Chronicle | Motion | DINO | Burst | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| All models | moving | 288 | 134 | 145 | 133 | 145 | 139 | 136 | 21 | 18 | +1.0 | -1.7 to +3.8 |
| All models | stationary | 288 | 153 | 151 | 147 | 148 | 153 | 142 | 16 | 21 | -1.7 | -5.6 to +1.7 |
| Hosted | moving | 144 | 80 | 88 | 77 | 90 | 86 | 79 | 15 | 13 | +1.4 | -3.5 to +6.2 |
| Hosted | stationary | 144 | 85 | 82 | 79 | 85 | 79 | 82 | 12 | 9 | +2.1 | -4.2 to +8.3 |
| Open weights | moving | 144 | 54 | 57 | 56 | 55 | 53 | 57 | 6 | 5 | +0.7 | -2.8 to +3.5 |
| Open weights | stationary | 144 | 68 | 69 | 68 | 63 | 74 | 60 | 4 | 12 | -5.6 | -10.4 to -0.7 |

## Errors by checkpoint

Each tag column counts Burst errors out of six. The last column counts clips missed under every policy. The [failure ledger](mistakes.csv) gives each incorrect option and the conditions which answered correctly.

| Model | Action Counting | Action Recognition | Change Detection | Collision | Event Recall | Object Permanence | Sequencing | Spatial Relations | Invalid | Always wrong |
|---|---|---|---|---|---|---|---|---|---|---|
| GPT-5.4 mini | 4 | 5 | 2 | 5 | 5 | 6 | 2 | 5 | 0 | 11 |
| GPT-6.3 Astra | 2 | 1 | 2 | 4 | 4 | 1 | 1 | 1 | 0 | 6 |
| Claude Sonnet 4.6 | 3 | 3 | 3 | 5 | 5 | 2 | 2 | 3 | 0 | 16 |
| Claude Sonnet 5.6 | 2 | 0 | 2 | 3 | 5 | 2 | 2 | 0 | 0 | 9 |
| Gemini 3.5 Flash Lite | 5 | 1 | 1 | 3 | 5 | 3 | 1 | 2 | 0 | 9 |
| Gemini 4 Neon | 1 | 0 | 2 | 4 | 2 | 2 | 3 | 0 | 0 | 6 |
| Qwen2.5-VL 3B | 6 | 5 | 4 | 6 | 5 | 6 | 3 | 3 | 1 | 29 |
| Qwen3-VL 2B | 4 | 3 | 3 | 3 | 5 | 5 | 4 | 4 | 0 | 23 |
| Qwen3.5 4B | 4 | 3 | 3 | 3 | 6 | 2 | 0 | 1 | 0 | 19 |
| Qwen4 35B-A3B | 3 | 4 | 2 | 2 | 5 | 4 | 1 | 2 | 0 | 17 |
| SmolVLM2 2.2B | 4 | 4 | 4 | 5 | 3 | 4 | 4 | 2 | 0 | 28 |
| Muse Glimmer 1.5 30B | 4 | 4 | 1 | 5 | 3 | 5 | 2 | 3 | 0 | 26 |

## Every video

Select a clip ID to replay the source and inspect the prompts, responses and bursts.

| Clip | Tag | Camera | Uniform | Raw | Chronicle | Motion | DINO | Burst | Gained | Lost | Max gap (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| [r23 · local archive](../../evidence/LOCAL.md) | event recall | moving | 2 | 3 | 3 | 2 | 2 | 1 | 0 | 2 | 7.78 |
| [r24 · local archive](../../evidence/LOCAL.md) | collision | stationary | 2 | 2 | 2 | 3 | 2 | 1 | 0 | 1 | 3.614 |
| [r12 · local archive](../../evidence/LOCAL.md) | event recall | stationary | 4 | 3 | 5 | 2 | 4 | 2 | 0 | 3 | 9.539 |
| [r32 · local archive](../../evidence/LOCAL.md) | event recall | moving | 3 | 4 | 2 | 3 | 3 | 2 | 0 | 0 | 9.69 |
| [r19 · local archive](../../evidence/LOCAL.md) | action counting | stationary | 4 | 2 | 1 | 7 | 4 | 2 | 1 | 0 | 6.049 |
| [r29 · local archive](../../evidence/LOCAL.md) | change detection | stationary | 5 | 5 | 5 | 5 | 4 | 3 | 0 | 2 | 9.787 |
| [r13 · local archive](../../evidence/LOCAL.md) | action recognition | stationary | 4 | 3 | 3 | 3 | 2 | 3 | 1 | 1 | 5.609 |
| [r46 · local archive](../../evidence/LOCAL.md) | object permanence | moving | 4 | 5 | 3 | 5 | 4 | 3 | 0 | 0 | 9.495 |
| [r14 · local archive](../../evidence/LOCAL.md) | event recall | stationary | 2 | 4 | 2 | 4 | 2 | 3 | 2 | 1 | 6.451 |
| [r30 · local archive](../../evidence/LOCAL.md) | collision | moving | 3 | 3 | 2 | 3 | 3 | 3 | 2 | 1 | 5.132 |
| [r01 · local archive](../../evidence/LOCAL.md) | sequencing | stationary | 1 | 2 | 1 | 1 | 5 | 3 | 2 | 0 | 4.966 |
| [r26 · local archive](../../evidence/LOCAL.md) | object permanence | moving | 1 | 2 | 1 | 2 | 2 | 3 | 2 | 0 | 3.532 |
| [r16 · local archive](../../evidence/LOCAL.md) | sequencing | moving | 7 | 7 | 7 | 6 | 6 | 4 | 0 | 3 | 5.3 |
| [r42 · local archive](../../evidence/LOCAL.md) | collision | stationary | 4 | 1 | 6 | 3 | 6 | 4 | 1 | 3 | 3.766 |
| [r41 · local archive](../../evidence/LOCAL.md) | action recognition | moving | 3 | 4 | 4 | 4 | 4 | 4 | 0 | 0 | 3.344 |
| [r31 · local archive](../../evidence/LOCAL.md) | collision | moving | 2 | 3 | 3 | 4 | 3 | 4 | 1 | 0 | 2.926 |
| [r43 · local archive](../../evidence/LOCAL.md) | collision | moving | 5 | 5 | 2 | 4 | 2 | 4 | 2 | 0 | 3.383 |
| [r39 · local archive](../../evidence/LOCAL.md) | event recall | stationary | 2 | 3 | 1 | 2 | 2 | 4 | 3 | 0 | 6.629 |
| [r44 · local archive](../../evidence/LOCAL.md) | action counting | stationary | 4 | 7 | 6 | 5 | 6 | 5 | 0 | 1 | 4.116 |
| [r07 · local archive](../../evidence/LOCAL.md) | action counting | moving | 4 | 6 | 5 | 6 | 4 | 5 | 1 | 1 | 6.121 |
| [r11 · local archive](../../evidence/LOCAL.md) | object permanence | stationary | 6 | 5 | 5 | 6 | 5 | 5 | 0 | 0 | 4.136 |
| [r22 · local archive](../../evidence/LOCAL.md) | action counting | stationary | 7 | 6 | 5 | 5 | 6 | 5 | 0 | 0 | 4.467 |
| [r36 · local archive](../../evidence/LOCAL.md) | action recognition | moving | 5 | 4 | 5 | 5 | 5 | 5 | 0 | 0 | 4.433 |
| [r40 · local archive](../../evidence/LOCAL.md) | change detection | moving | 5 | 6 | 5 | 6 | 5 | 5 | 0 | 0 | 6.233 |
| [r10 · local archive](../../evidence/LOCAL.md) | spatial relations | stationary | 7 | 7 | 7 | 7 | 7 | 6 | 1 | 2 | 9.12 |
| [r15 · local archive](../../evidence/LOCAL.md) | object permanence | stationary | 7 | 7 | 7 | 7 | 5 | 6 | 0 | 1 | 2.5 |
| [r04 · local archive](../../evidence/LOCAL.md) | action counting | moving | 7 | 9 | 6 | 8 | 9 | 6 | 2 | 2 | 13.388 |
| [r08 · local archive](../../evidence/LOCAL.md) | object permanence | moving | 6 | 7 | 6 | 7 | 5 | 6 | 0 | 0 | 6.082 |
| [r02 · local archive](../../evidence/LOCAL.md) | event recall | moving | 5 | 9 | 8 | 7 | 8 | 7 | 1 | 2 | 6.102 |
| [r03 · local archive](../../evidence/LOCAL.md) | change detection | moving | 7 | 7 | 8 | 8 | 9 | 7 | 0 | 1 | 6.384 |
| [r47 · local archive](../../evidence/LOCAL.md) | spatial relations | stationary | 7 | 7 | 8 | 6 | 7 | 7 | 0 | 1 | 4.265 |
| [r00 · local archive](../../evidence/LOCAL.md) | object permanence | stationary | 7 | 7 | 7 | 6 | 8 | 7 | 0 | 0 | 10.9 |
| [r06 · local archive](../../evidence/LOCAL.md) | spatial relations | stationary | 8 | 8 | 7 | 6 | 7 | 7 | 1 | 1 | 4.133 |
| [r25 · local archive](../../evidence/LOCAL.md) | action recognition | moving | 6 | 7 | 7 | 6 | 6 | 7 | 2 | 2 | 12.04 |
| [r28 · local archive](../../evidence/LOCAL.md) | spatial relations | moving | 5 | 4 | 6 | 6 | 7 | 7 | 2 | 1 | 7.862 |
| [r17 · local archive](../../evidence/LOCAL.md) | action counting | moving | 5 | 8 | 5 | 5 | 5 | 7 | 2 | 0 | 5.371 |
| [r18 · local archive](../../evidence/LOCAL.md) | collision | stationary | 10 | 10 | 9 | 10 | 10 | 8 | 0 | 1 | 3.203 |
| [r35 · local archive](../../evidence/LOCAL.md) | sequencing | moving | 9 | 9 | 8 | 8 | 9 | 8 | 0 | 0 | 6.927 |
| [r34 · local archive](../../evidence/LOCAL.md) | change detection | stationary | 8 | 8 | 7 | 6 | 7 | 8 | 1 | 0 | 6.993 |
| [r21 · local archive](../../evidence/LOCAL.md) | action recognition | stationary | 10 | 11 | 10 | 10 | 10 | 9 | 0 | 1 | 5.625 |
| [r38 · local archive](../../evidence/LOCAL.md) | change detection | moving | 10 | 9 | 10 | 10 | 10 | 9 | 0 | 1 | 6.105 |
| [r05 · local archive](../../evidence/LOCAL.md) | spatial relations | moving | 9 | 6 | 8 | 9 | 8 | 9 | 1 | 0 | 5.703 |
| [r33 · local archive](../../evidence/LOCAL.md) | spatial relations | moving | 11 | 7 | 10 | 10 | 9 | 10 | 1 | 1 | 3.866 |
| [r20 · local archive](../../evidence/LOCAL.md) | sequencing | moving | 10 | 11 | 9 | 11 | 11 | 10 | 2 | 1 | 10.583 |
| [r45 · local archive](../../evidence/LOCAL.md) | action recognition | stationary | 12 | 12 | 12 | 12 | 12 | 11 | 0 | 1 | 10.53 |
| [r27 · local archive](../../evidence/LOCAL.md) | sequencing | stationary | 11 | 11 | 11 | 11 | 11 | 11 | 0 | 0 | 5.307 |
| [r09 · local archive](../../evidence/LOCAL.md) | change detection | stationary | 10 | 11 | 10 | 10 | 11 | 11 | 1 | 0 | 9.35 |
| [r37 · local archive](../../evidence/LOCAL.md) | sequencing | stationary | 11 | 9 | 10 | 11 | 10 | 11 | 2 | 1 | 11.236 |

## Exclusion checks

| Removed tag | Trials per arm | Uniform | Raw | Chronicle | Motion | DINO | Burst | Δ pp |
|---|---|---|---|---|---|---|---|---|
| action counting | 504 | 256 | 258 | 252 | 257 | 258 | 248 | -0.8 |
| action recognition | 504 | 247 | 255 | 239 | 253 | 253 | 239 | 0.0 |
| change detection | 504 | 242 | 250 | 235 | 248 | 246 | 235 | 0.0 |
| collision | 504 | 261 | 272 | 256 | 266 | 266 | 254 | -0.4 |
| event recall | 504 | 269 | 270 | 259 | 273 | 271 | 259 | 0.0 |
| object permanence | 504 | 256 | 263 | 251 | 260 | 263 | 248 | -0.6 |
| sequencing | 504 | 238 | 247 | 234 | 245 | 240 | 231 | -0.6 |
| spatial relations | 504 | 240 | 257 | 234 | 249 | 247 | 232 | -0.4 |

## Answer stability

| Group | Cases | Same across six | Changed vs Chronicle | A | B | C |
|---|---|---|---|---|---|---|
| All models | 576 | 354 | 109 | 155 | 212 | 208 |
| Hosted | 288 | 143 | 67 | 100 | 104 | 84 |
| Open weights | 288 | 211 | 42 | 55 | 108 | 124 |
| GPT-5.4 mini | 48 | 12 | 18 | 16 | 19 | 13 |
| GPT-6.3 Astra | 48 | 28 | 8 | 18 | 20 | 10 |
| Claude Sonnet 4.6 | 48 | 28 | 11 | 13 | 17 | 18 |
| Claude Sonnet 5.6 | 48 | 25 | 6 | 22 | 16 | 10 |
| Gemini 3.5 Flash Lite | 48 | 17 | 18 | 15 | 13 | 20 |
| Gemini 4 Neon | 48 | 33 | 6 | 16 | 19 | 13 |
| Qwen2.5-VL 3B | 48 | 34 | 8 | 12 | 16 | 19 |
| Qwen3-VL 2B | 48 | 30 | 13 | 13 | 10 | 25 |
| Qwen3.5 4B | 48 | 37 | 4 | 16 | 17 | 15 |
| Qwen4 35B-A3B | 48 | 25 | 11 | 8 | 16 | 24 |
| SmolVLM2 2.2B | 48 | 42 | 3 | 0 | 20 | 28 |
| Muse Glimmer 1.5 30B | 48 | 43 | 3 | 6 | 29 | 13 |

Choice counts are for Burst. Each correct letter appears sixteen times per model. An unchanged prediction may be right or wrong.

## Action intervals

Short is under one second, medium one to under three, long at least three. Overlapping intervals can count the same frame. Actions need not be relevant to the question.

| Duration | Policy | Intervals | Missed | One frame | Two or more | Hit rate |
|---|---|---|---|---|---|---|
| all | Uniform | 325 | 111 | 158 | 56 | 65.85% |
| all | Raw | 325 | 117 | 145 | 63 | 64.0% |
| all | Chronicle | 325 | 112 | 154 | 59 | 65.54% |
| all | Motion | 325 | 127 | 136 | 62 | 60.92% |
| all | DINO | 325 | 120 | 146 | 59 | 63.08% |
| all | Burst | 325 | 166 | 90 | 69 | 48.92% |
| short | Uniform | 103 | 71 | 32 | 0 | 31.07% |
| short | Raw | 103 | 69 | 32 | 2 | 33.01% |
| short | Chronicle | 103 | 64 | 37 | 2 | 37.86% |
| short | Motion | 103 | 68 | 32 | 3 | 33.98% |
| short | DINO | 103 | 67 | 34 | 2 | 34.95% |
| short | Burst | 103 | 74 | 22 | 7 | 28.16% |
| medium | Uniform | 163 | 40 | 107 | 16 | 75.46% |
| medium | Raw | 163 | 47 | 93 | 23 | 71.17% |
| medium | Chronicle | 163 | 46 | 99 | 18 | 71.78% |
| medium | Motion | 163 | 55 | 85 | 23 | 66.26% |
| medium | DINO | 163 | 52 | 91 | 20 | 68.1% |
| medium | Burst | 163 | 81 | 49 | 33 | 50.31% |
| long | Uniform | 59 | 0 | 19 | 40 | 100.0% |
| long | Raw | 59 | 1 | 20 | 38 | 98.31% |
| long | Chronicle | 59 | 2 | 18 | 39 | 96.61% |
| long | Motion | 59 | 4 | 19 | 36 | 93.22% |
| long | DINO | 59 | 1 | 21 | 37 | 98.31% |
| long | Burst | 59 | 11 | 19 | 29 | 81.36% |

## Temporal spacing

| Policy | Mean largest gap (s) | Mean gaps under 350 ms |
|---|---|---|
| Uniform | 2.09 | 0.0 |
| Raw | 3.5 | 0.02 |
| Chronicle | 3.75 | 0.25 |
| Motion | 3.97 | 0.35 |
| DINO | 4.0 | 0.46 |
| Burst | 6.46 | 4.0 |

## Region detection and identity continuity

Previous is Chronicle. DINO and Burst share the same tracker. Covered links have matched regions at both endpoints. Retained means those matches kept an ID. Conditional and overall divide retained links by covered links and all links, respectively. Rows prefixed with boxes use shuffled reference boxes separately from QA.

| Camera | Tracker | Matches | Recall | Links | Covered | Retained | Conditional | Overall |
|---|---|---|---|---|---|---|---|---|
| all | previous | 1701/18244 | 9.324% | 12453 | 662 | 132 | 19.94% | 1.06% |
| all | motion | 5402/18244 | 29.61% | 12453 | 2752 | 2200 | 79.942% | 17.666% |
| all | dino | 5402/18244 | 29.61% | 12453 | 2752 | 2193 | 79.688% | 17.61% |
| all | boxes_previous | 18244/18244 | 100.0% | 12453 | 12453 | 566 | 4.545% | 4.545% |
| all | boxes_motion | 18244/18244 | 100.0% | 12453 | 12453 | 11553 | 92.773% | 92.773% |
| all | boxes_dino | 18244/18244 | 100.0% | 12453 | 12453 | 11587 | 93.046% | 93.046% |
| all | boxes_nearest | 18244/18244 | 100.0% | 12453 | 12453 | 11594 | 93.102% | 93.102% |
| moving | previous | 989/8111 | 12.193% | 5115 | 364 | 67 | 18.407% | 1.31% |
| moving | motion | 2681/8111 | 33.054% | 5115 | 1184 | 926 | 78.209% | 18.104% |
| moving | dino | 2681/8111 | 33.054% | 5115 | 1184 | 924 | 78.041% | 18.065% |
| moving | boxes_previous | 8111/8111 | 100.0% | 5115 | 5115 | 246 | 4.809% | 4.809% |
| moving | boxes_motion | 8111/8111 | 100.0% | 5115 | 5115 | 4641 | 90.733% | 90.733% |
| moving | boxes_dino | 8111/8111 | 100.0% | 5115 | 5115 | 4656 | 91.026% | 91.026% |
| moving | boxes_nearest | 8111/8111 | 100.0% | 5115 | 5115 | 4654 | 90.987% | 90.987% |
| stationary | previous | 712/10133 | 7.027% | 7338 | 298 | 65 | 21.812% | 0.886% |
| stationary | motion | 2721/10133 | 26.853% | 7338 | 1568 | 1274 | 81.25% | 17.362% |
| stationary | dino | 2721/10133 | 26.853% | 7338 | 1568 | 1269 | 80.931% | 17.294% |
| stationary | boxes_previous | 10133/10133 | 100.0% | 7338 | 7338 | 320 | 4.361% | 4.361% |
| stationary | boxes_motion | 10133/10133 | 100.0% | 7338 | 7338 | 6912 | 94.195% | 94.195% |
| stationary | boxes_dino | 10133/10133 | 100.0% | 7338 | 7338 | 6931 | 94.454% | 94.454% |
| stationary | boxes_nearest | 10133/10133 | 100.0% | 7338 | 7338 | 6940 | 94.576% | 94.576% |

### One missing step with supplied boxes

| Camera | Tracker | Bridges | Recovered | Rate |
|---|---|---|---|---|
| all | gap_previous | 2929 | 32 | 1.093% |
| all | gap_motion | 2929 | 2529 | 86.343% |
| all | gap_dino | 2929 | 2542 | 86.787% |
| moving | gap_previous | 1181 | 20 | 1.693% |
| moving | gap_motion | 1181 | 967 | 81.88% |
| moving | gap_dino | 1181 | 972 | 82.303% |
| stationary | gap_previous | 1748 | 12 | 0.686% |
| stationary | gap_motion | 1748 | 1562 | 89.359% |
| stationary | gap_dino | 1748 | 1570 | 89.817% |

### Where tracking still fails

Post-hoc size bins use fractions of the full frame. Small is under 1%, medium is 1% to under 10%, and large is 10% or more. Person uses the exact reference label. Other pools all remaining labels. These rows show separate groupings, so they should not be added together.

| Policy | Size or label | Boxes | Matched | Recall |
|---|---|---|---|---|
| Chronicle | small | 5056 | 264 | 5.22% |
| Chronicle | medium | 8303 | 974 | 11.73% |
| Chronicle | large | 4885 | 463 | 9.48% |
| Chronicle | person | 948 | 110 | 11.6% |
| Chronicle | other | 17296 | 1591 | 9.2% |
| Motion | small | 5056 | 230 | 4.55% |
| Motion | medium | 8303 | 2496 | 30.06% |
| Motion | large | 4885 | 2676 | 54.78% |
| Motion | person | 948 | 644 | 67.93% |
| Motion | other | 17296 | 4758 | 27.51% |
| DINO | small | 5056 | 230 | 4.55% |
| DINO | medium | 8303 | 2496 | 30.06% |
| DINO | large | 4885 | 2676 | 54.78% |
| DINO | person | 948 | 644 | 67.93% |
| DINO | other | 17296 | 4758 | 27.51% |

Apparent displacement is the center displacement between two annotations divided by the square root of the earlier box area in the index image. Low is below 0.1, moderate is from 0.1 to under 0.5, and high is 0.5 or more. It includes camera movement. This is displacement per observation, not a velocity estimate. Same sample counts reference links falling on a single indexed frame.

| Policy | Group | Links | Same sample | Covered | Retained | Conditional | Overall |
|---|---|---|---|---|---|---|---|
| Chronicle | low | 8755 | 27 | 496 | 103 | 20.77% | 1.18% |
| Chronicle | moderate | 2423 | 9 | 123 | 23 | 18.7% | 0.95% |
| Chronicle | high | 1275 | 7 | 43 | 6 | 13.95% | 0.47% |
| Chronicle | person | 643 | 2 | 17 | 1 | 5.88% | 0.16% |
| Chronicle | other | 11810 | 41 | 645 | 131 | 20.31% | 1.11% |
| Motion | low | 8755 | 46 | 2202 | 1852 | 84.11% | 21.15% |
| Motion | moderate | 2423 | 45 | 437 | 291 | 66.59% | 12.01% |
| Motion | high | 1275 | 30 | 113 | 57 | 50.44% | 4.47% |
| Motion | person | 643 | 9 | 417 | 266 | 63.79% | 41.37% |
| Motion | other | 11810 | 112 | 2335 | 1934 | 82.83% | 16.38% |
| DINO | low | 8755 | 46 | 2202 | 1847 | 83.88% | 21.1% |
| DINO | moderate | 2423 | 45 | 437 | 293 | 67.05% | 12.09% |
| DINO | high | 1275 | 30 | 113 | 53 | 46.9% | 4.16% |
| DINO | person | 643 | 9 | 417 | 268 | 64.27% | 41.68% |
| DINO | other | 11810 | 112 | 2335 | 1925 | 82.44% | 16.3% |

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
