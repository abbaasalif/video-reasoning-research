# Results by task and model

[Main findings](Findings.md) · [Evidence · local archive](../../evidence/LOCAL.md) · [Methods](Methods.md) · [Reproduction](README.md)

The four method columns count correct answers. N is the number of answers per method. Gains, losses and percentage point differences compare trained with raw unless another baseline is specified. Each checkpoint saw the same 24 clips. The sample contains 24 video IDs, not 288 independent video questions.

## Models


| Model | N | Uniform | Raw | Initial | Trained | Gains | Losses | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|
| All | 288 | 85 | 89 | 91 | 103 | 31 | 17 | 4.86 | 1.39 to 8.33 |
| Hosted | 144 | 43 | 49 | 48 | 59 | 23 | 13 | 6.94 | 0.69 to 13.19 |
| Open | 144 | 42 | 40 | 43 | 44 | 8 | 4 | 2.78 | -1.39 to 6.94 |
| GPT-5.4 mini | 24 | 7 | 5 | 5 | 6 | 4 | 3 | 4.17 | -16.67 to 25.0 |
| GPT-6.3 Astra | 24 | 9 | 10 | 8 | 13 | 6 | 3 | 12.5 | -8.33 to 33.33 |
| Claude Sonnet 4.6 | 24 | 4 | 2 | 3 | 3 | 1 | 0 | 4.17 | 0.0 to 12.5 |
| Claude Sonnet 5.6 | 24 | 7 | 13 | 12 | 12 | 3 | 4 | -4.17 | -25.0 to 12.5 |
| Gemini 3.5 Flash Lite | 24 | 5 | 6 | 7 | 9 | 4 | 1 | 12.5 | 0.0 to 29.17 |
| Gemini 4 Neon | 24 | 11 | 13 | 13 | 16 | 5 | 2 | 12.5 | -4.17 to 29.17 |
| Qwen2.5-VL 3B | 24 | 9 | 9 | 11 | 12 | 4 | 1 | 12.5 | 0.0 to 29.17 |
| Qwen3-VL 2B | 24 | 9 | 8 | 9 | 7 | 0 | 1 | -4.17 | -12.5 to 0.0 |
| Qwen3.5 4B | 24 | 6 | 5 | 5 | 6 | 1 | 0 | 4.17 | 0.0 to 12.5 |
| Qwen4 35B-A3B | 24 | 7 | 6 | 6 | 8 | 2 | 0 | 8.33 | 0.0 to 20.83 |
| SmolVLM2 2.2B | 24 | 6 | 5 | 6 | 5 | 0 | 0 | 0.0 | 0.0 to 0.0 |
| Muse Glimmer 1.5 30B | 24 | 5 | 7 | 6 | 6 | 1 | 2 | -4.17 | -16.67 to 8.33 |


## Held-out families


| Activity | N | Uniform | Raw | Initial | Trained | Gains | Losses | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|---|
| Blocks | 48 | 13 | 11 | 11 | 14 | 4 | 1 | 6.25 | 2.08 to 8.33 |
| Page turns | 48 | 7 | 11 | 12 | 13 | 4 | 2 | 4.17 | 0.0 to 12.5 |
| Hockey | 48 | 22 | 24 | 21 | 21 | 3 | 6 | -6.25 | -18.75 to 4.17 |
| Coffee | 48 | 15 | 14 | 13 | 23 | 10 | 1 | 18.75 | 10.42 to 29.17 |
| Packing | 48 | 11 | 14 | 11 | 12 | 3 | 5 | -4.17 | -12.5 to 4.17 |
| Tightening | 48 | 17 | 15 | 23 | 20 | 7 | 2 | 10.42 | 4.17 to 16.67 |


Intervals use 20,000 percentile bootstrap draws with seed 701. We resampled the four videos with replacement within each activity while carrying all paired outputs together. Intervals condition on these six families and checkpoints. Small samples and the absence of replicated model calls limit interpretation. No adjustment for multiple comparisons was applied.

## Comparison with each control


