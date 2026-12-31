# How to read the comparison

Think of a question as a request to pick a row in a table. For **which action starts later**, we need two choices. Use the *start time* column. Pick the *larger* value. The computer can now compare the numbers and return the ID.

Here is the [first test recording, F001 · local archive](../../evidence/LOCAL.md). A person turns something on twice and moves objects four times. The [15 frames · local archive](../../evidence/LOCAL.md) are shown in playback order. The labels come from the dataset. Each row combines all occurrences of one named action.

| Action | ID | First start | Last finish | Active frames | Count |
|---|---|---:|---:|---:|---:|
| Moving objects | J | 252 | 626 | 118 | 4 |
| Turning something on | T | 136 | 767 | 146 | 2 |

**Which starts earlier?** T, because 136 comes before 252.  
**Which starts later?** J, because 252 comes after 136.  
**Which finishes later?** T, because 767 comes after 626.

Starting later and finishing later give different answers here. On other recordings they agree. Half the test recordings have each arrangement. Scoring the operation itself catches mistakes that a correct event ID can hide.

**Earlier means an earlier first frame.** Both actions may continue or happen again after that frame. This question does not require T to have ended before J began. If we play the video backward, the last frame becomes frame zero. The new first starts are 79 for T and 220 for J. T still starts earlier in [this reversed example · local archive](../../evidence/LOCAL.md).

## What did the two questions buy us?

The independent method asks for a comparison and a quantity in two separate conversations. In the conditional method, the first conversation is identical. In the second one, we start the reader's reply with the comparison it chose and let it continue. If it chose “larger” we can supply “Use the larger” and see whether it writes “start time.” No correct comparison is supplied in this test.

A joint reply asks for both decisions at once. A second control repeats the first choice in the user's question. A direct answer asks the reader itself to name the winning event. Only this last method lacks a visible operation to inspect.

## The model's actual choices

On this [later-start question · local archive](../../evidence/LOCAL.md), Qwen chose “Use the larger value.” It got that part right. The problem came when it selected which numbers to compare.

| Method | Calculation selected by Qwen | Returned ID |
|---|---|---|
| Separate choices | Larger finish time | T |
| Begin with its first choice | Larger duration | T |
| One joint answer | Smaller count | T |
| Repeat its first choice in the request | Larger finish time | T |
| Direct event ID | No visible calculation | T |

All five paths missed J. On the [earlier-start question · local archive](../../evidence/LOCAL.md) the first two both selected the smaller start time and answered T correctly. They failed the pair because they answered T in both directions. This is one example. The [main results](Findings.md) count all recordings.

## What counts?

- A **pair** passes if both opposite questions pass on the same evidence. Always naming T can get one question right. It cannot pass the pair.
- An **exact pair** uses both correct operations. An **answer pair** returns both correct IDs. Every exact pair also passes as an answer pair.
- For start order, each recording has three wordings and two playbacks. A **strict pass** requires all six pairs, or 12 individual answers, on that recording.
- A **fix** means that changing the method turns a failed pair into a pass. A **loss** is a pass that becomes a failure. The difference divided by all pairs is the change in percentage points.
- When we give the operation explicitly, we measure how well a reader can report the rule. This is the **copy check**. It tells us how well the response format works when operation selection is unnecessary.

The comparisons use 160 evaluation recordings, even when a table shows 960 start pairs. They share the same videos and repeat the same question patterns. Uncertainty calculations keep each recording together. Knowing the correct event log is a major advantage. The separate direct comparison removes that log. It still supplies the two actions and frames sampled using their annotated times.
