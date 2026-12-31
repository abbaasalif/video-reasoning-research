# Qwen did better on start times with separate choices

**Keep the two decisions separate for now.** On 256 new real recordings, giving Qwen the correct event IDs still left a basic error. For the short question about which action started later, independent word prompts chose the latest **finish** every time. Asking for both parts together made the paired answers less reliable in all three planned comparisons.

## How a correct ID can hide a mistake

In [recording O001 · local archive](../../evidence/LOCAL.md), a person puts something into a container twice and pretends to pour once. We gave Qwen the action labels and these measurements from the video.

| ID | Action | Starts | Finishes | Active frames | Times seen |
|---|---|---:|---:|---:|---:|
| N | Putting something into something | 52 | 457 | 181 | 2 |
| J | Pretending to pour | 197 | 327 | 131 | 1 |

**Which event type starts later?** Use the `start` column and choose its larger value, `max`. That gives J. Reading the last frame instead gives N. Asking Qwen for each word separately produced `end max`, which returned N. With the first letter mapping, separate choices gave `start max` and were correct. One joint letter gave `end max` for both earlier and later. The comparison-first word response got both operations right here. [Rephrase the same question · local archive](../../evidence/LOCAL.md) and that response becomes `start min` for both.

In [O002 · local archive](../../evidence/LOCAL.md), K runs from its first start at 103 to its final finish at 328. R starts at 358 and ends at 580. The same mistaken `end max` choice returns R, which is also the correct later start. A system scored only by the final answer would get credit.

Across **all 512** short later-start questions, separate words selected `end max`. They selected `start min` on all 512 earlier-start questions. This passed **256/256** pairs when start and finish order agreed, and **0/256** when they disagreed. No pair had both exact operations. The log-only control had the same pattern. With the longer wording, Qwen chose `start` on 204 of 512 later-start questions. [Selected operations](polarity.csv) · [Order conflicts](conflict.csv) · [Inspect any case · local archive](../../evidence/LOCAL.md)

## What we changed

The preceding study, E37, often failed because the model selected the same ID twice. For its reserved start pairs, only 4 of 208 correct answers came from two exact operations. That test offered start, duration and count. Here we supply both IDs by name in every question, fix those inputs in the same executor and add finish time as a fourth choice. We also change the panel, table and wording. The error moving from duration in E37 to finish here suggests confusion between available measurements. We cannot attribute the change to adding one column alone.

The reader is **Qwen3-VL-2B-Instruct**, frozen. It saw 15 sampled frames and an accurate table for two action types in each video. The table includes the first start, last finish, sum of active frames across occurrences and occurrence count. Each question needs a quantity and either the smaller or larger value. Our interpreter compares the chosen numbers. It has no access to the question or reference answer.

- **Letters.** Two separate prompts ask for one of four quantities and one of two comparisons. One joint prompt offers all eight complete operations. Every menu is tested again with the meanings in place and all letters reassigned. Joint uses one scored token instead of two.
- **Words.** Two independent prompts ask for a word each. A joint request asks for both words in either order, such as `start max` or `max start`. We take the most likely allowed first token and then the most likely allowed continuation after that choice. All three paths use two token decisions.
- **Scoring.** Each pair includes both opposite questions about the same quantity, for example earlier and later. An **exact pair** needs both operations right. An **answer pair** needs both returned event IDs right, even if a different calculation happened to work. Direct ID questions have no observable operation.

We asked two phrasings in both playback directions for each quantity. There are 8,192 individual main questions, or 4,096 pairs. Reassigning the letters gives 8,192 letter pairs. Start time accounts for one quarter. All estimates use **256 recording units**. Repeated questions, mappings, continuations and reversed views do not create more recordings. [Protocol](protocol.md) · [Actual prompts](questions.py) · [Executor](execute.py)

## The twelve planned comparisons

The two score columns count passing pairs. **Fixed** counts separate failures that joint selection solved. **Lost** counts the reverse. The change is joint minus separate in percentage points. Each bracket gives a 95% interval from resampling whole recordings.

