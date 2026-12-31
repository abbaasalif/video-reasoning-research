# How video models use evidence across frames

This is a text record of the 30-slide presentation from December 28, 2026. It predates E31–39. What was proposed at the time is part of the history. Use the [full report](../paper/main.pdf) and [study index](README.md) for the later tests and current conclusions.

The slide order, text, speaker notes and 300 table cells were checked against the native presentation. This transcript follows the saved object order, which can differ from reading across columns. Photographs, charts and decoration remain in the original and local slide copies. A reference to a picture may require that copy. No slide was changed for this archive.

The presentation simplified some tasks for explanation. Its figures are historical summaries. Use the [audited comparisons](../evidence/comparisons.csv) for individual denominators.

## 1. Can AI tell what happened first?

We want AI to follow events in new videos using just a few carefully chosen frames.

**Speaker notes**

A single picture shows where the marbles are now. It cannot tell us which one crossed a line first. We are testing whether a general video tool can help an existing model answer questions about order, timing and change.


Sources
Project simulation, Physics/preview42.png. MuJoCo rigid-body simulation and Mitsuba rendering.
Research motivation: REVEAL, Appendix B.3, pp. 24–25. <https://arxiv.org/pdf/2602.11244v2#page=24>
Yu et al., VSTAT, visual state tracking. <https://arxiv.org/pdf/2606.03920>

## 2. Which went into the backpack first?

The problem

The brown wallet or the black headphones? Try answering from these eight pictures

Read left to right, starting at the top. The time under each picture tells you how many seconds have passed.

What the model sees

We took eight still images, called frames, from a 22-second video. About three seconds pass between frames.

What it might miss

Both objects start on the table. A hand can move an object into the bag between two pictures.

Video frames from Google DeepMind’s Perception Test, CC BY 4.0. We sampled, resized and labeled the frames.

**Speaker notes**

Ask the audience what they can infer and which image they would want to see next. The original question asked for the order of all six objects. We use the first two here to explain the problem. We scored models only on the original question.


Sources
Inquiry/questions.json and records/v07.json. Item v07x, original video_6367, overview sheet.
Pătrăucean et al., Perception Test, Google DeepMind. <https://github.com/google-deepmind/perception_test>  <https://creativecommons.org/licenses/by/4.0/>

## 3. The wallet went in first

The problem

Now look at four frames from the first six seconds of the same video

We picked these four frames by hand. The full test asked models to put all six items in order.

At about 2 seconds

In the top right picture, the hand moves the wallet into the bag. The headphones are still on the table.

At about 4 seconds

In the bottom left picture, the hand picks up the headphones. They leave the table after the wallet.

Google DeepMind, Perception Test, CC BY 4.0. We selected four frames from video 6367 and resized them for this example.

**Speaker notes**

We chose these four frames by hand to illustrate what useful evidence looks like. They are not a new model trial. The project asks whether software can make that choice automatically, across activities we did not anticipate.


Sources
Inquiry/questions.json and Inquiry/keys.json, v07x. The full answer is wallet, headphones, cream tube, diary, book and cloth bag.
Google DeepMind Perception Test, video_6367, frames 0, 70, 130 and 160. <https://github.com/google-deepmind/perception_test>  <https://creativecommons.org/licenses/by/4.0/>

## 4. Can software find the moments a model needs?

Our goal

We want one system that works on new videos without special rules for each activity

01

Choose what to show

We built software around the AI model. We call it the harness. Its frame selector scans the video and picks a few images to show the model.

02

Ask the model to decide

The model sees the selected frames and the question. Even if the harness finds both objects, the model still has to work out which moved first.

03

Keep the test fair

First, show 16 evenly spaced frames. Then let the harness pick 16. If better choices help, the same model should get more questions right.

We trained the frame selector separately. The AI models that answered questions stayed the same.

**Speaker notes**

In the backpack example, we would like the system to find the moment when the wallet enters the bag without a special rule for wallets. The harness can inspect many more images than the answering model receives. We control the final frame count so that more images alone cannot explain a gain.


Sources
Inquiry/Methods.md describes the two requests for extra views. Tempo/Methods.md describes the frame selector, encoder and common frame budget.
Tempo/design.md and Tempo/paired.csv define the matched comparisons and how we count changes in correctness.

## 5. Changing the frames made little difference overall

Main finding

We compared two frame selectors on 64 new videos. Each picked 16 images per question

800 vs. 801

The models got 800 answers right with our earlier selector and 801 with our new one.

We asked each of 12 models the same 128 questions. That gave us 1,536 answers for each way of choosing frames.

