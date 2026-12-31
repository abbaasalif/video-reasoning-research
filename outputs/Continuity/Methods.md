# What the frozen harness can measure

[Findings](Findings.md) · [Study design](protocol.md) · [Evidence viewer · local archive](../../evidence/LOCAL.md) · [Results tables](Tables.md) · [Reproduction](README.md)

## Training data

Forty-eight silent simulations provide 3,840 frames. Eight scenes each depict swinging bodies, falling blocks, gliding collisions, scattering around obstacles, rolling behind a curtain and rebounds. The first three sets are the training videos of the earlier transfer study. The additional scenes use new initial conditions, cameras, colors and geometry. Every clip has 80 samples at 25 Hz. We used MuJoCo 3.3.7 at 1 ms integration steps and rendered the resulting poses in Mitsuba with CUDA, indirect lighting, area lights, textured planes, rough plastic, OptiX denoising and eight samples per pixel.

Only RGB video pixels, file hashes and frame timing cross into the training pipeline. Simulator coordinates, semantic object names, questions and answer keys do not supply training targets. The learner starts from random weights. It uses OpenCV’s local motion estimates as noisy pseudo-labels. This is self-supervision with an engineered tracking prior. It does not learn a complete physics engine or the language task.

## Five local predictions

Each interior sample gets sixteen sites ranked using local changes and corners, with spatial suppression. We trace points through six samples on either side with pyramidal Lucas–Kanade optical flow at 192 × 128 resolution. A point must remain inside the view and survive a forward and backward consistency check with an error below 1.6 pixels. Failures are retained as a signal for selection. Training losses only use valid portions. The descriptor samples a three-by-three neighborhood of blurred RGB values, represented internally in BGR order. All motion targets use image coordinates.

| Objective | Model input and self-supervised target | Important limitation |
|---|---|---|
| Persistence across a gap | Use the recent patch and three past increments to predict its displacement six steps later without seeing those intervening images. | Valid optical flow favors visible cases. Independent shutter probes test real disappearances separately. |
| Identity | Match the current patch with its own tracked future descriptor among sixteen candidates from the same clip using a shared embedding and cosine contrastive loss. | This learns local correspondence. Multiple points can belong to one object. No unique global body ID is learned. |
| Missing interval | Infer the middle patch and position as residuals to endpoint interpolation. Inputs are two endpoint descriptors, the gap displacement, and motion just outside the interval. | Flow through the full clip establishes paired endpoints. Recovering the missing middle from those inputs is easier than finding the endpoints unaided. |
| Physical prediction | The shared motion network forecasts the three-step displacement of a tracked image point. | Camera motion and object motion are mixed. The output describes motion in the image, with no force or depth estimate. |
| Evidence value | A partial cue with mean colors and two past motion increments scores sixteen patches from six samples earlier. Predict how much each stored texture would reduce error at a future patch three steps ahead. | These are local lookups over a fixed time span. This objective does not create a persistent object database. |

For evidence value, subtract each patch’s channel means. Let B be the mean squared magnitude of the future centered patch and E the squared error when replacing it with stored centered texture. The target is (B − E) / (0.005 + B + E). A positive value means the recalled texture improves on predicting zero texture. We measure both score prediction error and actual usefulness of the highest-ranked valid choice. The lookup comparison includes the same-color baseline and the best available choice with hindsight. It is separate from QA.

The network has 45,154 trainable parameters. It fits 52,224 local tracks with separate masks per objective. Epoch zero records the unfitted control. AdamW runs for 18 epochs with a learning rate of 0.0025, batch size 48 anchor frames and gradient norm clipping at 2. The seed is 481082. Loss weights for persistence, identity, midpoint, near motion and memory are 1, 0.13, 1, 1 and 0.5. The final epoch is used without selecting on test results. Training curves, valid example counts and source hashes are in [training.json](training.json).

## How evidence is selected

