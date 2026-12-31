# When tracking a changing owner gets hard

**The most useful intervention was to calculate partial scores while ownership changes.** On the 192-row test, supplying four verified subtotals per key raised GPT-6.3 Astra from 16/24 to 24/24, Sonnet 4.6 from 2/24 to 22/24 and Gemini 3.5 Flash-Lite from 7/24 to 20/24. The model still had to add the subtotals, compare results and recognize ties. These gains measure a harness with a correct event log and an explicit query program. The experiment does not test visual recognition.

[Inspect the timelines · local archive](../../evidence/LOCAL.md) · [Results for all 12 checkpoints](Tables.md) · [Experimental design](README.md) · [Every missed question](failures.csv) · [Coverage](completion.csv)

The study contains 840 distinct prompts per checkpoint, for 10,080 model trials. Of these, 480 per model form the main test, 240 are controls or assisted versions and 120 are an exploratory follow-up. No trial includes images or video. The generator and an independent solver reading the literal prompts agreed on all 840 labels.

## How much did the harder test reveal?

| Checkpoint | Main / 480 | Accuracy | Largest source of first-pass errors |
| --- | ---: | ---: | --- |
| Gemini 4 Neon | 480 | 100.0% | No main errors. Live tracking exceeded its first output budget. |
| Sonnet 5.6 | 479 | 99.8% | One equal-duration overlap |
| GPT-6.3 Astra | 474 | 98.8% | Five tied overlaps and one direct lookup |
| Sonnet 4.6 | 464 | 96.7% | Five lookup misses and four joint tracking misses |
| Gemini 3.5 Flash-Lite | 315 | 65.6% | Locating two events and tracking a key, then resolving nonunique references |
| GPT-5.4 mini | 168 | 35.0% | Abstained on every answerable two-reference item |
| Six open checkpoints combined | 667/2,880 | 23.2% | Weak event selection and little response to changed exchanges |

The six open checkpoints ranged from 18.3% for Qwen3-VL 2B to 28.3% for Qwen4 35B-A3B. All models chose from five options, including undetermined. Uniform guessing gives 20%. Hosted models generated freely with different reasoning settings. The open models had constrained single-letter decoding. That limits what these gaps tell us about the underlying model families.

The three checkpoints that had perfect chronological scores on the earlier four-choice test still solved nearly every main question. The new task structure, number of options and response budgets differ. The previous and current percentages are descriptive, not a controlled estimate of the effect of log length.

## Where the answers failed

### An unspecified event can still give a unique answer

The reference test deliberately pairs two possible signals. On 48 questions the two signals lead to different final owners. On 48 others they converge. GPT-5.4 mini correctly chose undetermined on 47 of the former but also chose it on all 48 of the latter. Muse Glimmer answered 46/48 and 1/48 respectively. High abstention recall alone therefore overstates understanding.

In **W01-32-invariant**, the two bells begin at 40 and 60. Different people sent them, but each sender held the gold key at the relevant instant. Ivo holds gold at the end. The note does not identify the bell, yet the requested owner is known.

### Tied overlaps expose a boundary in the strongest models

Astra selected the right sender on all 29 main items with one longest overlap and 14/19 with a tie. In all five misses the selected person had another equally long overlap that started later. One example is **W06-96-overlap**. Both Raj’s signal at 143 and Ivo’s at 148 overlap the reference by nine units. The earliest-start rule selects Raj. Astra chose Ivo.

The follow-up used 24 new 192-row logs. Astra scored 20/24 on ties and 22/24 when the two best durations differed by one unit. Sonnet 5.6 and Neon scored 24/24 in both groups. These small differences do not establish a general tie disadvantage. [See the ranked intervals](overlaps.csv).

### Changing a single exchange

We modified one participant in one swap and kept the question, option ordering and all other records fixed. The correct final owner always changed. Astra, Neon and both Sonnet checkpoints got both sides of all 48 pairs right. Flash-Lite got 31/48 pairs right. GPT-5.4 mini answered seven original and six edited questions correctly, with **zero pairs fully correct**.