What changed?

The new selector fixed 75 mistakes. It also turned 74 correct answers into mistakes. That left one extra correct answer overall.

For now, we would use evenly spaced frames. They gave us 805 correct answers without training a selector.

Latest study on 64 Perception Test videos. Each model saw 16 frames per answer. Slides 10–13 explain the comparison.

**Speaker notes**

A frame selector is the part of our software that chooses what to show. The result compares two versions of that software on exactly the same videos. The small difference gives us no reliable reason to replace evenly spaced frames as the default. The following examples show why the effect can go either way.


Sources
Tempo/accuracy.csv, Tempo/paired.csv and Tempo/Findings.md. We resampled videos, keeping all readers and both questions together. The change was +0.07 percentage points, with a paired 95% interval from −1.69 to +1.89.

## 6. What if we give the model the exact times?

Where mistakes happen

In 24 simulated races we knew when each marble crossed a line. We tested 12 models

We asked which marble crossed first and how long it took to travel between lines.

| What the model saw | Correct | Accuracy |
|---|---|---|
| 12 evenly spaced frames | 135 | 46.9% |
| 36 evenly spaced frames | 136 | 47.2% |
| 12 frames at crossings | 141 | 49.0% |
| A list of crossing times | 198 | 68.8% |

Giving the model the crossing times helped far more than giving it extra pictures. A model can see a crossing and still struggle to tell exactly when it happened.

Marble race study. Each row counts 288 answers. The simulator supplied the times. We do not have those times for ordinary videos.

**Speaker notes**

MuJoCo simulated rigid bodies and Mitsuba rendered the footage. The direct comparison with verified times corrected 83 answers and lost 20. The 95% interval for the gain was 16.32 to 27.78 percentage points. Selecting event frames alone gave an interval from −1.39 to +5.90 points. The models did not extract the verified log themselves.


Sources
Physics/Findings.md, The experiment and evidence supplied. Physics/paired_changes.csv, direct to event and direct to timeline.
Image from Physics/preview29.png.

## 7. A second look helped the model spot a change

Test 1. Let the model choose

What changed on the table while the camera was pointing away?

Start with eight frames

We showed Claude Sonnet 5.6 eight evenly spaced frames and asked where it wanted a closer look.

Next, let it request more frames

It asked for four frames as the camera returned, then four from just before it turned away.

What the model answered

Even spacing led it to say someone added a spoon. After two requests, it correctly said the spoon and oil bottle moved.

Video frames from Google DeepMind’s Perception Test, CC BY 4.0. We sampled, resized and labeled the frames.

**Speaker notes**

The model saw no choices during planning. On each turn it could choose a time window or the full clip. On the second turn it could also request a crop. A final fresh call received the 16 frames and the answer choices. Blind learned sampling and even spacing within the requested ranges also solved this example.


Sources
Inquiry/trials.csv and keys.json, v04x, Claude Sonnet 5.6. Original video_8094. First window E, second B.
Pătrăucean et al., Perception Test, Google DeepMind. <https://github.com/google-deepmind/perception_test>  <https://creativecommons.org/licenses/by/4.0/>

## 8. A closer look can hide the rest of the action

Test 1. Let the model choose

How many different actions did the person repeat during the video?

Where Qwen4 looked

Qwen4 used all eight extra frames on just 1.5 seconds of the video. Only the eight pictures at the top show the full sequence.

How the answer changed

With 16 evenly spaced frames, Qwen4 gave the right answer, three. When it picked where to look, it answered two.

Three models lost a correct answer on this question. None gained one.

Video frames from Google DeepMind’s Perception Test, CC BY 4.0. We sampled, resized and labeled the frames.

**Speaker notes**

This is a possible retrieval failure. The model spent its extra frames on one short interval. We cannot infer exactly what it saw or counted from its final choice. Across the full study, the longest unseen gap averaged 14.34% of clip duration with interactive selection and 8.20% with uniform selection.


Sources
Inquiry/items.csv, trials.csv and records/v02.json. Item v02y, video_3441. Inquiry/intervals.csv. The question on the slide paraphrases the original.
Pătrăucean et al., Perception Test, Google DeepMind. <https://github.com/google-deepmind/perception_test>  <https://creativecommons.org/licenses/by/4.0/>

## 9. Letting models choose added 5 correct answers in 640

Test 1. Let the model choose

Ten models each answered 64 questions about 32 videos. Every method showed 16 frames

