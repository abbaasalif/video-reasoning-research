# E38 · Where does the two-word response change the result?

**Supplementary analysis, added during collection.** This is a descriptive use of decisions already listed in the [frozen plan](protocol.md). It does not change the 12 main comparisons, thresholds, reader, data or prompts. The independent and two-word requests have different instructions. The contrast between them alone cannot show which choice changed.

Consider the question “Which event type starts later?” with both IDs supplied. For quantity first, an independent first choice could be `length`. The prompt asking for both words might give `start`. We have a separate comparison request and a continuation score after each possible first answer. This permits four ways to assemble two choices.

| Route | First answer | Second answer |
|---|---|---|
| Independent | Ask for one word | Ask separately for the other word |
| Change first only | Start the two-word response | Ask separately for the other word |
| Change second only | Ask for one word | Use its value as the first word of the two-word response and read the continuation |
| Both changes | Start the two-word response | Read its continuation |

Use the same steps in comparison-first order. The two middle rows are recombinations. They can be run with two legal-token evaluations each. They require no correct prefix, answer or knowledge of the question type to choose a path. A conditional response changes both the instructions and the preceding word. We cannot attribute a difference specifically to causal attention between the words.

The primary endpoint for interpretation is still the pair of full operations. Show event IDs separately. Count the passes and matched gains and losses for each change from either starting point, within each word order and tie convention. The interaction is the change caused by switching the second step with the two-word first step minus the same change with the independent first step. This is a decomposition of the saved responses. It does not select a new interface or make an inference about a new panel. Inspect the A and B letter and plain-word pair transitions separately to see how many changes in accuracy involve the wrong operation returning the right event.

The middle routes are outside the [main case viewer · local archive](../../evidence/LOCAL.md). The [word traces](word_traces.csv) give both raw slot numbers per question to check them in [the original responses](predictions.jsonl.gz). [Pair counts](word_paths.csv) · [Steps](word_steps.csv) · [Transitions](transitions.csv) · [Code](decompose.py)

After scoring, we added [descriptive intervals](word_intervals.csv) for every middle route. The [calculation](descriptive.py) uses the main study's 20,000 draws of whole recordings within the eight cells. The intervals are individual ranges. They do not adjust for the number of variants examined or cover uncertainty from trying a different reader, wording or sample design.
