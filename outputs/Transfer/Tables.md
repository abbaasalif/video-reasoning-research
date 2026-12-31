# Cross-scenario transfer results

[Main findings](Findings.md) · [Open viewer · local archive](../../evidence/LOCAL.md) · [Reproduction](README.md)

Each condition shows the number correct. Gains, losses, changes in percentage points and intervals compare learned with raw. Each model answers the same 24 videos. They are the sampling units. The two model groups differ in decoding and should be interpreted separately.

## Models


| Model | N | Uniform | Raw | Learned | Gains | Losses | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|
| All | 288 | 124 | 142 | 128 | 18 | 32 | -4.86 | -8.68 to -0.69 |
| Hosted | 144 | 69 | 87 | 74 | 15 | 28 | -9.03 | -17.36 to -0.69 |
| Open | 144 | 55 | 55 | 54 | 3 | 4 | -0.69 | -3.47 to 2.78 |
| GPT-5.4 mini | 24 | 7 | 12 | 11 | 4 | 5 | -4.17 | -29.17 to 20.83 |
| GPT-6.3 Astra | 24 | 14 | 15 | 13 | 2 | 4 | -8.33 | -29.17 to 8.33 |
| Claude Sonnet 4.6 | 24 | 7 | 9 | 9 | 4 | 4 | 0.0 | -20.83 to 20.83 |
| Claude Sonnet 5.6 | 24 | 14 | 16 | 15 | 3 | 4 | -4.17 | -20.83 to 12.5 |
| Gemini 3.5 Flash Lite | 24 | 11 | 14 | 13 | 2 | 3 | -4.17 | -20.83 to 12.5 |
| Gemini 4 Neon | 24 | 16 | 21 | 13 | 0 | 8 | -33.33 | -45.83 to -20.83 |
| Qwen2.5-VL 3B | 24 | 13 | 13 | 13 | 0 | 0 | 0.0 | 0.0 to 0.0 |
| Qwen3-VL 2B | 24 | 8 | 7 | 8 | 1 | 0 | 4.17 | 0.0 to 12.5 |
| Qwen3.5 4B | 24 | 7 | 7 | 6 | 0 | 1 | -4.17 | -12.5 to 0.0 |
| Qwen4 35B-A3B | 24 | 8 | 10 | 10 | 1 | 1 | 0.0 | -8.33 to 8.33 |
| SmolVLM2 2.2B | 24 | 7 | 6 | 6 | 1 | 1 | 0.0 | -12.5 to 12.5 |
| Muse Glimmer 1.5 30B | 24 | 12 | 12 | 11 | 0 | 1 | -4.17 | -12.5 to 0.0 |



## Activities


| Activity | N | Uniform | Raw | Learned | Gains | Losses | Δ pp | 95% interval |
|---|---|---|---|---|---|---|---|---|
| Cup stacking | 48 | 10 | 15 | 7 | 1 | 9 | -16.67 | -25.0 to -8.33 |
| Funnel ball | 48 | 8 | 16 | 16 | 6 | 6 | 0.0 | -8.33 to 10.42 |
| Keyboard | 48 | 21 | 25 | 25 | 2 | 2 | 0.0 | -6.25 to 6.25 |
| Morse | 48 | 33 | 32 | 32 | 2 | 2 | 0.0 | -12.5 to 12.5 |
| Numberpad | 48 | 20 | 23 | 20 | 6 | 9 | -6.25 | -18.75 to 4.17 |
| Shuffle puzzle | 48 | 32 | 31 | 28 | 1 | 4 | -6.25 | -14.58 to 4.17 |



We used 20,000 bootstrap samples with seed 701, resampling four videos with replacement within each family and carrying the entire set of paired model outputs together. These percentile intervals are conditional on the chosen videos, families and models. Four videos per family give very unstable intervals. No correction for multiple exploratory comparisons was made.

## Sensitivity to the baseline and parser