| Who chose the frames? | Correct | Accuracy |
|---|---|---|
| We used even spacing | 382 | 59.69% |
| Software alone chose the frames | 388 | 60.63% |
| Model picked a time, then even spacing | 387 | 60.47% |
| Model picked a time, software picked frames | 387 | 60.47% |
| We reused a different question’s frames | 384 | 60.00% |

+0.78 points

Against even spacing, letting the model request frames fixed 34 mistakes and cost 29 correct answers.

The 95% interval ran from −1.88 to +3.44 percentage points. We could not rule out a small loss.

Software alone got 388 right. Could we train it to pick frames that make a bigger difference?

Inquiry study on Perception Test. Two Gemini runs stopped early. The appendix reports the results for each model.

**Speaker notes**

The primary analysis specified 12 models. Two Gemini endpoints stopped early, so this is an exploratory complete-model comparison. We sampled 32 recordings from 3,779 eligible recordings using a fixed seed, with no task filtering. The paired bootstrap resampled whole recordings 20,000 times. Equal presentation counts do not imply equal compute.


Sources
Inquiry/protocol.md and Methods.md, selection, control paths and budget. Inquiry/accuracy.csv, contrasts.csv and coverage.csv.
Inquiry/overlap.json and boundary.json. Project history checks cannot establish whether a foundation model saw the clips in pretraining.

## 10. We taught the software to fill gaps in video

Test 2. Train the frame selector

Could learning what happens between frames help it choose which ones to show?

How it learned without labels

We hid short stretches of video. A small network predicted missing details from nearby frames. The video itself gave us a way to check the prediction. We call this self-supervised learning.

| Order during training | Prediction error |
|---|---|
| Random order | 0.995 |
| Original or reverse order | 0.904 |

What we trained

We call this network a temporal adapter. It learned from 80 earlier videos and 88 groups of simulated scenes. It helps pick eight frames to add to eight fixed views.

Did the order matter?

Training in sequence cut prediction error by 9.2% on 64 new videos. Would those better predictions help the model answer questions?

Tempo study. We measured the average squared error in the missing visual features. A smaller number means a better prediction.

**Speaker notes**

We trained a 112,480-parameter network on frozen DINOv3 features. The ordered model saw both forward and reversed sequences. It could use the context on both sides of a gap. At test time it used the visual features to select eight views beyond eight shared anchors. Only the resulting images and prompt reached the answering model.


Sources
Tempo/Methods.md and Tempo/training.json describe 168 training groups, 40 validation groups and 1,400 updates per fit.
Tempo/reconstruction_summary.csv and Tempo/Transfer.md. On 64 new videos, interpolation scored 0.953. The ordered model beat shuffled training on 58 recordings. Its separate offset prediction error was higher, 0.684 versus 0.618.

## 11. The new selector caught a brief appearance

Test 2. Train the frame selector

How many times did the person show an object to the camera? The correct answer was seven

Earlier selector, top image

The jump from 21.23 to 24.40 seconds skipped the sixth appearance. Only 1 of 12 models got the count right.

New selector, bottom image

Look at the fourth frame. At 22.20 seconds a hand holds a dark object. All seven events now appear. Four models got the count right.

In another clip, both caught all seven events, yet correct answers fell from 11 to 7.

Google DeepMind, Perception Test, CC BY 4.0. Each image shows the last eight frames we sent, with timestamps.

**Speaker notes**

Read each sheet left to right. In the fourth image of the first row, the adapter catches the sixth presentation. Other selected frames also changed, so we cannot attribute the three extra correct answers to frame 666 alone. A frame inside every event still leaves the reader to decide whether two appearances belong to one event.


Sources
Tempo/Examples.md and Tempo/per_question.csv. Cases v08x and v55x both ask for a count of seven. We chose these examples after scoring.
Tempo/intervals.json and Tempo/records/v08.json. The images come from the actual input sheets for v08x. Google DeepMind Perception Test, <https://github.com/google-deepmind/perception_test.>

## 12. Better predictions barely changed answer accuracy

Test 2. Train the frame selector

We asked 12 models two questions about each of 64 new videos. Each answer used 16 frames

| How we chose the frames | Correct | Accuracy |
|---|---|---|
| Even spacing | 805 | 52.41% |
| Earlier selector | 800 | 52.08% |
| Visual features without extra training | 812 | 52.86% |
| Adapter trained in random order | 796 | 51.82% |
| Adapter trained in sequence | 801 | 52.15% |

+0.07 points

Compared with the earlier selector, the new one fixed 75 mistakes and introduced 74.

The 95% interval ran from −1.69 to +1.89 percentage points. The results allow a small loss or gain.

In two more tests, models chose a time window. The new selector scored 791 and the earlier one 806.

