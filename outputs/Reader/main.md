# Qwen answered four more questions correctly. Its event ordering still failed.

We gave the original and fine-tuned Qwen3-VL 2B the same 16 video frames for every comparison. With our latest harness, accuracy rose from **60 to 64 correct out of 128**. Both versions answered **18 of 43 sequencing questions** correctly. When we asked about the moments before and after the same event, the tuned model answered both parts correctly on **1 of 13 videos**.

[Inspect the exact frames and predictions · local archive](../../evidence/LOCAL.md) · [Review every error](failures.csv) · [See the training plan](design.md) · [Reproduce the analysis](README.md)

> **Decision.** Keep the original model as the reference. The small gain on mixed questions merits another test. This run gives us no clear evidence that Qwen learned to follow events more reliably.

## What did training change?

The harness picks which images to show. Qwen then chooses an answer. We changed how Qwen processes those images by adding trainable weights to its language attention layers. The frame selectors stayed fixed. We used a single checkpoint for every test and compared both models in the same process.

| How we picked 16 frames | Original | Fine-tuned | Fixed | Lost | Net change in percentage points | Paired 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Even spacing | 59/128 | 63/128 | 6 | 2 | +3.13 | 0.00 to +7.03 |
| Earlier simulation-trained harness | 62/128 | 65/128 | 4 | 1 | +2.34 | −0.78 to +5.49 |
| Latest harness with temporal adapter | 60/128 | 64/128 | 6 | 2 | +3.13 | −0.78 to +7.81 |

With the latest harness, accuracy went from 46.88% to 50.00%. The change was 4/128, or exactly 3.125 percentage points. The interval includes a small decline. We resampled 64 recordings 20,000 times, keeping both questions from a recording together. These intervals describe sampling variation within the study. We ran one training seed.

Holding the tuned reader fixed, the earlier harness gained two correct answers over even spacing. The latest gained one. Changing both the reader and the selector moved the score from 59 to 64. The paired interval for this combined change was −0.78 to +8.59 points. The two harnesses retain eight common views and choose eight others from a 128-frame index. The answering model sees two sheets of eight images, totaling 520 visual tokens. It does not watch the source video or hear audio.

## A strong answer-order effect

With the latest harness, only 10 of 128 answers changed. All ten moved away from B. Four became A and six became C. Six changes fixed mistakes, two introduced mistakes, and two replaced one wrong answer with another. Across all three methods, 26 of 27 changed responses moved away from B. The same questions recur across methods.

We kept the images and question fixed and rotated the three choices so that each answer appeared once under A, B and C. We mapped each prediction back to its meaning. We added this check after seeing the severe letter preference in the self-supervised validation run, before scoring real questions.

| Answer-order check on the latest harness | Original | Fine-tuned |
| --- | ---: | ---: |
| Correct across three orderings | 179/384 | 188/384 |
| Chose the same meaning all three times | 41/128 | 39/128 |
| Correct in all three orders | 26/128 | 27/128 |
| Repeated the same letter all three times | 13/128 | 15/128 |

Averaging across positions still favored the tuned reader by 2.34 points. The exploratory paired 95% interval was +0.26 to +4.43 points across 64 videos. There are still only 128 distinct questions. Letter preference alone may not explain the full gain, but the tuned model changed its answer meaning on **89 of 128** questions when the choices moved. We cannot attribute the gain to temporal reasoning.

## What still failed on real videos?

With the latest harness, the following counts compare exactly the same questions. Tags overlap. The 16 designated “before” questions all ask about letter order before a shuffle. The “after” questions cover different activities. These groups cannot establish which direction is harder.

| Published question or subset | Original | Fine-tuned |
| --- | ---: | ---: |
| Sequencing | 18/43 | 18/43 |
| Counting objects | 8/27 | 8/27 |
| Counting actions | 4/11 | 5/11 |
| Designated before questions | 6/16 | 6/16 |
| Designated after questions | 8/16 | 9/16 |
| Both questions on the 32 randomly selected videos | 29/64 | 33/64 |

All four net gains came from the random half. The 32 direction-enriched recordings contributed no net gain across their 64 questions. On the full set, **58 questions were wrong under all six combinations**. On 54 of them, every combination chose the same wrong answer.

### A backpack count that never recovered

[The first eight selected frames show a person picking up a notebook near a backpack · local archive](../../evidence/LOCAL.md)
[The last eight selected frames show another notebook being lifted and returned to the table · local archive](../../evidence/LOCAL.md)

On video_9906, the reference says one object went into the backpack and none came out. Both models answered five in and one out with all three selectors. In the first sheet, a notebook moves toward the bag. In the second, the person lifts another notebook above the bag and returns it to the table. A count requires distinguishing movement near the bag from a completed transfer. Neither model got either count right under any of the three answer orders with the latest harness. See v36x and v36y.

### A fix and a regression

On v16x, the original model chose the right shoe as the first object hit after launch. The tuned model correctly chose the white book. The tuned answer was correct in two of three option orders. On v03y, the question asked whether the final letters on the table matched the computer. Training changed the correct “no” to “yes.” Each reader got that question right in only one of three orders.

## Can Qwen answer both sides of an event?

We built 13 additional question pairs from published action intervals. Each pair used one video, one reference event and the same three choices. We changed only the requested direction. The correct option must change. We used the **first start** of each action, even when actions overlapped. These are exploratory questions derived from annotations, without independent human review. We kept them out of the 128-question score.

| Evidence | Correct individual answers, original → tuned | Both directions correct, original → tuned | Same answer to both, original → tuned |
| --- | ---: | ---: | ---: |
| Even spacing | 12 → 10 of 26 | 2 → 1 of 13 | 7 → 8 of 13 |
| Earlier harness | 11 → 10 of 26 | 3 → 1 of 13 | 5 → 8 of 13 |
| Latest harness | 11 → 10 of 26 | 2 → 1 of 13 | 6 → 8 of 13 |
| Explicit start frames in text | 8 → 8 of 26 | 1 → 1 of 13 | 8 → 8 of 13 |

With the latest harness, answers to paired “before” questions fell from 8 to 6 of 13. Answers to “after” questions rose from 3 to 4. On eight recordings at least one selected frame fell in each of the four action intervals. The tuned model missed 12 of those 16 questions. An interval hit does not guarantee that the action is recognizable at this resolution.

### When the question changed, the answer stayed the same

[Frames of a person showing an object, breaking it, putting something into a container and mixing · local archive](../../evidence/LOCAL.md)

On video_5495, the annotated starts were showing at frame 74, breaking at 112, putting something into a container at 281 and mixing at 435. What started closest before breaking? Showing. What started closest after? Putting something into the container. Both models chose showing twice. When we supplied the start frames in text, both chose mixing twice. See v19b and v19a.

The text check removes the need to recognize the actions, but still requires comparing numbers, understanding “closest” and choosing an option. The failure can arise after retrieval. A small test using one prompt cannot tell us whether the dominant cause is language, arithmetic, answer bias or model architecture.

*Evaluation frames from Google DeepMind Perception Test, videos 9906 and 5495, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We sampled, resized, labeled and grouped them.*
