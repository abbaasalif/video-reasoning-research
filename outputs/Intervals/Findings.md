# Better timestamps did not reliably improve before and after answers

**Global visual search located events more accurately on the clearest clips. The best use of those frames was a second attempt after the model declined to answer.** Across eight checkpoints, direct answers scored 441/832 (53.0%). A visual-search retry reached 494/832 (59.4%). The previous point-based retry already reached 490/832 (58.9%). The four-answer difference is too small to conclude the new system is better.

[Explore the exact inputs · local archive](../../evidence/LOCAL.md) · [Per-model results](Tables.md) · [Methods and reproduction](README.md) · [Timing annotations](intervals.csv) · [Identity audit](reentry_audit.csv)

## Real-video results

Each checkpoint saw the same 104 questions over 68 masked NExT-QA and Video-MME clips. These are sampled, reconstructed contact sheets. The unit below is one checkpoint answering one question. The last row requires the checkpoint to get both opposite questions right on a single video.

| Set | Direct | Point | Interval | Tracked | Visual search | Point retry | Search retry |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original questions / 320 | 161 | 158 | 161 | 166 | 158 | 171 | 172 |
| Authored questions / 512 | 280 | 292 | 285 | 282 | 289 | 319 | 322 |
| Before / 288 | 159 | 159 | 156 | 157 | 161 | 178 | 179 |
| After / 544 | 282 | 291 | 290 | 291 | 286 | 312 | 315 |
| NExT-QA / 544 | 290 | 285 | 277 | 278 | 283 | 315 | 317 |
| Video-MME / 288 | 151 | 165 | 169 | 170 | 164 | 175 | 177 |
| Both directions / 256 | 88 | 95 | 92 | 90 | 90 | 102 | 100 |

Direct uses 32 chronological views without tools. Point uses a shared earlier GPT-5.4 mini reference and retrieves frames on the requested side. Interval estimates both boundaries. Tracked adds persistent subject and object outlines at the same times. Visual search uses SigLIP2 to search 64 samples across the whole clip, with a weak preference for the initial estimate. The search pass was added after inspecting the first timing results.

- **The original questions remain difficult.** The tracked condition fixed 30 answers and lost 25 compared with direct. Its +1.56 percentage point change has a 95% clip bootstrap interval of −2.70 to +5.79. Original before improved from 10/32 to 15/32. Original after stayed at 151/288. Only four original questions ask before, and just four original items come from Video-MME.
- **The boxes alone made little difference.** With identical prompts and timestamps, adding them changed 446/832 to 448/832, with 23 gains and 21 losses. The difference was +0.24 points (−1.72 to +2.27). The boxes changed the displayed evidence on 65 of 104 questions.
- **The search retry is a coverage improvement.** Of 185 direct nonanswers or malformed outputs, 53 were recovered. The rule preserves every substantive initial answer. Compared with point retry, search retry gained 14 and lost 10, or +0.48 points (−0.51 to +1.58). On both-directions accuracy the earlier point retry scored two more pairs. The direct-to-search change when everyone received search was only +0.72 points (−2.50 to +4.08).
- **Model choice matters.** Qwen4 improved from 52/104 direct to 62/104 with search and 69/104 with search retry. Sonnet 4.6 fell from 75 to 63 when search was used unconditionally. Sonnet 5.6 reached 90/104 with tracked retry. See [counts for all models](Tables.md).

## Event timing

Sonnet 4.6 and Sonnet 5.6 made separate interval annotations from the event phrase and chronological samples. They saw neither the direction nor the choices, predictions or each other's responses. One reference was the known start of the clip. Of the other 71 events, **23 reached at least 50% temporal overlap**, 42 had weaker agreement, four had only one annotation present, and two had neither. These annotations are machine estimates. Two related models can share errors. The two annotators also served as answerers in separate calls.

I additionally reviewed 32 paired reference scenes on a separate 32-sample grid without consulting their individual model timestamps. I marked one unresolved. This is an assistant review with access to prior study context. No human annotator participated. All timing labels stayed out of inference.

| Timing reference | n | Fixed window | Adaptive interval | Global search | Change from adaptive, 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sonnet 4.6 present | 68 | .201 | .200 | .274 | +.074 [−.001, +.155] |
| Sonnet 5.6 present | 66 | .210 | .237 | .305 | +.068 [−.006, +.147] |
| Both agreed | 23 | .410 | .404 | .573 | +.169 [+.029, +.319] |
| Separate visual review | 31 | .289 | .303 | .360 | +.057 [−.058, +.177] |

Values are average intersection over union in time. On the agreed subset, global search reduced mean endpoint error from 5.32 to 3.46 encoded seconds. The initial interval expansion also raised the proportion of focused samples strictly on the requested side from 75.6% to 83.3% across the 42 questions with agreed references. This favorable subset is small and selected for agreement.

