# E35 | If the movement is exact, does Qwen answer correctly?

We kept Qwen and the E34 tracker fixed. The same object now supported questions on both axes. We changed how much help the model got, from no measurement to exact displacement computed from the object's visible pixels.

## Two tests on YouTube-VOS 2019

The main set contained one marked object on each of 160 new recordings. Another 64 recordings contained two targets moving in opposite directions along the same axis. Fifteen images stayed fixed for each target. A question counted as passed only when both playbacks and both orders of the two choices were correct. The main set had four questions per target, or 640 such tests.

## What we could separate

The tracker predicted a path and separately reported signed movement. We also subtracted the predicted endpoints directly. Then we told the same estimator where the object lay on its grid. Finally we calculated the change from annotated mask centers. These are measurements in the image. Camera movement, changing shape and partial visibility can move the visible center too.

## What happened

Of 320 horizontal or vertical signs, the learned estimate got 247 right, path subtraction 264 and guided estimation 311. On the 64 opposing scenes both estimated signs were right in 23, rising to 59 with guidance. Losing the target was a real source of errors.

## What exact values could fix

Of 640 strict cases, images alone passed 2, adding the estimate 131, guiding it 157 and supplying exact values 160. Exact versus estimated fixed 29 and lost none. The gain was 4.53 points, below the five-point target set before the run. All 29 fixes involved left and right. Exact values alone without images passed 129 cases.

## One failure that survived

In M001 the learned point stayed on the train in every picture. Its center moved 15.41 pixels right and 12.15 up. With exact values Qwen changed right to left on reversal, yet picked down both ways and the last picture both times for rightmost. We verified 32,256 choices. E36 separated selecting the number from interpreting its sign.

Evidence | protocol.md | motion.csv | primary.json | results.csv

# E36 | Can it read a sign but miss its meaning?

In a picture the vertical coordinate grows downward. A negative vertical change therefore means the center ended higher. We tested every step from choosing the coordinate to naming which endpoint is lower.

## How we controlled the comparison

We excluded all 252 recordings reviewed in E35. We balanced 160 new YouTube-VOS recordings by the signs of both changes and which axis changed more. Each of eight combinations had twenty clips. The same fifteen images, middle marker and original frozen Qwen appeared across conditions. The measurements came from the annotated visible centers. No learned tracker ran.

## Try A002

The owl moved 22.603 pixels left and 15.528 pixels up. Given the vertical number, minus 15.528, Qwen read the sign as negative. Asked which direction that meant, it chose down. Told explicitly that the owl moved up and asked which image showed it lower, it chose last. The first image was lower. This chain uses separate requests with the same evidence. We cannot see an internal chain of thought.

## Where behavior changed

A pass required both orders of the options and both playbacks. Qwen identified the two relevant axes on 159 of 160 clips. It selected both requested numbers on all 160 in either printed order. With the requested number alone, it identified the vertical sign on all 160. Horizontal direction passed 160 of 160. Vertical direction passed zero. It chose down on all 640 presentations, including 320 requiring up.

## Even a supplied word was fragile

Copying a supplied vertical direction passed 59 of 160. Rephrasing the request raised that to 154. Given the correct direction, Qwen picked last on all 1,280 presentations asking for the rightmost or lowest image. Leftmost passed 125 of 160. Highest passed three.

## What this isolates

Finding and reading a number can succeed when applying its meaning fails. An idle timeout interrupted the run. We retained the first 96 recordings and resumed, verifying 94,720 choices in total. The next test changed how a reader could report one event while keeping its meaning fixed.

Evidence | questions.py | results.csv | primary.csv | case_notes.csv

# E37 | Can the reader name the event it selected?

If one event can be reported by its name, row or answer letter, the three responses should point to the same event. We randomized those codes to test whether the reporting step was stable.

## How the table worked

We excluded the 388 earlier Perception Test recordings and selected 144 more. Each table had one repeated action type, two single types and random IDs. The main question compared the repeated type with one single type. The third was a distractor. The two single types also made an equal-count control. Each reader input contained fifteen pictures and verified facts.

## One event, three replies

In R001 putting something away started at frame 62 and closing something at 436. The earlier event was Z, row 2, option B. Qwen returned M, 2 and A in separate calls. Only the row was right. Its ID scores tied and the preset tie rule chose M. Supplying the winning action name made all three replies correct on that item.

## What happened across recordings

We asked both opposites for start, total active frames and number of occurrences. We crossed two playbacks with two ID assignments. This gave 1,728 pairs. Direct ID answers passed 401, rows 156 and letters 161. Giving the winner's name raised ID pairs to 869. Giving the operation and its inputs gave 496.

