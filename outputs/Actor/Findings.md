# Tracking and before/after reasoning

Across 12 models, tracking moved accuracy from 49.8% to 51.7% on the original questions and from 64.7% to 63.5% on the new direction pairs. The original-question interval includes zero.

Tracked minus wide on the original questions was +1.9 percentage points (95% interval -1.2 to +5.1). Compared with the phrase-only replay, the change was -0.6 percentage points (95% interval -3.7 to +2.5). On the 64 new questions, tracking versus wide was -1.2 percentage points (95% interval -3.5 to +1.3). On the balanced mix (36 before and 36 after), wide scored 518/864 (60.0%) and tracked scored 520/864 (60.2%). The change was +0.2 percentage points (95% interval -2.0 to +2.5).

Qwen4 native video scored 18/40 (45.0%) on originals and 47/64 (73.4%) on the pairs. Video versus the same checkpoint’s wide sheets on originals was +17.5 percentage points (95% interval +2.5 to +33.3). The runtime received an MP4 made from 32 restored frames at 2 fps. Both Qwen4 comparisons use Q4_K_M with a Q8_0 projector on a high-memory T4. Resolution, sampling positions and representation differ from the two-sheet run. Originals (40) with wide sheets had 11 right, 25 abstentions, 0 invalid. Video had 18 right, 15 abstentions, 0 invalid. On new pairs (64) wide sheets had 26 right, 37 abstentions, 0 invalid. Video had 47 right, 11 abstentions, 0 invalid. Across all 104, the 34 video-only gains came from answering questions skipped on the sheets. On the 38 attempted in both formats, video scored 31 and sheets scored 34. This overlap is selected by the model. The experiment shows a coverage gain, with no evidence of improved accuracy among shared attempts. On the 32 pairs, wide and video respectively solved 7 and 19 in both directions. The change was +37.5 percentage points (95% interval +15.6 to +59.4). Before changed from 19 to 26 correct, after from 7 to 21.

## Original questions, counts out of 40

| Model | Wide | Phrase | Actor | Track | Gains | Losses | Δ pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 22 | 18 | 20 | 24 | 7 | 5 | +5.0 |
| GPT-6.3 Astra | 33 | 34 | 31 | 30 | 0 | 3 | -7.5 |
| Sonnet 4.6 | 18 | 21 | 22 | 21 | 3 | 0 | +7.5 |
| Sonnet 5.6 | 25 | 27 | 23 | 27 | 5 | 3 | +5.0 |
| Gemini 3.5 Flash-Lite | 23 | 21 | 22 | 22 | 2 | 3 | -2.5 |
| Gemini 4 Neon | 27 | 30 | 29 | 30 | 5 | 2 | +7.5 |
| Qwen2.5-VL 3B | 27 | 29 | 29 | 29 | 2 | 0 | +5.0 |
| Qwen3-VL 2B | 17 | 20 | 17 | 15 | 1 | 3 | -5.0 |
| Qwen3.5 4B | 9 | 12 | 11 | 11 | 3 | 1 | +5.0 |
| Qwen4 35B-A3B | 11 | 11 | 10 | 9 | 1 | 3 | -5.0 |
| SmolVLM2 2.2B | 11 | 12 | 13 | 13 | 2 | 0 | +5.0 |
| Muse Glimmer 1.5 30B | 16 | 16 | 17 | 17 | 2 | 1 | +2.5 |
| Total | 239 | 251 | 244 | 248 | 33 | 24 | +1.9 |

## New pairs, both directions correct

| Model | Wide /32 | Actor /32 | Track /32 | Before /32 | After /32 | Same | Swapped | Opposite /64 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 16 | 19 | 15 | 21 | 24 | 5 | 1 | 8 |
| GPT-6.3 Astra | 32 | 32 | 31 | 32 | 31 | 1 | 0 | 1 |
| Sonnet 4.6 | 24 | 21 | 21 | 26 | 26 | 6 | 0 | 7 |
| Sonnet 5.6 | 30 | 27 | 29 | 32 | 29 | 1 | 0 | 1 |
| Gemini 3.5 Flash-Lite | 17 | 19 | 19 | 27 | 23 | 11 | 0 | 12 |
| Gemini 4 Neon | 29 | 30 | 30 | 32 | 30 | 1 | 0 | 1 |
| Qwen2.5-VL 3B | 7 | 7 | 8 | 25 | 15 | 21 | 0 | 21 |
| Qwen3-VL 2B | 2 | 0 | 1 | 10 | 7 | 20 | 0 | 5 |
| Qwen3.5 4B | 1 | 0 | 1 | 5 | 2 | 27 | 0 | 1 |
| Qwen4 35B-A3B | 7 | 3 | 2 | 20 | 4 | 12 | 0 | 2 |
| SmolVLM2 2.2B | 2 | 1 | 1 | 13 | 9 | 18 | 1 | 21 |
| Muse Glimmer 1.5 30B | 18 | 14 | 13 | 29 | 16 | 19 | 0 | 19 |

