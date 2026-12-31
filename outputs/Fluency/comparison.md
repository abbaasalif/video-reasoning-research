# What changed between the experiments?

This is a **descriptive analysis of saved replies**. I wrote it while the primary run was in progress, after checking the first example and before calculating aggregate results. The [registered conclusions](protocol.md) and [format addendum](robust/protocol.md) are unchanged.

The earlier comparison tested whether using the reader's own smaller or larger decision to begin its second reply helped relative to asking for the column independently. Denote that difference in percentage points by *gain*. A gain for one prompt family does not tell us how much gain another family will produce.

Keep both old wordings, the same 160 recordings, the same playback orders and the same verified inputs. This gives 640 start pairs per reader per method. Compare each gain on both exact operations and correct event IDs. Measure the change in gain between adjacent settings. For each comparison, resample each recording with all its answers together, within the eight sampling cells. Use 20,000 samples and the registered seed. These intervals are descriptive and use no additional decision threshold.

| Setting | What changes from the preceding row? |
|---|---|
| Qwen, E38 words with a restricted next token | New data. Fixed words in the E38 question and response instructions. This is the intended replication on new material. |
| Qwen, same requests with full replies | Same raw generations and legal-word scores. Read complete answers instead of selecting the highest-scoring legal token. Unusable replies count as failures. |
| Qwen, English sentences | Same footage, question, numbers and scoring goal. New names, table definitions, instructions and reply grammar. This step changes several things at once. |
| Qwen, question last | The same English sentence instruction appears before the question. This comparison uses the supplemental run. Batch groups can also change numerical behavior. |

SmolVLM2 uses the English sentence and its own additional style, a list of short permitted English phrases before the question. These two settings differ in more than the order of instructions. The additional comparison uses the same recordings. It does not add 160 new cases.

For both readers, also show all three wordings, the new wording alone, the strict number of recordings passing every applicable version, both-valid counts and the number of correct ID pairs with at least one wrong operation. Decompose the net change in correct IDs into the change in exact operations plus the change in correct IDs with incorrect operations. These quantities can move in opposite directions. A zero difference for a component does not mean that the underlying examples were unchanged.

The same-question comparison cannot separate exact-sequence scoring from the output grammar when both are changed. The original word requests with identical saved call records are the cleanest check of the effect of imposing the legal tokens. The natural-language task still asks for a short answer. It does not estimate the performance of a free-form explanation.