### Start time

| Joint response | Endpoint | Separate | Joint | Fixed | Lost | Change [95% interval] |
|---|---|---:|---:|---:|---:|---|
| Letter | Exact | 526/2,048 | 254/2,048 | 163 | 435 | −13.28 [−17.09, −9.42] |
| Letter | Answer | 836/2,048 | 560/2,048 | 241 | 517 | −13.48 [−17.24, −9.77] |
| Quantity first | Exact | 148/1,024 | 0/1,024 | 0 | 148 | −14.45 [−16.80, −12.21] |
| Quantity first | Answer | 500/1,024 | 57/1,024 | 18 | 461 | −43.26 [−46.19, −40.33] |
| Comparison first | Exact | 148/1,024 | 72/1,024 | 72 | 148 | −7.42 [−10.45, −4.30] |
| Comparison first | Answer | 500/1,024 | 292/1,024 | 142 | 350 | −20.31 [−23.24, −17.29] |

All six declines cleared the prespecified five-point and statistical thresholds, including when we reversed how equal token scores were resolved. For the independent words, 352 of 500 successful answer pairs used at least one wrong operation. The most generous count of correct event IDs overstates reliable selection.

### All four quantities together

| Joint response | Endpoint | Separate | Joint | Fixed | Lost | Change [95% interval] |
|---|---|---:|---:|---:|---:|---|
| Letter | Exact | 2,529/8,192 | 1,868/8,192 | 1,072 | 1,733 | −8.07 [−10.19, −5.96] |
| Letter | Answer | 3,421/8,192 | 2,981/8,192 | 1,402 | 1,842 | −5.37 [−7.65, −3.05] |
| Quantity first | Exact | 669/4,096 | 543/4,096 | 189 | 315 | −3.08 [−4.64, −1.56] |
| Quantity first | Answer | 1,622/4,096 | 754/4,096 | 268 | 1,136 | −21.19 [−23.29, −19.12] |
| Comparison first | Exact | 669/4,096 | 865/4,096 | 520 | 324 | +4.79 [+2.64, +6.93] |
| Comparison first | Answer | 1,622/4,096 | 1,452/4,096 | 756 | 926 | −4.15 [−6.52, −1.86] |

The one positive change, +4.79 points for exact operations, was below the five-point minimum. Comparison first gained 196 exact pairs, while correct answer pairs with a wrong operation fell from 953 to 587. The net result was 170 fewer correct answer pairs. Single-question accuracy hid this difference. Both methods returned 5,412/8,192 correct IDs.

The [decision rule](decision.csv) required gains in both endpoints overall and on starts under both tie rules, with positive changes across the start subgroups. No replacement qualified. We used 20,000 stratified recording resamples and two-sided exact sign flips of paired recording differences with a Holm correction across 12 tests. Intervals are individual. All 12 adjusted p-values were below .002 under the first-listed rule. Statistical significance alone did not qualify a gain. [Primary results](primary.csv) · [Both tie rules](tie_check.csv) · [Individual questions](singles.csv) · [By recording](by_video.csv)


## Why the comparison broke down

**The requested response format changes the result.** We scored the most likely permitted token at each step. Qwen’s preferred token across its whole vocabulary often fell outside that set. We saved it for every decision.

| First choice on a main question | Top token was permitted | What this means |
|---|---:|---|
| Quantity alone | 8,129/8,192 | Usually follows the one-word format |
| Comparison alone | 8,165/8,192 | Usually follows the one-word format |
| One joint letter | 16,072/16,384 | Usually starts with an allowed letter |
| Quantity first in two words | 669/8,192 | Often starts with an opening parenthesis |
| Comparison first in two words | 0/8,192 | The most common first token combines an opening parenthesis with `min` |

The two-word results measure constrained choices. We did not generate full unrestricted replies. A parenthesis could begin a sensible response. After the prefix `start`, Qwen's unrestricted top token was a single space in 8,107/8,192 cases. With the two legal next tokens, each containing a leading space, it ranked `min` above `max` in **all 8,192**. That makes an exact later-start program impossible on the quantity-first path. Even providing the correct first word on both start questions left 0/1,024 exact comparison pairs. [Top tokens](top_choices.csv) · [Format check](format_tokens.csv) · [Given a correct prefix](conditional_pairs.csv)