Tempo study. Each method produced 1,536 answers. We estimated uncertainty by resampling whole videos 20,000 times.

**Speaker notes**

We kept eight anchor images and varied the other eight. Each reader saw the same questions and answer choices across methods. The raw, shuffled and ordered versions used the same coverage rule. The small gain over the old selector fell short of our three-point threshold. Uniform spacing remains the simplest default.


Sources
Tempo/accuracy.csv, Tempo/paired.csv and Tempo/design.md. The paired difference uses unrounded counts. The adapter scored 0.72 points below raw features, with a 95% interval of −2.21 to +0.85.
Tempo/Diagnostics.md. Each guided pair shared one planning call. Invalid plans led to unguided selection. We counted 16 invalid answers across seven methods as incorrect. Dropping invalid pairs left the primary difference unchanged.

## 13. Most mistakes persisted across all seven methods

What still goes wrong

Could another set of frames help the same model answer the same question?

540 of 735

mistakes with the new selector also occurred with every other method.

In 464 cases, the model chose the same wrong answer all seven times. Showing it different moments did little to change its decision.

110 of 128 questions

At least one model always got each of these questions right, while another always got it wrong.

This gives us a reason to test what the model learns from the pictures it already has.

Tempo study. Five methods showed the same images across models. Two let each model choose a segment. A correct guess is possible.

**Speaker notes**

Some models answered correctly even with sparse evidence. Others missed under every selection. Both guessing and image preprocessing could contribute. Across videos, the correlation between improved reconstruction over interpolation and improved accuracy over the frozen selector was 0.003. This does not establish that a new model architecture is necessary.


Sources
Tempo/failures.csv, Tempo/reader_spread.csv, Tempo/transfer_intervals.csv and Tempo/Diagnostics.md. The 95% interval for the correlation was −0.26 to +0.25.

## 14. Can training help Qwen read the same frames?

Next experiment

We would start with Qwen3-VL 2B, an open model we can fine-tune ourselves

| Version of Qwen | Selector | Frames |
|---|---|---|
| Original | Earlier | 16 |
| Fine-tuned with LoRA | Earlier | 16 |
| Original | New | 16 |
| Fine-tuned with LoRA | New | 16 |

We would give the original and trained models identical images for each comparison.

What would change?

Fine-tuning gives a model more practice. A method called LoRA lets us train a small set of new weights while keeping Qwen’s original weights fixed.

What would it practice?

Which frame fits a gap in the video? Is this the same object after a hand covers it?

Proposed experiment. So far we have trained only the software around the answering model.

**Speaker notes**

The four rows form a two-by-two test of the reader and the selector. For each row, keep visual tokens, answer order and decoding fixed. Start with rank-8 LoRA updates to language attention. Use a separate run to test the multimodal projection. A second training task could match an object across occlusion. Remove clocks and frame numbers, randomize alternatives and reject ambiguous matches.


Sources
Tempo/Tuning.md describes the proposed experiment. The original Qwen training framework is at <https://github.com/QwenLM/Qwen3-VL/tree/main/qwen-vl-finetune.>
Hugging Face PEFT guide to low-rank adaptation, <https://huggingface.co/docs/peft/main/conceptual_guides/lora.>

## 15. How we will know what helped

Next experiment

Can the model follow the order of events in a video it has never seen before?

01

Test on unfamiliar videos

Use fresh recordings with an equal mix of before and after questions. Include cases like the backpack, where an object disappears from view.

02

Check what the pictures show

Ask reviewers to pick frames that clearly show the answer. If both versions improve with those frames, we need to change what the harness shows.

03

Compare the two models

A gain on identical frames would support fine-tuning. If both models fail, give them a verified list of events to test reasoning separately.

The latest study asked only three explicit “after” questions and no “before” questions. We still need a balanced test.

**Speaker notes**

Keep the new evaluation independent of the 64 videos used here. Include questions the video cannot settle. Compare the two readers on the same pixels with each selector. If both succeed with event records but fail on verified views, investigate visual interpretation. Failure on the timeline calls for a separate reasoning check. Neither outcome on its own proves that the architecture must change.


Sources
Tempo/items.csv and Tempo/Findings.md. Only three question stems used the word after. None used before. These counts describe wording, not all temporal skills.
Tempo/Tuning.md and Tempo/design.md. The fine-tuning comparison is a proposal. No model training results appear on these final two slides.

## 16. Appendix and detailed results

17–19

Combining frames

When does the order of events matter?

20–22

Tracking events

Can tools keep track of moving objects?

23–25

Learning from simulations

Do gains carry over to real videos?

26–28

