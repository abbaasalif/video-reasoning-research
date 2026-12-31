# Qwen read the sign correctly, then chose “down” every time

**E36 · 29 December 2026 · Qwen3-VL-2B-Instruct · 160 new real recordings**

We gave Qwen the correct vertical change in an object’s position. It identified the sign on **160 of 160 recordings**. When we asked whether the very same change meant up or down, it passed **0 of 160**. It chose “down” on every presentation, including the 320 that required “up.”

**The clearest failures came when Qwen had to turn a measurement into a direction and when it had to use a direction to choose a frame.** It could find the requested number. A second number caused some interference. Removing that number left both failures intact.

[Inspect a recording · local archive](../../evidence/LOCAL.md) · [See all scores](results.csv) · [Read the protocol](protocol.md) · [Reproduce the analysis](README.md)

## One video, three different questions

The owl below moves left and up in the image. Its visible center shifts by −22.603 pixels horizontally and −15.528 vertically. Image y increases downward. A negative vertical change means the owl ends higher, so its center is **lower in the first frame**. We compare only the two endpoints.

<!--CASE A002-->

| Question on the original playback | Evidence supplied | Correct | Qwen chose |
|---|---|---|---|
| What is the sign of the vertical change? | −15.528 | Negative | Negative |
| Which way did the center move vertically? | −15.528 | Up | Down |
| Which frame has the lower center? | “Moved up” | First | Last |
| Which frame has the rightmost center? | “Moved left” | First | Last |
| Which frame has the leftmost center? | “Moved left” | Last | Last |

These are the original choice orders. On the owl, Qwen got the sign right in all four presentations. Even when we provided “up,” it copied the word in one choice order and switched to “down” when A and B changed places. [Inspect that swap · local archive](../../evidence/LOCAL.md) or [compare the two horizontal endpoints · local archive](../../evidence/LOCAL.md). We chose this illustration from the images before looking at outcomes.

## What counts as a pass?

Each case has the same recording, same marked target, one requested axis, one question and one kind of evidence. We test forward and reverse playback. We repeat both with the choices swapped. **All four answers must be right.** A fixed response such as “last frame” gets half the individual endpoint questions right and passes no recordings. An axis or number lookup must also work on both axes to count as a joint pass.

Each picture-based trial uses the same 15 views in the selected playback order. Qwen sees a dot on view eight. An exact measurement is the change in the original mask’s visible center, expressed in input pixels. We compute it independently of Qwen. Camera motion and shape changes count. The model receives neither the masks nor the correct letter. Giving the direction in words deliberately supplies the answer to a direction question. That is a copying control.

## Where does the error appear?

| Independent probe | Horizontal / 160 | Vertical / 160 | Both axes / 160 |
|---|---:|---:|---:|
| Name the axis for rightmost or lowest, frames only | 159 | 160 | 159 |
| Select the requested number, x printed first | 160 | 160 | 160 |
| Select the requested number, y printed first | 160 | 160 | 160 |
| Read its sign, both numbers with x first | 160 | 154 | 154 |
| Read its sign, requested number alone | 160 | 160 | 160 |
| Name direction, frames only | 0 | 0 | 0 |
| Name direction, both numbers with x first | 160 | 0 | 0 |
| Name direction, requested number alone | 160 | 0 | 0 |
| Name direction, “positive” or “negative” | 4 | 0 | 0 |
| Copy the supplied direction | 160 | 59 | 59 |
| Copy it with a rephrased question | 160 | 154 | 154 |
| Choose rightmost or lowest, given the direction | 0 | 0 | 0 |
| Choose leftmost or highest, given the direction | 125 | 3 | 3 |

[All conditions](results.csv) · [Joint passes](both_axes.csv) · [Same-recording transitions](transitions.csv) · [Counts and example links for 26 patterns](case_notes.csv)

**Axis selection.** The explicit lookup was perfect even when the fields changed order. There was still interference on other questions. When y was printed first, horizontal direction fell from 160 to 133 passes. All 27 losses came from the 80 recordings whose signs disagreed. On the vertical sign probe with x first, all six failures also had opposing signs. [See the breakdown](subgroups.csv) and [an example · local archive](../../evidence/LOCAL.md).