**The letter menu has a different problem.** Even when we supplied the operation in words, Qwen correctly encoded both opposites on only 1,628/4,096 separate and 429/4,096 joint pairs. With the original questions, changing the letters while leaving meanings in place preserved the joint operation on just 3,427/8,192 individual questions. It repeated the same letter on 1,461, necessarily changing the operation. The larger menu requires substantial work even with the answer operation known.

There is also a descriptive subset of 1,556 start pairs where all six letter selections across both methods were unambiguous and matched the unrestricted top tokens. Separate selection still led on exact operations, 380 versus 178, and on event IDs, 615 versus 402. This subset was identified after scoring. [Letter recoding](recoding.csv) · [Subsets](letter_subsets.csv) · [Pair transitions](transitions.csv)

**Wording can reverse the apparent benefit.** On short start questions, comparison first improved answers from 256 to 289 of 512. On the alternative wording it fell from 244 to **3** of 512. In the latter case, the two-word request selected the correct quantity on both questions 500 times but chose the right comparison twice on just one pair. For later starts it picked `min` in 511 of 512 cases. [Start breakdown](start_splits.csv) · [Per quantity](results.csv)

## Which controls changed the answer?

| Diagnostic | Observation | Interpretation |
|---|---|---|
| Ask for the event ID directly | 738/4,096 answer pairs overall and 252/1,024 on starts | Independent words and execution reached 1,622 and 500. They use two decisions and a calculator. Correct IDs alone leave the selected operation unknown. |
| Match two letter calls | Combine both joint mappings and get 1,779/4,096 answer pairs versus 1,680 and 1,741 for separate choices on maps A and B. On starts it was 348/1,024 versus 403 and 433. | A little more computation on the joint menu did not repair start order. The combined result is shared across both comparisons. |
| Reuse one joint letter distribution | Add the probabilities by quantity and comparison, then choose each separately. Exact pairs increased from 1,868 to 2,083 of 8,192 and answers from 2,981 to 3,111. | The prompt and scores stayed identical. Changing the decoder helped slightly. The two independent letter prompts still did better. |
| Score every two-word path | Quantity first gave 0 exact and 47 correct start pairs. Comparison first gave 70 exact and 290 correct out of 1,024. | Five or three scored tokens per question did not fix the greedy results. |
| Remove images on short questions | With independent words, exact pairs rose from 145 to 1,459 of 2,048. Start pairs stayed at zero. Separate letters on map A instead fell from 811 to 374. | This changes the input length, image tokens and introductory line. It does not isolate the effect of the pixels. |
| Reverse playback | Separate letters changed the start winner in 915/1,024 individual comparisons needing a change. Direct ID changed in 170/512. | Executing the same operation can adapt to the reversed numbers. Neither result proves that Qwen tracked the action in the images. |

[Matched comparisons](secondary.csv) · [Control changes](pair_changes.csv) · [Playback](changes.csv) · [Strict scores](strict.csv)

Of 184,320 decisions, 6,865 had a tie for the highest allowed score. With last-listed priority the overall answer change for comparison first moved from −4.15 to +0.20 points. The declines on start time remained. The six start changes also stayed negative after excluding all 11 recordings flagged for similar settings or frame-count discrepancies. [Sensitivity checks](sensitivity.csv) · [Screening notes](screen.md)


## One lead for the harness

**Exploratory only.** During collection we added a way to recombine the saved decisions. Ask for the comparison by itself. Take Qwen's own choice, for example `max`, and use it as the first word of the request for both words. Read the quantity that follows. This needs two token evaluations, no reference prefix and no fresh inference. It changes the first prompt while keeping the continuation used by the comparison-first response.

