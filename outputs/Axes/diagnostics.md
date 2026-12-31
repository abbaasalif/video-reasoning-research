# E36 · Additional checks on scores

This supplement was specified during inference, before inspecting results. The [locked plan](protocol.md) defines the four primary comparisons. Everything here is descriptive. No labels or adjustments from this file go to Qwen. No answers are changed.

## Does the preferred word move with the evidence?

For questions that should change under reversal, give the two **meanings** an index of 0 and 1. Examples are up and down, or first and last. In the opposite question, index 1 still means last even though a negative displacement now calls for it. The raw margin is the score for meaning 1 minus the score for meaning 0. In each recording, reversal makes each meaning correct once for each order of the answer choices.

For each choice order, look at the margin when meaning 1 is correct and the margin when meaning 0 is correct. Call half their difference the **response to reversal**. A positive value means the preference shifts toward the desired word. Half their sum measures a preference for one word across presentations. If the preference is larger than the response to reversal, the preferred word will often stay the same in both playbacks. At equality, score ties and the order of choices can decide the answer.

Average the two responses to reversal and the two preferences. Also record half their differences to measure how the response and preference change with choice order. These four numbers reconstruct all four margins. Count separately how often both orders move in the right direction and how often Qwen gets every answer right. A positive shift can coexist with four-presentation failure. A raw margin has no universal unit of confidence.

For axis and lookup, the required field stays fixed under reversal. Compare x and y questions within the same recording, playback, field order and A/B order instead. Margins are expressed toward the vertical field. A positive difference means Qwen gives it more weight when it is requested. The test of actually selecting both fields still requires eight correct choices.

## Does a distractor or a later answer word dominate?

For sign questions the true number stays fixed when the irrelevant sign flips. Count switches and the mean change in correct-answer margin. Align the latter with agreement between signs to detect dependence on the distractor. On the direction and endpoint questions, cross all four sign combinations as in the primary protocol. Only correction of the target sign should matter to a reader using the right field.

For endpoint questions compare matched choices for the original, opposite, reworded and renamed variants. The expected endpoint must change for the opposite question. It should stay the same on both controls. Summarize decisions by their meaning, including whether the required endpoint is first or last. Agreement on two formulations can occur when both answers are wrong.

## Which recordings illustrate the contrasts?

[examples.py](examples.py) defines 26 diagnostic patterns before inspecting scores. We record all matching IDs, even if none match. The first ID in lexical order supplies a reproducible example. When possible the link opens the first presentation on which only one of the two conditions is correct. The owl recording A002 was chosen from its images before looking at answers to illustrate how to read the diagram. A case selected for a pattern cannot estimate that pattern's prevalence on its own.

## Bounds on interpretation

These probes isolate **observable behavior**. A reader that can report the sign explicitly may still ignore it when asked for an endpoint. Giving a word removes a computation and can introduce a lexical cue. Removing one component also changes text length and relative position. The signed-decimal and polarity-word prompts differ in magnitude information and tokenization. Reversing a video also reverses any supplied true change. These comparisons do not expose an internal processing trace or establish which layer causes an error.
