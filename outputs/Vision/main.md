# Can Qwen learn to read motion from frame timing alone?

**This fine-tune did not improve video question answering.** With our latest harness, original Qwen3-VL-2B answered 66 of 128 questions correctly. The same model with two visual layers updated got 62 right. It improved slightly on a task that asks which frame comes next, but both versions got both directions right on just **1 of 14** before-and-after question pairs.

The experiment separates two jobs. A harness selects frames to show the model. The model must then work out what happened. To test the second job, we changed how Qwen represents images and sends those representations to its language model. We froze the language model and fed both versions identical evidence. Training used frame timing alone, with no question text or answer letters.

[Inspect the answers and frames · local archive](../../evidence/LOCAL.md) · [Review every remaining error](failures.csv) · [Reproduce this run](README.md)

## Comparing the same frames

We tested 64 short real videos that had never been used in this project. The table shows correct answers out of the same 128 published Perception Test questions. Each row uses a different method to select 16 frames. “Fixed” and “lost” count questions that changed from wrong to right or vice versa after tuning.

| Frame selection | Original | Tuned | Fixed | Lost | Change in percentage points | 95% paired bootstrap interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Latest harness with temporal adapter | **66 (51.6%)** | **62 (48.4%)** | 0 | 4 | −3.1 | −6.3 to −0.8 |
| Earlier simulation-trained harness | 64 (50.0%) | 63 (49.2%) | 1 | 2 | −0.8 | −3.9 to +1.6 |
| Even spacing | 62 (48.4%) | 60 (46.9%) | 4 | 6 | −1.6 | −6.3 to +3.1 |

The latest harness with the original model scored highest here. Relative to even spacing it fixed five mistakes and introduced one. With tuned Qwen, the latest harness matched the original model's evenly spaced score. It is worth keeping the original model as our baseline.

**How certain is the drop?** On the primary comparison only five choices changed. Four became wrong on four separate recordings, and one switched between two wrong answers. A bootstrap resamples only observed outcomes, so it cannot create a gain when none occurred. A two-sided exact test that swaps model names within each recording gives *p* = 0.125. This run shows no benefit and leaves uncertainty about the size and direction of the effect on other videos.

Two new errors, [v25x · local archive](../../evidence/LOCAL.md) and [v31x · local archive](../../evidence/LOCAL.md), tied the correct answer for the highest score at bfloat16 precision. We used the first maximum throughout. Choosing the last tied option instead gives 66 versus 63. Giving tied choices equal credit gives 66 versus 62.5. Removing [one question with duplicate distractors · local archive](../../evidence/LOCAL.md) gives 66 versus 62 out of 127.

### Did one of the two learned layers help?

We restored one weight matrix and its bias at a time after joint training. With only the visual attention update active, Qwen got **63/128**. With only the projection update active, it got **61/128**. Neither beat the original 66. These are tests of the jointly learned weights. Training each layer separately could produce different results.

[Matched comparisons](comparisons.csv) · [Ties and exact test](uncertainty.json) · [Sensitivity checks](sensitivity.csv)

## Where the model still fails

**Both versions missed 59 questions with every frame selector.** On 55 of those 59, all six runs gave exactly the same wrong answer. The full test includes 105 descriptive questions, so overall accuracy alone tells us little about temporal reasoning. Here are selected overlapping benchmark tags using the latest harness.

| Published question type | Original | Tuned |
| --- | ---: | ---: |
| Sequencing | 6/20 | 5/20 |
| Counting actions | 3/9 | 3/9 |
| Counting objects | 7/21 | 6/21 |
| Identifying spatial relations | 16/23 | 13/23 |
| Discovering patterns | 0/5 | 0/5 |

### A change that was visible in the frames

[Video 7107, question v57x · local archive](../../evidence/LOCAL.md) asks what changed while the camera looked away. Compare the table at frame 89 with frame 332. The green-handled peeler changed angle. The orange spatula was already present at the start. Original Qwen selected the rotated peeler. Tuned Qwen said someone added the spatula. **The same regression happened under all three frame selectors.** On the latest harness, enabling only the projection update also produced the error.

[The first eight frames show the peeler and spatula before the camera turns away · local archive](../../evidence/LOCAL.md)
[After the camera returns the peeler has changed angle and the spatula remains · local archive](../../evidence/LOCAL.md)

*Actual model inputs from Google DeepMind Perception Test, video_7107, sampled and grouped under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).*

### An ordering error that survived every change

In [the backpack video · local archive](../../evidence/LOCAL.md), the annotated order was book, book, power bank. All six runs put the power bank second. Neither model answered correctly under any of the three option orders with the latest harness. The hand and bag partly hide the objects during insertion. This example leaves open whether the failure occurred during object recognition or during ordering.

A narrower gain appeared on [a repeated action · local archive](../../evidence/LOCAL.md). With evenly spaced frames, tuning corrected the final count from two to three. Both harnesses already got it right with original Qwen.

## Before and after require two different answers

We generated two questions per eligible clip from published action intervals. Each pair has identical images, options and reference action. Only “before” and “after” change. The correct choices must differ. We compare first starts, even when events overlap. These 28 additional probes have no independent human review and are separate from the 128 published questions.

| Input | Before | After | Both right | Same answer twice |
| --- | ---: | ---: | ---: | ---: |
| Original, latest harness | 5/14 | 8/14 | 1/14 | 10/14 |
| Tuned, latest harness | 6/14 | 8/14 | 1/14 | 8/14 |
| Explicit start frames in text, either model | 3/14 | 2/14 | 1/14 | 11/14 |

The additional correct “before” answer came from [a cooking video · local archive](../../evidence/LOCAL.md). Tearing began at frame 72, pouring at 402, mixing at 698 and hitting at 800. Asked what began just before mixing, the original chose tearing and tuned Qwen correctly chose pouring. [Asked what began just after mixing · local archive](../../evidence/LOCAL.md), both chose tearing. The selected frames include each annotated interval, but the hitting action is difficult to recognize in the stills. Across all pairs, the tuned model missed seven of the 16 individual questions where frames touched all four intervals.

With explicit start frames and no images, the two models produced identical scores on every question, as expected with frozen language weights. They got **5/28** right and selected the last option 21 times, though it was correct only six times. This exposes a failure even when the times are supplied. Prompt format and choice bias could also explain some of it. The experiment cannot assign a fixed fraction of errors to reasoning versus perception.

[Event intervals and responses](event_audit.csv) · [Pair scores](pairs.csv) · [Text-only prompts and scores](timelines.jsonl)

## How much did Qwen use the video?

We kept the question fixed and replaced the frames with a different recording. Correct footage raised the original model from 53 to 66 correct and the tuned model from 51 to 62. Swapping videos changed only 37 and 40 answers, respectively. Of the tuned model's 66 errors, 47 stayed the same under the swap. Some questions share plausible answers across videos. This check measures sensitivity to evidence and cannot prove that an unchanged answer ignored the frames.

On the 20 sequencing questions, the original and tuned models scored 6 and 5 with the right video, versus 7 each with unrelated footage. That small subset gives no evidence of a sequencing advantage from the chosen frames.

We also rotated answer positions twice while keeping the video fixed. Only 54 of 128 original responses and 53 tuned responses kept the same meaning across all three orders. Correct answers in all three orders dropped from 39 to 35. Across 384 presentations, the totals were 194 versus 184. These are repeated presentations of the same 128 questions.

[Video swaps and answer changes](behavior.csv) · [Option order](order_summary.csv) · [Per-question results](items.csv)