| Pair measure | Independent | Both words, comparison first | Separate comparison, then conditioned quantity |
|---|---:|---:|---:|
| Exact starts | 148/1,024 | 72/1,024 | 379/1,024 |
| Correct start IDs | 500/1,024 | 292/1,024 | 628/1,024 |
| Exact across all quantities | 669/4,096 | 865/4,096 | 1,047/4,096 |
| Correct IDs across all quantities | 1,622/4,096 | 1,452/4,096 | 1,720/4,096 |

Compared with independent words, the recombination fixed 243 start answer pairs and lost 115, a gain of **12.50 points** with a descriptive 95% interval of +9.96 to +15.04. It improved both start wordings, from 256 to 290 and from 244 to 338. The gain was also positive in both playback directions. Exact start pairs improved by 231, with 237 fixes and six losses.

There are three reasons to hold off on adopting it.

1. Requiring all four start presentations to return both correct IDs reduced the number of passing recordings from **65 to 52 of 256**. Only 15 used exact operations across all four. At the pair level, 249 of 628 successes still contained a wrong operation.
2. Across all quantities the answer gain was +2.39 points. Duration answers fell from 533 to 442 of 1,024. Reversing the tie priority reduced the overall gain to +0.32 points.
3. These choices were recombined on an inspected panel. The other order also improved some totals but was brittle. Taking the quantity from the two-word prompt and asking for the comparison separately gave 401 exact start pairs on the short wording and just four on the alternative, each out of 512. Both approaches rely on constrained token scores.

[Supplementary design](word_diagnostic.md) · [All recombinations](word_paths.csv) · [Per-recording ranges](word_intervals.csv) · [Raw slot references](word_traces.csv)

## Data and limits

We selected 256 real validation recordings from [Google DeepMind's Perception Test](https://github.com/google-deepmind/perception_test). The dataset was used previously. We excluded all 532 recordings used in E25–E32 and E37 and checked file hashes and visual similarity. Shared actors and locations can remain. Qwen's pretraining exposure is unknown. These are our own questions derived from the published labels. No fine-tuning or prompt selection used these clips.

An ID groups occurrences of an action type, including across different objects. We checked 2,174 start and end points for 1,087 occurrences against timestamps and independently reconstructed every winner. These checks establish consistency with the published annotations. They do not establish that every action is labeled or visible in the sample. Each of eight combinations of start, finish and duration order relative to the more frequent action has 32 recordings. The later start conflicts with each other quantity in half the recordings. Reversal mirrors all the intervals and reorders the same frames.

This is a test of translating a question into a calculation. The table already contains the measurements, and the sampling uses annotated intervals. We cannot infer raw video understanding, a model-wide inability to reason about time or the need to retrain the architecture from one checkpoint and two wordings. The compared prompts differ in menu size, instructions and sometimes number of calls.

**Run record.** Qwen3-VL-2B-Instruct at revision `89644892e4d85e24eaac8bacfd4f463576704203` ran in BF16 on one Colab L4. The study used 163,840 image-and-text decisions and 20,480 log-only decisions, including forced continuations. A progress print failed after the first recording was saved. We corrected the timer, verified that file byte for byte and resumed at O002. All 256 recordings were recovered exactly once. The Colab balance fell from 217.06 to 200.42 compute units, including setup and transfer. The GPU was released. A second implementation reconstructed the decisions and checked both scoring orders.

[Source IDs](sources.csv) · [Evidence checks](verification.json) · [Run details](run_record.json) · [Replay instructions](README.md)

## What to test next

Before changing the architecture or training another sampler, test whether the reader can follow a response format that it naturally produces. Use a development set to check the syntax, then freeze the prompts. On fresh recordings compare independent words, the separate comparison followed by a conditioned quantity, and a joint response under the same call budget. Save complete free responses alongside constrained choices. Reject any apparent gain that disappears under a new phrasing or a strict per-recording test.

Cross the same questions with a log alone, the log plus correctly ordered images and the log plus irrelevant images matched in number and size. Include a second model family and additional relationship types. Keep the raw-video task separate. This would distinguish a formatting problem, a sensitivity to image context and a failure to select the intended temporal relationship.
