# E25 | Can a longer memory keep the same object in view?

If one glimpse is not enough, a tracker might remember a region's speed and appearance until it returns. We asked whether doing so would help choose twelve useful views of a real recording.

## A new source of video

We selected 36 separate Perception Test validation recordings and one three-choice question each. We balanced the supplied camera flag and answer positions within action counting, change detection, collisions, event recall, object permanence and sequencing. Two unflagged clips still showed glass shuffling. These were new recordings of a familiar activity.

## What we trained

From the 48 E24 simulations we made 201,055 examples. Each asked a small model to distinguish a later view of the same tracked point from alternatives. OpenCV provided approximate matches. Gaps ran from 0.02 to 3.84 seconds. We varied playback rate and added panning, zoom with rotation and jitter alongside a fixed camera. A two-dimensional image shift only approximates a moving camera.

## What changed

A short version linked adjacent sightings. A persistent version kept velocity, older appearance and possible returns across gaps. Each selected twelve pictures before seeing the question. The reader saw those pictures and times, never the tracker records. In r06, which asks about the first launch, the persistent selection jumped from frame 71 to 109. The marked launch spans frames 75 to 81.

## What happened

Across 432 answers from twelve readers, even spacing scored 223, raw change 235, E24's earlier selector 234, short memory 227 and persistent memory 224. Only 640 of 9,069 annotated links had matching detected boxes at both ends. Among those 640, short memory kept the correct identity for 443 links and persistent memory for 131.

## Where the tracker broke

In a separate check with the correct boxes, many new identities expired after 0.6 seconds, before the next sparse observation. Setting a short artificial time step restored many links. E26 changed the way boxes were proposed and compared, then tested whether a few fast bursts could catch brief events.

Evidence | Methods.md | scores.csv | tracking_summary.csv | tracker.py

# E26 | Better tracks, fewer moments seen

We changed both object detection and how sightings were linked. We also tried spending half the picture budget on two short bursts. These changes addressed different failures and needed separate controls.

## What we trained

A pretrained object detector proposed boxes. Its categories were discarded, but it had already learned from labeled COCO images. DINOv3 supplied visual descriptions of small regions. That image model stayed fixed. We trained six weights for comparing sightings on 90,190 examples from 48 simulations. A second fit used motion and color without the two DINOv3 distances. Both fits used the same noisy point tracks.

## What we measured on 48 new recordings

Of 12,453 annotated links, only 2,752 had a matched detection at each end. Counting all links, the old tracker kept 1.06 percent, the new motion and color version 17.67 percent and the version with DINOv3 17.61 percent. The last kept 2,193 links. Most of the increase came with changes shared by both new versions. A detector that misses one endpoint places a hard limit on later matching.

## How the bursts worked

Six global views remained, including both endpoints. We looked for local movement after compensating for camera motion and took two groups of three pictures. Each group used a center and nearby moments roughly 100 to 290 milliseconds away. Readers saw twelve ordered stills, with no access to the tracks.

## What happened

Across twelve readers and 576 answers, raw differences scored 296, motion 293, DINOv3 292, the older tracker 280 and DINOv3 with bursts 278. Of 325 annotated action intervals, ordinary DINOv3 selection reached 205 at least once. Bursts reached 159. They reached 69 intervals twice, up from 59, while the average largest gap grew from 4.00 to 6.46 seconds.

## The next question

In r19 the bursts used nine pictures before the first of four marked launches. They missed every launch. We next let the reader ask where to spend its extra pictures.

Evidence | Methods.md | tracking_summary.csv | pulse.py | scores.csv

# E27 | Can the reader ask for a better view?

Two questions about the same video may need different evidence. We let the answering model choose where to look and compared that choice with the request made for the other question.

## What the reader did

Each of 32 new recordings had two three-choice questions. The reader saw eight overview pictures, asked for a time range, received four more and inspected them. It could then ask for another interval or a region of the image. Four more pictures brought the total to sixteen. The final answer came from a fresh request. The planning turns cost extra.

## What the selector learned

We reserved eight of the earlier simulations to check the new score and used forty for training. The inherited tracker had seen all 48. For each of 10,000 sets we hid some observations and estimated them from the closest retained views. A small network learned which next picture would reduce the average error most. It had 449 adjustable values. It saw no question text. The reader supplied the question-dependent part by choosing a region or time.

## What happened

Ten readers completed all conditions, giving 640 answers per condition. Even spacing scored 382. Learned selection without a question scored 388. Interactive requests scored 387 with even spacing inside the selected range and 387 with learned ranking. Using the partner question's choices of evidence gave 384. The learned interactive method fixed 34 answers and lost 29 against uniform. Its change of plus 0.78 points had a 95 percent interval from minus 1.88 to plus 3.44.

## A better picture can answer the wrong question

On v02y, Qwen4 concentrated both requests on the paper between 9.55 and 11.05 seconds. Uniform got the count of three. Interactive returned two. In a later check, learned selection reduced the error in reconstructing hidden visual features more than even spacing on all 32 clips on average across gaps. That score measures visual similarity, not the answer.

## Missing runs

Gemini credit exhaustion left 249 of 320 final answers for Flash-Lite and zero for Neon. We excluded both from the matched ten-reader table. E28 changed what the selector was trying to learn.

Evidence | Methods.md | accuracy.csv | coverage.csv | retrieval.py

# E28 | Which view would separate early from late?