| Group | Learned vs | Gained | Lost | Δ pp | 95% interval |
|---|---|---|---|---|---|
| all | raw | 18 | 32 | -4.86 | -8.68 to -0.69 |
| all | uniform | 21 | 17 | 1.39 | -2.43 to 5.21 |
| hosted | raw | 15 | 28 | -9.03 | -17.36 to -0.69 |
| hosted | uniform | 19 | 14 | 3.47 | -5.56 to 11.81 |
| open | raw | 3 | 4 | -0.69 | -3.47 to 2.78 |
| open | uniform | 2 | 3 | -0.69 | -2.78 to 2.08 |




| Group | Method | N | Correct | Invalid | Alternative parse correct |
|---|---|---|---|---|---|
| all | uniform | 288 | 124 | 7 | 128 |
| all | raw | 288 | 142 | 7 | 146 |
| all | learned | 288 | 128 | 8 | 133 |
| hosted | uniform | 144 | 69 | 7 | 73 |
| hosted | raw | 144 | 87 | 7 | 91 |
| hosted | learned | 144 | 74 | 8 | 79 |
| open | uniform | 144 | 55 | 0 | 55 |
| open | raw | 144 | 55 | 0 | 55 |
| open | learned | 144 | 54 | 0 | 54 |



A missing or unparseable answer counts as wrong. The alternative parser also checks for an explicit option or its exact text. Hosted outputs were parsed from provider text. Open checkpoints constrained generation to a legal letter. The GPU was a Colab L4 with Torch 2.14.1+cu130 and Transformers 5.24.1. Qwen4 used llama.cpp build 13681 with Q4_K_M weights. Muse Glimmer used 4-bit NF4 with its vision input projection restored in floating point. Checkpoint identifiers and usage are in [usage.csv](usage.csv).

## Influence of individual families

These retrospective omissions change only the scoring population. Nothing is retrained or retuned. The remaining five families have 240 paired model answers.


| Omitted | Uniform | Raw | Learned | Learned − raw, pp |
|---|---|---|---|---|
| Cup stacking | 114 | 127 | 121 | -2.5 |
| Funnel ball | 116 | 126 | 112 | -5.83 |
| Keyboard | 103 | 117 | 103 | -5.83 |
| Morse | 91 | 110 | 96 | -5.83 |
| Numberpad | 104 | 119 | 108 | -4.58 |
| Shuffle puzzle | 92 | 111 | 100 | -4.58 |



## What was learned

Each of 24 unlabeled simulated videos contributes 512 randomly drawn pairs of different frames. At 36 × 24 pixels we summarize absolute color change, pooled local change, channel maxima and horizontal change gradients. Four statistics per map give 16 inputs. A small network with hidden widths 32 and 16 and ReLU activations predicts log-transformed detail loss. It has 1,089 parameters. We minimize mean squared error for 24 epochs with AdamW. The self-supervised target comes from the same video at 192 × 128. No generator labels, trajectories, questions or task-specific rules enter the learner.

The target is a blend of 65% absolute channel-averaged difference and 35% difference in blurred Laplacian edge magnitude. For each pair we compute 16 × 16 tile means, then combine 40% of the global mean with 60% of the top three tile means. The target definition is hand chosen. It trains a visual difference estimator, with no supervision for event meaning or object identity.

The raw control uses the mean thumbnail difference. Each adaptive policy divides pair costs by its own 75th percentile with a floor of 0.01 and adds 0.25 times temporal distance in units of the ideal uniform gap. A dynamic program chooses twelve ordered observations, fixing the first and last and assigning skipped candidates to their closest timestamp. All simulated frames and up to 120 evenly spaced VSTAT candidates are eligible. Uniform uses the full timeline. The vision-language models receive one 888 × 555 sheet of twelve frames with identical question wording and no family or method labels. The sheets are built from the original video to preserve aspect ratio.

## Memory diagnostics