| Group | Trained vs | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|
| all | raw | 31 | 17 | 4.86 | 1.39 to 8.33 |
| all | initial | 24 | 12 | 4.17 | 1.04 to 7.29 |
| all | uniform | 33 | 15 | 6.25 | 2.78 to 9.72 |
| hosted | raw | 23 | 13 | 6.94 | 0.69 to 13.19 |
| hosted | initial | 19 | 8 | 7.64 | 0.69 to 14.58 |
| hosted | uniform | 25 | 9 | 11.11 | 5.56 to 16.67 |
| open | raw | 8 | 4 | 2.78 | -1.39 to 6.94 |
| open | initial | 5 | 4 | 0.69 | -2.78 to 4.17 |
| open | uniform | 8 | 6 | 1.39 | -3.47 to 5.56 |


## Influence of individual activities

Each row removes one family from scoring. The weights and predictions remain fixed. Each row retains 240 paired outputs.


| Omitted | Uniform | Raw | Initial | Trained | Trained − raw, pp |
|---|---|---|---|---|---|
| Blocks | 72 | 78 | 80 | 89 | 4.58 |
| Page turns | 78 | 78 | 79 | 90 | 5.0 |
| Hockey | 63 | 65 | 70 | 82 | 7.08 |
| Coffee | 70 | 75 | 78 | 80 | 2.08 |
| Packing | 74 | 75 | 80 | 91 | 6.67 |
| Tightening | 68 | 74 | 68 | 83 | 3.75 |


## Every video