**Better localization and better answers can diverge.** On the 12 agreed events where search improved overlap, tracked and search both scored 111/184. Search fixed four answers and lost four. For PN007-after, the building sign went from zero overlap to .86, and Qwen4 moved from abstaining to the correct shot of the man reaching toward the camera. For PN065-before, overlap rose from .04 to .75, yet Sonnet 4.6 chose a later dog scene instead of its correct direct answer. See [conditional comparisons](timing_and_answers.csv).

## Persistent identity

The tracker carries appearance information beyond the first optical-flow failure. It can leave boxes blank, expand its search and recover an earlier visual match. It proposed 67 reappearances in both tracking directions. For each one, the two annotators saw the original marked seed and an unmarked test frame.

They agreed on a visible box at spatial overlap of at least 0.50 in 15 cases. Seven tracker boxes met that threshold against both annotations, and eight did not. In 13 cases both annotators marked the target unavailable or uncertain. The remaining 39 had inconsistent identifications or boxes. The extra embedding filter accepted all 67 proposals at its chosen threshold. **We cannot treat these recoveries as reliable identity matches.** This audit covers claimed reappearances only.

The exact-box simulation isolates that failure. The tracker recovered a returning patch in 24/60 cases, while the old stop-on-loss tracker recovered none. The new tracker also falsely followed a distractor on 10/60 no-return sequences. A stricter scale-pyramid matcher was then tested on 60 new seeds with paired return and absence versions. It recovered 60/60 and produced zero false tracks on the no-return versions, compared with 24 recoveries and 16 false tracks for the initial persistent tracker. A recovery here requires at least one correct post-gap box. The textures and scale changes follow a simple generator. The scale-pyramid variant has no real-video model result and stays experimental.

## Genuinely missing evidence

We constructed 32 shuffled timelines from real-video stills. Each supports two matched questions. One asks about a visible neighbor and the other about a hidden neighbor. Swapping two hidden shots changes the correct hidden image while leaving the visible input byte-for-byte identical. The latter question therefore requires abstention. These controlled shot sequences test missing evidence separately from natural video chronology.

| Condition | Correct visible / 256 | Correctly abstained / 256 | Both right / 256 |
| --- | ---: | ---: | ---: |
| Direct | 60 | 171 | 44 |
| Position hint | 82 | 163 | 72 |
| Hint with programmatic visibility check | 82 | 256 | 82 |

The hint locates the reference and the requested slot without giving the answer letter. The explicit visibility check forces E only on a detected hidden tile. It improved both-correct performance over direct by 14.84 points (95% interval +10.54 to +19.14). A separate pixel matcher solved all 64 unique questions by using the known layout and exact thumbnails. The visibility rule is specific to an explicit missing tile. Natural occlusions need separate validation.

**Sonnet 5.6 solved all 32 pairs directly.** With the hint, Qwen4 got all hidden cases right but zero visible ones. Muse improved from 0 to 11 pairs and Sonnet 4.6 from 9 to 24 pairs. Output formatting is a major limitation for some small models. Qwen3-VL had 64 invalid direct replies. The [abstention audit](abstention.csv) separates invalid output, unsupported guesses and false abstention.

## Controlled motion and execution

The interpolated OpenCV program got both letters right on all 24 fixed and 24 moving development trials. Both Claude versions retained all 48 correct answers when asked to verify them. Muse retained 18/24 fixed and 23/24 moving. Several open checkpoints often broke the two-letter output format or changed a correct proposal. These are reused motion schedules, not a new generalization test.

## Coverage and recommendation

Eight checkpoints completed 696 answer requests each, for **5,568 fresh responses**. Separately, 142 interval and 134 identity annotation calls completed. The six open checkpoints ran on an A100 80 GB. Colab's balance fell from 278.05 to 269.60 units. After shutdown there were zero active assignments. GPT-5.4 mini and GPT-6.3 Astra returned 429 insufficient_quota. Gemini 3.5 Flash-Lite and Gemini 4 Neon returned 402 RESOURCE_EXHAUSTED. Two probes per unavailable endpoint failed. There are no new scores for those four. [Coverage](coverage.csv) distinguishes blocked calls from incorrect responses.

**Keep the simple point-based retry as the reference system.** Global search is promising when localization itself matters. There is little evidence that it improves on the earlier retry policy for question answering. Use explicit visibility checks when missing evidence is detectable, and evaluate tracking against independently marked real identities before trusting a reappearance. The next decisive test is a held-out set with human timing and identity labels, natural occlusions and answerable controls at matched coverage.


