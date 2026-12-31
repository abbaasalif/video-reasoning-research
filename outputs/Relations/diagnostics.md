# E37 secondary analyses

These are descriptive checks specified before reader inference. They do not add primary hypotheses. [Primary plan](protocol.md)

## Four ways to get different answers to the same question

- Decode each valid token to its event title. Compare the three direct predictions, then repeat with the verified winning title in the prompt. If three incorrect codes resolve to one event, the answer can be consistent and still wrong. Measure agreement separately from correctness.
- Change just one code at a time. Swapping IDs changes both the table and how the inputs are referenced. Swapping letters changes only their output code. Swapping rows also changes table presentation order. Keep the underlying comparison unchanged. Check where a model follows a token, where it follows an event and where it chooses the distractor or a tie.
- Switch the requested polarity, play the frames backwards, restate the question or change which event is named first. An equivalent answer should preserve event identity. Reversed first starts should exchange winners, while the two other relations should be stable. Report both semantic consistency and performance on both sides. Two identical wrong answers can satisfy a stability test.
- Keep pairs, single calls and four-presentation joint successes separate. Compare direct ID choices with all four independent program components on the very same cases. An apparently correct choice can occur despite selecting the wrong field.

## Contributions to program errors

The executable grammar has three inputs to check. These are the data field, the minimum or maximum operator and the two IDs as an unordered pair. For each result, tabulate the exact combination of correct components. Execute all eight combinations of model choices and reference components. Report fixes and losses under each single repair and a full reference check. These replace information after inference. They show what a component repair could do under this interface. They are not additional model predictions or deployable gains.

## Additional checks

- Report how often inputs are copied in order, reversed, duplicated or refer to the distractor. Analyze the two opposite questions as separate calls before requiring both correct. Retain invalid programs.
- Compare ID choices for supplied selections with their deliberately wrong counterparts. With an incorrect cue, distinguish following the cue from recovering the actual event. This is a test of instruction following, since the question explicitly requests the supplied result.
- Tabulate how often Qwen emits one of the requested code tokens as its unrestricted first token, how often the forced winner is tied, and whether the result survives changing the exact-tie rule. Do not equate a first token with a fully parsed response.
- Inspect the subset where including the distractor would change the reference answer or introduce an extra winner. For the two one-occurrence singletons, the equality itself is the target. Compare the tied questions with false tie choices on unequal inputs.
- Check whether failures concentrate when the repeated action is shorter, when it is later or when the camera moves. Labels referring to the same room or action can repeat across different recordings. Only recording IDs are resampled.
- Use R001 as the fixed example. For additional failure types, link the first matching case in the saved order and include its denominator. Keep the clips private.