For every original frame, reconstruct it with the nearest stored timestamp. Pixel error is mean absolute difference on the 0–255 scale. Detail uses the training target, so it is a check of that objective. Tail is the within-clip 95th percentile of detail loss. Gap is the longest interval between stored frames in seconds. We average these quantities equally over clips.


| Set | Policy | Clips | Pixel error | Detail | Tail | Gap, s | Raw lookup % | Learned lookup % |
|---|---|---|---|---|---|---|---|---|
| simulation | uniform | 16 | 1.290 | 8.773 | 21.688 | 0.320 | 77.7 | 76.7 |
| simulation | raw | 16 | 1.202 | 8.120 | 19.001 | 0.362 | 78.3 | 76.1 |
| simulation | learned | 16 | 1.201 | 7.955 | 18.567 | 0.425 | 80.2 | 80.3 |
| VSTAT | uniform | 24 | 6.724 | 20.532 | 37.282 | 2.241 | 66.0 | 55.5 |
| VSTAT | raw | 24 | 5.356 | 18.026 | 33.106 | 3.808 | 69.7 | 62.6 |
| VSTAT | learned | 24 | 5.661 | 18.018 | 33.588 | 3.848 | 69.5 | 63.7 |
| cascade | uniform | 8 | 0.483 | 4.859 | 22.448 | 0.320 | 99.4 | 99.7 |
| cascade | raw | 8 | 0.327 | 3.651 | 16.978 | 0.385 | 97.8 | 96.6 |
| cascade | learned | 8 | 0.294 | 3.321 | 15.808 | 0.440 | 98.8 | 99.1 |
| rotor | uniform | 8 | 2.097 | 12.687 | 20.929 | 0.320 | 55.9 | 53.8 |
| rotor | raw | 8 | 2.077 | 12.589 | 21.023 | 0.340 | 58.8 | 55.6 |
| rotor | learned | 8 | 2.107 | 12.588 | 21.326 | 0.410 | 61.6 | 61.6 |
| cup_stacking | uniform | 4 | 5.817 | 31.060 | 48.725 | 4.062 | 60.0 | 33.8 |
| cup_stacking | raw | 4 | 4.771 | 27.690 | 44.613 | 7.758 | 69.4 | 48.8 |
| cup_stacking | learned | 4 | 5.026 | 27.605 | 46.135 | 7.457 | 69.4 | 50.0 |
| funnel_ball | uniform | 4 | 1.427 | 11.189 | 20.958 | 1.917 | 60.0 | 51.9 |
| funnel_ball | raw | 4 | 1.300 | 10.738 | 20.654 | 3.260 | 64.4 | 54.4 |
| funnel_ball | learned | 4 | 1.344 | 10.576 | 21.519 | 3.281 | 65.0 | 60.0 |
| keyboard | uniform | 4 | 11.156 | 30.896 | 50.153 | 1.558 | 88.1 | 81.2 |
| keyboard | raw | 4 | 10.514 | 29.812 | 47.965 | 2.350 | 93.8 | 86.9 |
| keyboard | learned | 4 | 11.432 | 30.373 | 48.665 | 2.442 | 87.5 | 84.4 |
| morse | uniform | 4 | 12.975 | 16.221 | 42.052 | 2.044 | 31.9 | 31.9 |
| morse | raw | 4 | 8.080 | 10.491 | 32.896 | 3.520 | 34.4 | 40.6 |
| morse | learned | 4 | 8.495 | 10.444 | 32.834 | 3.846 | 37.5 | 38.8 |
| numberpad | uniform | 4 | 8.645 | 30.316 | 54.785 | 2.033 | 89.4 | 81.9 |
| numberpad | raw | 4 | 7.227 | 26.635 | 46.919 | 3.242 | 93.1 | 85.6 |
| numberpad | learned | 4 | 7.410 | 26.322 | 46.587 | 3.217 | 90.6 | 88.1 |
| shuffle_puzzle | uniform | 4 | 0.325 | 3.510 | 7.017 | 1.833 | 66.9 | 52.5 |
| shuffle_puzzle | raw | 4 | 0.246 | 2.791 | 5.585 | 2.719 | 63.1 | 59.4 |
| shuffle_puzzle | learned | 4 | 0.255 | 2.790 | 5.785 | 2.844 | 66.9 | 61.3 |



