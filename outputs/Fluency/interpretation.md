# Reading E39 without counting lucky answers as understanding

**Diagnostic plan, written during the additional development check and before test inference.** Refer to the [primary plan](protocol.md) and [separate addendum](robust/protocol.md) for the locked comparison. None of these checks chooses another format, retrains a reader or overrides the decision rule.

## What the words mean

Take [F001 · local archive](../../evidence/LOCAL.md). T is turning something on and J is moving objects. T begins at 136, finishes at 767 and has two intervals. J begins at 252, finishes at 626 and has four intervals. Asking which starts earlier means choosing the smaller initial time, T. Asking which starts later means choosing the larger initial time, J. Choosing the earlier finish also returns J, for a different reason.

- A single question can be correct by coincidence. An opposite pair must answer both directions correctly. A strict pass must cover both directions in each of six forms (two playbacks by three wordings).
- Exact scoring requires the requested operation. Event scoring gives credit for the correct ID. The difference between them is the number of correct answer pairs that contain at least one mistaken operation.
- A direct ID has no observed program. Never infer its computation from its answer. Distinguish pairs with two valid replies from pairs where one fails the exact parser.

## Where can two calls help?

The comparison choice is shared by the independent and conditional procedures. A change must enter at the second step. Count changes to selected quantities on identical choices of smaller or larger. For later starts, count finish-time substitutions, duration, count, invalid outputs and smaller/larger reversals. Separate the effect on conflicts from cases where the wrong comparison gives the correct event. Report invalid cases on all examples and descriptive scores on common valid cases. Conditioning on validity can itself select different examples.

Two different first words are available for each joint continuation. Change only the prefix from smaller to larger and keep the question fixed. Report how often this changes the inferred quantity and how often either prefix yields an invalid reply. This diagnoses prefix sensitivity. It may help choose an operation for the wrong reason. A separate user-message reminder tests whether ordinary follow-up phrasing has the same effect.

For additional arithmetic checks, replace a predicted field or comparison with the requested component, without changing the other prediction. An invalid unreplaced component still fails. Give the number of pairs fixed or lost. This use of a known component measures error overlap. A deployed system does not receive this replacement.

## Data and context

The log reports correct measurements. Program selection can be done from the English question and definitions alone. Even a real gain here would primarily measure an interface for using structured evidence. A correct one-call answer with a table may involve reading the numbers, interpreting the relation and reporting an ID.

For the visual control focus on direct answers without the log, comparing the matching images to reassigned images under exactly the same request. Also compare names alone. When an answer should switch on reversal, check whether the reader switches correctly. When the event stays the same, check both directions too. A response that changes on reversal is not necessarily correct. Count the cases with a real change in the correct start ID separately from nested events where it stays the same. With no table, name-only requests are text-identical in both playbacks. Report any disagreement on these repeats.

## Outputs

Keep prescribed and supplemental runs separate. Check all raw responses against their locked prompt digests. Use observed token counts for the executed path as a cost proxy. The saved collection includes unused alternatives. Each would be unnecessary in a live two-call method. Compare aggregate rankings under a stricter syntax rule, the two tie conventions for the legacy prompts, and the timing and similarity exclusions. Inspect raw examples of gains, regressions and accidental answers, with links to the evidence.
