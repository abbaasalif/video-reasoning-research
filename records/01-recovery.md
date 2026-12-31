# E01 | Can four partial views make one picture?

A reader sees only a corner of the picture at a time. If the corners together reveal everything, does the reader still need help?

## What the reader saw

The generator made 32 pictures, each 384 pixels square. Eight contained words, eight contained made-up strings and sixteen contained shapes. In half the shape scenes some shapes crossed the borders between quarters. Each of four lossless frames uncovered a different quarter. Every other pixel was black. The order was top left, top right, bottom left and bottom right. In the video file each frame lasted half a second.

## Try one

M01 asks for the eight letters in SUNLIGHT. M03 uses KAVUNELY, which is hard to guess from a dictionary. M02 requires the pair 2,3 for two red circles and three blue squares. An object that straddles a border still counts once.

## What we changed

We compared the sequence with one partial view, a grid, an intact picture and repeated complete views. A short OpenCV program kept the brightest value at each location in each color channel. Because zero marked missing data and the picture stayed still, it recovered the source exactly. We also asked models to write code, and separately gave GPT a menu of operations we had written.

## What happened

Using the recovered still raised GPT-5.4 mini from 12 to 29 correct out of 32. Qwen2.5-VL rose from 15 to 29 and Qwen3-VL from 13 to 18. GPT scored 16 with a matched text menu and 32 with callable functions that included a color counter. The first short code response ended at the token limit. In the M01 strip test the retried program missed 110,592 pixels and the guided version missed none. Both failed when pixels were absent.

## Why we changed course

These were our own examples inspired by the Sequential Mosaic Test. GPT saw ordered images, Qwen also had a video path, Claude ran through a command-line client and Gemini saw grouped boards. The interfaces differed. We repeated the same scenes through direct provider interfaces in E02 before attributing differences to the models.

Evidence | data/manifest.json | summary.csv | program_scores.csv | functions_trial.py

# E02 | Does the way we offer a tool matter?

A model can name an operation in a sentence or select it from a formal list of functions. Would the choice of interface change its answer on exactly the same picture?

## What stayed fixed

We reused every E01 picture and key. Claude Sonnet 4.6 and Gemini 3.5 Flash-Lite each received 416 scored trials over 32 cases and two coding requests. Gemini also received the 32 original two-second video files. We requested two frames per second. We could verify the decoded files locally, but could not see which frames the provider processed internally.

## Try one

Imagine a blue square that touches two quarters of M02's kind of picture. Counting blue fragments in each view and adding them can give two. Joining the views before counting can give one. A tool may do exactly what it was asked and still be the wrong one to choose.

## What we changed

For the matched comparison the instructions stayed the same. One version parsed the whole reply as a tool name. The other let the provider return a structured function call. The menu could combine pixels, put views in a grid, count connected colored regions after combining, or add per-frame counts. A fresh request received the selected result and answered the task. It could still misreport the result. Other optional and required variants used different instructions.

## What happened

Out of 32, Claude scored 12 on ordered pictures, 21 on recovered pictures, 21 with the matched text menu and 29 with registered tools. Gemini scored 11, 30, 32 and 32 in the same sequence. Gemini scored 12 on native video. Two access errors before the working setup produced no scored predictions. We retained the recorded calls and scored the returned answers under the saved parsing rules.

## Why we changed course

A more structured interface helped Claude on these tasks. Gemini had already reached the maximum with text selection. Both had access to operations tailored to the scenes. This tells us little about moving objects. The next generator varied how and when the picture appeared.

Evidence | README.md | predictions.csv | tools.csv | direct.py

# E03 | Could one frame give away the race?

We wanted to make the pictures harder to assemble and test whether the reader could follow a change. We found an unintended shortcut in our first motion test.

## What the reader saw

Four strings and four shape scenes each appeared under four schedules. A 16 by 16 grid of tiles was assigned at random to eight or sixteen frames. Each tile appeared once or twice. Those 32 static clips were separate from 16 unmasked motion clips. In the latter, two colored disks moved in separate lanes past a dashed line. Yellow objects distracted the reader. Seven readers saw the main panel.

## Try one

Which disk center crossed the line at horizontal position 128 first, red or blue? Reverse the exact sequence. If each disk crosses once and the crossings are distinct, the correct answer switches. A picture that takes the maximum over time looks identical in both directions.

## What broke

In all 16 original races the lower disk won when the disks started on the left. The upper one won from the right. A rule that only sees frame one could get all 16. This proves a shortcut existed. It cannot tell us whether a particular model used it.

## What we fixed

We added 16 clips with identical first and last pictures to their partners. We exchanged which color crossed first inside each clip. For each of eight paths we now required correct answers for both schedules, each shown forward and backward. The extra tests used saved original replies plus fresh replies for the new clips.

## What happened

On the original 48 cases Claude went from 8 correct on frames to 34 with guided tools. Qwen3-VL stayed at 8. On the stricter motion test using ordered frames, Muse Glimmer passed all four versions on 4 of 8 paths and GPT on 0 of 8. Even this control allows a well-chosen interior frame to help. The static recovery result survived. We needed a separate test of what recovery buys on real footage.

Evidence | protocol.py | predictions.csv | twins.py | control/summary.csv

# E04 | Can nearby frames repair a real video?

In moving-strip videos, different parts of a real scene become visible at different times. We tried to fill each missing strip from a close moment while keeping eight pictures for the reader.

## Data and question

We used the supplied NExT-QA v3 variants. Of 200 questions across two files, 117 matched complete sources. Sorting by a fixed file and question rule gave 25 different videos from each file, with no video used twice. Only 11 of the 50 questions had the explicit temporal type TN. Others asked about causes, actions or descriptions. T01 asks what a baby did after throwing away a green cup. Five choices were possible. A sixth let the reader decline. That option was never the answer key.

## What the program did

For each of eight evenly spaced times, we looked up to 12 frames either way, also limited by time and anchor spacing. We estimated whether the black gaps ran across rows or columns. A strip qualified if more than 3.5 percent of its pixels were brighter than 16 on a 0 to 255 gray scale. We took the closest qualifying strip, preferring the earlier frame in a tie. With no match we retained the center strip. We also tried taking maximum values, selecting a denser window and matching supplied reference views.

## What happened

In the 256-strip condition, GPT went from 8 to 38 correct out of 50 and Qwen2.5-VL went from 24 to 38. When we reversed the repaired views and kept the original keys, they still scored 34 and 37. Those are agreements with the old keys. We had no fresh answers for the backward stories.

## What stayed uncertain

The repair used extra decoded pictures, including future pictures. A moving camera or black clothing can confuse it. Most importantly, recognizing a now visible object can improve the score without using order. We next tried recording events explicitly, and kept declines separate because the questions all had valid choices.

Evidence | README.md | cases.csv | harness.py | reversal.csv