Choosing where to look

Which models benefit from a closer look?

29

Training the selector

How did we train the earlier selector?

30

Results by model

How did each of the 12 models do?

**Speaker notes**

Use this guide to find the evidence behind each part of the main story. The studies use different videos and questions. Compare methods within each study.


Sources
Project reports in Replication, Order, Execute, Timeline, Physics, Identity, General, Transfer, Continuity, Chronicle, Pulse, Inquiry, Branch and Tempo.

## 17. Reading a word across four pictures

Combining frames

We showed a quarter of the scene at a time. Software stitched the four views into one image

Four partial views

Combined image

| Model | Grid | Combined |
|---|---|---|
| GPT-5.4 mini | 14 | 29 |
| Claude Sonnet 4.6 | 21 | 24 |
| Qwen2.5-VL 3B | 12 | 29 |
| Qwen3-VL 2B | 8 | 18 |

Each model tried 32 tasks. It read words, decoded invented strings or counted shapes.

Source: Project mosaic pilot, inspired by REVEAL, Appendix B.3.

**Speaker notes**

This was an independent synthetic extension of the mosaic experiment in REVEAL. The system supplied the reconstruction. This comparison does not test whether a model could write the code.


Sources
REVEAL, Appendix B.3, Figure 12, pp. 24–25. <https://arxiv.org/pdf/2602.11244v2#page=24>
Replication/summary.csv, grid and opencv rows. Images from Replication/data/M09.

## 18. A single picture loses the order of events

Combining frames

Which color crossed a line just before or after a flash? We tested fixed and moving lines

| Input or tool | Fixed gate | Moving gate |
|---|---|---|
| Masked frames only | 34 | 25 |
| Model-written Python with OpenCV | 49 | 31 |
| Python with strategy hints | 52 | 23 |
| Gap filling and tracking | 57 | 34 |

Correct answers out of 192 per column, across eight models.

The effect varied by model

With a moving gate, tracking raised Sonnet 4.6 from 2 to 17 correct out of 24. Sonnet 5.6 fell from 20 to 15.

What the code did

OpenCV is a tool for analyzing images. Sorting the crossing times from a tracker solved 20 of 24 moving trials.

Source: Project motion reversal and gate experiments. The rule used a known definition of a crossing.

**Speaker notes**

In the harder mask study, reversing a sequence preserved the combined pixels and flipped the answer. The gate study tested whether a model could use ordered inputs or write its own analysis. The rule had advance knowledge of the event definition.


Sources
Hard/README.md, motion and endpoint controls.
Order/Findings.md, Matched comparison. Order/Tables.md, moving-gate model results.

## 19. Most gains came from answering skipped questions

Combining frames

Eight models answered 104 before and after questions from NExT-QA and Video-MME

53.1% to 59.7%

The harness could ask again with a closer view or use event times to rule out choices. It kept most first answers.

| What changed | Answers |
|---|---|
| Skipped, then correct | +56 |
| Wrong, then correct | +3 |
| Correct, then wrong | −4 |
| Net gain across 832 attempts | +55 |

On the 650 questions that models answered the first time, the harness fixed three errors and introduced four.

Source: Project study of executable temporal reasoning on 68 videos. These tests used a development set.

**Speaker notes**

Direct answers scored 442/832, and the hybrid scored 497/832. In separate experiments, adaptive close-ups scored 125/280 versus 128/280 with more uniform views. Tracking people scored 520/864 versus 518/864 on balanced before and after questions. Better localization also had small effects when compared with a previous retry.


Sources
Execute/Findings.md, Real video and nonanswers. 68 masked videos, including 32 matched question pairs.
Adaptive/README.md, Main result. Actor/Findings.md, balanced mix. Intervals/Findings.md, 494/832 visual-search retries versus 490/832 point-based retries.

## 20. Can models reason from a list of events?

Tracking events

We checked times against the video, then asked the same 256 questions four ways

| Model | Frames | Time order | Shuffled | Lookup |
|---|---|---|---|---|
| GPT-6.3 Astra | 254 | 256 | 256 | 256 |
| Gemini 4 Neon | 256 | 256 | 256 | 256 |
| Claude Sonnet 5.6 | 255 | 256 | 256 | 256 |
| GPT-5.4 mini | 64 | 104 | 78 | 252 |
| Qwen4 35B-A3B | 82 | 71 | 59 | 247 |
| Muse Glimmer 1.5 | 55 | 112 | 83 | 256 |

Correct answers out of 256 per model. Shuffling kept each timestamp intact.

Finding an event by time

