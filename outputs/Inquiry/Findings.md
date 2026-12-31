# Better visual coverage, little change in answers

[Inspect the model inputs · local archive](../../evidence/LOCAL.md) · [Model and question tables](Tables.md) · [Methods](Methods.md) · [Locked protocol](protocol.md) · [Reproduce](README.md)

**Interactive retrieval has not shown a reliable accuracy advantage.** Ten models completed all five conditions on the same 32 new recordings and 64 questions. Against uniform sampling, interactive self-supervised retrieval recovered 34 answers and lost 29. That leaves five additional correct answers in 640 comparisons, **+0.78 percentage points** with a 95% paired recording-bootstrap interval of **−1.88 to +3.44**.

The planned 12-model comparison is incomplete. Gemini ran out of prepaid credits. The complete-model results below are exploratory. The [coverage file](coverage.csv) includes both unfinished endpoints, and [all outcomes](all_outcomes.csv) preserves missing cells.

## What changed at 16 frames

Each reader saw eight overview frames, asked for four more, then saw those results before making a second request. The second request could follow a region. Every final prompt used exactly 16 distinct frames, rendered at the same size, with the same question and original choices. The reader received no planning transcript. Fixed controls discarded the planning responses. Replay used the same model's choices for the paired question. Preprocessing indexed 148 instants. This is a matched reader budget, not a 16-frame limit on decoding or feature extraction.

|Condition|Correct / 640|Accuracy|Interactive SSL minus condition, pp [95% interval]|
|---|---:|---:|---:|
|Uniform spread|382|59.69%|+0.78 [−1.88, +3.44]|
|Question-blind learned selection|388|60.63%|−0.16 [−2.81, +2.50]|
|Interactive, evenly spaced within requests|387|60.47%|0.00 [−2.34, +2.19]|
|Interactive, learned selection|387|60.47%|Reference|
|Replay partner question's selections|384|60.00%|+0.47 [−2.34, +3.28]|

These are 32 independent sampling units for the bootstrap. The intervals retain both questions, all conditions and all readers per resampled recording. Small effects in either direction remain plausible. The comparison does not establish equivalence.

|Complete readers|Uniform|Interactive SSL|Difference, pp [95% interval]|
|---|---:|---:|---:|
|Two GPT and two Claude models|183/256|190/256|+2.73 [−2.34, +8.20]|
|Four Qwen models, SmolVLM2 and Muse Glimmer|199/384|197/384|−0.52 [−3.13, +1.82]|

Claude Sonnet 5.6 had the largest observed increase, 50 to 55 correct. GPT-6.3 Astra scored 55 with uniform and 54 with interactive SSL. Four readers improved, five declined and one tied. These differences each rest on 64 questions. See [all counts](accuracy.csv) and [per-model uncertainty](contrasts.csv). Open models used constrained decoding, including quantized Qwen4 and Muse. The two groups differ in many ways.

## The visual selector did learn something

The new 449-parameter ranker learned only from visual reconstruction on 40 simulated recordings. On eight simulation clips held out from that head, the selected candidate reduced nearest-neighbor feature error by 19.60% on average, versus 18.34% for the most temporally distant candidate. The language models stayed frozen. No task examples, benchmark questions, video categories, answers or test scores were used to fit the ranker.

In a **post hoc** real-video diagnostic, we scored the quality of four supplementary full frames against unselected observations from the other candidate partition. Within a fixed gap, learned selection reduced DINOv3 feature error by **47.70%** versus **43.22%** for even spacing. The difference was positive on all 32 recordings after averaging over gaps and rounds. The paired interval for the difference was +3.78 to +5.19 points. For global requests, the corresponding reductions were 18.45% and 14.44%.

[These measurements](transfer.json) test coverage in the same representation used to select frames. They do not measure whether the selected frames resolve the specific question. One trade-off was visible in time coverage. The longest unsampled interval averaged 14.34% of clip duration for interactive SSL and 8.20% for uniform. Concentrating on a detail can leave a short event elsewhere unseen. [Inspect interval lengths](intervals.csv).

## How often did the question change the evidence?

- The two stems produced different first actions on **143 of 320** model–recording pairs. After the second request, final images differed on **210 of 320**. The four hosted readers changed sheets on 112/128 pairs, the open readers on 98/192. The questions share a recording and can concern related content.
- With different images, the intended question's route earned 273/420 correct versus 269/420 on the partner's route. On 220 identical-media repeats, only one prediction changed. The changed-media subset depends on the model's decisions. The full paired comparison is the stronger test.
- Qwen2.5-VL requested gap A on 62/64 first turns. Muse requested B on 62/64 and produced different final sheets on only 5/32 pairs. Qwen3-VL chose the global action on all 64 second turns. Qwen3.5 chose a regional zoom on 62/64. These patterns are consistent with strong action preferences. A single prompt and fixed action order cannot distinguish visual strategy from preference for particular letters or positions.
- Across 182 regional requests, the selected track had a proposal on 393 of 728 crop tiles. The remaining 335 used the static crop. Availability does not verify that the track followed the right object. All responses on the complete panel parsed successfully.

