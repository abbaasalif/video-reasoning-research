# Methods and limits

[Study design](protocol.md) · [Results](Tables.md) · [Reproduction guide](README.md)

## What was learned

Pulse is a visual indexer for silent video. It selects frames before seeing the question. Training fits **six nonnegative correspondence weights** on top of frozen visual features. A paired Motion control fits four weights without the two DINOv3 distances. We do not fine-tune any answer model. The two training objectives use the same correspondences, negatives, order, optimizer and sensors apart from the neural appearance channels.

The visual backbone is the [timm distribution of Meta DINOv3 ViT-S/16](https://huggingface.co/timm/vit_small_patch16_dinov3.lvd1689m). We use patch tokens, discard the five prefix tokens, and normalize each 384-dimensional vector. A 192 × 128 image is resized to 240 × 160 for the encoder, giving a 15 × 10 patch grid. Gaussian pooling gives a vector for each proposed region, combined with a 4 × 4 color grid. The object proposal stage includes a frozen COCO-supervised [Torchvision SSDLite MobileNetV3](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.detection.ssdlite320_mobilenet_v3_large.html). It supplies boxes and scores. We discard category labels. This means the study combines self-supervised correspondence training and pretrained resources with different supervision histories. It does not claim a wholly self-supervised detector.

## Simulation and objective

The 48 unlabeled simulation inputs were rendered in the earlier Continuity study using MuJoCo and Mitsuba. There are eight clips each of swinging bodies, drops, gliding collisions, scattering, rebounds and curtain occlusions. Each has 80 frames at 25 Hz. Within each family, two clips get a fixed camera, two a pan, two zoom and roll and two handheld-style jitter. These image-space transformations approximate camera motion. They do not reproduce 3D parallax or optical changes from real camera movement.

From six starting times per video, Lucas–Kanade forward/backward flow generates tracks. Reject unreliable points using round-trip error ≥1.4 pixels or leaving a five-pixel border. We draw the history length separately from the prediction gap. We vary delays from one to 48 frames and playback across 0.5×, 1× and 2×. The realized gaps span 20 ms to 3.84 s. History spans 20 ms to 5.76 s. We perturb positions and patch sizes, and compensate motion using the known 2D augmentation during training. The underlying simulator poses, object IDs and question labels are never used.

A training triplet has the same tracked point at a later time, a nearby distractor, and another distinct tracked point. Two points can still be features on one physical object. This is weak supervision for object identity. Points that survive long intervals are overrepresented. Training does not directly supervise recovery behind opaque barriers.

Match cost uses displacement, residual after a capped velocity forecast, and distances from the last appearance and a prototype. In the DINO condition, the two appearance comparisons each include both color and cosine distances. All distances are nonnegative. The denominator for displacement increases with elapsed time. Track age cannot by itself penalize an otherwise perfect match. We minimize three-way cross entropy on negative costs plus a squared-weight penalty. Adam uses learning rate 0.04, batches of 768, twelve epochs, seed 8047 and softplus parameters. The final coefficients are normalized to sum to one for matching. There were 90,190 triplets. The final training objectives were 0.11781 with DINOv3 and 0.12054 without it. These are training measurements, not evidence of transfer.

## Detection and memory

The new tracker works over 120 candidate instants covering each entire recording, maintaining time in seconds. OpenCV tracks local features and estimates a partial affine camera transform with RANSAC. SSDLite boxes above the score threshold and generic motion and contour proposals are merged with suppression for overlap above 0.60. Up to 26 regions are kept per update. Regions can still be object fragments, background or several objects together.

The tracker stores location, size, smoothed velocity, latest appearance, a running prototype and an immutable trail of observations. It transforms the previous states into the current camera coordinates. It compares both a static position and the motion forecast for overlap. A Hungarian assignment combines learned correspondence cost with overlap, size and time, allowing unmatched states. It matches recent observations before dormant ones, and higher-confidence regions before weaker ones. Unmatched IDs remain eligible for four seconds regardless of whether they have been seen once or repeatedly. A proposed return is a hypothesis. No box is stored during an unobserved gap.

The implementation borrows conventional tracking techniques. It is a custom tracker and does not run a packaged BoT-SORT or OC-SORT benchmark. Chronicle uses its original dense index and a different proposal system. Improvement over Chronicle therefore combines several changes. Motion versus DINO is the better controlled descriptor comparison. The matching weights are refitted in the two conditions.

## Six conditions

| Label | Evidence policy |
| --- | --- |
| Uniform | Twelve regularly spaced frame indices including the first and last. |
| Raw | Twelve frames chosen by dynamic programming using thumbnail distances and temporal coverage. |
| Chronicle | Previous persistent selector, with the earlier affinity checkpoint, camera stabilization and dormant-ID policy. |
| Motion | New proposals and tracking with retrained motion and color matching. Twelve global frame selections. |
| DINO | Same new tracker and global selection, adding DINOv3 descriptors in the retrained metric. |
| Burst | Same DINO tracking and priority with six global anchors and two three-frame bursts. |

For Motion and DINO the weights on normalized local motion residuals, appearance change, new regions and returns are 33%, 39%, 18% and 10%. Dynamic programming optimizes weighted coverage over the 120 candidates. The learned association influences matches and frame priorities. The sampling rule itself is fixed.

Burst keeps six anchors including both endpoints. It uses the union of the candidate times and a grid targeting 10 Hz to search for local motion after camera compensation. Peaks combine residual speed (47%), speed changes (21%) and interpolated DINO track priority (32%). Peaks away from retained frames are favored. A center and two nearby frames target offsets between 100 and 290 ms, shorter for faster events. The second burst is selected after the first. Every sheet has twelve distinct frames. The model sees only the chronological sheet. The term burst here means grouped stills in a single prompt. Dense source clips, IDs, motion signals and annotated events are available only to the reviewer. No agent-driven search or model-written Python is used.

## Exposure and evaluation

We used the validation split of [Perception Test by Pătrăucean et al., Google DeepMind](https://github.com/google-deepmind/perception_test). The curator excludes every source ID in the previous panel. Each selected MP4 is distinct by source and SHA-256 and unmatched against the 509 earlier project MP4 paths. The curator chooses one clip per combination of eight question tags, two official camera flags and three correct answers using seeded digest ranking (341880). Only videos requiring no cut and with cup-game flag zero are eligible. A flag cannot guarantee the absence of a familiar task. The original options and order are retained. Camera and answer labels are used for balancing only. The categories overlap in meaning. Individual people, locations, actions, re-encodes and foundation-model pretraining exposure cannot be guaranteed unseen. These are new project recordings within a familiar public benchmark.

The generic feature cache and old baseline are computed independently from the labels. [Input hashes](inputs.json) bind those resources. [The study freeze](freeze.json) precedes applying the new policies to the recordings. Training includes no real examples. [The evidence lock](index-lock.json) precedes prompt staging. Every response is checked against the locked prompt and sheet hash. Duplicate sheets across policies remain in the experiment, allowing some assessment of response variability.

Every model gets one 888 × 555 JPEG showing three rows of four frames with source numbers and timestamps, the duration, a silent-video instruction and the original question with three choices. Request order rotates across methods by clip. The hosted APIs use their own image processing. Open checkpoints use one-token constrained A–C decoding. Qwen4 uses Q4_K_M. Muse uses NF4 with BF16 compute. SmolVLM2 uses reduced image size and Muse has an image-token cap. Resolution, quantization and decoding differ across checkpoints. Fixed image budget does not equalize indexing compute or model-side visual tokens.

## Statistics and failure diagnosis

The primary comparison is Burst minus Chronicle. Each clip contributes the difference in fraction correct across the fixed twelve models. Resample clips within tag with replacement using 20,000 draws and seed 701, retaining paired answers together. Percentiles give 95% intervals conditional on these models. Subgroups, other contrasts and individual clips are exploratory, with no correction for multiple comparisons. We have one generation per condition. We cannot generally estimate rerun noise. Model totals, answer letters and alternate successful conditions are recorded individually.

The object diagnostics are independent of QA. At each annotation time, use the nearest indexed observations. Match boxes one-to-one by maximizing the number with intersection over union at least 0.5 and then overlap. A reference link is the same annotated object at adjacent instants in the union of annotation times for that clip. Conditional retention divides same-ID matches by links matched at both ends. Overall retention divides by all eligible links. A method that covers harder objects can have lower conditional retention. Adjacent annotations can also map to one indexed time. The separate supplied-box test randomizes the order of annotated boxes and withholds IDs. Every fourth observation starting at index two loses all detections in the gap variant. The camera transform remains available. This probes missed observations, not real occlusion reasoning. These custom metrics differ from official benchmark scores.

For action coverage, count selected frame numbers inside inclusive annotated intervals. Short means under one second, medium one to under three, long at least three. Intervals may overlap or be unrelated to a question. One frame can show an object while missing the action. Multiple frames can still be ambiguous. Scores cannot isolate innate temporal reasoning from perception, evidence selection and guessing.

