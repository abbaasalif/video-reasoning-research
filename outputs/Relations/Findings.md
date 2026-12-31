# Qwen often treated “starts later” as a question about duration

**We found two failures.** Qwen sometimes chose the wrong quantity to compare. Even when we supplied the winning action by name, it struggled to report that action under a different code. We tested frozen Qwen3-VL-2B-Instruct on 144 real recordings with randomized event IDs.

**One harness change helped duration and counting.** In a separate check on 120 of those videos, requiring two different IDs raised paired accuracy from 23.3% for direct answers to 72.3% with execution. Earlier/later stayed almost flat. Only 4 of 480 start-time pairs used the correct steps on both questions.

## What we tested

We want a model to identify **which event** satisfies a question and give the same answer under any labeling scheme. In E36, Qwen read a vertical sign correctly but chose “down” every time. E37 moves from motion to event comparisons. We kept the reader frozen and changed what we asked it to output.

Each video has a table of three action types. Two are named in the question and one is extra. An ID refers to a type of action, so five instances of putting an object away count as five occurrences of one ID. For the main test, Qwen saw the same 15 sampled frames and verified numeric log. We used the source annotations to remove uncertainty about start, duration and count.

We asked both opposites for each relationship. Which starts earlier or later? Which lasts fewer or more frames in total? Which occurs fewer or more times? A **pair passes only when both answers are right**. We repeated each pair with forward and reversed playback and with the two IDs exchanged. The 1,728 pairs share 144 recordings. [Study plan](protocol.md) · [Sample checks](screen.md) · [Inspect all 7,488 questions · local archive](../../evidence/LOCAL.md)

## Same action, different codes

In [R001 · local archive](../../evidence/LOCAL.md), putting something away starts at frame 62 and closing something at 436. The earlier action can be reported as **ID Z, row 2 or choice B**. Qwen gave M, 2 and A. These refer to three different events. The ID scores for M and Z tied at 32.5, so the preset rule picked M. The letter error was untied. [Giving the winning title · local archive](../../evidence/LOCAL.md) made all three reports correct on this question.

| Requested code | Direct, both correct | Winner named, both correct | Pairs fixed / lost by naming |
|---|---:|---:|---:|
| Event ID | 401 / 1,728 (23.2%) | 869 / 1,728 (50.3%) | 484 / 16 |
| Table row | 156 / 1,728 (9.0%) | 669 / 1,728 (38.7%) | 516 / 3 |
| Choice letter | 161 / 1,728 (9.3%) | 260 / 1,728 (15.0%) | 141 / 42 |
| All three codes | 21 / 1,728 (1.2%) | 90 / 1,728 (5.2%) | 71 / 2 |

**The title condition gives away the semantic answer.** The remaining work includes following the instruction, finding that title and reporting its code. Even with the title supplied, the three reports disagreed on 2,677 of 3,456 individual questions. A change of output format also changes the prompt, so we cannot assume that the model made the same internal choice on different calls.

A second check changed **only the two choice letters** in the original presentation. The correct letter always changed. Qwen kept its old letter on 719/864 questions. Of the 314 originally right, only 33 stayed right. When the winning name was supplied on both calls, only 72 of 343 stayed right. This is direct evidence of difficulty using an arbitrary code. [Cue effects](cue_effects.csv) · [Decoded agreement](semantic_agreement.csv) · [Label swaps](changes.csv)

## The five planned tests

Every row starts from the same **401 correct ID pairs**. A fix changes a failed pair to a pass. A loss changes a pass to a failure. Intervals are 95% recording-level intervals for percentage-point changes.

| Change from direct ID | Both right / 1,728 | Fixed / lost | Change in points [95% interval] |
|---|---:|---:|---:|
| A · Report a row | 156 | 67 / 312 | −14.2 [−17.1, −11.2] |
| B · Report a letter | 161 | 114 / 354 | −13.9 [−17.1, −10.5] |
| C · Give the winning name | 869 | 484 / 16 | +27.1 [+23.4, +30.8] |
| D · Give the operation and IDs | 496 | 183 / 88 | +5.5 [+2.8, +8.1] |
| E · Execute four model choices | 183 | 148 / 366 | −12.6 [−15.1, −10.0] |

All five met the preset rule of at least five points in magnitude, an interval excluding zero and Holm-adjusted p below .05. The signs and decisions held under the opposite score-tie rule and after removing both same-kitchen recordings. Only C supplies the winning action. D gives the field, min or max and two IDs. Its paired improvement coexisted with a slight fall in individual answers from 1,893 to 1,880 of 3,456. Consistency and average accuracy answer different questions.