On the paired questions, tracked minus wide was -1.8 percentage points (95% interval -5.0 to +1.3) for before and -0.5 percentage points (95% interval -4.4 to +3.6) for after. Each direction has 32 questions per model. The original set contains only four before questions.

| Model | Before wide | Before tracked | After wide | After tracked | Paired Δ pp |
| --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 24 | 21 | 21 | 24 | +0.0 |
| GPT-6.3 Astra | 32 | 32 | 32 | 31 | -1.6 |
| Sonnet 4.6 | 29 | 26 | 25 | 26 | -3.1 |
| Sonnet 5.6 | 32 | 32 | 30 | 29 | -1.6 |
| Gemini 3.5 Flash-Lite | 30 | 27 | 18 | 23 | +3.1 |
| Gemini 4 Neon | 31 | 32 | 30 | 30 | +1.6 |
| Qwen2.5-VL 3B | 25 | 25 | 14 | 15 | +1.6 |
| Qwen3-VL 2B | 12 | 10 | 8 | 7 | -4.7 |
| Qwen3.5 4B | 4 | 5 | 3 | 2 | +0.0 |
| Qwen4 35B-A3B | 19 | 20 | 7 | 4 | -3.1 |
| SmolVLM2 2.2B | 12 | 13 | 9 | 9 | +1.6 |
| Muse Glimmer 1.5 30B | 29 | 29 | 21 | 16 | -7.8 |

## Balanced mix, counts out of 72

| Model | Wide | Actor | Track | Gains | Losses | Δ pp |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-5.4 mini | 46 | 43 | 45 | 9 | 10 | -1.4 |
| GPT-6.3 Astra | 65 | 63 | 62 | 0 | 3 | -4.2 |
| Sonnet 4.6 | 47 | 49 | 47 | 4 | 4 | +0.0 |
| Sonnet 5.6 | 57 | 55 | 59 | 5 | 3 | +2.8 |
| Gemini 3.5 Flash-Lite | 53 | 49 | 49 | 2 | 6 | -5.6 |
| Gemini 4 Neon | 58 | 60 | 62 | 6 | 2 | +5.6 |
| Qwen2.5-VL 3B | 52 | 54 | 54 | 2 | 0 | +2.8 |
| Qwen3-VL 2B | 29 | 26 | 25 | 2 | 6 | -5.6 |
| Qwen3.5 4B | 13 | 15 | 16 | 4 | 1 | +4.2 |
| Qwen4 35B-A3B | 30 | 29 | 29 | 4 | 5 | -1.4 |
| SmolVLM2 2.2B | 23 | 27 | 26 | 4 | 1 | +4.2 |
| Muse Glimmer 1.5 30B | 45 | 47 | 46 | 3 | 2 | +1.4 |
| Total | 518 | 517 | 520 | 45 | 43 | +0.2 |

Keep the wide answer unless it abstains or is invalid. Then use the tracked answer. This offline simulation recovered 19 of 135 such original responses, reaching 258/480. Of those retries, 11 gave a wrong substantive answer and 105 still gave no valid choice. On paired questions it recovered 11 of 145. This rule cannot reduce exact-match accuracy because every replaced answer already scores zero. It costs extra calls and may turn a safe abstention into an error. A separate control repeated the original wide input for all 50 hosted abstentions. On the 44 original-question abstentions across 17 clips, the repeat recovered 4, actor retrieval recovered 11 and tracking recovered 13. Tracked versus repeated wide was +20.5 percentage points among these retries (95% interval +7.3 to +36.7). On the six paired abstentions the counts were 1, 1 and 2. This comparison is exploratory. The locator costs extra and the control used an extended output budget for Sonnet 4.6 and Neon.

