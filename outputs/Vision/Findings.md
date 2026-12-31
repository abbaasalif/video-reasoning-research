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

## What changed in the visual features?

We started from the original Qwen3-VL 2B checkpoint. We updated the output of self-attention in the final visual block and the final projection that passes visual features to the language model. The language model and all other weights stayed fixed. Both learned layers changed. Their weight matrices moved by 1.66% and 2.49% of their starting norms, respectively.

Training used **943 exercises from 159 recordings** for two passes on an NVIDIA L4. We used the prior development split for comparability. One additional training recording supplied no usable exercise. We held out 216 exercises from 36 other recordings. The 158 optimizer steps took about 100 seconds excluding loading, validation and evaluation.

The model saw six separate crops per exercise. Frame positions gave the loss a way to identify the right moment. The network received no question text, class labels, answer letters or visible timestamps added by us. For a missing view, the scoring rule averages two visual representations. For a nearby view it uses the last representation. For continuation, it extends the last observed change by half a step. The learned model represents each frame, while the fixed rule combines frames.

| Held-out matching exercise | Simple pixel distance | Original Qwen | Tuned Qwen |
| --- | ---: | ---: | ---: |
| Fill a gap | 49/72 | 49/72 | 49/72 |
| Find the nearest view | 45/72 | 48/72 | 48/72 |
| Continue in the current direction | 47/72 | 45/72 | 45/72 |
| All exercises | 141/216 | 142/216 | 142/216 |

The update fixed four matches and broke four. Average matching loss fell from 0.911 to 0.870. That means the model gave the right match more probability on a geometric-average basis. It did not improve the number of correct top choices. On continuation alone the loss rose slightly, from 0.981 to 0.994.

When context ran forward and backward, each version found both correct continuations in 12 of 36 pairs. Pixel distance got 13 pairs right. The simple rule compared image pixels using the same interpolation or extrapolation as the feature scorer. The high pixel score suggests that visual similarity can solve many exercises. These results do not establish that the model learned to track object identity.

### A failure in reverse

[Three context frames and three candidate frames from a video with letter cards · local archive](../../evidence/LOCAL.md)

Read the top row from left to right. It runs backward through frames 535, 467 and 399. The next sampled moment is frame 332, at bottom right. The original model picked the middle candidate from frame 603. The tuned model picked the left candidate from frame 196. The printed letters are part of the filmed scene. They were never used as answer labels. We display six crops together here for readability. Qwen encoded each separately.

*Google DeepMind Perception Test, video_11339. We sampled and resized the images under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).*

## Does a small improvement in motion matching transfer?

After the development check, we added a stricter visual test on all 64 new videos. We removed the printed timestamps from evenly spaced frames. Each example showed the same candidates twice. Reversing the context changed which candidate should come next. The test uses no words or answer letters. Each recording contributed five pairs.

| Representation | Individual continuations correct | Both directions right | Same frame picked twice |
| --- | ---: | ---: | ---: |
| Pixel distance | 399/640 | 126/320 | 128/320 |
| Original Qwen | 410/640 | 128/320 | 108/320 |
| Tuned Qwen | 416/640 | 132/320 | 104/320 |

The tuned representation fixed 14 continuations and lost eight. The difference was **+0.94 percentage points**, with a 95% paired interval from −0.31 to +2.19 points. The small gain is compatible with sampling variation. It did not translate into better answers on the published questions.

[Motion results by time spacing](motion.csv) · [Raw motion scores](motion.jsonl) · [Development results](matching.csv)

## What to try next

1. **Use a task that requires following an identity over time.** Take unlabeled videos, hide a short interval and require the model to reconnect visible regions across it. Include similar-looking distractors from the same scene. Check tracks in both directions and omit uncertain matches. Reject training exercises that a single frame or a simple pixel comparison can solve reliably.
2. **Let the trained component see motion.** In this run Qwen encoded crops separately. A fixed formula compared the last two views. Train a small temporal module on ordered clips, then test it with identical frames shuffled or reversed. Keep the vision-only update from this run as a control.
3. **Separate ordering from reading a multiple-choice prompt.** On new recordings, have independent reviewers verify event times. Test the same queries using a sorted timeline, an unsorted timeline and a direct prediction of the event name. Compare with a deterministic time lookup. This would reveal whether the model can use an accurate timeline without relying on option position.
4. **Require transfer before deployment.** Repeat across training seeds, reserve recordings from another video collection, and compare with frozen Qwen using identical inputs. Measure paired direction success as well as published accuracy. Retain the original checkpoint until a gain survives these checks.

This experiment tested two visual layers in one 2B model. It does not show that a general harness has reached its limit or that broader model training is necessary. It does show why a lower visual matching loss alone is a weak criterion for selecting a video reasoning system.

## How we kept the comparison fair

We selected 64 full recordings from 3,539 eligible videos in the Perception Test validation split. Selection followed a seeded hash order. We excluded 324 previously used source IDs. The 64 MP4 hashes were distinct and absent from an inventory of 697 earlier file hashes. A second check compared visual fingerprints across 22,752 pairs. Even the most similar of the five pairs rechecked across time differed on 35% of fingerprint bits. Edited excerpts could escape this screen.

The recordings lasted 12.9 to 34.9 seconds, with a median of 21.0 seconds. They were unseen in this project's training and previous comparisons. All come from the same collection as the training videos. Some actions, people, locations and question templates may recur. Qwen's pretraining exposure is unknown.

For each video, the harness had 128 candidate frames. We kept eight common frames spaced across time and added eight more. We either spaced the extra frames evenly, chose them with the earlier simulation-trained selector or chose them with our latest external temporal adapter. The adapter and even spacing shared a median of 11 out of 16 frames. The selectors were fixed and had no access to the answer key.

Each Qwen version saw exactly the same 16 frames, in the same order, with the same timestamps, prompt and answer choices within each comparison. We used two sheets of eight frames totaling 520 visual tokens, without audio. This tests the model as deployed in our frame-based harness. Native video encoding, full-rate motion and free-form generation remain untested. We scored the most likely of three letters only at evaluation time.

The primary comparison uses the temporal adapter and the original question order. Each video contributed two published questions. The 95% intervals use 20,000 paired resamples of whole recordings. They reflect uncertainty from the sampled videos, with just one training run. Tag breakdowns overlap. Additional controls and the 14 event pairs are exploratory.

### Training details

The training signal came from the timing of the footage itself. For each exercise we derived the closest candidate time and compared the three visual matches using a cross-entropy loss at temperature 0.055. Similarity gave equal weight to a pooled image representation and the mean of 24 local token similarities. We penalized changes from the starting visual tokens using one minus cosine similarity.

We used AdamW with a batch of 12, a peak learning rate of 0.00004, ten warmup steps, cosine decay and gradient clipping at 1. Qwen ran in bfloat16, with optimizer updates on full-precision master weights. All four tensors received nonzero gradients in every step. Training accuracy measured during updates rose from 594/943 to 617/943 across the two passes. We used the final weights without selecting on test answers.

[Study design](design.md) · [Reproduction guide](README.md) · [Training log](steps.jsonl) · [Checkpoint details](hardware.json) · [Sources](sources.csv) · [Duplicate screen](duplicates.json)

Google DeepMind [Perception Test](https://github.com/google-deepmind/perception_test) provided the video, benchmark questions and original action annotations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We resized and sampled the images, added time labels for question answering and constructed separate event queries from the action intervals.
