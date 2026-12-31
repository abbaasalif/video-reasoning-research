# How the selector learns what to inspect

[Findings](Findings.md) · [Experiment plan](protocol.md) · [All results](Tables.md) · [Inspect a prediction · local archive](../../../evidence/LOCAL.md)

## What changes

The earlier selector learned to cover a video. It preferred a frame when adding it made the remaining hidden frames easier to approximate. That can favor a representative image of a long scene. The new selector asks a different question. If the scene could have unfolded at several different speeds, which image would best distinguish those possibilities?

For example, a hand may pass a cup early or late between two observations. Both timings give the same first and last view. Another view of the empty table adds little information. A view where the hand could plausibly be on either side of the cup is more useful. The selector never receives a rule about hands, cups or motion direction.

## How we generate training targets

1. Use 48 existing unlabeled videos generated with MuJoCo and Mitsuba. These include swinging, falling, colliding, scattering, bouncing and partially hidden bodies. Camera augmentations include panning, zoom, roll and jitter. These image transforms do not reproduce full 3D camera motion. The new and prior heads share the same 40 training clips and eight held-out simulations. The inherited tracker saw all 48.
2. For each 80-frame video, use the full view and four random regions. Draw 50 windows per view, each 18 to 80 frames long. Vary the time between frames. Reveal the endpoints and a random set of support frames. Sample eight candidate times and reserve other times for hidden comparisons.
3. Construct seven monotonic timings of each window. With normalized time t, the alternatives are t + w sin(πt) / π for seven equally spaced weights from −0.94 to +0.94. Snap each point to the nearest sampled moment. Update equal prior weights using visual similarity to the support observations.
4. At each hidden time, ask whether the visual state looks closer to the earliest or the latest alternative at that time. This is a binary visual comparison. A noisy observation at a candidate is more likely to resemble a similar alternative. Likelihoods use a softmax of negative DINOv3 distance divided by a window-dependent scale.
5. Compute the expected drop in binary entropy at each hidden time, averaging over the possible new readings. Average across hidden times. The signal is in bits. More information about timing need not resolve the meaning of a question.

The teacher compares feature values at different times in the same indexed sequence. Hidden comparison times are disjoint from the eight choices and from memory. The scorer can use the dense visual index, including features of nearby moments. This is a selection problem, not forecasting from only the overview.

The 1,185-parameter regressor uses 35 inputs, 32 ReLU units and one linear output. Inputs include distances to retained frames, position between the surrounding observations, local change at several scales and novelty. AdamW runs for 20 epochs with learning rate 0.003. The loss combines squared error with half the squared error after centering within each choice set. The output ranks candidates. Treat it as a score, since a linear estimate can fall outside the teacher range.

## What the reader does

A frozen model receives eight overview images. It gets the question and alternatives without answer letters and chooses one of seven gaps or the full clip. It then sees four additional images and can revisit a time range or request a region near the second new tile. Each choice triggers four greedy picks. The visual score updates after every pick. The final answer uses all three sheets in a fresh context. The first and second planning responses and the separate initial answer never appear in the final prompt.

The model guides the search using language. The trained score sees visual features, timestamps and memory only. No model is fine-tuned on a benchmark answer, task type or question. No model writes Python in this comparison. The harness executes the visual operations. We do not measure each reader's internal confidence or train a question-specific value model.

The index samples 148 distinct frames across the recording. The eight anchors are indices 0, 21, …, 147. Odd and even offsets inside each gap form disjoint retrieval pools. The original uniform control preserves these anchors and fills the two sheets using fixed staggered positions. It approximates even spacing. The first retrieval indices are 9, 51, 93, 135 and the second are 6, 31, 73, 115, subject to nearest allowed index in the code. For the exact selections use the source frame numbers in trials.csv. An unrestricted, perfectly equidistant 16-frame control would change the shared overview.

The memory uses frozen [DINOv3 ViT-S/16](https://huggingface.co/timm/vit_small_patch16_dinov3.lvd1689m) features and motion, edge and SSDLite MobileNetV3 proposals. The detector had COCO supervision. Its class labels are discarded. The six association weights came from forward and backward optical-flow agreement on the 48 simulations. A region request scores a fixed area and follows a nearby track for rendering when possible. A missed track falls back to the fixed crop. Tracks may drift, and a timestamp alone cannot certify what was visible.

## Review and recovery details

Gemini initially could not accept review requests. A separate Claude 5.6 pass was collected while it was unavailable. The intended Gemini 3.5 Flash Lite review later completed. The primary audit uses Claude 4.6 and Gemini 3.5 Flash Lite. Gemini marked 11 spans with tile labels like T05 instead of integers. The review parser removes the leading T and preserves the tile number. Both original and supplementary responses are saved. Three questions were unclear to both reviewers. Those questions stay in the evaluation. Agreement on unclear is not a human finding of unanswerability.

One Colab runtime ended while Muse was running. The recovery uploaded a verified response prefix, the original runner and only the remaining image sheets. All 272 remaining calls were final answers, so the original retrieval requests were preserved. The archive contains the prefix digest, both runtime traces and the recovery script. A prefix check verifies that all 560 saved responses survived byte for byte.

## Limits on conclusions

This is a sample of new recordings from a previously used validation set. The holdout concerns this project. Public training data for the foundation models are unknown. No screening selected only difficult or temporal questions. Two questions from each source enable the partner control, but they can need the same event. Each completed reader contributes the same number of answers.

The 16-frame budget refers to distinct source images shown to the reader. Planner calls process repeated images, and the harness has already indexed the recording. The control methods differ in computation. Retrieval is offline and can look forward. Prompt and decoding differences across providers also affect results. Transformers models use one allowed token, Gemini requests an enum, and the other interfaces use their logged settings. Per-model comparisons are paired within that model.

Published action annotations mark events regardless of the question. For a separate diagnostic, blinded reviewers see 48 equally spaced frames, the question and its choices. They identify the most diagnostic span, global evidence or an unclear case. An overlap between reviewers is an estimate. Human adjudication is still needed, especially when multiple moments are required. No reviewer output reaches the retrieval system.
