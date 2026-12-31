# E14 | Can code follow a changing scene?

The VSTAT benchmark asks for a state that changes as a video unfolds. A state can be the location of a ball, the number of visits to a face of a die or the identity of a cup. We built a different visual detector and update rule for each family.

## Try the authors' examples

In dice 0035 the yellow face visits the bottom four distinct times. In tilt 0007 a hidden ball starts at corner 3. The program read right, down, left, down, left, down. After those moves the ball's locations were 3, 3, 4, 4, 4, 4. Both examples matched the supplied answers. In filmed game 0001 the program chose the right cup. The key said center.

## How the test worked

We set aside eight development clips. We had already seen a picture sheet and the label for filmed game 0001 during setup and development. The panel was partly exposed. The programs knew which task they were solving and used information such as the opposite faces of the die or the ball's starting corner. We ran them on all remaining clips in four categories. The dense version used all synthetic frames and every second filmed frame.

## What happened

Code alone got 46 of 48 die clips, 48 of 48 tilt clips, 24 of 48 rotating cup games and 1 of 8 filmed games correct. For a smaller panel of six videos per category, six hosted readers saw the question alone, 60 pictures on sheets, an event list calculated from those same pictures or a list calculated from denser video. The last three scored 71, 83 and 80 of 144.

## Where the error came from

On the filmed subset the dense rule missed all six clips. Readers agreed with its wrong conclusions in 25 of 36 decisions. Direct viewing got 17 right and the dense lists only 6. In game 0001, two tracks attached to different heights of one cup and later marked empty table. A reader that follows an incorrect list perfectly will inherit its error.

## What changed next

E15 kept several possible identities alive through uncertain moments. It also tested whether readers could apply the same swaps more easily when grouped into short intervals.

Evidence | Findings.md | metrics.csv | solver.jsonl | solve.py

# E15 | Which cup is still the same cup?

Three similar cups cross. A tracker that commits immediately can follow the wrong one for the rest of the clip. We kept several plausible paths and checked them in both time directions.

## What the tracker remembered

Each possible explanation carried three positions, three velocities and counts of missed sightings. We prevented two identities from taking the same detection at once. If a cup was missing we predicted where it might be. At each step we kept eight low-cost assignments. A second pass ran backward. The system compared how the paths moved between clearer moments. Two detections of the same cup could still fool it.

## What we measured

From 50 rotating and 10 filmed games we used four for development and 56 for testing. These came from E14. The old method got 25 final positions right. The new detector with just one path got 21. Retaining alternatives gave 35 forward and 37 backward. Combining the passes gave 39, fixing 20 previous errors and losing six correct answers.

## Where the gain stopped

The combined method solved 36 of 48 rotating games and 3 of 8 filmed games. Backward alone solved four filmed games. After looking at the errors, we adjusted for changes in camera scale and reached 46 of 48 rotating games. This last number is a development result on the same material. A rule to accept only agreeing paths kept 21 rotating cases, all correct, but kept zero filmed cases.

## Can the reader apply the swaps?

Twelve readers saw six games of each kind. Frames gave 50 correct out of 144. The old exchange list gave 41 and the new one 68. We then combined the same exchanges into four short maps. Each map says where every incoming position ended. Applying four maps gave 78. The underlying paths stayed fixed. Code following either new representation scored 9 of 12.

## Why add a workspace?

These readers inherited a specialist's paths. We wanted readers to decide what to inspect, remember useful pictures and revise a mistaken choice.

Evidence | tracking.csv | model_summary.csv | failures.csv | tracker.py

# E16 | Can the reader return to a useful moment?

We built a visual workspace. It could keep an image with its source time, crop a region, show motion, recall an earlier observation and replay an edit. We first checked whether the right moments even reached the reader.

## What changed

A fixed sampler chooses frames by time. An adaptive sampler also looks for change. A small search inspired by Harness Squared tried a limited set of sampling weights and instructions, evaluated them locally and saved the selected version. The reader's weights stayed fixed. The search could rearrange the available tools and guidance within those limits.

## A test we could score exactly

Each generated clip lasted ten seconds at 24 frames per second. Six colored squares flashed for two to eight frames each. The background could pan or change brightness. Eight clips helped select the settings. We scored 24 new ones. Ten selected frames per clip gave 144 opportunities to catch a flash. One selected index inside the true interval counted as a hit, even if no model recognized it.

## What we fixed

On the first split the learned sampler caught 30 of 144 flashes. Fixed adaptive sampling caught 67. We added a signal for changes that disappear, checking both sides at gaps of 2, 5 and 10 frames. On a fresh split the old policy caught 59 and the revised one 87. One picture per second caught 29, even spacing including both ends 18 and an adaptive overview 59. The average largest gap grew from 1.00 seconds at one picture per second to 2.14 with the revision.

## Where it failed to transfer

We reused 23 real intervals where the E11 annotators agreed. With 32 views, the overview captured all seven NExT-QA and all sixteen Video-MME references. The transient setting captured seven and eleven. A short change can pull attention away from a longer event.

## What this did not measure

Adaptive methods read all 240 frames locally. The brief GPT demonstrations on cups could show tool behavior, but could not establish an answer gain. On one filmed trial the track failed at frame 67. E17 compared complete answers.

Evidence | Findings.md | evaluation_v2/summary.csv | interval_check.csv | improve.py