Across the six open checkpoints, 272/288 pairs yielded the same prediction despite the change. Only one pair had both answers right. Qwen4 read the direct sender on 44/48 lookups yet solved only 10/48 original final-owner questions. Some other open checkpoints also struggled with direct lookup, so their errors cannot be isolated to temporal updating alone.

### Additional records versus extra reasoning

The 96-row main questions include longer chains and different references. Flash-Lite fell from 169/240 to 146/240 compared with the 32-row version. In a cleaner control, we appended 64 irrelevant later records to unchanged before and after questions. Flash-Lite went from 34/48 to 40/48, with an uncertain change of +12.5 points (95% scenario bootstrap interval −4.2 to +27.1). Astra, Neon and Sonnet 5.6 remained at 48/48. This experiment offers little evidence that extra rows alone explain the failures.

## Which assistance helped?

**For joint queries**, the model identifies a repeated signal, locates another signal relative to it and tracks the first sender’s key through the second signal’s end. Flash-Lite scored 18/48 without help, 25 with verified event times, 24 with ownership updates and 32 with both. Both aids together corrected 18 answers and introduced four errors, a net +29.2 points (95% interval +8.3 to +47.9). Sonnet 4.6 reached 48/48 with ownership updates alone. Astra, Neon and Sonnet 5.6 already scored 48/48 unaided.

Across open checkpoints, providing both aids changed accuracy from 44/288 to 48/288 (+1.4 points, 95% interval −1.0 to +3.8). A longer annotated log was not a reliable remedy. [Paired changes by checkpoint](effects.csv)

**For live tracking**, each active person earns one point per time unit for their current key. Simultaneous signals by one person count once. Keys can change owners in the middle of a signal. The control provides the exact subtotals for four consecutive windows.

| Hosted checkpoint | Live first | Live after cutoff retries | Four subtotals |
| --- | ---: | ---: | ---: |
| GPT-5.4 mini | 3/24 | 3/24 | 3/24 |
| GPT-6.3 Astra | 16/24 | 16/24 | 24/24 |
| Sonnet 4.6 | 2/24 | 6/24 | 22/24 |
| Sonnet 5.6 | 23/24 | 23/24 | 24/24 |
| Gemini 3.5 Flash-Lite | 7/24 | 7/24 | 20/24 |
| Gemini 4 Neon | 0/24 usable | 24/24 | 24/24 |

**Neon’s first-pass result was a response-budget failure.** All 24 unaided live attempts stopped at 4,096 tokens. At 16,384 allowed tokens, all 24 completed correctly. The successful unaided responses averaged 6,361 reported output tokens, including thinking. Subtotals reduced this to 677 at the same accuracy, about 89% fewer output tokens. This excludes the cost of computing subtotals and the initial failed attempts. Seven Sonnet 4.6 live responses also hit the original cap, and one remained incomplete after retry. [Token counts](token_use.csv) · [Retry outcomes](cutoffs.csv)

The six constrained open checkpoints went from 44/144 unaided to 47/144 with subtotals. Their scores offer little evidence of a consistent gain. Results by model appear in the [follow-up table](Tables.md).

In **H14-live**, blue and jade each score 289, ahead of red at 253 and gold at 233. Astra picked blue and Sonnet 5.6 picked jade. All six hosted checkpoints selected undetermined on **H14-blocks**, where the tie could be calculated from subtotals. This is the only tied key total in the follow-up, so it is an illustrative case.

## What to put in the harness

1. Keep an explicit interval log and an ownership table. Resolve every plausible reference and compare the resulting answers before abstaining.
2. Calculate overlaps in code and apply a specified tie rule. For activity totals, split at every start, end and swap, deduplicate concurrent signals by sender and accumulate each segment under the current key.
3. Return evidence times, state transitions and subtotals for verification. Record model cutoffs separately from wrong answers. If an operator is fully specified, the deterministic solver can return the result directly.

The [dataset guide](DATASET.md) describes how to reuse the prompts independently of the predictions. The next end-to-end test is to replace the verified rows with extracted events on the same videos. Event recall, identity errors and answer accuracy should be measured separately. The current results support those operations on structured timelines. They do not establish a gain on natural video.