GPT-5.4 mini missed 152 questions on the ordered list. Given the exact time to check, it recovered 151 of them.

Following changes

On a harder 192-row task, verified subtotals helped Sonnet 4.6 track changes in ownership. It rose from 2 to 22 correct out of 24.

Source: Project timeline and changing-ownership tests. The ownership task used a separate set of questions.

**Speaker notes**

The lookup question removes the need to select an event by its relation to another event. The harder ownership task is a separate text-only experiment. Code supplied four subtotals for each key, leaving the model to combine them and compare totals.


Sources
Timeline/Findings.md, What changed when perception was removed? Six of 12 checkpoints shown. Timeline/main_residuals.csv.
Depth/Findings.md, 192-row ownership test. The independent solver verified all generated answers.

## 21. Could a model follow one cup through a shuffle?

Tracking events

The tracker kept several possible paths for each cup and checked them forward and backward

| Method | Rotating | Filmed | Total |
|---|---|---|---|
| Direct answer | 25/72 | 21/72 | 46/144 |
| Tools only | 41/72 | 17/72 | 58/144 |
| Memory and sampling | 56/72 | 22/72 | 78/144 |
| With adapted guidance | 57/72 | 22/72 | 79/144 |

We tested 12 models on six rotating games and six filmed games. Each method used the same clips.

32 of 33

extra correct answers came from rotating tables. In filmed games, hands hid the cups during swaps.

Changing the instructions added just one correct answer over memory and sampling.

Source: Project identity study using VSTAT shell games. The tracker used knowledge of the task.

**Speaker notes**

The earlier multiple-path tracker improved from 25/56 to 39/56 final positions. On the earlier 12-clip comparison, adapting the harness yielded 55/144 versus 52/144 direct. The upgraded comparison here used a new direct run and a specialist tracker. Do not subtract scores across the two runs.


Sources
Yu et al., VSTAT, <https://arxiv.org/pdf/2606.03920.> Shell/Findings.md, candidate paths and verification.
Compare/Findings.md and Identity/Findings.md, Results. Two clips had appeared in demonstrations. Results without demos are in Identity.

## 22. 36 evenly spaced frames led across six new tasks

Tracking events

We tested 12 models on 24 clips, including cup stacking and Morse code, with no task-specific rules

Correct answers out of 288

What the model could do

It could write Python or use built-in visual tools. Memory let it save two views and replace them after review.

Why frame count matters

Memory beat 12 evenly spaced frames by 17 answers. It fell four short of 36 evenly spaced frames.

Source: Project generalization study. The methods used one to four model calls. Both frame baselines used one call.

**Speaker notes**

The six activities were cup stacking, funnel ball, keyboard, Morse flashes, number pad and shuffle puzzle. The adapted version used sampling settings and instructions selected on separate development clips. Model calls differed by condition. We therefore needed a comparison with the same number of views and turns.


Sources
General/Findings.md, What was tested and overall scores. General/protocol.md, frozen conditions.
VSTAT dataset, <https://huggingface.co/datasets/nyu-visionx/vstat.>

## 23. Could we teach the tools with simulated videos?

Learning from simulations

We trained the tracker and frame selector while keeping the answering models unchanged

Learning to follow an object

We simulated 48 clips with different objects and camera motion. A tracker learned which patches likely showed the same object by matching motion forward and backward.

Learning to choose a frame

The selector learned to pick frames that help reconstruct missing views. It trained on 40 simulations. We held out eight to test that selector.

Source: Project simulation studies. The tracker used all 48 simulations. Only the frame selector held out eight.

**Speaker notes**

MuJoCo produced the motion and Mitsuba rendered the images. The tracker used optical flow as a noisy signal. The later frame selector learned from 10,000 examples across whole frames and random regions. Neither component trained on benchmark answers or task labels. Pretrained components included a detector trained with COCO annotations.


Sources
Continuity/Methods.md, Training data. Illustration from Transfer/check.jpg.
Pulse/Methods.md, Simulation and objective. Inquiry/Methods.md and training.json, selector training and holdout split.

## 24. Simulation gains did not carry over consistently

Learning from simulations

We stopped training before each test and compared methods on the same clips within each study

| Test set | Reference method | Learned method | Net change |
|---|---|---|---|
| 24 unfamiliar clips | Pixel changes, 142/288 | Learned changes, 128/288 | −14 |
| 16 synthetic clips | Pixel changes, 64/192 | Visual memory, 78/192 | +14 |
| 8 recorded clips | Pixel changes, 25/96 | Visual memory, 25/96 | 0 |
| 36 real recordings | Earlier selector, 234/432 | Persistent memory, 224/432 | −10 |