**Signed numbers.** With one number, Qwen read every sign correctly on both axes, even without the legend. It still failed every vertical direction case using the original wording. Spelling out “positive” or “negative” left that score at zero. Defining both negative mappings recovered one case. On the same recordings, switching the horizontal cue from a number to a polarity word dropped accuracy from 160 to 4. The representation of the evidence matters.

**Choosing an endpoint.** With the direction supplied, Qwen answered “last frame” on all **1,280** original rightmost and lowest presentations. Changing the options to “start” and “end,” rephrasing the question, or giving the two coordinates in playback order recovered no strict passes for these comparisons. Yet the opposite question, “leftmost,” passed on 125 recordings. **No recording passed both leftmost and rightmost with direction words.** This asymmetry limits any claim about general temporal ability.

<!--CHART-->

## Four comparisons fixed before inference

We focused on vertical motion because it failed in [E35](../Motion/Findings.md). Each row compares two prompts on the same 160 recordings. A gain is a recording that failed the first prompt and passed the second. A loss is the reverse.

| Test and change | Passes | Gains / losses | Change in points [95% interval] | Holm p |
|---|---:|---:|---:|---:|
| A · Read the sign with both numbers → only y | 154 → 160 | 6 / 0 | +3.75 [+1.25, +6.88] | 0.0625 |
| B · Name direction from a signed number → a polarity word | 0 → 0 | 0 / 0 | 0 [0, 0] | 1 |
| C · With the same number, name direction → read sign | 0 → 160 | 160 / 0 | +100 [+100, +100] | < 0.001 |
| D · With the same direction word, infer endpoint → copy direction | 0 → 59 | 59 / 0 | +36.88 [+29.38, +44.38] | < 0.001 |

**C and D met all three criteria.** We required at least five percentage points, a paired 95% interval excluding zero and a two-sided exact paired test below 0.05 after Holm adjustment. We drew 20,000 bootstrap samples of complete recordings with seed 36911. A missed the size and adjusted-test thresholds. B hit the floor in both conditions. At a floor or ceiling the empirical interval can collapse to one value. That describes this sample and leaves uncertainty about new recordings.

<!--PAIRED-->

The largest gap compares two questions with different output words. It establishes a behavioral difference, without identifying a specific neural mechanism. A clear gap in D means the original endpoint question adds a cost even after the direction is supplied. A direction word in the prompt makes copying possible. It does not demonstrate motion perception.

[Prespecified comparisons](primary.csv) · [All paired contrasts](effects.csv) · [Supplementary analysis](diagnostics.md)

## Does Qwen react to the correct sign?

Yes, even when its final answer stays wrong. To separate the two numbers, we held the frames and question fixed and changed only one sign at a time. The table uses x printed first. Each field has 1,280 paired tests per row, crossing four presentations with both settings of the other sign.

| Question | Choices changed when the requested sign flipped | Choices changed when the other sign flipped | Mean effect of correcting the requested sign |
|---|---:|---:|---:|
| Left or right | 1,280 | 0 | +11.64 |
| Up or down | 0 | 0 | +2.31 |
| Rightmost endpoint | 0 | 0 | +0.95 |
| Lowest endpoint | 4 | 2 | −0.19 |

The effect is the change in the raw score for the correct answer minus the score for the wrong answer. Positive means the scores move toward the truth. A larger score does not necessarily win. On vertical direction, correcting the requested sign helped the average score gap on **all 160 recordings**, yet never changed the answer. On the lowest endpoint, the effect was negative on 159 recordings and zero on one. This helps distinguish a strong word preference from an inconsistent use of the measurement.

With just one vertical number, the average score advantage for “down” was **6.76** when down was correct and **2.88** when up was correct. On every recording, both answer orders moved toward the required word when playback reversed. They still favored “down.” In contrast, when x was given first and deliberately made wrong, the left/right choice followed the false x sign in all 640 presentations with the other sign correct. These measurements test reliance on supplied information. They do not show independent visual verification.