For a stricter test we required all eight answers per video and relationship. Direct ID passed 3/432, row 2/432, letter 13/432, supplied operation 17/432 and the original program 2/432. No case passed all eight in all three direct formats. [Main tests](primary.csv) · [Sensitivity](sensitivity.csv) · [Complete scores](results.csv)

## Where the program failed

The harness asks Qwen four independent questions on the same evidence. Choose the quantity, choose the smaller or larger value, copy the first ID and copy the second ID. A small interpreter compares the two values and reports the winner. It accepts the two IDs in either order. A repeated ID is invalid. No rule reads the natural-language question for Qwen.

| Both opposite questions passed | First start | Total frames | Occurrences | Overall |
|---|---:|---:|---:|---:|
| Pairs tested | 576 | 576 | 576 | 1,728 |
| Choose the right quantity | 9 | 450 | 576 | 1,035 |
| Choose min or max | 526 | 576 | 576 | 1,678 |
| Select both requested IDs | 9 | 77 | 107 | 193 |
| All program components correct | 1 | 53 | 107 | 161 |
| Program returns the right answers | 7 | 68 | 108 | 183 |
| Direct ID answers | 248 | 82 | 71 | 401 |

**The largest immediate problem was copying the two IDs independently.** Qwen repeated an ID on 2,527/3,456 individual questions. The IDs were the only wrong component on 872/1,728 pairs. Substituting just the true IDs after inference raised the output from 183 to 1,380 pairs. Replacing only the field gave 196 and replacing only the operator gave 181. These substitutions use privileged information. Correct output can also hide errors. On [R001 · local archive](../../evidence/LOCAL.md), the program compared S and Z instead of Z and M. Z happened to be earlier than both.

**The quantity depends on the wording.** Qwen selected start on 576/576 “starts earlier” calls. For “starts later” it picked start on 9/576 and length on 567/576. In the original forward view, changing “starts later” to “first appearance comes after” raised correct field selection from 2 to 144 of 144, while correct max selection fell from 133 to 4. Direct start pairs fell from 69 to 29. The same wording change repaired one step and disrupted another. [Polarity](polarity.csv) · [Program errors](component_errors.csv) · [Substitutions](secondary.csv) · [Interpreter](execute.py)

## A separate test of distinct IDs

After inspecting the first 12 recordings, we documented a [separate rule](binding_plan.md) before R025 ran. We excluded R001–R024 from this check. The other 120 recordings form a subset of the original 144. This is exploratory work within E37. It uses the same four calls, with no extra training, examples, frames or model decisions.

Choose the **two different IDs with the largest combined score** from the two copy calls. This rule sees only those score lists. It has no access to the question, reference pair or winning action. The interpreter still uses the model’s chosen quantity and min or max. Direct ID uses one call, so the comparison with the original four-call program isolates the effect of the constraint at equal cost.

| Reserved pairs | Direct ID | Original program | Distinct IDs | Exact with distinct IDs |
|---|---:|---:|---:|---:|
| First start / 480 | 207 (43.1%) | 7 (1.5%) | 208 (43.3%) | 4 (0.8%) |
| Total frames / 480 | 69 (14.4%) | 56 (11.7%) | 399 (83.1%) | 336 (70.0%) |
| Occurrences / 480 | 59 (12.3%) | 92 (19.2%) | 434 (90.4%) | 427 (89.0%) |
| All / 1,440 | 335 (23.3%) | 155 (10.8%) | 1,041 (72.3%) | 767 (53.3%) |

Compared with direct ID, constrained execution fixed 823 pairs and lost 117, a **+49.0 point** difference [45.6, 52.4]. Against the original four-call program it fixed 886 and lost zero, +61.5 points [58.1, 64.9]. Zero losses are expected here because already valid programs remain unchanged and duplicates had counted as failures. Exact programs rose from 135 to 767 pairs. Of the 1,041 correct results, **274 still contained a wrong step**. Breaking score ties the other way yielded 1,049 correct results and 789 exact pairs.

A concrete repair is [R025, shorter duration · local archive](../../evidence/LOCAL.md). Closing something (J) took 102 frames. Juggling (K) took 149. Both ID calls favored K at 32.5. The next choice for the first ID was J at 32.0. With distinct IDs, J and K had the highest combined score. The model chose minimum duration and the interpreter correctly returned J. [Timing of the decision](binding_lock.json) · [Counts](binding_results.csv) · [Effects](binding_effects.csv) · [Decoder](binding.py)

