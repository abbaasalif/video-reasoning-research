# When does visual state tracking work?

**We solved two of the three synthetic task families in the paper’s perception experiment with high accuracy. Following an occluded object through swaps remains unreliable.** These are task-specific implementations. They receive a task category and use known properties of each scene. No human typed in the test events.

[Yu et al., VSTAT](https://arxiv.org/pdf/2606.03920) report that providing event transcripts can greatly simplify tracking (§3.3, pp. 9 and 28–29). Their video and coding agents remained close to a frequency baseline on 39 questions (§3.5). We asked a narrower question. Can a program get the necessary events out of the pixels, and can a model use those events correctly?

## Four examples from the authors’ agent test

| Official clip | What to track | Dense code | Reference | Direct models correct |
|---|---|---|---|---|
| [dice 0035 · local archive](../../evidence/LOCAL.md) | Distinct visits of yellow to the bottom | 4 | 4 | 3/6 |
| [tilt 0007 · local archive](../../evidence/LOCAL.md) | Hidden ball starting at corner 3 | 4 | 4 | 2/6 |
| [rotating cups 0049 · local archive](../../evidence/LOCAL.md) | Cup B as the camera moves | Left | Left | 3/6 |
| [real cups 0001 · local archive](../../evidence/LOCAL.md) | Cup hiding a smaller cup | Right | Center | 4/6 |

The tilt detector recovered right, down, left, down, left, down. The state after each tilt was 3, 3, 4, 4, 4, 4. For the real game, the detector correctly starts at the right. By source frame 150, the blue and green tracks occupy one cup at two heights. On frame 216, two markers sit on empty table. Replaying those crossings faithfully cannot repair the identity loss.

[Real cup tracking at 12 selected frames. Red marks the initially right cup. · local archive](../../evidence/LOCAL.md)

## Dense code on the wider release

We used every released clip in four categories. Eight development clips are excluded here. The 24 clips used for API comparisons are included. The last column gives the most common correct answer within each evaluation slice, an optimistic constant-answer reference chosen after seeing labels.

| Task | Correct | Accuracy | Most frequent answer |
|---|---:|---:|---:|
| Rolling die | 46/48 | 95.8% | 14/48 |
| Tilted box | 48/48 | 100% | 15/48 |
| Rotating cups | 24/48 | 50.0% | 18/48 |
| Real cups | 1/8 | 12.5% | 3/8 |

Across the other 128 clips outside the API panel and development set, scores in table order were 40/42, 42/42, 22/42 and 1/2. The real cup sample is especially small. This is a retrospective study of public data. We viewed a montage of real clip 0001 during setup and its label during development, so the panel is not fully blind. No held-out labels were used as inputs to solve a question.

## Six models on the same 24 questions

Each number is correct out of 24. Models saw the question alone, three ordered contact sheets, or text observations computed by the tracker. The 60-frame log uses the very same decoded sheet pixels available to the direct model. Dense processing uses every synthetic frame and every second frame of the real recordings. Code runs a deterministic state update on each log.

| System | Question only | Frames | 60-frame log | Dense log |
| --- | --- | --- | --- | --- |
| GPT-5.4 mini | 7 | 6 | 5 | 5 |
| GPT-6.3 Astra | 7 | 15 | 16 | 13 |
| Claude Sonnet 4.6 | 7 | 7 | 15 | 16 |
| Claude Sonnet 5.6 | 6 | 14 | 16 | 14 |
| Gemini 3.5 Flash-Lite | 9 | 10 | 15 | 18 |
| Gemini 4 Neon | 4 | 19 | 16 | 14 |
| Code | – | – | 16 | 14 |

Allowing automatic logs from the same images replaced 25 correct answers with errors and fixed 37 errors. The net change was +8.3 percentage points. A descriptive 95% paired bootstrap interval spans −3.5 to +20.1 points, resampling six clips within each task 20,000 times and keeping all six systems together. The clip selection is purposive and the panel is small. This does not establish a general improvement. Gemini 4 Neon made six empty direct responses at its initial token limit. Its first pass scored 15/24 counting these as errors. One higher-cap retry of those six alone brought it to 19/24. No other provider needed a retry. All later comparisons use the completed responses.

## Separating execution from perception

The first four scores below count matches to the official answer. The last two count matches to the deterministic answer implied by the supplied log, even if the log is wrong. Each task has six clips × six models. These observations share clips and are correlated.

| Task | Trials | Blind | Frames | 60 log | Dense log | Agree 60 | Agree dense |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rolling die | 36 | 8 | 19 | 29 | 30 | 29 | 30 |
| Rotating cups | 36 | 4 | 15 | 7 | 13 | 31 | 25 |
| Tilted box | 36 | 14 | 20 | 30 | 31 | 30 | 31 |
| Real cups | 36 | 14 | 17 | 17 | 6 | 30 | 25 |
| All | 144 | 40 | 71 | 83 | 80 | 120 | 111 |

On real cups, dense code missed all six. Models followed its log to the same wrong answer in 25/36 cases. Their six correct answers came from disagreeing with the log. On the die and box the matched logs imply the correct answer in all twelve cases, yet models missed 13/72. Some residual errors therefore survive even after the key visual state is exposed. Answer agreement alone cannot certify each intermediate observation.

A separate die-only control added the opposite-face pairs and counting rule to the images. The per-model scores stayed 0, 6, 0, 6, 1, 6 out of six in the order above. The three newer checkpoints already solved all six directly. Reducing the frames to explicit observations mattered most for the weaker visual results. GPT-5.4 mini still managed just 1/6 from those die logs.

## Replaying the paper’s figures

**Figure 9.** Released clip [dice 0001 · local archive](../../evidence/LOCAL.md) matches the target color and the illustrated sequence of visits. Its detected red top occurs at initial position 0, then 2, 6–8 and 17. Pink is opposite red. Consecutive stays merge, giving **4**. This is a development example. The paper does not provide a file ID in the caption.

**Figure 10.** The printed exchange list has an ellipsis. We used released rotating-cup videos including the authors’ agent example above. We cannot independently recover every swap in that figure from the excerpt alone.

**Figure 11.** From the printed starting corner 2, the six directions give 3 → 4 → 4 → 1 → 2 → **3**. This extra probe uses the written sequence. The illustration appears to show the ball at bottom left initially. Both starts lead to 3. We found no exact six-direction match in our automatic logs and keep this test separate from video results.

| Model | Fig. 9 frames (4) | Fig. 9 log (4) | Fig. 11 text (3) |
| --- | --- | --- | --- |
| GPT-5.4 mini | 4 | 3 | 3 |
| GPT-6.3 Astra | 4 | 4 | 3 |
| Claude Sonnet 4.6 | 3 | 4 | 3 |
| Claude Sonnet 5.6 | 4 | 4 | 3 |
| Gemini 3.5 Flash-Lite | 3 | 1 | 4 |
| Gemini 4 Neon | 4 | 4 | 3 |

## How the tracker works and where it fails

- **Die.** Use the renderer’s 25-frame cadence, select low-motion rests and classify the top symbol’s color. Infer the hidden face using the fixed pairing from Figure 9 and count runs including the initial state. A turn in place can preserve the top face. A prototype that forced a roll at every step failed on development clip 0001 and was discarded. In [0017 · local archive](../../evidence/LOCAL.md) the fourth sampled top is pink and the detector calls it white. In [0034 · local archive](../../evidence/LOCAL.md) the third is white and the detector calls it blue. Both introduce an extra visit. The saved figures show 20 rest crops in row order.
- **Tilt.** Use the six expected action windows, estimate the lid’s slope and apparent height, and update one coordinate of the starting corner supplied in the question. The method relies on the fixed camera, geometry and timing. Correct final corners can hide earlier mistakes.
- **Cups.** For synthetic cups, fit the first center-cup template and initialize the target in the middle. For real footage, estimate the starting position from color and detect bright curved rims. Choose assignments by motion prediction and template score. Convert changes in horizontal rank to adjacent exchanges and replay them. Camera rotation, hand occlusion and duplicate detections undermine identity. The code always commits to one trajectory. More measurements can add spurious exchanges.
- **Scope.** These are hand-designed, category-specific detectors. They use priors about camera, timing and physics. No model received an answer key, transcript written by a person in the main run, or live tool access. This evaluates external perception and state execution. It does not measure whether a general coding agent can discover these procedures. The original paper uses different inputs, models and an extensive suite of 1,500 questions. No official full-benchmark score or comparison with its leaderboard is implied.

## Recommended next test

The most useful next experiment is to keep several plausible cup assignments through occlusion. Enforce one physical cup per track, reconcile forward and reverse paths, and flag clips where the candidate paths disagree. Evaluate identity at intermediate checkpoints on new recordings with independently marked crossings before trusting a final answer. Use separate clips for tuning. On dice, test variable timing and unseen color pairings to measure dependence on renderer conventions.

## Reproduction

[Official release](https://huggingface.co/datasets/nyu-visionx/vstat) by Sihyun Yu and colleagues, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The subset, frame sheets, crops, trajectory overlays and logs are derived here. [Authors’ evaluation code](https://github.com/vision-x-nyu/vstat). See [README](README.md) for prompts, splits, files, rerun instructions and model settings.