## Failure analysis

Zoom coverage. Only 30 of 72 reference searches produced a tighter crop, affecting 41 of 104 questions. On those 41, tracking versus the identical time window without crops changed accuracy by +2.6 percentage points (95% interval -0.4 to +5.7). This is a selected subgroup. Across the 63 questions with byte-identical actor and tracked views there were still 7 gains and 12 losses. Repeated inference alone can change answers.

Temporal coverage. Of 32 new references, 20 refined centers were within one global tile of the annotated example. In 22 cases the replay covered the reference example within half a tile. Only five covered an earlier or later example with the same tolerance. Repeated actions can have multiple valid times. These are coverage proxies.

N035-10 · Cyclist on a bridge. GPT-5.4 mini abstained with wide coverage and chose kneeling in the actor replay. All 16 tracked views were magnified and it then chose grabbing the bridge, the labeled answer.

N045-7 · Woman and boy. The locator chose the boy on the motorcycle while describing the woman as out of frame. GPT-5.4 mini correctly chose bending down on both the wide and uncropped actor views, then abstained with tracking. Following the reference actor can hide the person whose reaction matters.

N019-3 · Removing an item. The actor and tracked sheets are identical. GPT-5.4 mini changed from the correct choice to abstention. This loss cannot be attributed to a crop.

M034-012-2 · Museum. The new locator moved to the student near the start. All six hosted models already answered correctly on the wide and phrase replays. A better location gave no measurable answer gain here.

Direction sensitivity. The wide view solved 279/384 before and 218/384 after trials in the new pairs. Tracked views solved 272 and 216. Muse selected the same answer on 14/32 wide pairs. Astra solved both directions on all 32 wide pairs, leaving little room to improve. These items have visually distinctive options and do not capture the difficulty of the original items.

Model versions. On wide views of the originals, GPT-6.3 Astra scored 33/40 versus GPT-5.4 mini’s 22. Sonnet 5.6 scored 25 versus 18 for 4.6, and Gemini 4 Neon scored 27 versus 23 for Flash-Lite. Qwen2.5-VL 3B scored 27 compared with 11 for Qwen4 on sheets. Reasoning settings, image handling, quantization and abstention rates differ. Model age alone is a poor selection rule.

## Methods and limits

The image comparison includes 4,224 decisions over 12 checkpoints. Each model saw 104 wide, 104 actor, 104 tracked and 40 phrase trials. The 40 originals on 36 clips contain 4 before and 36 after questions. New annotations cover 16 NExT-QA and 16 Video-MME clips with different targets and balanced A–D positions in each direction. They were authored from visible global views without independent human adjudication. The 104 questions overlap the two reporting sets and are not direction-balanced as a whole.

OpenCV restores locally visible strips and indexes 128 views per video. Sheet one always shows the same 16 evenly sampled views. Sheet two shows 16 offset whole-clip samples (wide), a prior phrase-based window (phrase), a participant-aware window (actor) or that same window with conservative magnification (track). The actor comparison changes both context and window selection.

GPT-5.4 mini locates a reference in 64 views, verifies it in 16 denser views and seeds actor and object boxes. It receives neither labels nor options. OpenCV follows corners in both directions, rejects inconsistent motion and appearance changes, and falls back to the scene if the actor track ends. Boxes have no ground-truth identity checks. The locator is shared across answer models.

Each image trial has the same prompt across arms, with no answer-stage code execution. Abstentions and invalid answers score zero. Scoring uses final options after one higher-budget retry for 193 truncated Sonnet 4.6 and 23 Neon responses. The original responses are retained. Reasoning settings, precision, decoding and model sizes differ. Pooling weights checkpoints equally. Intervals resample clips 5,000 times, retaining all related questions and models. They exclude run-to-run and annotation uncertainty and have no multiple-comparison correction.

Estimated hosted spend is USD 16.03, including the locator, retries with logged usage and three pilots. Unlogged timeouts, taxes, account credits, Colab and earlier experiments are excluded. See usage.csv for token counts. Colab’s balance fell from 294.42 before GPU allocation to 289.81 after shutdown, a difference of 4.61 compute units. No active assignments remained. The Muse run uses the official INT4 GGUF with the direct user recipient prefix. The failed FP16 pilot and the formatting pilot are preserved separately. This is a study of the shared masked clips and reconstructed views. It is not an official benchmark score or a training result.