The previous selector preferred an image that represented many others. An image of an empty table might do that beautifully and still tell us nothing about when the hand moved.

## What we changed

For each training window we imagined seven different timings of the same movement. They shared endpoints. We asked how much an extra view could reduce uncertainty about which visual state occupied hidden moments. A small network learned to rank candidate times from visual distances and timing. It had 1,185 adjustable values and trained on 10,000 sets from forty simulations. On eight held-out simulations it beat the previous score on all eight and simple novelty on six.

## Where we tested it

We excluded 116 previously used real recordings and selected 32 new ones, each with two questions. We indexed 148 times, kept eight overview images and let the reader request four additional pictures twice. The uniform comparison kept those eight anchors and filled gaps at preset offsets. We also reassigned the menu letters and replayed the selections made for the other question about that recording.

## An example of late evidence

In v09x the choices were never connected, connected during the video or already connected at the start. The first eight pictures showed the socket empty at 0 and 5 seconds and connected by 14.99. Qwen4 requested about 20 to 25 seconds and then a close view of the upper left. Every extra picture came after the change. The fixed selection included the hand near the socket at 12.16 seconds. The reader correctly chose connected during the video there. With close views it kept its initial answer of already connected, despite the early evidence.

## What happened

With twelve readers, eight overview pictures alone scored 503 of 768. Uniform sixteen scored 489, interactive selection 487, reassigning menu letters 490 and using the partner question's pictures 478. The main method fixed 49 answers and spoiled 51 compared with uniform. Its simulation advantage did not produce the intended real-video gain.

## Which record to use

The original 576 and updated 640 answers per condition are incomplete snapshots. The completed revision has 768. Count these once. Next we generated physically different alternatives instead of playing the same motion at different speeds.

Evidence | Methods.md | gain_training.json | accuracy.csv | contrasts.csv

# E29 | What if the world itself changes?

Two scenes can share a start yet differ in who moved or which path an object took. We trained a selector to look where two such histories would be easiest to distinguish.

## How the alternatives were made

MuJoCo moved six bodies on a table. Two runs shared the initial scene, camera and distractors. The other history could change a path, a moving object or the order of movements. We made 48 training pairs and 16 test pairs. Half the tests reserved a curved path. Each history had 40 rendered frames.

## What learned

The training calculation knew both histories. It estimated how much an extra picture would improve the choice between them for an ideal observer under an assumed noise level. The small selector saw only one history. It learned from visual distances and time. On the simulated test its chosen picture improved that theoretical score by 5.35 points versus 2.48 for even selection. These are expected gains under the assumed noise model.

## What happened on real recordings

Twelve readers answered two questions on each of 48 fresh videos. Uniform sixteen scored 706 of 1,152. The trained method scored 703, with 57 fixes and 60 losses. Shuffled targets gave 697. Editing timing on earlier simulations gave 682 and editing earlier real recordings gave 695. A reader request gave 695. An interval selected by Sonnet 4.6, also one of the readers, gave 701. It saw 48 thumbnails and the options. A separate Gemini review was used only for evaluation.

## What helped in particular cases

On v03x, a sign was concealed in a hand. One of twelve readers got it from uniform pictures and eight from the physics selection. Across the panel, adding published action intervals to uniform pictures reached 764. These descriptions can reveal the action or its count. On the sign question they gave zero correct.

## Why include real training data next?

After reducing each video to forty times, adjacent visual descriptions changed about eleven times more on the real recordings than on the paired simulations. Camera motion, lighting and appearance also affect this measure. It cannot tell us that objects moved eleven times faster. E30 added real clips to training.

Evidence | Methods.md | learn.py | paired.csv | Transfer.md

# E30 | Does training on real motion close the gap?

We put a small network on top of a frozen image model. It could combine information across time and select pictures for any reader. The readers themselves stayed unchanged.

## Where the training data came from

We trained on 168 groups. These were 48 paired physical scenes, 40 earlier rendered clips and 80 earlier real recordings from E27 to E29. Each paired scene counted once. We held out 40 groups to check this fit and reserved 64 new Perception Test recordings for answering questions. Earlier evaluation clips now contributed to training. They cannot be counted again as new tests.

## What the network practiced

DINOv3 described each image. We blanked short stretches of those descriptions and added noise to visible ones. A 112,480-parameter network tried to restore missing descriptions and predict the descriptions four steps earlier and later. A second copy trained after scrambling the times. Both used 1,400 updates. Neither used a question, answer or action interval. Some training clips ran backward, so the task rewarded continuity without always teaching the original direction.

## What happened

Each reader answered 128 questions, two per recording. Out of 1,536 decisions, uniform scored 805, the frozen E29 selector 800, raw visual coverage 812, scrambled training 796 and the trained adapter 801. Asking the reader to guide the older selector gave 806. Giving the same guidance to the adapter gave 791. Each condition supplied sixteen pictures.

## What changed for individual questions

Against the earlier selector the adapter fixed 75 and lost 74, a gain of 0.07 percentage points. The 95 percent interval ran from minus 1.69 to plus 1.89. On v08x the question asked how often a person showed objects to the camera. The key was seven. Correct readers rose from one to four. Such examples coexist with losses elsewhere.

## Why change the reader?

Four studies had now compared learned selection with sixteen spread-out views on separate real panels. None showed a one-point gain. We kept uniform sampling as a reference and tried changing how one open model interprets the same pictures.

Evidence | Methods.md | temporal.py | accuracy.csv | paired.csv