On the eight recorded clips, visual memory fixed seven answers and lost seven. The follow-up on 36 new recordings also showed no clear advantage.

Source: Transfer, Continuity and Chronicle studies. Each fraction counts correct model answers. Each study used 12 models.

**Speaker notes**

The first test compared simple pixel differences with a learned estimate of change. The next two rows split a single 24-video study by video source. The last study added time-aware memory across 36 new real recordings, with a paired difference of −2.3 percentage points and a 95% interval from −6.0 to +1.6. Do not combine these denominators.


Sources
Transfer/Findings.md, Selection rule. Continuity/Findings.md, Evaluation set. Chronicle/Findings.md, persistent memory versus previous selector.

## 25. Better tracking did not guarantee better answers

Learning from simulations

On 48 new real videos, we compared six ways to choose 12 frames for each of 12 models

| Frame selection | Correct | Accuracy |
|---|---|---|
| Uniform spacing | 287 | 49.8% |
| Pixel changes | 296 | 51.4% |
| Earlier tracker | 280 | 48.6% |
| Motion and color | 293 | 50.9% |
| DINOv3 features | 292 | 50.7% |
| DINOv3 with two bursts | 278 | 48.3% |

Tracking the same object

DINOv3 describes images with numbers. Matching these descriptions helped the tracker link 17.6% of views of the same object, up from 1.1%.

Missing the event

Two short bursts used half the frames. In one glass shuffle, the bursts focused on lifting the glasses before and after the swap.

Source: Pulse tracking study. Each method produced 576 answers. A link connects two observations of the same object.

**Speaker notes**

The feature extractor represents image patches so the tracker can compare appearances across time. Of 12,453 eligible links, detections covered both endpoints on 2,752. DINOv3 preserved 2,193. Comparing bursts against DINOv3 without bursts gave 31 wins and 45 losses. The earlier tracker was Chronicle.


Sources
Pulse/scores.csv, all-model rows. Pulse/Findings.md, Localization remains limiting and Glass shuffle r46.
Pulse/object_links.csv and Pulse/contrasts.csv. Perception Test, <https://github.com/google-deepmind/perception_test.>

## 26. Four models gained, five lost ground and one tied

Choosing where to look

Each model answered 64 questions with evenly spaced frames and again with frames it requested

| Model | Uniform | Interactive | Change |
|---|---|---|---|
| GPT-5.4 mini | 37 | 39 | +2 |
| GPT-6.3 Astra | 55 | 54 | −1 |
| Claude Sonnet 4.6 | 41 | 42 | +1 |
| Claude Sonnet 5.6 | 50 | 55 | +5 |
| Qwen2.5-VL 3B | 33 | 36 | +3 |
| Qwen3-VL 2B | 37 | 36 | −1 |
| Qwen3.5 4B | 34 | 32 | −2 |
| Qwen4 35B-A3B | 35 | 34 | −1 |
| SmolVLM2 2.2B | 26 | 25 | −1 |
| Muse Glimmer 1.5 30B | 34 | 34 | 0 |

Results by model group

The four GPT and Claude models gained seven answers in 256. The six open models lost two in 384. Both estimates have wide uncertainty.

Two incomplete runs

Gemini Flash Lite scored 36 and 32 on 48 matched questions. Neon stopped before final answers. Both finished our later test on 64 videos.

Source: Inquiry model runs. We kept partial Gemini data separate and counted no missing response as a wrong answer.

**Speaker notes**

The 12-model estimate remains unknown. Gemini 3.5 Flash Lite saved 569 of 640 responses and Gemini 4 Neon saved 265 of 640. There are 71 and 375 missing requests respectively. These endpoints do not enter the ten-model comparison. Open models ran on an NVIDIA L4, including quantized Qwen4 and Muse.


Sources
Inquiry/accuracy.csv, coverage.csv and contrasts.csv. The complete hosted group gained 2.73 percentage points with a 95% interval of −2.34 to +8.20. The open group lost 0.52 points with an interval of −3.13 to +1.82.

## 27. Did each question lead to more useful frames?

Choosing where to look

Each video had two questions. We tried giving the model the frames it picked for the other question

210 of 320

model and video pairs produced different images for the two questions.

When the images differed, the model got 273 of 420 answers right with its own frames and 269 with the other question’s frames.

Three extra answers

Across all 640 answers, the intended requests scored 387 and the swapped requests scored 384. That small difference could reflect chance.

Some models rarely changed their first choice. Qwen2.5 picked the first gap 62 times out of 64. Muse picked the second gap just as often.