# E17 | Does a policy chosen in practice help on test games?

We returned to the twelve earlier cup games. Each model could choose where to look. We compared giving it tools, giving it persistent visual records and choosing its guidance from practice.

## How a trial worked

There were twelve checkpoints and four conditions, for 576 final answers. The direct reader saw an overview and answered once. Each assisted reader made two tool choices before answering. It could choose a region or time window. The tools-only condition retained its two outputs as ordinary context. The memory condition kept indexed pictures, including reference positions, and added an adaptive overview. The final version used settings and instructions selected in calibration.

## What “evolving” meant

Two separate games were used for calibration. The available operations and candidate guidance were bounded. The system selected a policy for a reader and then used it on the evaluation clips. It could not write a new tracker or learn new model weights. Two of the twelve test clips had already been shown in workspace demonstrations. All twelve had appeared in earlier studies.

## What happened

Out of 144 answers per condition, direct got 52 right, tools only 52, memory with adaptive sampling 50 and the selected policy 55. Against direct the final version fixed 21 and spoiled 18. The 95 percent interval for the change ran from minus 8.33 to plus 11.81 points across games. Changing how one calibration reply was read moved the result by three answers, as large as the net difference.

## Why 55 is hard to interpret

Six of the twelve correct positions were on the right. Always saying right would score 72 of 144. In the selected policy, 102 of 131 chosen tracks were lost. Another 27 of 144 trials asked for the same time window twice. A memory full of repeated crops can look detailed while preserving little evidence.

## What changed next

We kept both direct and tools-only comparisons. E18 checked the starting object, kept alternative tracks, revisited disputed moments and avoided showing the same pictures repeatedly.

Evidence | Findings.md | summary.csv | replays.csv | policy.py

# E18 | What did the better cup tracker actually fix?

We made the start of each track explicit and let the system revise the path between two moments where forward and backward estimates agreed. We separated this specialist from exploratory tests of other trackers.

## What we changed

For filmed games the detector voted on the warm-colored inner cup early in the clip. For rotating tables it measured which cup lifted. We required three quarters of the votes and a minimum separation between candidates. Weak support would withhold the sentence describing the final position. All twelve panel clips passed. The tracker kept eight possible assignments per direction, revisited disputed segments and suppressed duplicate views. These choices use knowledge of the game.

## What happened

On the same twelve questions and twelve readers, direct scored 46 of 144, tools 58, memory and adaptive sampling 78, and the selected policy 79. Of the 33 extra correct answers over direct, 32 came from rotating tables and one from filmed games. The tracker alone solved all six rotating clips and two of six filmed clips. In eight readers the selected guidance was still the basic version.

## Was the final hint doing the work?

Removing the endpoint text lowered the selected version from 79 to 64. The reader could use an explicit position supplied by the tracker. We cannot attribute the 33-answer gain to memory alone. The direct count also changed from E17. We use the baseline measured in each run.

## Separate tracker checks

We tried DINOv3, an image model that describes appearance, and ARC-SORT, a method for linking detections over time. Neither supplied evidence to the readers. A DINOv3 check turned a correct endpoint into an error on R07. Similar cups can match the same background or hands. Across the panel and 46 more games, ARC-SORT supplied a matchable final identity on only 13 of 58. Ten of those were right. None of nine filmed games had a match.

## What changed next

A method that recognizes cup lifts has limited use on a keyboard or a puzzle. We removed all task-specific tools for E19.

Evidence | README.md | summary.csv | tracking.csv | supplemental.csv

# E19 | Does the same harness work on unfamiliar tasks?

We removed the cup detector, swap rules and any code that recognized a particular task. We froze the general tools before testing six VSTAT families that had not been used to develop them.

## How we chose the questions

We selected four clips each for cup stacking, funnel ball, keyboard, Morse flashes, number pad and shuffle puzzle. Each family had one correct answer at each letter A through D. The questions and labels were inspected for eligibility and balance. They were withheld from policy fitting. Four different clips helped choose sampling settings. Two supported instruction selection.

## What the reader could do

Twelve readers each faced 24 questions under eight conditions. The tools could inspect a time window or region, compare two images or estimate movement. The memory held two versioned visual records that could be replaced with neighboring views. A separate condition let a model propose one restricted Python program over 96 frames. We gave no detector for a named task.

## What happened

Out of 288 decisions, questions alone scored 111, twelve even frames 127, twelve adaptive frames 131, Python 127 and tools 136. Fixed memory reached 144 and selected memory 137. Thirty-six evenly spaced frames in one request reached 148. Both memory versions used four calls. Comparing 144 to 127 alone would credit the harness for an advantage that more uniform views could also deliver.

## What happened to the programs?

Of 288 proposals, 209 ran. There were 67 syntax errors and twelve rejected operations or values. Only two successful programs explicitly called OpenCV. Others used helpers, often repeating the example crop. A failed attempt kept the overview. Python fixed 33 answers and lost 33. Replay reproduced each successful image and each failure category. We also fixed an image-loading error and resumed the affected Qwen trials.

## Why we turned to simulation

A general visual tool can still lack a useful signal for what to inspect. We wanted many scenes whose physical state could be known without writing an answer key by hand. E20 through E24 tested that direction.

Evidence | protocol.md | summary.csv | programs.csv | policy.py