The harness is offline. It can examine the entire video before deciding what to retain. It scans at most 120 evenly spaced samples, including the endpoints. It uses actual later pixels for prediction-error estimates. No claim is made about online forecasting while selecting evidence.

1. **Uniform** takes twelve evenly spaced frames from the entire video.
2. **Raw** uses pairwise mean absolute differences of 36 × 24 thumbnails. The cost is divided by its 75th percentile with a floor of 0.01, then penalized by 0.25 times temporal distance in units of the ideal uniform gap. A dynamic program minimizes total reconstruction cost using twelve samples, assigning each skipped candidate to the closest retained timestamp. The first and last are fixed.
3. **Initial** uses the same optimizer with five extra signals derived from the initial random network.
4. **Trained** changes only the weights of that network. Four signals use prediction residuals. We assign the fifth, the best predicted recall benefit, to the earlier evidence. Each signal pools the four strongest local values, rescales them using the clip’s 15th and 90th percentiles, and clips to the unit interval. Failed track fractions supply 20% of each residual signal. The combined weight is exp(3 × (mean signal − 0.5)). It multiplies the cost of skipping each observation. The relative scaling suppresses differences in absolute calibration across the initial and trained networks.

Each QA call receives one 888 × 555 contact sheet with twelve time-stamped views in chronological order using the original aspect ratio. The benchmark question is attached after the evidence bank is locked. No predicted event names, roles, trajectories, correct options marked as such, or method labels enter the prompts. Relative condition order rotates with video ID. The auxiliary search, zoom and revision functions are available separately. These calls tested the automatic unedited selection only. Dropping one signal at a time offline quantifies the change to the twelve selected frames. No QA effect is attributed to an individual loss.

## What counts as unseen

The curator compared the new VSTAT family names to 184 distinct hashes from six earlier project source manifests. Every new file hash was checked against earlier sources, training clips and the rest of this panel. Six VSTAT family identifiers and all 24 video IDs are new to these project studies. This cannot rule out overlap in general skills such as counting or in the foundation models’ training data.

The four hockey items use original VSTAT choices. Each of five other families uses four distinct numeric answers from four different videos. Within each family the other three answers become distractors. The correct letter is balanced once per A–D, with a deterministic seeded order. This changes open numeric questions into multiple choice, and those scores cannot be compared with official free-response results. Guessing uniformly gives 25% in expectation. Reusing a family’s answers can provide priors. Each request uses a fresh context. Clips are 20 to about 76 seconds long and include eight self-recorded videos and sixteen synthetic videos. Source links and credit appear in [sources.csv](sources.csv).

## Independent tests and caveats

Sixteen additional simulations use springs, with a moving foreground shutter in eight. Simulator state is available only to the diagnostic evaluator. It projects four body centers into the image. For the motion probe, the network receives true past center positions and descriptors at those positions. We compare endpoint error with staying still and extrapolating the last three increments at constant velocity. Center occlusion is determined by a ray intersection with the shutter’s front face, not full silhouette visibility. This diagnostic isolates forecasting given exact recent locations. It does not evaluate detection.

For reappearance we take the last clear patch before a center occlusion and the first clear patch after it. We compare it against all visible candidate centers in that later frame, requiring at least two. Center positions are supplied and a margin is applied at the screen edges. Events are correlated within eight clips. Matching the same object across the gap is a stricter test than a visible optical-flow target but much easier than finding the candidates. A supplementary test rerenders the same eight trajectories with all four materials identically colored. The camera, motion and shape cues remain. It was added after seeing near-ceiling accuracy and did not change training or selection.

A second supplementary test compares two sampling rates at the same starting pixels in VSTAT. We take 16 interior anchor times per video, trace the same sixteen sites at each time and retain only tracks valid at both rates. The target is optical flow, not physical ground truth. Slower sampling spans a longer horizon and changes tracking difficulty. The results describe these differences together. Neither diagnostic triggers tuning or another QA run.