Source: Inquiry paired replay. Ten models each saw 32 recordings with two questions per recording.

**Speaker notes**

Swapping tests whether one question benefits from its own evidence. It does not require questions to concern unrelated events. On the 220 identical-media repeats, only one prediction differed. The overall paired change was +0.47 percentage points with a 95% interval from −2.34 to +3.28. The changed-image subset is descriptive.


Sources
Inquiry/routing.csv, behavior.csv, trials.csv and contrasts.csv, active versus swap.

## 28. A closer look still left the water temperature unclear

Choosing where to look

What can you say about the temperature of the water being poured?

The model found the pour

GPT-6.3 Astra asked for a closer look at the pot and cup. It answered “hot.” The official answer was “cold.”

What the images establish

The frames show the pouring action. They give little direct evidence of temperature. Nine of ten models missed this item in all five conditions.

Video frames from Google DeepMind’s Perception Test, CC BY 4.0. We sampled, resized and labeled the frames.

**Speaker notes**

This example illustrates a limit of diagnosing temporal reasoning from answer accuracy. Keep the official key for scoring. In an independent audit, ask reviewers whether the available images support a unique answer. Across all 640 model and question pairs, 198 missed all five conditions.


Sources
Inquiry/items.csv and trials.csv, v31x, video_2388. Inquiry/routing.csv, all_wrong count.
Pătrăucean et al., Perception Test, Google DeepMind. <https://github.com/google-deepmind/perception_test>  <https://creativecommons.org/licenses/by/4.0/>

## 29. Can one more frame distinguish two explanations?

Training the selector

We tested two ways to train the system that chooses which frames a model sees

Reconstructing missing details

In our first test on 32 videos, the selector chose views that helped reconstruct hidden visual features. We measured how much each method reduced the error.

| Frame selector | Error reduction |
|---|---|
| Even spacing | 43.2% |
| Learned selection | 47.7% |

Distinguishing two histories

We then simulated pairs of scenes where similar objects moved in different orders. The selector learned to find a frame that showed the difference.

Results on 48 new real videos

The selector got 703 of 1,152 answers right. Even spacing got 706. This is the earlier selector we tested against the temporal adapter.

Sources include the Inquiry reconstruction study and the Branch study on 48 Perception Test videos.

**Speaker notes**

The two studies measured different outcomes. The table shows a reduction in visual reconstruction error. The second study measured answer accuracy across 12 models. Against uniform sampling, the simulation selector fixed 57 answers and lost 60. We then asked whether learning from real as well as simulated sequences would help.


Sources
Inquiry/transfer.json and Inquiry/Methods.md describe the visual coverage test on 32 videos.
Branch/Findings.md and Branch/paired.csv report a change of −0.26 percentage points, with a 95% interval from −2.69 to +2.08.

## 30. The largest gain came from Gemini 4 Neon

Results by model

Correct answers out of 128 for each model with the earlier and new frame selectors

| Hosted models | Earlier | New |
|---|---|---|
| GPT-5.4 mini | 56 | 61 |
| GPT-6.3 Astra | 106 | 104 |
| Claude Sonnet 4.6 | 67 | 63 |
| Claude Sonnet 5.6 | 91 | 91 |
| Gemini 3.5 Flash Lite | 73 | 69 |
| Gemini 4 Neon | 106 | 114 |

The six hosted models gained 3 answers overall. Neon got 113 with visual features alone.

Open models lost 2 answers overall. Qwen4 fixed 7 errors and lost 7 correct answers.

Tempo study. Each row compares the same model with two selectors. Image processing and decoding differed across models.

| Open models | Earlier | New |
|---|---|---|
| Qwen2.5-VL 3B | 55 | 52 |
| Qwen3-VL 2B | 44 | 44 |
| Qwen3.5 4B | 49 | 48 |
| Qwen4 35B-A3B | 58 | 58 |
| SmolVLM2 2.2B | 45 | 46 |
| Muse Glimmer 1.5 30B | 50 | 51 |

**Speaker notes**

Neon gained eight correct answers over the simulation selector and only one over raw DINOv3 coverage. The latter interval includes zero. These exploratory comparisons cannot tell us which model would benefit most on another collection. The earlier incomplete Gemini runs belong to the separate Inquiry study.


Sources
Tempo/accuracy.csv and Tempo/paired.csv. The six hosted models went from 499 to 502 correct out of 768. The six open models went from 301 to 299.
Tempo/inventory.csv and Tempo/Methods.md. All models finished all seven methods. The open models ran on an NVIDIA L4. Qwen4 and Muse used quantized weights.
