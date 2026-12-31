# A better score can hide the wrong rule

**Keep the two decisions separate as a baseline.** We tested whether starting the model’s second answer with its own first choice would help it tell which action started earlier or later. In the main English format, neither Qwen nor SmolVLM2 got both rules right on a single pair. Qwen returned the right event IDs a little more often. Every one of those successful pairs contained a wrong rule.

[Walk through one recording](reading.md) · [See the full tables](Appendix.md) · [Inspect the replies · local archive](../../evidence/LOCAL.md)

## What does the model have to do?

Take [recording F007 · local archive](../../evidence/LOCAL.md). We showed each model 15 frames and a verified table of two actions. Both event IDs were already supplied. Here are the two columns that explain the mistake.

| ID | Action | First frame | Occurrences |
|---|---|---:|---:|
| M | Tearing something into pieces | 19 | 2 |
| V | Pretending to pour | 388 | 1 |

Which action **started later**? The correct operation is to choose the **larger start time**. Qwen chose the **smaller count**. V happens to have both, so the code returned the right ID. On [F003 · local archive](../../evidence/LOCAL.md), switching to the new method lost the pair. The action that lasted longer had started earlier.

We tested two ways of asking for the rule. Each uses at most two calls and the same first response. The interpreter then applies the rule to the same numbers.

- **Separate** asks whether to take the smaller or larger value. A second, independent request asks which column to use.
- **Prefix** takes the model’s own choice, starts its next answer with words such as “Use the larger”, and lets the model finish the sentence. We never supply the correct comparison in this test.

An **exact pair** requires the right rule for both opposites on the same example. An **ID pair** requires the right two event IDs, however obtained. A **strict pass** requires all three wordings in both playback directions, or 12 correct answers on one recording.

## What happened on 160 fresh recordings?

Each row covers 960 pairs of earlier and later start questions. The arrows go from separate to prefix. Changes are percentage points. Brackets give 95% intervals from resampling whole recordings.

| Model | Exact pairs | ID pairs | ID pairs fixed / lost | Change in ID score |
|---|---:|---:|---:|---:|
| Qwen3-VL 2B | 0 → 0 | 171 → 193 | 126 / 104 | +2.29 [−0.31, +5.10] |
| SmolVLM2 2.2B | 0 → 0 | 92 → 0 | 0 / 92 | −9.58 [−11.88, −7.50] |

Neither model passed all versions on any recording with either method. Both missed the [criteria set before testing](protocol.md). Across first starts, final finishes, active time and counts, Qwen fell from **1,403 to 1,103** correct ID pairs out of 3,840. It lost 132 on finishes and 190 on duration, gained 22 on starts and tied on counts. SmolVLM2 dropped from 411 to zero.

[Explore the paired scores](chart.json)

## The two models failed in different ways

**Qwen got the earlier rule right 926 times out of 960 and the later rule right zero times** with separate choices. Starting the reply with its first decision cut earlier successes to 426. Later stayed at zero. When given the rule explicitly, Qwen copied it correctly on 2,557 of 2,560 separate requests and 2,555 with the prefix.

For later starts Qwen chose “smaller” 803 times out of 960. It chose “larger” 54 times and produced 103 unusable first replies. On all 54 correct first choices, the prefix method then picked duration. [See F001 · local archive](../../evidence/LOCAL.md) or [check the component counts](polarity.csv).

**SmolVLM2 struggled to express a rule.** Only 11 of its 1,920 individual prefix answers to start questions could be used. None formed a complete pair. On [F001 · local archive](../../evidence/LOCAL.md) it completed the answer with the word “quantity” instead of giving a column name. It could copy a supplied rule in the prefix format on 2,535 of 2,560 requests, but only 1,013 separately. The observed loss is a real failure of this interface. It tells us little about which rule the model would have chosen in another format.

## Why did the earlier experiment look promising?

The [E38 exploratory result](../Operators/word_diagnostic.md) used only the best allowed next token for each decision. We deliberately repeated that comparison on the new recordings. Keeping the two old wordings gives 640 pairs.

- **Restricted tokens.** Qwen improved from 91 to 192 exact pairs and 310 to 354 ID pairs. The ID gain was 6.88 points [3.75, 10.00]. Yet strict ID passes fell from **46 to 18** of 160 recordings.
- **Full replies to those same prompts.** Reading the whole answer instead of the best allowed token left 287 correct ID pairs with separate choices. The prefix produced zero readable pairs. The old wording is a poor fit for full generation.
- **English sentences for the same questions.** The prefix now lost 42 ID pairs, from 171 to 129. We changed the instructions, table labels and answer grammar together. This comparison cannot isolate one of those changes.

The modest gain in the main test came entirely from the third wording. Asking which action “gets under way first” and which “gets under way second” raised ID pairs from **0 to 64 of 320**. That offset the 42 losses on the older wordings. All 64 new successes still used at least one wrong rule. Across all 1,920 individual start questions, Qwen’s correct IDs fell from 1,097 to 1,073. [Same-wording comparison](formats.csv) · [Individual answers](singles.csv)

## Did the answer format change the conclusion?

Neither model reached our 90% copying threshold on all three methods during development. Before the test we added a second format for each model. We kept the original decision rule. This comparison uses the **same 160 recordings**.

