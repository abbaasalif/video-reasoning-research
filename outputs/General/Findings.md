# Which visual assistance transferred to new tasks?

**The simplest high-coverage input had the highest observed accuracy.** Across 12 checkpoints, 36 uniformly spaced frames in one request scored 148/288 (51.4%). Fixed visual memory scored 144/288 (50.0%) and the evolved harness scored 137/288 (47.6%). A direct answer from 12 frames scored 127/288 (44.1%).

> Use uniform 36 as the baseline for the next transfer study. The difference between fixed memory and uniform 36 was only four answers. These data leave room for a benefit or a loss from memory at the same final panel count.

[Explore the exact evidence · local archive](../../evidence/LOCAL.md) · [Full model and family tables](Tables.md) · [Frozen protocol](protocol.md) · [Reproduce the run](README.md)

## What was tested

We used six [VSTAT](https://huggingface.co/datasets/nyu-visionx/vstat) families held out from earlier harness experiments. Four unique videos per family gave one correct answer at each letter A–D. That makes **24 distinct questions**, each answered by 12 models under eight conditions. There are 2,304 scored answers and 5,040 logged model responses, including 144 development decisions. No model saw an evaluation key or a family label as a separate input. The original questions naturally disclose what the task is.

The shared model interface uses a silent, time-indexed visual overview. Models can request regions, time windows, motion, differences or optical flow. Memory keeps two versioned visual records and lets the model replace either with neighboring full frames. The evolved version also uses sampling parameters selected for coverage on four other clips and model-specific guidance probed on two of those clips. The guidance and sampler were fixed before each model's evaluation. No cup tracker, keyboard recognizer, Morse decoder, puzzle solver, hand-coded answer rule or evaluation-dependent route was used.

The question and answer metadata were inspected for eligibility and letter balancing. “Held out” means held out from harness development and previous runs, with some visual overlap possible, such as cups in different activities. Foundation-model training exposure is unknown. This is a transfer panel within one benchmark.

## What changed relative to a direct answer?

| Condition | Correct | Accuracy | Fixed | Lost | Calls per question |
|---|---:|---:|---:|---:|---:|
| Question only | 111 | 38.5% | 32 | 48 | 1 |
| Direct, uniform 12 | 127 | 44.1% | — | — | 1 |
| Adaptive 12 | 131 | 45.5% | 26 | 22 | 1 |
| Uniform 36 | 148 | 51.4% | 42 | 21 | 1 |
| Model-written Python | 127 | 44.1% | 33 | 33 | 2 |
| Tools only | 136 | 47.2% | 42 | 33 | 3 |
| Fixed memory | 144 | 50.0% | 45 | 28 | 4 |
| Evolved memory | 137 | 47.6% | 41 | 31 | 4 |

Each row is out of 288 model–video pairs. Fixed counts a direct error that became correct. Lost counts a direct success that became an error. The question-only comparison runs in the same direction as the other rows.

**The prespecified primary comparison** was evolved minus direct. The observed change was +3.47 percentage points, with a descriptive 95% family-bootstrap interval of −2.43 to +9.38. A secondary parser recovered unambiguous final choices from some longer replies, reducing the estimated change to +2.43 points. Restricting to pairs with two valid primary answers yielded +2.15. None of these comparisons isolates evolution from extra frames and turns.

**The equal-panel comparison** is more informative for the harness. Relative to uniform 36, fixed memory corrected 26 and lost 30 (−1.39 points, interval −7.29 to +5.56). Evolved memory corrected 25 and lost 36 (−3.82 points, interval −8.33 to +1.39). Against fixed memory, evolution corrected 21 and lost 28. The evolved score remained below both when any one family was omitted. Uniform 36 beat direct in all six families on this panel.

Equal final panels do not imply equal computation. Uniform 36 exposed 36 distinct frame indices. Fixed and evolved memory averaged 31.3 and 30.2 because the model could revisit the same moments. Memory used four calls and roughly 3.3 times the aggregate input tokens of uniform 36. Different tokenizers and provider settings make this an input-volume comparison only. The study does not isolate memory from sampling, revised views or extra turns.

## Where the failures persisted

| Family | Question only | Direct | Uniform 36 | Fixed memory | Evolved | Missed all seven visual methods |
|---|---:|---:|---:|---:|---:|---:|
| Cup stacking | 4 | 11 | 14 | 21 | 18 | 21 |
| Funnel ball | 13 | 12 | 14 | 14 | 9 | 19 |
| Keyboard | 23 | 23 | 30 | 26 | 28 | 11 |
| Morse flashes | 31 | 30 | 33 | 31 | 31 | 9 |
| Number pad | 19 | 19 | 22 | 22 | 21 | 10 |
| Shuffle puzzle | 21 | 32 | 35 | 30 | 30 | 8 |

Each family has 48 model–video pairs across four clips. **78/288 pairs failed under every visual method**. Of those, 73 had seven parseable wrong answers and 27 gave the same wrong choice every time. Both memory variants missed 123 pairs. Uniform 36 solved 19 of those, while both memory variants solved 15 pairs that uniform 36 missed. These are paired outcomes, not counts of distinct videos.

The following trials were selected after scoring to illustrate the patterns. The links open the exact evidence. Switch methods and inspect each turn to check the comparison.

* **A useful retrieval.** [Sonnet 5.6 on cup stacking v105 · local archive](../../evidence/LOCAL.md) had to identify the animal on the seventh cup from the bottom. All 12 models missed with Direct. Sonnet answered giraffe with Direct and Uniform 36. It retained early and middle views with fixed memory and correctly selected hippo. Only three models got this clip right with fixed memory.
* **A regression after revision.** [Gemini 4 Neon on funnel ball v107 · local archive](../../evidence/LOCAL.md) had to compare elapsed times from each ball's own release. Both memory variants selected the early third and optical flow. Fixed retained both and got ball 1 right. Evolved replaced the flow record with neighboring frames and picked ball 6. Its overview also changed, so the edit alone cannot be blamed. Only one model answered correctly with Evolved.
* **Missing an exclusion.** [Qwen3.5 on number pad v119 · local archive](../../evidence/LOCAL.md) correctly identified 5 and 7 as unpressed under Uniform 36. Both memory variants used differences and motion crops and chose 0 and 7 instead. The final sheets indexed only 21 and 20 distinct moments. The logs cannot show whether the relevant press was missed, misread or forgotten.
* **Success without a video.** [Keyboard v114 · local archive](../../evidence/LOCAL.md) offered “standard” alongside three other words. Ten models picked it correctly without images, six with Direct and eleven with Uniform 36. On Morse, question-only already reached 31/48, tying both memory variants. A correct letter gives weak evidence for visual decoding in these cases.

## Did more capable models use the harness differently?

The hosted group scored 72/144 direct, 87/144 uniform 36, 91/144 fixed memory and 84/144 evolved. The open-weight group scored 55, 61, 53 and 53 out of 144 respectively. Fixed memory's small hosted advantage over uniform 36 had a family-bootstrap interval of −4.86 to +12.50 points. The open-weight difference was −5.56 points, with an interval of −11.11 to 0. The groups differ in size, decoding, image processing and quantization of their models, so this comparison cannot establish a licensing or architecture effect.

GPT-6.3 Astra reached 21/24 with fixed memory against 17/24 with uniform 36. Qwen4 went from 8/24 direct to 12/24 under uniform 36, fixed memory and evolved memory. Muse Glimmer reached 12/24 direct and 11/24 under each memory condition. Qwen3-VL fell from 9/24 uniform 36 to 5/24 with fixed memory. See [all twelve rows](Tables.md) for the complete comparison.

The development loop retained the base guidance on ten models. Only Sonnet 5.6 and Qwen3.5 selected the exploration hint. No checkpoint selected the composed hint. Fixed memory revised at least one record on 102 trials and evolved memory did so on 108. The proxy rewards temporal spread, new frames and salience. It has no measure of whether the chosen evidence resolves the question. This limited evolution experiment provides no evidence of reliable additional benefit.

## Could models write useful inspection code?

**209 of 288 programs executed.** Of those, 29 repeated the supplied crop exactly and 48 contained that crop, including wrappers. Only two successful programs explicitly invoked a cv2 operation. Other programs used helper functions backed by OpenCV. There were 67 syntax errors and 12 rejected operations or values. A failed proposal left the overview in place. All 209 successful programs reproduced the original image bytes on replay. All failures reproduced their error class.

[Muse · local archive](../../evidence/LOCAL.md) ran 24 programs but used five distinct normalized programs and repeated the example exactly 12 times. Qwen2.5-VL used the same grayscale wrapper 17 times. SmolVLM2 produced no executable program. In contrast, Astra and Gemini 4 Neon each executed 24 distinct programs. Across the complete Python condition 33 gains and 33 losses canceled out. The test measures one bounded proposal over a 96-frame bank. It leaves general Python proficiency and iterative debugging unmeasured. See [code variety](repertoire.csv) and [programs](programs.csv).

## What we can conclude

There is evidence that increasing the frame budget helped this panel. We did not establish a transferable advantage from the adaptive memory loop beyond that stronger baseline. Cup stacking is a candidate benefit worth retesting independently. Optimizing against these particular failures would make the panel development data.

The current observations combine visual resolution, temporal sampling, model perception, retrieval, answer priors, reasoning and response format. They cannot distinguish a difficult computer-vision problem from a reasoning failure. The next discriminating experiment would freeze this interface and evaluate a fresh set of families with independently annotated decisive observations. Compare the same questions under raw video evidence, verified visual observations and an accurate event timeline. Score observation recall separately from conditional answer accuracy. Keep the new labels out of the retriever, and balance answer plausibility using a blind control. That would identify which errors survive correct perception.

### Measurement notes

The six-family bootstrap resampled whole families 20,000 times, retaining the matched outcomes of all models. Four clips per family, shared examples across models, one response per condition and exploratory secondary contrasts limit generalization. The intervals are descriptive. The 288 pairs are not independent video samples. Open models were forced to choose a legal discrete token. Hosted models produced text with invalid final responses counted as misses. There were 21 intermediate defaults in fixed memory and 20 in evolved memory. See [answer audit](answer_audit.csv) and [paired estimates](paired.csv).

All 12 checkpoints completed 420 responses apiece. Early Qwen3 and Qwen4 runs stopped because the GPU image loader initially missed newly generated inspection sheets. The loader was corrected to reuse the same hash-checked lookup as the hosted runner. Prior responses were retained. The final replay verified the request sequence, evidence and development decisions. [Reproduction notes and attribution](README.md) document this change, runtime settings and the source videos.
