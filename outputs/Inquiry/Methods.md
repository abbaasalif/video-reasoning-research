# How the model asks for evidence

[Interactive study · local archive](../../evidence/LOCAL.md) · [Findings](Findings.md) · [Tables](Tables.md) · [Locked protocol](protocol.md) · [Reproduction](README.md)

## What learns

A frozen multimodal model interprets the question, chooses where to look, inspects the returned images and chooses again. Inside its chosen time range or region, a small learned model ranks frames by how much visual information they should add. The language model receives no training. The selector receives no language. Question conditioning therefore acts through the reader's decisions. This experiment does not test a trained text-to-video embedding or an agent reinforced with benchmark success.

The visual backbone is [DINOv3 ViT-S/16](https://huggingface.co/timm/vit_small_patch16_dinov3.lvd1689m), frozen. The prior Pulse tracker uses generic motion and edge proposals plus boxes and scores from [SSDLite MobileNetV3](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.detection.ssdlite320_mobilenet_v3_large.html), previously supervised on COCO. The tracker discards class labels. It combines last-seen and accumulated DINO and color descriptors with motion and elapsed time. Assignment allows a track to survive a gap of up to four seconds. The six matching weights were previously learned from 90,190 optical-flow triplets on 48 simulation clips. Forward and backward agreement supplies tentative correspondences. No human identities or simulator state enter the metric. A tracked patch can drift across physical objects.

## New self-supervised training

The unlabeled clips were generated earlier with MuJoCo and Mitsuba. They cover swinging bodies, drops, gliding collisions, scattering, rebounds and occlusion behind curtains. Each has 80 frames. Image-space camera augmentations include fixed framing, panning, zoom and roll, and jitter. These transformations approximate a subset of camera movement. They do not reproduce real parallax.

Sort by file digest and reserve the first eight simulations for a check of the new head only. The inherited tracker used all 48 simulations. For each of 40 training clips, use the full image and four random spatial regions. Draw 50 windows per view, with length from 18 to 80, irregular time increments, observed endpoints and random extra memory frames. Draw eight candidates and set aside the other interior observations. All 10,000 training sets are independent of real-video performance and prompts.

Each frame representation pools normalized DINOv3 patch tokens over a view and its four quarters. Distance is one minus the average cosine similarity. For each set of hidden observations, approximate every observation by its closest retained frame. A candidate's target is the fractional reduction in mean nearest-neighbor error when adding it to memory. Those observations are withheld from memory and the candidate list. Their features can still contribute to window statistics because retrieval has an offline index of the whole video. This objective measures visual coverage, not prediction of unseen future pixels.

The 12 inputs describe distance to memory, time and visual separation, adjacent-frame changes and the distribution of distances in the requested window. Fit a 12 → 32 → 1 ReLU network with 449 parameters, AdamW, learning rate 0.003, 20 epochs, batches of 192 sets, squared error and seed 882014. Training statistics standardize inputs. Each retrieval greedily takes four observations, adding each to temporary memory before selecting the next. Present them in chronological order.

|Selection of one candidate|Mean fractional error reduction on eight simulation clips|
|---|---:|
|Mean of all candidates|0.10666|
|Farthest in time|0.18337|
|Most visually novel|0.17379|
|Learned selector|0.19603|
|Best possible among the eight|0.21748|

These 2,000 correlated sets test one-step selection. The single-step simulation score cannot establish improvement on a real question or validate four successive choices. See [training statistics](training.json) and [the inherited tracker run](matcher-training.json).

## Equal visual budget

Each real recording is decoded without audio. The index observes 148 evenly spaced source frames, from the beginning through the last frame. Source timestamps are read during decoding with a frame-rate fallback for invalid timing. At 192 × 128 tracking resolution, the encoder resizes to 240 × 160 and produces a 15 × 10 grid of 384-dimensional patch vectors. All possible views are built before the reader sees a question. The index has no answer key, language, tag or access to model replies.

1. **Plan.** Read eight overview images and the original question stem. Choose a gap A through G between neighboring tiles or H to span the recording. The model sees no multiple-choice options yet.
2. **Inspect.** Read the same overview and four recovered images. Select another time range or request regional detail I through L near the second recovered image. The four quadrants give a spatial reference. In that interval, visual ranking uses a fixed 60% width and height view near the quadrant. The returned crops move with the closest proposal center within 0.22 normalized distance of the quadrant center. If the proposal is absent on a returned frame, the crop reverts to its static position. The conditional second request is interactive even though all possible images have been cached.
3. **Answer.** A fresh request contains the overview, the two follow-ups and the exact original stem and choices. Neither previous response text nor treatment identity is shown. Each request is independent. A region label on a tile identifies a crop. Tiles have equal 208 × 126 image areas with 29-pixel label strips. The overview sheet is 832 × 310 and each follow-up is 416 × 310. Sixteen distinct frames appear at the end, 36 tile presentations cumulatively. Provider image resizing and token costs vary.

Each gap has 20 interior frames. Odd and even positions in each gap are assigned to separate rounds. This guarantees distinct sources when the model revisits the same interval. For a time request, the selector scores against the overview plus selections already made in that round. It does not rerank against the first four extras on a second time request. For regional retrieval it also includes the first four extras. This bounds the precomputed bank at 97 sheets per recording. The fixed global supplement fills all gaps and adds an early sample. Its spacing is approximate because the overview is shared.

Every question has two interactive trajectories, a blind learned and a uniform control, plus a replay of the paired question's interactive learned path. Both controls have sham planning whose output is ignored. Replay reuses the same model's other-question trajectory, including its crop and tracking choices. The donor also lacks the answer options during planning. Repetition is intentional even if both paths match. See [protocol](protocol.md) for sharing and comparison rules.

## Generalization boundary

We took the first 32 eligible source IDs after seeded hashing from a pool of 3,779 full, uncut validation recordings with at least two distinct stems and three options. Neither categories, question relevance to time, choice positions, camera type nor anticipated difficulty enter selection. One clip can have two related questions. This is a mixed video-QA evaluation. It cannot estimate success specifically on temporal order, unseen task families, all types of video or a deployment distribution. The evaluation records are new to this project by source identity and exact hashes. Unknown pretraining exposure remains possible.

The six hosted and six open-weight systems receive the same files for a given route. The open models use a one-token choice constraint. Gemini requests a letter enum. GPT and Claude are prompted to produce a single letter. The prompt parser and missing-response rules are frozen. The open systems include compressed checkpoints and differ in resolution, model scale and tokenization. The within-model contrasts are more interpretable than absolute cross-model rankings.

## Reading failures

Two exploratory checks use no answer feedback. The [overlap audit](overlap.json) compares five aligned grayscale frames per recording at 8%, 29%, 50%, 71% and 92% of source length. It compares median-thresholded low-frequency DCT coefficients. The closest match among 457 unique previous files differed in 35.9% of bits. The closest pair within this panel differed in 41.1%. This does not exclude other cuts, heavy edits or related scenes.

For [the real-video transfer check](transfer.json), fix the requested range and the eight overview frames. Compare four evenly chosen or learned extra frames. Evaluate nearest-neighbor feature reconstruction on interior points in the opposite sampling partition, outside both candidate lists. The offline index still sees their features in its distance statistics. Average within clip over seven gaps and two rounds, or over two global requests separately. Bootstrap recordings as above. This compares a shared representation with itself and can favor frame selection that uses that representation. It measures coverage rather than semantic relevance. It was added after inference began and never used to update the harness.

An improvement or regression is a change in agreement with the official key. It does not isolate the causal failure of one module. Same-media repeats test response consistency. Different-media replay conditions on a model decision and is descriptive. Several questions can depend on the same event. A replay advantage can reflect useful neighboring information or sampling noise. An incorrect answer across five conditions can reflect omissions shared by every schedule, the rendering resolution, recognition or reasoning, option bias or an ambiguous key. None is diagnosed from the miss alone.

We resample the 32 recordings as intact blocks with both questions, all conditions and every complete model retained. Ten of the planned 12 models completed the run. The intervals capture between-recording variation for those fixed readers. They do not account for alternative decoder seeds, population-level model variation or the two incomplete endpoints. The planned primary contrast covers all 12 models and is unavailable. The ten-model estimates and subgroups are exploratory without multiplicity correction.
