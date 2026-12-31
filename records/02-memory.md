# E05 | Do written observations help?

A short video can be hard to remember. We asked one reader to take notes, then let seven readers use those notes while looking at the same pictures as before.

## Data and question

NExT-QA contributed 117 questions on 90 videos with the 256-strip treatment. Video-MME contributed 102 questions on 34 videos from the forward vertical, 128-strip, 24-repeat release. We used supplied questions, choices and keys. Earlier model answers stayed out of the prompts. A narrower set of 40 event questions had 36 asking about after and just four about before. Some asked for explanations as well as order. We also built 32 probes separate from the 219 original questions.

## What we changed

We restored 16 views and arranged them on one numbered sheet. GPT-5.4 mini described each view without seeing the question. Every reader received the board alone and the board with the notes in time order. For the event questions and probes we also selected relevant notes and tried reversing the notes. No reader heard the audio or saw subtitles.

## How we checked order

For a probe with a reference event and two alternatives, the program compared their estimated positions. The rule chose a side only when the alternatives fell on opposite sides of the reference. A tie or missing match sent the decision back to the memory response. Other controls removed the option to decline, gave only a location or gave Claude more room to finish.

## What happened

Seven readers times 219 questions gave 1,533 decisions per method. With notes the correct count fell from 739 to 605. Declines increased from 405 to 695. NExT-QA lost 144 correct answers and Video-MME gained 10. One difference across the full panel would hide that split.

## What we kept

The saved notes make individual errors easier to inspect. Adding every note by default hurt this comparison. We tried finding the relevant part of the clip and showing the reader more pictures there. A later fix to the command-line tool recognized explicit starts and ends. It earned no credit in this run.

Evidence | README.md | memory.py | scores.csv | decisions.csv

# E06 | Is a close-up worth the extra pictures?

If a question asks what happened after a cup was thrown, perhaps the reader needs more views just after the throw. We compared that idea with spending the same picture budget across the full clip.

## What stayed fixed

We returned to the 40 original event questions on 36 clips. All seven readers saw the same choices. An initial board held 16 pictures. The main comparison gave the answering model 32 pictures in both conditions, with matching tile sizes. The search itself could read more. This was a development test on familiar clips.

## How the search worked

OpenCV reconstructed 128 times. GPT-5.4 mini saw 64 of them and the phrase after the direction word, without the answer options. It proposed a time. A second call saw 16 larger nearby views, without the first explanation, and checked the event. Both calls used the same model. An error in the first location could put the true event outside the second call's reach.

## How we spent the budget

For 26 visible events we used 32 consecutive samples. For 13 partial matches we spread the views over twice that span. One question referred to a boundary. We aimed to put the reference near picture 9 for after questions and picture 24 for before questions. This leaves more pictures on the side being asked about. The edges of a clip can force a shift.

## What happened

Out of 280 decisions, 16 pictures gave 122 correct, 32 spread evenly gave 128, and 32 chosen by the search gave 125. The difference against 32 even pictures was minus 1.07 percentage points. Repeatedly drawing whole clips gave a 95 percent interval from minus 6.56 to plus 5.02. Adding the verifier's note reduced the count to 89.

## What changed next

Starting from the 16-picture response and retrying skips gave 137 correct whether the second pass was even or focused. A retry itself mattered. Cutting the question into a short phrase could lose who performed the action. E07 kept the actor and global views.

Evidence | README.md | search.py | retrieval.csv | scores.csv

# E07 | What if we follow the right person?

A phrase such as “puts it down” can match several people. We tried preserving the subject of the question, following that subject locally and always keeping a view of the whole scene.

## Where the pairs came from

We kept the 40 original questions and added 32 different clips with two new questions each. In M004 the reference is a moon surrounded by dark clouds. One question asks about the earlier image, a red disc behind white writing. Its partner asks about the later image, a bird on a bare branch. These are authored choices from sampled views. The marked positions are examples of events, not measured boundaries.

## How we controlled the direction mix

The 104 questions now covered 68 clips. The full set still had more after questions. We also compared a balanced set of 36 before and 36 after. Across twelve readers this gives 864 decisions per method. We report the original and newly written questions separately because they differ in difficulty and construction.

## What we changed

All methods kept 16 global views and varied the next 16. One used a second wide view of the clip. Others searched by phrase, used the actor in the question, or added a magnified view of a tracked region. A shared GPT locator proposed positions. OpenCV followed distinctive image corners forward and back, checked how well nearby points moved together and compared appearance. A failed track could end. A missing reference returned the wide views.

## What happened

Wide views scored 518 of 864 and the tracked version 520. The change was plus 0.2 points, with a 95 percent interval from minus 2.0 to plus 2.5. On the original 40 questions, accuracy rose from 49.8 to 51.7 percent. On the new 64 it fell from 64.7 to 63.5 percent.

## What stayed uncertain

The tracker could follow a nearby patch without following the right person. We had no independent identity check. Qwen4 answered more often when given a video file. E08 tested how much that changed the outcome.

Evidence | annotations.psv | tracking.py | scores.csv | Findings.md

# E08 | Did video help Qwen4 reason or answer more often?

We repeated the open-model evaluation on an NVIDIA L4. The aim was to check whether a change of input format could rescue skipped questions and what errors that would cost.

## What we repeated

Six open checkpoints returned to E07's 104 questions. The clearest format comparison used Qwen4 35B-A3B. One input consisted of two chronological sheets of pictures. The other was a silent video made from 32 restored images at two frames per second. The choices and labels stayed the same. Sample times, image resolution, encoding and the instructions describing the input could all differ.

## How to read the retry

For each saved sheet response, keep an actual choice. If the reply declines or cannot be read, use the recorded video answer. We also replayed the reverse policy. Reuse of saved replies lets us work out what each policy would have done. It gives no new independent observations.

## What happened

Sheets yielded 36 correct, 6 wrong and 62 skipped out of 104. Video alone gave 62 correct, 15 wrong and 27 skipped. Switching to video gained 33 correct answers and lost 7. All 33 gains were on questions skipped on sheets. On the 36 questions attempted in both formats, sheets gave 32 correct and video 29. The model itself determines that subset.

## What a retry costs

Sheets followed by video on the 62 skips would use 166 calls. Those 62 extra calls gave 33 correct decisions, 8 wrong ones and 21 further skips. The final totals were 69 correct, 14 wrong and 21 skipped. Of 32 paired clips, sheets got both questions right on 6, video on 18 and the sheet-first policy on 21. Video first followed by sheets used 131 calls and gave 66 correct overall.

## What we learned

The better policy depends on the cost of an incorrect answer and an extra call. The gain in total correct answers came from covering more questions. Next we tested whether a model could write its own visual analysis when the task required precise event order.

Evidence | models.csv | routing.csv | routed_decisions.csv | routes.py
