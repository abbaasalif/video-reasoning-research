# E20 | Why replace an animation before testing it?

Our first generator could prescribe a sequence of lights on a turntable. We stopped before measuring any model. We keep the design because it explains why the physical simulator came next.

## What was built

The script described a rotating arrangement of four numbered positions. It scheduled red flashes and a central blue signal. Each clip contained 240 frames at 24 per second. The generator controlled the observations directly. A known event list made it possible to match a question to an exact answer without paying anyone to label a clip.

## What we planned to ask

Which pod flashed red immediately before the blue signal? Which flashed immediately after it? Which pod flashed twice in the entire recording? A light remaining on across several frames counts as one flash. The script was set up to change one event within a pair while keeping most of the scene stable.

## Why we moved on

A programmed light can test whether a sampler sees a short event. It does not test whether a small physical difference changes a sequence of collisions. We wanted a system where the answer would emerge from the motion of the objects. That would give us a second way to check the labels and keep the visual evidence separate from the measurements used to score it.

## Status

No evaluated reader, no accuracy denominator and no comparison belong to this entry. Zero correct would imply someone had taken a test. No one did. The code and generated material remain in the archive for provenance. E21 supersedes the prototype with a rigid-body simulation.

## A useful distinction

A simulator can supply an answer key for evaluation, exact measurements to help a reader, or just pictures for training. These are different uses. E21 deliberately gives some conditions the measurements. E22 learns one visual step from pixels. E23 and E24 try to learn a tool that does not need the marble-board rules.

Evidence | README.md | simulate.py

# E21 | If we know the exact moment, is the problem solved?

We let a physics engine determine the order of a race. Then we changed one starting position so slightly that the picture looked nearly the same but the correct answer changed.

## How a race was made

MuJoCo calculated the motion of four marbles among pins on a tilted board. Mitsuba rendered the images. We produced 112 frames at 40 per second. Physics ran at 1,600 steps per second. We estimated the first time each center crossed each gate and checked that running at twice the step rate gave the same answer. This checked the answer, not the precise crossing time.

## A pair to try

In r05 and r17, blue starts just 8 millimeters apart. Which marble finished immediately before yellow? In r05 the order was white, red, blue, yellow. In r17 yellow passed blue. The answer changes from blue to red. Qwen4 said red twice with even frames and blue twice with memory. It solved both with the event list.

## What the comparisons mean

There were twelve pairs, eight races per question type. The three types asked about the previous finisher, the next finisher or the longest time between gates. Twelve readers answered each. We tried the question alone, even spacing, adaptive views, reviewable memory, simulator-selected views, initials over the marbles and an exact written timeline.

## What happened

Out of 288 decisions, twelve evenly spaced pictures, twelve adaptive pictures and memory each scored 135. Thirty-six even pictures scored 136. Selecting twelve pictures with all crossings covered gave 141. Adding initials gave 134. The timeline gave 198. Requiring both races right changed 39 of 144 with twelve even views to 76 with the timeline.

## Why we kept going

In r12 GPT-5.4 mini chose the marble before blue when asked for the one after it, despite having the correct list. Time selection and comparison are different problems. Exact event text also assumes access to information a normal camera does not record. E22 tried to recover the list from pixels.

Evidence | protocol.md | cases.md | world.py | summary.csv

# E22 | Could a learned detector replace part of the simulator?

We wanted a written event record without reading the physics engine. The first learning target was deliberately small. Given one picture, find the parts that are moving.

## How we obtained training targets

For each of the 24 previous races we formed a background estimate by taking the middle value at each pixel across time. Changes from that background supplied approximate foreground labels. A network trained on 20 clips and used four separate clips for checks, keeping similar backgrounds together. It saw 2,280 training patches and 456 validation patches. No human outlines or simulator positions were used as targets.

## What learned and what stayed fixed

The detector had 23,553 adjustable values and trained for eight passes over the data. On validation patches the overlap of predicted and teaching masks rose from 0.033 to 0.910, where 1 means agreement everywhere. This is agreement with an approximate teacher. We still wrote the line detector, the color names, the rules for linking sightings and the rule for a crossing. The background calculation can use later frames.

## What we tested