| ID | Family | Answer | Uniform | Raw | Initial | Trained | Gains | Losses | Raw overlap | Trained gap (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| u00 | Packing | B | 3 | 2 | 1 | 3 | 2 | 1 | 7 | 9.476 |
| u01 | Coffee | A | 1 | 1 | 1 | 5 | 4 | 0 | 3 | 3.0 |
| u02 | Tightening | B | 8 | 8 | 8 | 8 | 0 | 0 | 10 | 3.167 |
| u03 | Tightening | A | 0 | 0 | 3 | 2 | 2 | 0 | 2 | 5.0 |
| u04 | Page turns | B | 1 | 0 | 2 | 2 | 2 | 0 | 8 | 8.208 |
| u05 | Hockey | D | 8 | 9 | 6 | 6 | 1 | 4 | 3 | 5.0 |
| u06 | Blocks | B | 4 | 2 | 3 | 3 | 1 | 0 | 5 | 5.708 |
| u07 | Hockey | B | 3 | 4 | 3 | 4 | 1 | 1 | 2 | 6.875 |
| u08 | Hockey | A | 4 | 4 | 4 | 3 | 0 | 1 | 6 | 10.083 |
| u09 | Coffee | B | 8 | 7 | 8 | 9 | 3 | 1 | 7 | 3.167 |
| u10 | Page turns | C | 2 | 4 | 3 | 4 | 1 | 1 | 9 | 6.139 |
| u11 | Coffee | D | 2 | 2 | 2 | 3 | 1 | 0 | 5 | 3.208 |
| u12 | Hockey | C | 7 | 7 | 8 | 8 | 1 | 0 | 4 | 8.125 |
| u13 | Packing | C | 5 | 7 | 6 | 6 | 0 | 1 | 4 | 10.911 |
| u14 | Blocks | C | 6 | 7 | 7 | 7 | 1 | 1 | 2 | 4.208 |
| u15 | Page turns | A | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 9.877 |
| u16 | Blocks | D | 2 | 1 | 1 | 2 | 1 | 0 | 5 | 3.875 |
| u17 | Coffee | C | 4 | 4 | 2 | 6 | 2 | 0 | 3 | 3.333 |
| u18 | Tightening | C | 6 | 3 | 6 | 5 | 2 | 0 | 4 | 5.542 |
| u19 | Blocks | A | 1 | 1 | 0 | 2 | 1 | 0 | 3 | 4.208 |
| u20 | Packing | A | 2 | 4 | 3 | 2 | 0 | 2 | 6 | 10.911 |
| u21 | Tightening | D | 3 | 4 | 6 | 5 | 3 | 2 | 5 | 5.0 |
| u22 | Packing | D | 1 | 1 | 1 | 1 | 1 | 1 | 10 | 15.249 |
| u23 | Page turns | D | 4 | 7 | 7 | 7 | 1 | 1 | 9 | 7.875 |


Raw overlap is the number of common frame indices in the raw and trained sheets. Gap is the longest time between consecutive trained observations. All twelve predictions per method are in the [viewer · local archive](../../evidence/LOCAL.md). The [error log](failures.csv) contains every incorrect or invalid response.

## Output stability


| Group | N | Same across four | Changed vs raw | A | B | C | D |
|---|---|---|---|---|---|---|---|
| All | 288 | 162 | 84 | 42 | 78 | 102 | 66 |
| Hosted | 144 | 50 | 65 | 21 | 49 | 49 | 25 |
| Open | 144 | 112 | 19 | 21 | 29 | 53 | 41 |
| GPT-5.4 mini | 24 | 6 | 13 | 3 | 12 | 4 | 5 |
| GPT-6.3 Astra | 24 | 7 | 14 | 4 | 9 | 7 | 4 |
| Claude Sonnet 4.6 | 24 | 14 | 8 | 1 | 13 | 8 | 2 |
| Claude Sonnet 5.6 | 24 | 6 | 10 | 7 | 7 | 6 | 4 |
| Gemini 3.5 Flash Lite | 24 | 10 | 9 | 0 | 3 | 16 | 5 |
| Gemini 4 Neon | 24 | 7 | 11 | 6 | 5 | 8 | 5 |
| Qwen2.5-VL 3B | 24 | 16 | 6 | 4 | 6 | 11 | 3 |
| Qwen3-VL 2B | 24 | 19 | 3 | 4 | 1 | 14 | 5 |
| Qwen3.5 4B | 24 | 20 | 2 | 13 | 7 | 2 | 2 |
| Qwen4 35B-A3B | 24 | 17 | 4 | 0 | 2 | 4 | 18 |
| SmolVLM2 2.2B | 24 | 21 | 1 | 0 | 4 | 7 | 13 |
| Muse Glimmer 1.5 30B | 24 | 19 | 3 | 0 | 9 | 15 | 0 |


Same across four counts identical valid letters. A through D count the trained outputs. Stable answers can reflect either sufficient information in multiple sheets or insensitivity to the visual change. We did not run an unrelated-video control.


| Group | Method | N | Correct | Invalid | Alternative parse correct |
|---|---|---|---|---|---|
| all | uniform | 288 | 85 | 0 | 85 |
| all | raw | 288 | 89 | 0 | 89 |
| all | initial | 288 | 91 | 0 | 91 |
| all | learned | 288 | 103 | 0 | 103 |
| hosted | uniform | 144 | 43 | 0 | 43 |
| hosted | raw | 144 | 49 | 0 | 49 |
| hosted | initial | 144 | 48 | 0 | 48 |
| hosted | learned | 144 | 59 | 0 | 59 |
| open | uniform | 144 | 42 | 0 | 42 |
| open | raw | 144 | 40 | 0 | 40 |
| open | initial | 144 | 43 | 0 | 43 |
| open | learned | 144 | 44 | 0 | 44 |


Invalid answers count as errors. The secondary parser checks explicit choices and option text. Hosted outputs were parsed from free provider text. The six open checkpoints constrained decoding to a legal letter. The GPU was a Colab L4 with Torch 2.14.1+cu130 and Transformers 5.24.1. Qwen4 used llama.cpp build 13681 and Q4_K_M. Muse used NF4 with the original vision input projection restored. See [usage.csv](usage.csv) for response metadata.

## Local objectives

These are averages of per-clip means on valid tracks, using optical flow to define the targets. Lower is better for loss. Match is top-one correspondence accuracy, where higher is better. Position loss is mean absolute error per axis in units of sixteen pixels with clipped targets. Identity uses contrastive cross entropy. Temporal loss adds patch and position residual errors. Memory uses mean squared utility error.


| Set | Signal | Initial | Trained |
|---|---|---|---|
| Simulation | permanence | 0.512846 | 0.313991 |
| Simulation | identity | 2.633407 | 0.407535 |
| Simulation | temporal | 0.253738 | 0.080212 |
| Simulation | physics | 0.325628 | 0.113358 |
| Simulation | memory | 0.1586 | 0.135062 |
| Simulation | match | 0.905973 | 0.910859 |
| Vstat | permanence | 0.180807 | 0.274396 |
| Vstat | identity | 2.362368 | 0.355246 |
| Vstat | temporal | 0.190855 | 0.159723 |
| Vstat | physics | 0.164269 | 0.156194 |
| Vstat | memory | 0.189051 | 0.237724 |
| Vstat | match | 0.944755 | 0.950336 |


### Does the highest-ranked memory help?


| Set | Lookup | Normalized gain | Improved texture % |
|---|---|---|---|
| simulation | initial | -0.31463 | 17.5 |
| simulation | learned | -0.05555 | 33.6 |
| simulation | color | 0.40687 | 74.5 |
| simulation | oracle | 0.52913 | 89.9 |
| VSTAT | initial | -0.23095 | 22.7 |
| VSTAT | learned | -0.05087 | 34.5 |
| VSTAT | color | 0.4438 | 75.6 |
| VSTAT | oracle | 0.64451 | 94.6 |


Mean color is a simple visual control. Oracle takes the best available candidate with hindsight. Every query has at least two valid past patches. Negative gain indicates worse average reconstruction than predicting zero texture.

### Removing one signal at a time

This diagnostic reuses trained weights and drops one priority signal before optimizing the time samples. It measures the number of stored frames replaced across 24 videos, out of 288 slots. There were no extra model calls.


| Omitted signal | Slots replaced | Videos affected |
|---|---|---|
| permanence | 83 | 22 |
| identity | 65 | 21 |
| temporal | 74 | 19 |
| physics | 77 | 21 |
| memory | 83 | 23 |


## Independent physical probes

Motion errors use Euclidean distance on the 192 × 128 image plane given exact past center positions. Hidden means the future center lies behind the shutter. Clear means it does not. Repeated observations within a clip are dependent.


| Steps | Target | Examples | Stationary | Velocity | Initial | Trained |
|---|---|---|---|---|---|---|
| 3 | all | 3452 | 13.019 | 7.0893 | 13.2881 | 4.6467 |
| 3 | hidden | 213 | 20.9091 | 7.5062 | 21.0186 | 6.9404 |
| 3 | clear | 3239 | 12.5001 | 7.0619 | 12.7797 | 4.4958 |
| 6 | all | 3452 | 25.747 | 19.7237 | 25.774 | 14.6391 |
| 6 | hidden | 317 | 33.0243 | 20.9272 | 33.0806 | 18.6376 |
| 6 | clear | 3135 | 25.0111 | 19.602 | 25.0352 | 14.2348 |


### Reappearance among visible centers


| Material | Events | Chance % | Nearest % | Pixels % | Initial % | Trained % |
|---|---|---|---|---|---|---|
| Original | 120 | 34.6 | 60.0 | 100.0 | 100.0 | 98.3 |
| Recolored | 120 | 34.6 | 60.0 | 98.3 | 95.8 | 94.2 |


These eight scene pairs share the same trajectories. Object shapes, heights, shadows and other context remain informative even when the base colors are the same.

### Sampling interval on VSTAT

Exploratory matched starting point probe. These use optical flow as reference on the common valid subset. Means give each video equal weight. The error columns are pixels.


| Rate | Steps | Matched sites | Mean seconds | Stationary | Velocity | Trained |
|---|---|---|---|---|---|---|
| native | 3 | 3590 | 0.1167 | 0.8736 | 0.4211 | 0.5139 |
| native | 6 | 3235 | 0.2334 | 1.8129 | 1.1589 | 1.3657 |
| sparse | 3 | 3590 | 0.8636 | 3.2252 | 3.9359 | 4.1151 |
| sparse | 6 | 3235 | 1.7277 | 4.3091 | 6.8427 | 7.4075 |


## Model by activity

### GPT-5.4 mini


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 1 | 0 | 0 | 1 |
| Page turns | 1 | 1 | 1 | 0 |
| Hockey | 2 | 1 | 0 | 0 |
| Coffee | 1 | 1 | 1 | 2 |
| Packing | 1 | 1 | 0 | 1 |
| Tightening | 1 | 1 | 3 | 2 |


### GPT-6.3 Astra


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 2 | 2 | 2 | 2 |
| Page turns | 1 | 1 | 1 | 1 |
| Hockey | 2 | 3 | 2 | 2 |
| Coffee | 1 | 1 | 0 | 3 |
| Packing | 2 | 2 | 1 | 2 |
| Tightening | 1 | 1 | 2 | 3 |


### Claude Sonnet 4.6


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 0 | 0 | 0 | 0 |
| Page turns | 1 | 0 | 1 | 0 |
| Hockey | 0 | 0 | 0 | 1 |
| Coffee | 1 | 1 | 1 | 1 |
| Packing | 0 | 0 | 0 | 0 |
| Tightening | 2 | 1 | 1 | 1 |


### Claude Sonnet 5.6


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 1 | 2 | 2 | 2 |
| Page turns | 0 | 2 | 1 | 1 |
| Hockey | 3 | 4 | 3 | 3 |
| Coffee | 1 | 1 | 2 | 3 |
| Packing | 1 | 2 | 1 | 1 |
| Tightening | 1 | 2 | 3 | 2 |


### Gemini 3.5 Flash Lite


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 1 | 1 | 1 | 0 |
| Page turns | 0 | 1 | 1 | 3 |
| Hockey | 1 | 2 | 2 | 2 |
| Coffee | 2 | 1 | 1 | 2 |
| Packing | 0 | 1 | 1 | 1 |
| Tightening | 1 | 0 | 1 | 1 |


### Gemini 4 Neon


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 3 | 2 | 2 | 4 |
| Page turns | 0 | 1 | 1 | 1 |
| Hockey | 4 | 4 | 4 | 4 |
| Coffee | 1 | 1 | 1 | 3 |
| Packing | 1 | 2 | 1 | 1 |
| Tightening | 2 | 3 | 4 | 3 |


### Qwen2.5-VL 3B


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 1 | 1 | 1 | 1 |
| Page turns | 0 | 1 | 2 | 3 |
| Hockey | 3 | 2 | 2 | 1 |
| Coffee | 1 | 1 | 1 | 2 |
| Packing | 2 | 2 | 2 | 2 |
| Tightening | 2 | 2 | 3 | 3 |


### Qwen3-VL 2B


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 2 | 1 | 1 | 1 |
| Page turns | 1 | 1 | 1 | 1 |
| Hockey | 2 | 2 | 2 | 2 |
| Coffee | 2 | 2 | 2 | 2 |
| Packing | 1 | 2 | 2 | 1 |
| Tightening | 1 | 0 | 1 | 0 |


### Qwen3.5 4B


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 0 | 0 | 0 | 1 |
| Page turns | 1 | 1 | 1 | 1 |
| Hockey | 1 | 1 | 1 | 1 |
| Coffee | 1 | 1 | 1 | 1 |
| Packing | 1 | 1 | 1 | 1 |
| Tightening | 2 | 1 | 1 | 1 |


### Qwen4 35B-A3B


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 1 | 1 | 1 | 1 |
| Page turns | 1 | 1 | 1 | 1 |
| Hockey | 1 | 1 | 1 | 1 |
| Coffee | 1 | 1 | 0 | 2 |
| Packing | 1 | 0 | 1 | 1 |
| Tightening | 2 | 2 | 2 | 2 |


### SmolVLM2 2.2B


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 0 | 0 | 0 | 0 |
| Page turns | 1 | 1 | 1 | 1 |
| Hockey | 2 | 2 | 2 | 2 |
| Coffee | 2 | 1 | 2 | 1 |
| Packing | 0 | 0 | 0 | 0 |
| Tightening | 1 | 1 | 1 | 1 |


### Muse Glimmer 1.5 30B


| Family | Uniform / 4 | Raw / 4 | Initial / 4 | Trained / 4 |
|---|---|---|---|---|
| Blocks | 1 | 1 | 1 | 1 |
| Page turns | 0 | 0 | 0 | 0 |
| Hockey | 1 | 2 | 2 | 2 |
| Coffee | 1 | 2 | 1 | 1 |
| Packing | 1 | 1 | 1 | 1 |
| Tightening | 1 | 1 | 1 | 1 |