## What still failed

**198 of 640 model–question pairs were wrong in all five conditions.** This includes 35/256 among the completed hosted readers and 163/384 among open readers. The examples below were selected after scoring to illustrate distinct failure modes. Links open the exact route and answer. The explanations describe the saved evidence and leave causal attribution open.

|Case|What the evidence shows|
|---|---|
|[Repeated actions · Qwen4 · local archive](../../evidence/LOCAL.md)|Uniform gave the keyed count of three. Interactive retrieval gave two. Both extra sheets concentrated between 9.55 and 11.05 seconds on the paper, leaving earlier hand movements to the overview. Three readers lost this item, none recovered it.|
|[Which repetition differed? · Sonnet 5.6 · local archive](../../evidence/LOCAL.md)|Every supplemental frame came after 8.5 seconds in a 14.1-second recording. The key says the second repetition. The reader picked the third. Only one of ten interactive readers got it right. The images do not establish which repetition was missed.|
|[Backpack order · GPT-5.4 mini · local archive](../../evidence/LOCAL.md) and [Claude 4.6 · local archive](../../evidence/LOCAL.md)|Both chose F twice, giving identical evidence concentrated on closing the bag. GPT changed from A to the keyed B. Claude answered C. The recovered answer alone does not demonstrate successful localization of the packing sequence.|
|[Water temperature · Astra · local archive](../../evidence/LOCAL.md)|Astra localized the pour and requested the upper-left detail. It answered hot. The key says cold. The available images show the pour but no direct measurement of temperature. Nine readers missed this item in every condition.|
|[Tabletop premise · Astra · local archive](../../evidence/LOCAL.md)|All ten readers missed all five passes. The key rejects the premise that an object was removed. The frames show a ball moving near a fixture and a hand reaching in. The timing and meaning of removal deserve independent review. The key was preserved.|
|[A recovery · Sonnet 5.6 · local archive](../../evidence/LOCAL.md)|The reader inspected the return of the table and then the earlier camera turn. It changed from spoon added to the keyed answer that the spoon and oil bottle moved. Even spacing within these requests and blind learned selection also succeeded. The partner route reversed the requested gaps and missed.|

There were only **five questions tagged sequencing**. Uniform scored 21/50 across ten readers, interactive SSL 24/50 and interactive even 25/50. The three action-counting questions went the other way, 16/30 to 13/30 for interactive SSL. These are post hoc counts on mixed questions. They cannot support a specific claim about before/after reasoning. [All annotation slices](annotations.csv).

## Unfinished Gemini calls

The run saved 7,234 of 7,680 planned responses, including **3,449 final answers**. All six open models ran on a Colab L4. The session was released. The API first reported a project spending limit, then exhausted prepaid credits. There were no retries based on correctness.

|Endpoint|Recorded responses|Final answers|Still needed|
|---|---:|---:|---:|
|Gemini 3.5 Flash Lite|569/640|249/320|71|
|Gemini 4 Neon|265/640|0/320|375|

For Flash Lite, 48 questions have both uniform and interactive SSL answers. Uniform got 36 and interactive SSL got 32. Across 47 questions with all five answers, these scores are 35 and 32. This is an incomplete subset. Neon completed planning for some requests but reached no final answers. Missing outputs were neither filled in nor scored wrong.

Allowing every missing answer to be either right or wrong, the planned 12-model primary difference could still range from **−10.16 to +10.29 points**. This is a worst-case bound, not a confidence interval. [Full-panel bounds](bounds.json) · [Response inventory](coverage.csv).

## Decision

Keep uniform sampling as the comparison default. The learned representation covers more visual states, but the current loop has yet to show that it retrieves the most useful evidence for a question. The next general-purpose test should randomize the action labels and their order while retaining the same physical requests, and measure whether the reader still chooses the same physical time window. That separates action-position bias from evidence-based selection without training for particular events, objects or video genres. Test any revised system on a fresh recording panel.

The [Perception Test](https://github.com/google-deepmind/perception_test) recordings are new to the project by source ID and hash. We cannot establish absence from the foundation models' pretraining. The panel was selected without task or content preferences. See the [sampling boundary](boundary.json), [technical methods](Methods.md) and [source credits](sources.csv).