Retrieval uses 40 evenly spaced ranks from the frames excluded by every selector in the clip. Each query is an image with no timestamp. Each lookup chooses the nearest visual match from the twelve stored images. A hit is within a twelfth of the clip duration. Repeated scenes can be visually indistinguishable. Neither the lookup nor an edit was used during the QA comparison.

## Physical state at the selected timestamps

Exploratory analysis after freezing. Give each policy the exact object states at its chosen times, keeping simulator identity fixed. Measure mean center error using the nearest stored state and linear interpolation, plus rotation error from the nearest state. The tail column averages each clip’s 95th percentile interpolated center error. The probe includes all bodies, including stationary and off-camera bodies. It tests the best available information under these reconstruction rules. It does not measure visual tracking.


| Family | Policy | Nearest mm | Linear mm | Angle ° | Tail mm |
|---|---|---|---|---|---|
| cascade | uniform | 3.506 | 2.458 | 1.852 | 15.964 |
| cascade | raw | 2.0 | 0.984 | 1.039 | 6.812 |
| cascade | learned | 1.711 | 0.892 | 0.886 | 5.699 |
| rotor | uniform | 12.743 | 6.103 | 15.0 | 52.73 |
| rotor | raw | 11.94 | 4.985 | 15.087 | 42.768 |
| rotor | learned | 13.266 | 6.204 | 15.542 | 49.436 |





## Response stability and historical controls

Same across all three counts identical legal letters among cases with three valid answers. Repeat changes compare the prior uniform run with the current uniform run on byte-identical sheets, using pairs where both answers parsed. The historical columns give numbers correct from the earlier General study, in order of question only, uniform 12 and uniform 36. The trials were run at different times and provider behavior can change. Historical calls are excluded from the main comparison.


| Model | Same across all three | Repeat changes | Prior blind | Prior 12 | Prior 36 |
|---|---|---|---|---|---|
| All | 184 / 274 | 42 / 281 | 111 | 127 | 148 |
| Hosted | 59 / 130 | 42 / 137 | 62 | 72 | 87 |
| Open | 125 / 144 | 0 / 144 | 49 | 55 | 61 |
| GPT-5.4 mini | 7 / 24 | 11 / 24 | 7 | 9 | 9 |
| GPT-6.3 Astra | 10 / 24 | 9 / 24 | 15 | 14 | 17 |
| Claude Sonnet 4.6 | 6 / 11 | 0 / 17 | 10 | 7 | 13 |
| Claude Sonnet 5.6 | 13 / 23 | 6 / 24 | 6 | 14 | 15 |
| Gemini 3.5 Flash Lite | 10 / 24 | 11 / 24 | 8 | 13 | 15 |
| Gemini 4 Neon | 13 / 24 | 5 / 24 | 16 | 15 | 18 |
| Qwen2.5-VL 3B | 22 / 24 | 0 / 24 | 8 | 13 | 12 |
| Qwen3-VL 2B | 23 / 24 | 0 / 24 | 5 | 8 | 9 |
| Qwen3.5 4B | 20 / 24 | 0 / 24 | 10 | 7 | 8 |
| Qwen4 35B-A3B | 19 / 24 | 0 / 24 | 10 | 8 | 12 |
| SmolVLM2 2.2B | 21 / 24 | 0 / 24 | 6 | 7 | 8 |
| Muse Glimmer 1.5 30B | 20 / 24 | 0 / 24 | 10 | 12 | 12 |



## Per-model breakdown

