# Testing a joint temporal module on a different dataset

## Decision and split

Our question is whether a new visual component can improve Qwen's answers on new footage, without learning from written questions. The original reader and the modified reader start from Qwen3-VL-2B-Instruct at revision 89644892e4d85e24eaac8bacfd4f463576704203. We freeze every Qwen parameter and train one module on Perception Test video alone. We keep the final checkpoint after 600 steps. No benchmark answer is used in training, model selection or visual retrieval.

The training split contains 160 recordings. Another 36 from the same dataset are reserved for a diagnostic. The test uses [TempCompass](https://github.com/llyx97/TempCompass) from the [lmms-lab mirror](https://huggingface.co/datasets/lmms-lab/TempCompass/tree/c8a67d88a3bc6fd4b2f9ae2f9e112668fbe05722). We use the 204 numeric source IDs and exclude the edited or concatenated variants from the published-question analysis. The [paper](https://arxiv.org/abs/2403.00476) describes why the benchmark includes reversed and composed versions.

Before inference we visually screened the ninth sampled frame of each source. For the main analysis we included 118 likely live-action recordings, leaving out 26 graphics or game clips and 60 ambiguous cases. This single visual judgment cannot establish provenance. The full set remains a sensitivity check. Source hashes are compared with the project inventory, including training footage. Qwen pretraining exposure cannot be determined.

## What learns

For each training recording, decode 40 time points spanning the clip. Draw 16 equally spaced positions within a random subinterval and randomly reverse the sequence half the time. Each resized frame produces 24 tokens of width 2,048 from the frozen Qwen visual merger. The temporal module receives all 384 tokens together. It also receives each token's deviation from its mean across the 16 frames, plus learned position embeddings. A local 3D convolution mixes space and time. Two transformer blocks allow every position in every frame to attend to all the others. A projection adds a residual to the original representation before language decoding. The extra deep visual connections remain unchanged.

Use three losses on the same unlabeled sequences.

1. Hide regions or complete frames and swap two time positions. Predict clean visual features. Hidden or swapped positions get five times the weight of intact positions.
2. At hidden positions, match the reconstructed feature to its original time among all 16 candidates at the same spatial position. Subtract the time average to reduce the contribution of static appearance.
3. Identify the two swapped positions using a separate training head. Discard its scores during question answering.

The total loss is weighted reconstruction error plus 0.12 times each auxiliary loss. We use AdamW, batch size 8, peak learning rate 0.0006, 30 warmup steps, cosine decay, gradient clipping at 1 and seed 541217. The development check compares masked reconstruction error with simple temporal mean filling and reports how many of two exchanged positions are recovered. The development check measures proxy learning only.

## Evaluation

All versions receive identical frames, rendered as 16 separate images in playback order, and the same question and choices. Each frame is letterboxed to 192 × 128. We sample uniformly across the entire recording. No audio, frame labels, timestamps, category information, duration or question-conditioned retrieval is supplied. Each reader chooses the highest next-token score among the permitted answer letters. Letters are used only for testing. We also count tied maxima. We preserve the published ordering of options and count each question once.

- **Original** runs the unmodified model.
- **Joint** applies the trained temporal module to the 16 real frames.
- **Repeated frame control** gives the module 16 copies of each single frame and takes the output at that frame's actual position. The language model still sees all 16 distinct frames. This keeps the learned transformation but removes cross-frame evidence inside it. The module was trained on moving clips, so repeated input is a diagnostic intervention.

The primary endpoint is the difference in accuracy between Joint and Original on the 575 published questions from the footage screen. We report gains, losses, matched clip bootstrap intervals and a two-sided within-clip randomization test. The 946 published questions over all source clips are a secondary result. Report performance by action, speed, direction, attribute change and event order. Several question wordings can describe a single event. We resample recordings, keeping all questions about one recording together.

For a separate reversal diagnostic, find the original and reverse questions with the same exact stem, temporal dimension and different answer texts. Keep one pair per source and stem. Make those two answer texts the only choices and shuffle them once per pair with a fixed seed. Reverse precisely the same sampled images for the second presentation. A pair passes only when the answer changes in the right direction. The footage subset has 80 such pairs from 27 recordings. These derived questions are separate from the published score. A model that always gives the same answer scores 50% on individual presentations and zero on complete pairs.

Control and subgroup comparisons are descriptive. We run one training seed. We will keep original Qwen as the baseline unless the new module provides a clear gain on the main endpoint and improves the paired direction test.