[Intervention estimates](shifts.csv) · [Per-recording shifts](shift_by_video.csv) · [Answer words](answer_words.csv) · [Word preferences](preferences.csv)

## How much depends on the prompt?

- **The answer order matters.** With “up” supplied, Qwen copied it in 160/160 original-order presentations and 59/160 swapped presentations. The 101 mistakes all selected “down.” [Giving B priority on exact ties](sensitivity.csv) changes the strict score from 59 to 82. Tests C and D still meet the practical rule. The 160-versus-zero sign and direction contrast has no ties.
- **Changing the sentence matters.** Asking where the center finished relative to where it started raised vertical copying from 59 to 154. It fixed 96 recordings and lost one. Rephrasing left the vertical score at zero when Qwen had to interpret the signed number. This is a wording effect on a copying task.
- **The visual context matters in both directions.** Without frames or the playback preamble, the supplied direction was copied correctly every time. The original endpoint question still failed every time. Each of those text-only word tests has only four distinct prompts per axis. Repeated prompts do not supply 160 independent examples. On the two-number vertical sign probe, adding the frames and preamble increased strict passes from 0 to 154. We cannot assign that difference to vision alone.

These are descriptive checks. [Repeated inputs](distinct_inputs.csv) · [Question and answer variants](relations.csv) · [Detailed decisions](choices.csv)

## What this changes for the harness

The original aim is to help a model reason about unfamiliar videos. A tracker that supplies perfect numbers cannot by itself fix the errors above. A useful next test is to separate **which relationship is requested** from **how the final choice is expressed**. On new outcomes and question templates, ask for a structured relation, compare it with the ordinary answer and check it independently under reversal and a change of reference. Keep the numeric facts fixed within each comparison.

A general calculation can be a diagnostic upper bound. To count as a gain for the harness, the model must identify the correct relation without hand-written rules for “lowest” or “rightmost.” Evaluate unseen relations such as order, duration and repeated events. Include opposite questions, deliberately wrong measurements and identical evidence budgets. Keep gains and regressions together.

## Scope and audit trail

This is a deliberate extension of E35. The same original image-only and exact-pair templates were applied to different recordings. With the accurate pair the result again reached **160/640 cases**, all horizontal direction. Images alone passed **0/640** here and 2/640 in E35. The question forms share recordings. These are separate panels.

We selected one visible target per [YouTube-VOS 2019](https://youtube-vos.org/dataset/vos/) recording from the training partition of the [same archive](../Motion/source.json). We excluded all 252 recordings screened in E35. The new panel balances directions and which component is larger. We checked 2,400 original masks, 1,677 prior video fingerprints and 5,130 prior frame hashes. All 320 signs survived resizing. These are new examples for this project’s reader evaluation. Pretraining exposure and every possible edited duplicate cannot be ruled out.

The original Colab runtime ended after an idle timeout. We retained A001–A096, verified the full prefix byte for byte and resumed at A097 on a second NVIDIA L4. Any later work lost from the first runtime may have been repeated. The environments, frozen model and prompts matched. All 32 distinct text-only prompts shared across the sessions had identical raw scores. The two sessions used about **6.60 Colab compute units** by the observed account balance change, including setup. The GPU was released.

The final archive contains one result per planned presentation, **74,240 with frames and 20,480 text-only**. The 94,720 decisions make 23,680 four-presentation cases across 160 recordings. The scorer reads just the A and B next-token scores. The main rule gives A priority on ties. We counted 825 ties and repeated the scoring with B priority. These conclusions apply to one frozen 2B model and this decision format. Choosing a frame from two endpoints is a narrower problem than answering a general question about events before or after another event.

[Verification](verification.json) · [Runtime and recovery](run_record.json) · [Session comparison](runtime_check.json) · [Evidence index and replay](README.md) · [Inspect every case · local archive](../../evidence/LOCAL.md)