## The program compared an event with itself

Four calls picked the two input IDs, quantity and comparison. Code applied those choices. It passed 183 pairs, fixing 148 and losing 366 against direct ID. Qwen selected a duplicate ID on 2,527 of 3,456 questions.

## A useful but limited fix

After inspecting 12 recordings we specified another check, excluded the first 24 and tested the remaining 120. Requiring distinct IDs raised the program from 155 to 1,041 of 1,440 pairs. Direct ID got 335. Only 767 used the exact intended programs. Start pairs moved from 207 to 208 versus direct. Only four of 480 had both rules right. On 474 later-start questions Qwen selected duration. E38 supplied both inputs.

Evidence | protocol.md | primary.csv | binding_plan.md | binding_effects.csv

# E38 | Should we ask for the whole rule at once?

The two correct event IDs were now fixed in code. Qwen had to choose only what to compare and whether to take the smaller or larger value. Would making that one decision help?

## The comparison

We excluded 532 previous IDs and selected 256 fresh Perception Test recordings. Each had two action types with different first starts, final finishes, active durations and counts. The more frequent action could start earlier or later, finish earlier or later, and last less or more time. We took 32 recordings for each combination. This made start and finish order disagree in half the clips.

## What went wrong in O001

J starts later. N finishes later. Asked for the later start, the separate word choices selected the larger finish and returned N. With one short wording we had 256 recordings in two playback directions. On all 512 later-start questions this version chose the larger finish. It chose the smaller start for every earlier-start question. It therefore got both IDs right for 256 pairs where the orders agreed and zero where they conflicted.

## Planned results

A second wording gave 1,024 pairs. Two letter assignments doubled that. Separate calls passed 836 of 2,048 start pairs. A single joint letter passed 560, with 241 fixes and 517 losses. With restricted words and two token decisions each, separate requests passed 500 of 1,024. Choosing the quantity first gave 57 and comparison first gave 292. Exact rule pairs were 148, zero and 72 respectively. Changing the call budget in secondary checks did not remove the disadvantage.

## A more promising combination

In a separate exploratory analysis we took the comparison from the independent request. We then used the quantity chosen when the second answer began with that comparison. This raised ID pairs from 500 to 628 of 1,024 and exact pairs from 148 to 379. Yet fewer recordings passed every start version, down from 65 to 52 of 256.

## Why repeat it

These decisions were restricted to permitted tokens. Ordinary replies could behave differently. A timer failed after O001. We retained its bytes, resumed with O002 and verified all 184,320 decisions. E39 repeated the comparison on new recordings with a broader response format.

Evidence | questions.py | primary.csv | secondary.csv | word_diagnostic.md

# E39 | Does the gain survive a short English answer?

We tested the promising E38 combination on new recordings. The reader now had access to its full vocabulary for up to twenty generated tokens. The important distinction was between a correct event ID and a correct rule.

## What we held fixed

We excluded 788 earlier Perception Test IDs. Sixteen new recordings were for choosing response styles and 160 were for testing. Every main comparison used the same two IDs, fifteen annotation-guided pictures, checked measurements and program. We crossed three wordings with two playbacks. Both earlier and later had to pass. This gave 960 start pairs per method and reader.

## How the two methods differ

Separate requests choose the comparison and quantity independently. The prefix method starts the second reply with the reader's own comparison, for example “Use the larger”. It never supplies the correct comparison. We tested Qwen3-VL 2B and SmolVLM2 2.2B. Neither met the original copying target on every development format.

## What repeated and what failed

With restricted choices and the two E38 wordings, Qwen improved from 310 to 354 ID pairs out of 640. Recordings passing every version fell from 46 to 18. With English answers, neither reader produced both correct start rules on any of 960 pairs under either main method. Qwen's ID pairs rose from 171 to 193, with 126 fixes and 104 losses. SmolVLM2 fell from 92 to zero. It produced no complete readable prefix pairs.

## Why the Qwen gain is uncertain

The 95 percent interval for the change ran from minus 0.31 to plus 5.10 points. On the two prior wordings Qwen lost 42 ID pairs. It gained 64 on the third, all with at least one wrong rule. Across all four quantities its ID pairs fell from 1,403 to 1,103 of 3,840.

## What to keep

Keep separate decisions as a reference. Score whether a reply can be read, which rule it states and which event the program returns. A control putting the question last and the exact examples appear in the main text. The archive contains 506,880 test generations, including controls and alternate completions, and 7,680 development generations.

Evidence | protocol.md | primary.csv | scores.csv | robust/comparisons.csv