### GPT-5.4 mini


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 1 | 1 | 0 |
| Funnel ball | 0 | 1 | 2 |
| Keyboard | 1 | 2 | 2 |
| Morse | 3 | 4 | 4 |
| Numberpad | 0 | 2 | 1 |
| Shuffle puzzle | 2 | 2 | 2 |



### GPT-6.3 Astra


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 1 | 1 | 0 |
| Funnel ball | 0 | 1 | 1 |
| Keyboard | 3 | 4 | 4 |
| Morse | 4 | 4 | 3 |
| Numberpad | 2 | 1 | 2 |
| Shuffle puzzle | 4 | 4 | 3 |



### Claude Sonnet 4.6


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 1 | 1 | 1 |
| Funnel ball | 0 | 1 | 2 |
| Keyboard | 0 | 1 | 0 |
| Morse | 2 | 1 | 2 |
| Numberpad | 1 | 1 | 1 |
| Shuffle puzzle | 3 | 4 | 3 |



### Claude Sonnet 5.6


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 1 | 2 | 0 |
| Funnel ball | 0 | 1 | 2 |
| Keyboard | 4 | 3 | 4 |
| Morse | 4 | 3 | 4 |
| Numberpad | 1 | 3 | 1 |
| Shuffle puzzle | 4 | 4 | 4 |



### Gemini 3.5 Flash Lite


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 1 | 1 | 0 |
| Funnel ball | 0 | 1 | 2 |
| Keyboard | 2 | 4 | 4 |
| Morse | 3 | 3 | 2 |
| Numberpad | 2 | 2 | 2 |
| Shuffle puzzle | 3 | 3 | 3 |



### Gemini 4 Neon


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 0 | 4 | 0 |
| Funnel ball | 0 | 2 | 0 |
| Keyboard | 4 | 4 | 4 |
| Morse | 4 | 4 | 4 |
| Numberpad | 4 | 4 | 2 |
| Shuffle puzzle | 4 | 3 | 3 |



### Qwen2.5-VL 3B


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 1 | 1 | 1 |
| Funnel ball | 1 | 1 | 1 |
| Keyboard | 3 | 3 | 3 |
| Morse | 3 | 3 | 3 |
| Numberpad | 3 | 3 | 3 |
| Shuffle puzzle | 2 | 2 | 2 |



### Qwen3-VL 2B


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 1 | 1 | 1 |
| Funnel ball | 1 | 1 | 1 |
| Keyboard | 0 | 0 | 0 |
| Morse | 1 | 1 | 1 |
| Numberpad | 2 | 1 | 2 |
| Shuffle puzzle | 3 | 3 | 3 |



### Qwen3.5 4B


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 0 | 0 | 0 |
| Funnel ball | 3 | 3 | 2 |
| Keyboard | 0 | 0 | 0 |
| Morse | 3 | 3 | 3 |
| Numberpad | 0 | 0 | 0 |
| Shuffle puzzle | 1 | 1 | 1 |



### Qwen4 35B-A3B


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 1 | 1 | 2 |
| Funnel ball | 0 | 1 | 0 |
| Keyboard | 1 | 1 | 1 |
| Morse | 3 | 3 | 3 |
| Numberpad | 1 | 2 | 2 |
| Shuffle puzzle | 2 | 2 | 2 |



### SmolVLM2 2.2B


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 1 | 1 | 1 |
| Funnel ball | 1 | 1 | 1 |
| Keyboard | 1 | 1 | 1 |
| Morse | 1 | 1 | 1 |
| Numberpad | 1 | 1 | 1 |
| Shuffle puzzle | 2 | 1 | 1 |



### Muse Glimmer 1.5 30B


| Family | Uniform / 4 | Raw / 4 | Learned / 4 |
|---|---|---|---|
| Cup stacking | 1 | 1 | 1 |
| Funnel ball | 2 | 2 | 2 |
| Keyboard | 2 | 2 | 2 |
| Morse | 2 | 2 | 2 |
| Numberpad | 3 | 3 | 3 |
| Shuffle puzzle | 2 | 2 | 1 |

