# Before and after on a Colab L4

**The most useful change was giving Qwen4 a second way to see the clip when it declined to answer.** It solved both directions on 6 of 32 clips using wide sheets, 18 with video, and 21 when a sheet abstention triggered a video retry. That last figure comes from replaying the saved outputs. The gain came from answering more questions. The results do not establish an improvement in reasoning on questions the model already attempted.

**Tracking did not show a consistent benefit.** Across six open checkpoints, the tracked replay lost 11 net correct answers on the 64 matched questions per model. Ten of the eleven came from the “after” direction. Choosing a different time window appears more consequential here than adding magnification.

[Explore individual replies · local archive](../../evidence/LOCAL.md) · [Reproduction guide](README.md) · [All decisions](decisions.csv) · [Model revisions](models.csv)

## Qwen4 and the cost of retrying

The sheet format uses two chronological mosaics. The video format sends the same checkpoint a silent MP4 built from 32 ordered, restored JPEG samples at 2 fps. Its instructions describe video instead of sheets. Sampling positions, resolution, visual encoding and prompting differ. The labels and answer options stay fixed.

| Policy | Originals /40 | Before /32 | After /32 | Both /32 | Total /104 | Wrong | Skipped | Calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Wide sheets | 10 | 20 | 6 | 6 | 36 | 6 | 62 | 104 |
| Video | 15 | 26 | 21 | 18 | 62 | 15 | 27 | 104 |
| Wide first, retry with video | 18 | 28 | 23 | 21 | 69 | 14 | 21 | 166 |
| Video first, retry with wide | 17 | 26 | 23 | 19 | 66 | 17 | 21 | 131 |

**What changed.** Video alone gained 33 correct answers and lost 7 relative to wide sheets. All 33 gains followed sheet abstentions. On the 36 questions attempted in both formats, sheets scored 32 and video scored 29. That overlap is selected by the model. On the original 40, the gain of 5 answers has a wide 95% interval of −2.6 to +29.3 percentage points. On the 32 paired clips, both directions correct increased by 37.5 points, with an interval of +15.6 to +59.4.

**Routing.** Keep a substantive first answer. Retry only on abstention or invalid output. No label enters that decision. Of the 62 sheet abstentions, video supplied 33 correct answers, 8 errors and 21 further abstentions. This raised overall accuracy from 34.6% to 66.3%. The alternative video-first policy reached 63.5% with 35 fewer requests. A single video call reached 59.6%. Request counts exclude preprocessing and each input format has a different runtime. The two policies reuse measured answers and were evaluated after the original experiment. They require fresh validation on unseen clips.

**Dataset differences.** On the authored NExT-QA questions, wide, video and wide-first retry scored 11, 30 and 30 out of 32. On the authored Video-MME questions the figures were 15, 17 and 21. Each source has just 16 paired clips. On the 36 original NExT-QA items the same methods scored 8, 13 and 15. On the four original Video-MME items they scored 2, 2 and 3.

## What changed with actor retrieval and tracking

Every sheet trial kept 16 global samples visible. Its second sheet showed 16 offset whole-clip samples (wide), an earlier phrase-selected window, a participant-aware window (actor), or that same actor window with selective magnification (tracked). A shared GPT locator had previously inspected 64 views and verified the anchor in 16 denser views without options or labels. The OpenCV tracker followed corners in both directions, rejected inconsistent tracks and retained the scene when tracking failed. Identities were not independently verified. This run used the resulting frozen views.

| Set | Wide | Actor | Tracked | Tracked gains / losses vs wide | Change in points, 95% interval |
|---|---:|---:|---:|---:|---:|
| Original | 95/240 | 95/240 | 94/240 | 7 / 8 | −0.4 [−3.2, +2.6] |
| Authored pairs | 162/384 | 151/384 | 151/384 | 12 / 23 | −2.9 [−6.3, +0.8] |
| Before in pairs | 99/192 | 98/192 | 98/192 | 7 / 8 | −0.5 [−3.1, +2.6] |
| After in pairs | 63/192 | 53/192 | 53/192 | 5 / 15 | −5.2 [−10.4, 0.0] |
| Balanced mix | 194/432 | 193/432 | 192/432 | 14 / 16 | −0.5 [−2.5, +1.7] |

On the pairs, switching from actor to tracked fixed four answers and lost four. The loss relative to wide was already present in the actor window. The earlier phrase replay scored 102/240 on the originals. Tracked scored 94/240, a difference of −3.3 points [−6.5, −0.8]. These exploratory intervals do not correct for multiple comparisons.

### Correct answers by checkpoint

The four original columns are out of 40 each. The last three columns are out of 64, with one before and one after question on each of 32 additional clips.