| Model and change | Readable start pairs | Exact pairs | ID pairs |
|---|---:|---:|---:|
| Qwen, put the question last | 425 → 398 | 5 → 4 | 108 → 81 |
| SmolVLM2, list phrases and put the question last | 121 → 274 | 0 → 0 | 60 → 129 |

Qwen now copied a supplied rule on over 99% of individual requests for each method, including a single joint response. But asking it to **choose** the operation often produced extra text. For example, [F128 · local archive](../../evidence/LOCAL.md) contains the correct comparison inside a longer explanation. We left the original scoring rule unchanged. Of 398 pairs readable under both methods, 106 → 81 gave both correct IDs.

SmolVLM2’s apparent gain was entirely in pairs where only the prefix produced two usable answers. On the 121 pairs both methods could express, the same 60 were correct. SmolVLM2 still struggled to copy the supplied rules. Its one-call joint response got 74 exact pairs and 187 ID pairs. That exploratory result uses a different response format and call budget. [All methods](robust/scores.csv) · [Shared readable pairs](robust/splits.csv)

**Could unusable replies hide an improvement?** In the main format Qwen gave two readable answers under both methods on 857 of 960 pairs. None selected both correct rules. Keeping the readable parts fixed and allowing every possible meaning for missing parts, the prefix could improve exact pairs by at most **2 of 960**. That is below the 48-pair minimum set in advance. SmolVLM2 and the question-last formats have far more missing answers and wider [bounds](Appendix.md#how-much-could-response-handling-explain). This calculation measures what the parser could hide, separately from uncertainty about new videos.

## What do the images contribute?

We also let the reader name an ID directly in one call. Here are correct start ID pairs out of 960. The first two columns omit the numeric log. The last two add it. All four conditions include two named actions and 15 images.

| Model | Unrelated frames | Correct frames | Log + unrelated | Log + correct |
|---|---:|---:|---:|---:|
| Qwen | 111 | 133 | 318 | 307 |
| SmolVLM2 | 83 | 73 | 170 | 170 |

Keeping the right pictures and adding the table helped both models. With a table present, substituting another recording’s pictures left similar direct scores. Without the table, matching images raised Qwen’s score across **all four quantities** by 2.27 points [0.60, 3.96]. The start-only interval reached zero. We used one fixed assignment of unrelated pictures.

**Similar totals can hide unstable choices.** In a follow-up analysis we kept the question and numbers identical and replaced the pictures. Among 1,716 readable comparisons of individual start questions per method, Qwen changed its rule **66 times** with separate choices and **576 times** with the prefix. Its final ID changed 64 and 300 times respectively. These are repeated questions on 160 recordings. [All comparisons](Appendix.md#does-the-reader-keep-the-same-rule)

For example, in reversed recording F002 the earlier start is S, at frame 70. The separate calls selected the smaller start time in both versions. The prefix selected the shorter duration with [matching images · local archive](../../evidence/LOCAL.md) and the earlier finish with [unrelated images · local archive](../../evidence/LOCAL.md). Neither was the requested rule. Only the first happened to return S.

**Reversing playback was revealing.** In 480 comparisons the correct start ID had to switch when we played the same frames backwards. With matching images and no log, Qwen switched only 25 times and got both playbacks right 13 times. SmolVLM2 switched 16 times and got both right 8 times. Adding the mirrored log raised these to 93 and 25 correct comparisons. The other 480 comparisons should keep the same ID because one action begins first and finishes last. [Reversal counts](reversal.csv)

## What this settles

Choosing the comparison first helped Qwen on the old restricted words. That benefit did not carry over reliably to ordinary answers. The evidence points to two problems. The model can misunderstand the operation even with correct measurements, and a reply can fail the requested format. A better tracker alone cannot explain errors on an already correct table. These results do not establish that new model weights or a new architecture are necessary.

**Next step before training.** Have two reviewers independently read a sample of the saved replies without the questions or expected answers. Ask which comparison and quantity each reply actually states. Keep ambiguous or incomplete replies separate. If clear answers were rejected, improve the interface and validate it on new material. If reviewers confirm wrong rules, test whether changing only a relevant timestamp changes the returned ID while the selected rule stays the same.

## Scope and checks

We used two frozen checkpoints on an NVIDIA L4. The 160 test recordings and 16 separate development recordings come from Perception Test validation. We excluded the project’s 788 earlier IDs and replaced [one exact video duplicate under a new ID](screen.md) before inference. The split can still share people and places. We cannot check exposure during pretraining.

The questions are ours. The measurements come from published action intervals checked against frame timing and recomputed for reverse playback. We used their timing to select images even in the no-log control. This measures use of supplied evidence on a selected panel. It cannot establish performance on raw video, on a new dataset or across larger model families.

Natural answers used the full vocabulary with greedy decoding and a 20-token cap. The fixed parser counted incomplete replies and extra explanations outside the requested forms as failures. We saved both possible continuations and scored only the reader’s choice. The [appendix](Appendix.md) covers missing answers, copying, screen exclusions, timing and numerical checks. [Reproduce the analysis](README.md) · [Inspect the independent recount](verification.json)
