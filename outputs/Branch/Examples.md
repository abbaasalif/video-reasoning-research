# What the models could actually see

[Findings](Findings.md) · [Open the viewer · local archive](../../evidence/LOCAL.md) · [Results by question](per_question.csv)

These cases were selected after inspecting the results to illustrate distinct problems. The rates across all recordings are in the [tables](Tables.md). Each image below shows one of the actual input sheets. The linked full-resolution frames are for inspection only.

## A retrieved frame reveals a red mark

[What is the person concealing in their hand? · local archive](../../evidence/LOCAL.md) The choices are paper, coin and sign. The correct answer is sign.

| Method | Overview | Uniform | Physics pairs | Reader guided | Reviewer guided | Timeline |
| --- | --- | --- | --- | --- | --- | --- |
| Correct out of 12 | 1 | 1 | 8 | 8 | 10 | 0 |

Uniform sampling shows only part of the mark at frame 548 and then a floor at frame 586.

[Last eight uniform images, with an incomplete view of the palm · local archive](../../evidence/LOCAL.md)

The physics selector also keeps frame 548. It adds frame 553 at 19.94 seconds. The red cross on the person's palm is now visible. All six hosted models chose sign with this selection. Five had answered incorrectly on the uniform frames. This is a change a harness can plausibly make without changing the reader.

[Last eight selected images, with a red cross visible at bottom right · local archive](../../evidence/LOCAL.md)

Gemini's estimated interval begins at frame 557. The metric counts a miss even though frame 553 carries the answer. The time labels in this study are approximate.

## A lost view changes a count

[How many shapes did the person draw? · local archive](../../evidence/LOCAL.md) The benchmark key is four. The last cell in this first uniform sheet shows the paper facing the camera at frame 442.

| Method | Overview | Uniform | Physics pairs | Reader guided | Reviewer guided | Timeline |
| --- | --- | --- | --- | --- | --- | --- |
| Correct out of 12 | 0 | 5 | 1 | 1 | 6 | 6 |

[The four drawn shapes at 14.72 seconds in the final cell · local archive](../../evidence/LOCAL.md)

With physics selection the first sheet ends at frame 398, before the clear reveal. The next sheet begins at frame 501, after the paper is down. The action is still recognizable as drawing. The number of shapes is much harder to read. Four hosted models lost a correct answer.

[Physics selection before the page is displayed · local archive](../../evidence/LOCAL.md)

[Physics selection once the paper is lowered · local archive](../../evidence/LOCAL.md)

Gemini's interval spans frames 429 to 507. Frame 501 counts as a hit. The two examples show why a time hit cannot establish that the reader received sufficient evidence.

## Small objects survive in the source and disappear in the sheet

[How many letters changed position? · local archive](../../evidence/LOCAL.md) The answer is two. The scene is dominated by a person mixing food. In the upper right of the source image, toy blocks sit near the bowls. Compare [frame 716 before the shuffle · local archive](../../evidence/LOCAL.md) with [frame 803 afterwards · local archive](../../evidence/LOCAL.md). The two frames were in the physics selection.

| Method | Overview | Uniform | Physics pairs | Reader guided | Reviewer guided | Timeline |
| --- | --- | --- | --- | --- | --- | --- |
| Correct out of 12 | 3 | 3 | 4 | 2 | 2 | 4 |

[The letter blocks appear near the edge of the scene and occupy a small part of each tile · local archive](../../evidence/LOCAL.md)

The published action list marks a shuffle between 24.93 and 26.25 seconds. It does not identify the letters. Both independent review passes marked this question unclear. GPT-6.3 Astra answered zero across all ten methods. Higher-resolution observations are worth testing here. This example alone cannot establish how much an automatic crop policy would help.

## The timeline gives the answer away

[How often was the first action repeated? · local archive](../../evidence/LOCAL.md) The answer is two. The published list contains two claps, at 3.48–4.19 and 4.42–4.90 seconds, before the next action begins. A reader can count those entries even if the images miss both contacts.

| Method | Overview | Uniform | Physics pairs | Reader guided | Reviewer guided | Timeline |
| --- | --- | --- | --- | --- | --- | --- |
| Correct out of 12 | 3 | 1 | 2 | 2 | 1 | 6 |

[Was the device ever on? · local archive](../../evidence/LOCAL.md) The published list explicitly mentions turning something on and then off. Gemini 4 Neon changed from “I don't know” to “yes” with those annotations. A timeline can directly supply semantics that are difficult to recover from thumbnails. These cases explain why the timeline condition is a diagnostic with privileged information.

## The visual change is visible and some readers still miss it

[Did the light work? · local archive](../../evidence/LOCAL.md) The question suggests that the lamp may have failed. The uniform sheet shows it glowing blue from frame 99. Astra selected the unplugging explanation in the uniform condition. It chose the correct answer after the action text was added. Claude Sonnet 4.6 selected the unplugging explanation across all ten conditions.

| Method | Overview | Uniform | Physics pairs | Reader guided | Reviewer guided | Timeline |
| --- | --- | --- | --- | --- | --- | --- |
| Correct out of 12 | 8 | 4 | 4 | 4 | 5 | 6 |

[The table lamp turns blue across multiple observations · local archive](../../evidence/LOCAL.md)

This case warrants testing how models handle a misleading premise. The available outputs cannot distinguish a parsing error from a failure to bind the lamp to the action or a reliance on the wording of the question.

The recordings and annotations come from [Google DeepMind's Perception Test](https://github.com/google-deepmind/perception_test), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Frames were sampled, resized and timestamped. [Credits](sources.csv)