We generated twelve new board layouts with two races each, changing camera, pins, surface, gates and lighting. One release change had to flip the answer in each pair. For the duration question, finishing last could not reliably stand in for spending longest between gates. The readers saw twelve even frames or one of three lists in the same format. The lists left out ranks, durations and the final answer.

## What happened

Across six hosted readers, direct gave 97 correct of 144. The original background-change method gave 130. The learned detector gave 132 and the simulator log also gave 132. Equal totals can come from different correct answers. The learned component added only two over the simpler method.

## Status and evidence

We stopped before testing open readers because most of this solution depended on marbles and gates. The 576 condition responses are recorded once. The scored table lives in the E23 folder. They are a separate race experiment. E23 removed the vocabulary and the crossing rules.

Evidence | protocol.md | learn.py | frozen/training.json | ../Transfer/race_diagnostic.csv

# E23 | Can we learn which pictures to remember?

Instead of detecting a named object, we tried to predict how much visual detail would be lost if one moment stood in for another. A single selection algorithm could then use that estimate on any clip.

## What we trained

Twenty-four rendered videos showed swings, falling blocks and gliding collisions, eight per family. For each video we sampled 512 pairs of images. A small network with 1,089 adjustable values learned from 12,288 pairs to predict the change in fine detail and edges using only inexpensive measurements from small images. It trained for 24 passes. It never received a question, name of an object or answer.

## The comparison that matters

We kept both endpoints and ten other views. One condition used even spacing. A second used a selection rule that minimized the cost of missing changes, estimated with raw pixel differences. The third used that same rule with the learned score. We fixed the pictures before attaching the question. All twelve readers returned to E19's 24 VSTAT videos. The test was new to the learned score, but familiar to the project.

## What happened

Out of 288 decisions, even spacing gave 124 correct, raw differences 142 and learned differences 128. The learned version fixed 18 and lost 32 relative to raw. On cup stacking, raw scored 15 of 48 and learned 7. In v109 the question asks which animal appears on the bottom cup. Both selections include frame 642. The next selected frame was 767 for raw and 863 for learned. Several other frames differed too, so we cannot blame just that gap.

## What the separate simulations showed

We also tested eight domino cascades and eight rotor scenes. Using the selected times to fill in missing positions reduced error on dominoes from 0.98 to 0.89 millimeters. On rotors error grew from 4.99 to 6.20. These were motion checks without questions.

## Why we changed the training target

Preserving fine detail need not preserve the object that answers the question. E24 added short tracks and asked the learner to predict what happened in a gap.

Evidence | protocol.md | train.py | freeze.json | paired.csv

# E24 | Do several learning tasks make better visual memory?

We tried to preserve motion and the identity of small image regions. An important comparison used the very same network before training. That helps distinguish learning from the selection procedure around it.

## What we trained

We reused the first 24 simulations from E23 and added 24 showing scattering, rolling behind a curtain and rebounds. The 48 clips contained 3,840 frames. OpenCV followed 52,224 short point paths. A path was trusted only where following it forward and back returned close to the start. The estimates can still be wrong.

## What the network practiced

It predicted how a patch would persist across a gap, which nearby patch belonged to it, what the missing middle looked like, how it would move next and when recalling an earlier view would help. A network with 45,154 adjustable values trained for 18 passes. The five scores influenced which moments were expensive to omit. The reader received just twelve time-stamped pictures and the question.

## Where we tested it

Four new VSTAT videos each covered blocks, page turns, hockey, coffee, packing and tightening. All 24 had new file hashes. The hockey items retained the supplied options. For numeric questions, the other three answers from the same family became distractors. Each family used each answer letter once. We compared even sampling, raw differences, the untrained network and the trained one.

## What happened

Across twelve readers the four scores were 85, 89, 91 and 103 correct out of 288. Training versus raw differences fixed 31 and lost 17. On the sixteen synthetic videos it rose from 64 to 78 of 192. On eight recorded videos both methods scored 25 of 96. There were seven fixes and seven losses there.

## Why this changed our test set

The recorded and synthetic groups also differed in activity. We cannot isolate realism as the cause. The gain justified testing the approach on a larger supply of real recordings, keeping the number of pictures sent to each reader fixed. E25 moved to the Perception Test.

Evidence | Methods.md | training.json | learner.py | subgroups.csv