| Model | Original wide | Phrase | Actor | Tracked | Paired wide | Actor | Tracked |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen2.5-VL 3B | 26 | 30 | 28 | 28 | 39 | 39 | 40 |
| Qwen3-VL 2B | 17 | 20 | 17 | 15 | 20 | 15 | 16 |
| Qwen3.5 4B | 10 | 10 | 10 | 10 | 8 | 5 | 7 |
| Qwen4 35B-A3B | 10 | 11 | 7 | 8 | 26 | 25 | 23 |
| SmolVLM2 2.2B | 11 | 12 | 13 | 13 | 21 | 22 | 21 |
| Muse Glimmer 1.5 30B | 21 | 19 | 20 | 20 | 48 | 45 | 44 |

### Where the direction breaks down

Each cell below counts clips out of 32. Both means that changing the direction produced the two distinct correct options. Repeated counts the same substantive choice in both directions. Skipped both includes invalid output. See [failure cases](failure_cases.csv) for individual responses.

| Model | Wide before | Wide after | Both wide | Both actor | Both tracked | Repeated wide | Skipped both wide |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen2.5-VL | 25 | 14 | 7 | 7 | 8 | 24 | 0 |
| Qwen3-VL | 12 | 8 | 2 | 0 | 0 | 13 | 13 |
| Qwen3.5 | 3 | 5 | 2 | 0 | 1 | 0 | 26 |
| Qwen4 | 20 | 6 | 6 | 4 | 3 | 0 | 11 |
| SmolVLM2 | 12 | 9 | 2 | 1 | 1 | 12 | 4 |
| Muse Glimmer | 27 | 21 | 17 | 13 | 13 | 13 | 0 |

- Qwen2.5-VL had the best original wide score and repeated the same option on 24 pairs. Single-question accuracy hides this failure to respond to a change of direction.
- Qwen3.5 abstained on 56/64 wide questions. Qwen3-VL produced all eight unparseable responses across the three paired image conditions. Skips and invalid outputs count as misses.
- Muse lost four correct “after” answers with tracking and stayed at 27/32 for “before”.
- For M024-013-3, Qwen4 declined to identify what followed filling a bottle with oil. Video recovered the keyed answer of applying glue to the cork. On M019, wide sheets solved both directions. Video chose a skeleton for “before” and abstained on “after”. The retry rule preserved the two correct sheet replies.

## Hardware, repeatability and limits

The runner started at 07:00:12 UTC on 24 December 2026 and finished at 07:41:43. The requested G4 was unavailable and Colab assigned an NVIDIA L4 with 23,034 MiB. Peak sampled memory was 21,240 MiB. The observed balance fell from 289.81 to 287.88 units. Shutdown showed zero assignments and zero units per hour. No plan change or new hosted API calls were made. The earlier hosted runs remain in the companion Actor study.

| Checkpoint and input | Earlier T4 | L4 | Changed responses | Correct T4 → L4 |
|---|---|---|---:|---:|
| Qwen2.5-VL | FP16 | FP16 | 5/352 | 232 → 230 |
| Qwen3-VL | FP16 | FP16 | 2/352 | 121 → 120 |
| Qwen3.5 | FP16 | BF16 | 11/352 | 62 → 60 |
| Qwen4 sheets | Q4_K_M | Q4_K_M | 39/352 | 115 → 110 |
| Qwen4 video | Q4_K_M | Q4_K_M | 10/104 | 65 → 62 |
| SmolVLM2 | FP16 | FP16 | 3/352 | 115 → 113 |
| Muse Glimmer | INT4 GGUF | NF4 with BF16 | 60/352 | 207 → 217 |

The two runs differed on 130/2,216 parsed replies. Each 352 includes four conditions on the originals and three on the pairs. These are correlated trials. Qwen4 used llama.cpp b13681 with a Q8_0 vision projector, reasoning disabled and partial CPU offload on both accelerators. Summed Qwen4 request time fell from 1,805 to 294 seconds on sheets and 989 to 236 seconds on video, excluding setup. Hardware, batching, CPU placement and numerical precision can vary. Muse also changed the checkpoint artifact and inference engine. These comparisons cannot isolate a GPU effect on accuracy.

The originals include 4 before and 36 after questions on 36 clips. The additional 32 clips have mirrored questions with identical options and different targets. Correct positions are balanced across A–D within each direction. These questions were authored from the sampled views without independent human adjudication. The 72-question balanced mix combines the 40 originals with 32 authored before questions, so question source and direction are confounded. The full 104 are unbalanced. All analyses use the private reconstructed views. These are exploratory results on a subset, with no official benchmark or training claims.

Open models used direct greedy answers capped at eight tokens. No model could execute code at answer time. A fixed parser scored valid letters. The 95% percentile intervals use 5,000 paired bootstrap resamples by clip, retaining related questions and models. They do not capture label uncertainty or variation between reruns.

**Next test.** On held-out clips, compare the wide-first video retry with a second identical sheet call under a matched budget. Include a time-reversed version with independently checked targets, and report both-directions accuracy, abstentions and wrong answers separately. This would help distinguish additional visual coverage from sensitivity to order.
