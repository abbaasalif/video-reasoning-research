# E36 · Where does Qwen lose the meaning of motion?

**Plan fixed before model inference · 29 December 2026 · Extension of E35**

In [E35](../Motion/Findings.md) Qwen got every horizontal direction case right with the exact displacement. It always answered “down” or “last frame” on the other questions. Changing both signs together shifted some of the underlying scores, so it was unclear which component Qwen read. Here we hold the video, marker, model and answer budget fixed and change individual components. We give correct measurements directly. There is no training, retrieval, tracking model or answer correction.

## Data and exposure

Use real annotated frames from the public [YouTube-VOS 2019](https://youtube-vos.org/dataset/vos/) training partition as held-out evaluation material. Use the same [archive revision](../Motion/source.json) as E35. These are new recordings for this project's reader evaluations. The E35 mask census examined the archive for eligibility. Exclude every recording from the 252 reviewed for E35, even unused reserves. Base-model exposure during pretraining cannot be verified.

Start from the E35 visibility rules. Select 15 uniformly spaced annotated frames from first to last. Require the target to occupy at least 0.05% of every view and 0.2% at the first, middle and last. Fit and pad to 192 × 128. Measure the center as the mean of visible target pixels on the original annotation and transform the mean to image coordinates. Require an absolute change of at least 9.6 pixels on both axes. This includes camera movement and changes in visible shape. “Exact” is relative to these masks.

Use seed 36911 to sort source and target IDs by SHA-256. Choose one eligible object per recording. In each of four displacement quadrants, take 20 recordings with the larger horizontal displacement magnitude and 20 with the larger vertical one. Screen the first 26 candidates per cell. Require a unique larger component even after rounding to three decimals. Require the full middle-frame dot including its outline to be inside the target. Exclude potential duplicate shots before seeing model outputs. Use five-view perceptual fingerprints in both directions with an 18% distance threshold against 1,425 earlier entries, all 252 E35-reviewed clips and earlier retained E36 recordings. Also check available frame hashes, review contact sheets and inspect candidate local-feature matches. These checks may miss edited duplicates or shared filming sessions.

The fixed panel contains 160 recordings and 160 targets. Every recording has two tested axes. The eight cells are balanced by design. Scores do not describe all natural motion, the full dataset or recovery after complete occlusion.

## Test questions

All visual prompts use the same 15 individual frames and magenta marker on frame eight. Reverse playback reverses the order of those frames and exchanges the two endpoint coordinates. A positive change means right on x and down on y. We retain E35's unmodified image-only and exact-pair prompts for the two original questions. Correct inputs are called estimates in the prompts to keep the interface fixed.

| Question code | What is being tested | Answer choices before swapping |
|---|---|---|
| axis | Identify the relevant coordinate for “rightmost” or “lowest” | horizontal / vertical |
| lookup | Select the printed change for the named axis from two components | x value / y value |
| sign | Read the sign of the printed change for a named axis | negative / positive |
| direction | Report the movement of the visible center | left / right or up / down |
| endpoint | Compare just the two endpoints for rightmost or lowest | first frame / last frame |
| rephrase_dir | Same direction, independent wording | Same as direction |
| rephrase_end | Same endpoint, different wording | first frame / last frame |
| opposite | Compare the endpoints for leftmost or highest | first frame / last frame |
| rename | Same endpoint stem with different choice words | start / end |

A case requires all four A/B decisions correct for one recording, question, axis and evidence condition. We cross both playback directions with both answer orders. Reversal changes the correct direction, sign or endpoint. On the axis and lookup probes, the desired axis remains fixed and both axes must also be checked jointly to rule out always selecting one field. In lookup the numbers change under reversal. On the opposite question the required endpoint reverses relative to the original. Do not force these relationships at inference.

## Evidence conditions

The complete condition matrix is in [questions.py](questions.py). Each prompt is a new, independent call with no history. All conditions run on every recording for each included question and axis. The original direction and endpoint tasks each have 21 conditions. The nine question forms together have 74 combinations per axis. Per recording this gives 148 four-presentation cases, 464 image decisions and 128 text-only decisions, or 94,720 decisions overall.

- **Both components.** Use the exact x and y changes, written x first or y first. In a two-by-two intervention independently leave or negate the requested component and the other component. All magnitudes, frames and questions stay the same. Compare the exact vector, only the other sign flipped, only the requested sign flipped and both flipped. Judge final answers by the actual marks and playback, even under misinformation. The sign probe only uses changes whose requested sign is correct.
- **One component.** Present only the requested number and keep E35’s positive sign definitions. The explicit version gives negative definitions too. The bare version removes the definitions. This separates the competing number from the instruction wording.
- **Polarity and direction words.** Replace the single signed decimal by “positive” or “negative” with the original legend. In another arm supply the direction word instead, with or without the original legend. Asking for direction with a word already given is a copying control. It cannot count as independent motion recognition. Asking for the endpoint with that word tests the remaining relation.
- **Positions.** Show only the requested coordinate at the two endpoints in playback order, with no first/last label attached to either value. This bypasses the signed change and requires comparing two numbers. These positions are expressed in input pixels.
- **Controls.** Image-only trials omit measurements. Text-only prompts omit all visual tokens, retain the same task description and have the same numbers or words. Text-only and word trials are diagnostic interventions. No model receives a label indicating the correct answer letter.

## Primary comparisons and decisions

We focus on the vertical axis because it failed in E35. Define success as all four presentations correct. For each comparison, compute the difference on the same 160 recordings. Report fixes, losses, the difference in percentage points, a 95% paired recording bootstrap interval from 20,000 draws with seed 36911 and a two-sided exact paired sign-flip test. Adjust four p-values together with Holm’s method. Call a contrast practically clear if its absolute difference is at least five percentage points, the interval excludes zero and the adjusted p-value is below 0.05. Report the sign of every effect. There is no claim of equivalence when a test fails this rule.

| ID | Score subtracted | Score added | What a positive difference suggests |
|---|---|---|---|
| A | Sign with x then y | Sign with y alone | A competing component makes sign reading harder |
| B | Direction with the single y number | Direction with the y polarity word | Converting a printed signed decimal to polarity is costly |
| C | Direction with the single y number | Sign with the same number | Reading the sign is easier than translating it into up/down |
| D | Endpoint with a direction word, no legend | Direction with the same word | The first/last relation or its answer format adds a cost after direction is available |

These tests complement one another. Their differences are not additive causal shares. A comparison between two questions changes the language and the required output. A low score on both can hide a genuine difference in the model's preferences. Check direct lookups, missing negative definitions, copy controls and raw scores before drawing a conclusion about a processing stage. The horizontal comparisons, other prompts, counterfactuals and item-level breakdowns are diagnostics.

## Checks beneath the selected answer

Record both raw next-token logits. Compute the correct answer's score minus the incorrect answer's score, after mapping option letters back to their meaning. Average over both orderings and playbacks within a video. For each of the two field orders, measure the change when the requested sign is corrected, averaging over both settings of the other sign. Measure the corresponding effect of correcting the irrelevant component. For that component, also align the effect with the sign of the other number, because its direction agrees with the target on half the clips and disagrees on the rest. Count actual choice switches separately. Check the response gap when the desired answer is up versus down, first versus last, and whether swapping choice order changes the word. Score shifts do not count as successful answers.

Report case-level transitions between stages, paired first/last versus opposite and alternate questions, and differences between text-only and visual conditions. A word copied from an input and any arithmetic that uses a known question template are diagnostics only. Keep unanswerable-video reasoning, full time ordering and generalization beyond these selected probes out of the claims.

## Execution and integrity

Use frozen Qwen/Qwen3-VL-2B-Instruct revision 89644892e4d85e24eaac8bacfd4f463576704203 in BF16 with SDPA on an approved Colab GPU. Use four rows per batch for one condition, in forward, reverse, swapped forward and swapped reverse order. No vision feature reuse or cross-prompt KV caching. Score only the single A and B tokens. Pick the higher score with A winning a tie and also recompute with B winning ties. Store hashes, prompts, logits, selected letters, batch metadata, raw inputs and masks. No exploratory tuning or selection on responses. Save complete recordings atomically for recovery. In a technical interruption only resume unfinished recordings using the same frozen code. Report missing comparisons and any deviation. Reconstruct truth independently from the saved mask centers after inference.