## Why earlier and later are still unresolved

The net change was **one start pair**. The constrained program fixed 109 and lost 108, +0.2 points [−3.8, +4.2]. On 474 of 480 later questions the field was length. Of 208 correct start pairs, 204 had at least one incorrect program component. Requiring all eight answers left one successful start case in 120 recordings, compared with 74 for duration and 99 for count.

We then checked where a duration comparison would accidentally select the right start winner. Each video supplies both situations because reversing playback flips start order and preserves total duration.

| What the later event does | Direct ID | Distinct IDs | Exact with distinct IDs |
|---|---:|---:|---:|
| It also lasts longer | 101 / 240 | 178 / 240 | 2 / 240 |
| It lasts less time | 106 / 240 | 30 / 240 | 2 / 240 |

See [R025 forward · local archive](../../evidence/LOCAL.md) and [reversed · local archive](../../evidence/LOCAL.md). With distinct IDs the program takes the largest **duration** both times and returns K. Forward, J starts later. Reversed, K starts later. An unchanged calculation becomes correct when the two relationships happen to agree. This breakdown was added after the main analysis. [Agreement check](binding_breakdown.csv) · [Cross-check code](binding_audit.py)

## Controls and limits

- **Images and log.** On the same 864 original-ID pairs, direct ID passed 217 with both inputs, 145 with frames and names alone and 117 with the log alone. The frames were selected using action annotations. The log can solve the task without vision. These comparisons cannot establish how the reader would perceive or track an unannotated event.
- **Wrong names.** On 1,728 individual control questions, Qwen reported the deliberately wrong title’s ID 1,151 times and the actual winner 574 times. The instruction explicitly asked it to follow the name. This probes reporting behavior.
- **Equal counts.** When both actions really occurred once, direct ID and choice letter returned the correct X on zero of 288 pairs. Row passed 13, and the original program passed 58. Even supplying “TIE” gave zero ID pairs. A real equality differs from missing evidence.
- **Order and relabeling.** On reversal, direct ID got both versions right on 61/288 individual start questions. It repeated a requested event on 224 even though the answer had to change. Swapping the two IDs without changing playback left 298/864 correct on both versions. The [case index](case_notes.csv) links the first matching failures.
- **Input and output limits.** We used published action intervals and independently checked their timing. Repeated labels can refer to different objects. There were 16 moving-camera clips. The 144 IDs and hashes were absent from earlier project panels. Exposure during pretraining is unknown. These are selected cases from one familiar dataset and one frozen model.
- **Decoding.** We scored the best legal next token. In all 3,456 main ID calls the unrestricted first token was legal. For log-only letters, just 4/1,728 were legal. Full free-form answers were never generated. There were 3,942 tied top scores among 94,464 decisions. [First tokens](first_token.csv) · [Score sensitivity](results_alt.csv)

## What to do next

**Keep distinct-ID decoding for comparisons that require two different inputs.** A general tool can enforce that condition without knowing which event wins. The present gain depends on a verified table and a simple two-input operation. We have evidence for improving the interface on counting and duration. A gain in start order still needs to be demonstrated.

**Test how a model chooses the relationship before another sampling or training run.** On fresh recordings, give the two IDs explicitly to every condition. Ask for a single joint choice of the quantity and min or max, compare it with two separate choices and use the same executor. Cross paraphrases, reverse playback and force the irrelevant quantity to imply the opposite answer. Require correct steps and correct answers. Replicate on another reader before drawing an architectural conclusion.

## Reproduction and evidence

We used 20,000 stratified resamples of complete recordings for intervals and two-sided exact sign flips with Holm correction for the five primary tests. The other tables are descriptive. Labels and sampled images are adapted from [Google DeepMind’s Perception Test](https://github.com/google-deepmind/perception_test) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Sources and credits](sources.csv)

One Colab L4 finished 94,464 of 94,464 decisions in 3 h 10 min 10 s of reader time. There were no restarts. The observed balance change was 8.77 compute units including setup and transfers. We verified all 668 selected intervals, 2,160 frame samples, prompts, scores and both tie orderings. [Run record](run_record.json) · [Verification](verification.json) · [Replay instructions](README.md) · [Raw prediction file](predictions.jsonl.gz) · [Interactive results · local archive](../../evidence/LOCAL.md)
