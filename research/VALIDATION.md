# Evidence checks for the video reasoning log

[Research log](../RESEARCH_LOG.md) · [Interpretation](NOTES.md) · [Input fingerprints](evidence_sha256.csv) · [Offline checker](audit.py)

This is a derived file. The checker reads saved local data and never calls a model. See the research log for the review date. It checks selected numbers, the comparison populations and the links. It does not rerun inference, independently label videos or verify all historical code.

## What counts as an independent test?

- **Mosaics.** The top-level summary is byte-identical to E01. E02 changes the interface on the same examples.
- **Masked videos.** E07, E08, E10 and E11 contain the same 104 question ID, clip key and target combinations. Treat them as one development panel. E06 focuses on the earlier 40-question subset.
- **Cups.** E15, E17 and E18 use the same 12 game IDs for the reader comparison. The 56-game E15 tracker panel includes these games.
- **VSTAT.** All 24 E19 evaluation file hashes recur in E23. None recurs in E24. The E22 response IDs across six readers and four conditions match the 576 rows archived under E23.
- **Perception Test.** The eleven manifests below list 964 unique source IDs and equally many unique file hashes. Of those IDs, 948 appear in evaluation panels and 16 in the separate E39 development panel. Earlier test recordings were sometimes reused for development. Exact ID and file checks alone missed one duplicate during E39 screening. All 676 decoded frames matched an older recording. Both IDs for that recording are reserved from future selection.
- **Resolve.** The original, updated and completed ZIP accuracy tables have 576, 640 and 768 responses per final arm respectively. The latter two match the corresponding unpacked files byte for byte. E28 uses the completed version.
- **Qwen.** E33's screened subset is inside the all-source count. E34 uses final predictions after ten marker corrections. Its 804 presentations reuse 134 targets across three prompt conditions and two directions.
- **E35.** Each of 160 main recordings yields four cases on one target. Another 64 each contain two targets moving in opposite directions on one axis. The checker reads 32,256 raw A/B comparisons, derives the answers from the centers and checks all four presentations per case. Both objects must pass eight presentations for a paired scene to count. Exact vectors, mask guidance and grid calculations use annotations. The exploratory margin counts measure relative score changes. They do not count as correct answers.
- **E36.** We excluded all 252 E35-reviewed recordings. The new 160 recordings contain 20 examples in each combination of horizontal sign, vertical sign and larger component. Each of the 23,680 cases requires both playback directions and both choice orders. The joint-axis checks require eight correct choices. The audit derives every answer from 94,720 raw A/B score pairs and source mask centers, then verifies the four paired tests and Holm adjustment. These are repeated measurements on 160 recordings. Direction words supply the answer on the copying controls. The study audit also checks the original 96-recording archive against the resumed run.

- **E37.** We excluded all 388 earlier Perception Test IDs and MP4 digests. A separate reader of the prediction files reconstructs the timing of 668 intervals from the original timestamps, parses Qwen's tables and checks all 94,464 prompts against their frozen digest. Each of the 144 recordings contributes 12 opposite-question pairs on the primary test. The recount independently checks the main answer formats, program components, literal outputs, strict scores, exact sign flips and Holm tests under both score tie rules. The study verifier checks every control, both score orderings and the recording-level bootstrap. Naming the winning event supplies the answer. Executing a program requires four probes. The visual control keeps the source titles and annotation-guided frame sampling.

- **E38.** The 256 new recordings exclude all 532 earlier Perception Test IDs. Both event IDs are fixed. The independent check reads the original Colab records, parses the actual prompts and reassigned labels, reconstructs the 1,087 intervals from timestamps and verifies 184,320 token decisions against the archived predictions. It checks every decoded path under both tie rules and recomputes the 12 paired tests and their Holm adjustments. The full study replay also checks the recording-level bootstrap, the preserved first recording, the decision rule and the supplementary recombinations of word choices. The two letter mappings double the number of presentations. Images are annotation-guided and every method receives a verified numeric log.

- **E39.** The 16 development recordings selected two reply formats per reader using explicitly supplied rules. The two evaluations use the same 160 additional recordings. The independent check reads all 514,560 raw generations, verifies the test prompt digests, reconstructs action times from the original annotations, reselects the response styles and recounts the paired scores. The four primary tests compare prefix and separate choices with the log and matching frames, keeping all six start pairs per recording together. The study replay also verifies bootstrap intervals and the reference-free response parser. A conditional calculation uses the reader's own first decision. Direct ID answers have no observed rule.

[E25 (36)](../outputs/Chronicle/sources.csv) · [E26 (48)](../outputs/Pulse/sources.csv) · [E27 (32)](../outputs/Inquiry/sources.csv) · [E28 (32)](../outputs/Resolve-complete/Resolve/sources.csv) · [E29 (48)](../outputs/Branch/sources.csv) · [E30 (64)](../outputs/Tempo/sources.csv) · [E31 (64)](../outputs/Reader/sources.csv) · [E32 (64)](../outputs/Vision/sources.csv) · [E37 (144)](../outputs/Relations/sources.csv) · [E38 (256)](../outputs/Operators/sources.csv) · [E39 (160 test + 16 development)](../outputs/Fluency/sources.csv)

## What changed with the same reader roster?

This retrospective comparison uses the main learned policy against 16 uniform frames within each study. E30 originally used the frozen Branch selector as its primary comparator. We checked 16 distinct source frame indices on each side of every matched decision here. The images can differ. Reader-side request budgets and preprocessing costs differ by method.

| Study and tested policy | Readers | Clips | Uniform | Tested | Fixes / losses | Change in points | Clips up / down / tied |
|---|---:|---:|---:|---:|---:|---:|---:|
| E27 Interactive coverage | 10 | 32 | 382/640 | 387/640 | 34 / 29 | +0.781 | 11 / 9 / 12 |
| E28 Interactive uncertainty | 12 | 32 | 489/768 | 487/768 | 49 / 51 | -0.260 | 13 / 12 / 7 |
| E28 Interactive uncertainty | 10 | 32 | 391/640 | 394/640 | 43 / 40 | +0.469 | 14 / 10 / 8 |
| E29 Physical alternatives | 12 | 48 | 706/1152 | 703/1152 | 57 / 60 | -0.260 | 17 / 19 / 12 |
| E29 Physical alternatives | 10 | 48 | 564/960 | 558/960 | 44 / 50 | -0.625 | 15 / 19 / 14 |
| E30 Temporal adapter | 12 | 64 | 805/1536 | 801/1536 | 65 / 69 | -0.260 | 20 / 24 / 20 |
| E30 Temporal adapter | 10 | 64 | 630/1280 | 618/1280 | 45 / 57 | -0.938 | 16 / 26 / 22 |

The ten common readers exclude the two incomplete Gemini runs in E27. Each clip contributes two questions per reader. A clip is up when it gains more correct answers than it loses across those questions and readers. This is a sensitivity check on existing trials. Do not add the ten-reader and twelve-reader rows together. Each method and panel changed, so these rows do not estimate a single treatment effect.

## Recounted outcomes

The table has 146 comparisons across 38 measured entries. E20 has a status record only. Each denominator applies separately to each slash-separated result. The checker compares parsed answers to saved labels or compares paired outcome fields. It also reconstructs E16 hits from sampled indices and event windows, reads the E13 stress summary, and checks E22 trial keys against saved responses. A hit on a coverage or tracking diagnostic has a different meaning from a correct model answer.

| ID | Panel or unit | Conditions in order | Denominator | Successes | Source |
|---|---|---|---:|---|---|
| E01 | gpt | video / opencv | 32 | 12 / 29 | [Data](../outputs/Replication/predictions.csv) |
| E01 | qwen | video / opencv | 32 | 15 / 29 | [Data](../outputs/Replication/predictions.csv) |
| E01 | qwen3 | video / opencv | 32 | 13 / 18 | [Data](../outputs/Replication/predictions.csv) |
| E02 | claude-sonnet-4-6 | video / opencv / api_equal | 32 | 12 / 21 / 29 | [Data](../outputs/API-rerun/predictions.csv) |
| E02 | gemini-3.5-flash-lite | video / opencv / api_equal | 32 | 11 / 30 / 32 | [Data](../outputs/API-rerun/predictions.csv) |
| E03 | claude | frames / guided | 48 | 8 / 34 | [Data](../outputs/Hard/predictions.csv) |
| E03 | qwen3 | frames / guided | 48 | 8 / 8 | [Data](../outputs/Hard/predictions.csv) |
| E03 | All four variants | Muse / GPT | 8 | 4 / 0 | [Data](../outputs/Hard/control/predictions.csv) |
| E04 | gpt | raw / local / reverse | 50 | 8 / 38 / 34 | [Data](../outputs/Integration/predictions.csv) |
| E04 | qwen25 | raw / local / reverse | 50 | 24 / 38 / 37 | [Data](../outputs/Integration/predictions.csv) |
| E05 | Original QA | direct / memory | 1,533 | 739 / 605 | [Data](../outputs/EventMemory/decisions.csv) |
| E06 | Before and after | direct / uniform / adaptive / guide / retry_uniform / retry_adaptive | 280 | 122 / 128 / 125 / 89 / 137 / 137 | [Data](../outputs/Adaptive/decisions.csv) |
| E07 | Balanced subset | global32 / tracked | 864 | 518 / 520 | [Data](../outputs/Actor/decisions.csv) |
| E08 | Qwen4 replay | wide / video / wide_then_video | 104 | 36 / 62 / 69 | [Data](../outputs/Pro/routed_decisions.csv) |
| E09 | Moving gate | Direct / Python / guided / tracking | 192 | 25 / 31 / 23 / 34 | [Data](../outputs/Order/Challenge/decisions.csv) |
| E10 | Original and authored | direct / hybrid / forced | 832 | 442 / 497 / 539 | [Data](../outputs/Execute/control_decisions.csv) |
| E11 | Search and retries | direct / semantic / retry_focus / retry_semantic | 832 | 441 / 447 / 490 / 494 | [Data](../outputs/Intervals/search_decisions.csv) |
| E11 | Both visibility questions | direct / hint / guard | 256 | 44 / 72 / 82 | [Data](../outputs/Intervals/gap_scores.csv) |
| E12 | Qwen3-VL | image / ordered / shuffled / lookup | 256 | 58 / 65 / 67 / 198 | [Data](../outputs/Timeline/main_decisions.csv) |
| E12 | Sonnet 4.6 | chronological / aligned | 128 | 107 / 128 | [Data](../outputs/Timeline/policy.csv) |
| E13 | neon | primary | 480 | 480 | [Data](../outputs/Depth/decisions.csv) |
| E13 | sonnet | primary | 480 | 479 | [Data](../outputs/Depth/decisions.csv) |
| E13 | astra follow-up | live / blocks | 24 | 16 / 24 | [Data](../outputs/Depth/stress_scores.csv) |
| E13 | claude follow-up | live / blocks | 24 | 2 / 22 | [Data](../outputs/Depth/stress_scores.csv) |
| E14 | dice | dense code | 48 | 46 | [Data](../outputs/VSTAT/predictions.csv) |
| E14 | tilt_v2 | dense code | 48 | 48 | [Data](../outputs/VSTAT/predictions.csv) |
| E14 | shell_game_rotate | dense code | 48 | 24 | [Data](../outputs/VSTAT/predictions.csv) |
| E14 | shell_game | dense code | 8 | 1 | [Data](../outputs/VSTAT/predictions.csv) |
| E14 | Six hosted | direct / matched / dense | 144 | 71 / 83 / 80 | [Data](../outputs/VSTAT/predictions.csv) |
| E15 | Code on 56 games | original / greedy / forward / backward / verified | 56 | 25 / 21 / 35 / 37 / 39 | [Data](../outputs/Shell/tracking.csv) |
| E15 | Reader panel | frames / old swaps / new swaps / maps | 144 | 50 / 41 / 68 / 78 | [Data](../outputs/Shell/predictions.csv) |
| E16 | Flashes captured | 1 FPS / uniform / adaptive / learned / search | 144 | 29 / 18 / 59 / 87 / 64 | [Data](../outputs/Workbench/evaluation_v2/test.json) |
| E17 | Shell QA | direct / tools / memory / evolve | 144 | 52 / 52 / 50 / 55 | [Data](../outputs/Compare/trials.csv) |
| E18 | Shell QA | direct / tools / memory / evolve / hidden | 144 | 46 / 58 / 78 / 79 / 64 | [Data](../outputs/Identity/trials.csv) |
| E18 | ARC-SORT, panel | ID returned / correct | 12 | 3 / 3 | [Data](../outputs/Identity/tracking.csv) |
| E18 | ARC-SORT, extra | ID returned / correct | 46 | 10 / 7 | [Data](../outputs/Identity/supplemental.csv) |
| E19 | Six VSTAT families | 12 / adaptive / 36 / Python / tools / memory / evolved | 288 | 127 / 131 / 148 / 127 / 136 / 144 / 137 | [Data](../outputs/General/trials.csv) |
| E19 | Program audit | executed / fixed / lost | 288 | 209 / 33 / 33 | [Data](../outputs/General/trials.csv) |
| E21 | Marble races | direct / adaptive / dense / memory / event / timeline | 288 | 135 / 135 / 136 / 135 / 141 / 198 | [Data](../outputs/Physics/trials.csv) |
| E22 | Six hosted | direct / motion / student / oracle | 144 | 97 / 130 / 132 / 132 | [Data](../outputs/Transfer/race_diagnostic.csv) |
| E23 | All readers | uniform / raw / learned | 288 | 124 / 142 / 128 | [Data](../outputs/Transfer/trials.csv) |
| E23 | hosted repeat | changed answer | 137 | 42 | [Data](../outputs/Transfer/stability.csv) |
| E23 | open repeat | changed answer | 144 | 0 | [Data](../outputs/Transfer/stability.csv) |
| E24 | All readers | uniform / raw / initial / learned | 288 | 85 / 89 / 91 / 103 | [Data](../outputs/Continuity/trials.csv) |
| E25 | All readers | uniform / raw / previous / reset / persistent | 432 | 223 / 235 / 234 / 227 / 224 | [Data](../outputs/Chronicle/trials.csv) |
| E25 | Preserved links | reset / persistent | 9,069 | 443 / 131 | [Data](../outputs/Chronicle/tracking_summary.csv) |
| E26 | All readers | uniform / raw / previous / motion / dino / burst | 576 | 287 / 296 / 280 / 293 / 292 / 278 | [Data](../outputs/Pulse/trials.csv) |
| E26 | Preserved links | previous / motion / dino | 12,453 | 132 / 2200 / 2193 | [Data](../outputs/Pulse/tracking_summary.csv) |
| E27 | 16-frame answers | uniform / blind / even / active / swap | 640 | 382 / 388 / 387 / 387 / 384 | [Data](../outputs/Inquiry/trials.csv) |
| E28 | 16-frame answers | uniform / coverage / blind / active / shuffled / swap | 768 | 489 / 481 / 480 / 487 / 490 / 478 | [Data](../outputs/Resolve-complete/Resolve/trials.csv) |
| E28 | Overview | initial | 768 | 503 | [Data](../outputs/Resolve-complete/Resolve/trials.csv) |
| E29 | 16-frame answers | uniform / simulation / shuffle / timeline | 1,152 | 706 / 703 / 697 / 764 | [Data](../outputs/Branch/trials.csv) |
| E30 | 16-frame answers | uniform / simulation / raw / permuted / adapter / guided / adaptguide | 1,536 | 805 / 800 / 812 / 796 / 801 / 806 / 791 | [Data](../outputs/Tempo/trials.csv) |
| E31 | Choice order | changed meaning | 128 | 89 | [Data](../outputs/Reader/rotated_answers.csv) |
| E31 | Original, tuned by selector | uniform / tuned / simulation / tuned / Tempo / tuned | 128 | 59 / 63 / 62 / 65 / 60 / 64 | [Data](../outputs/Reader/items.csv) |
| E31 | Both event questions | original / tuned | 13 | 2 / 1 | [Data](../outputs/Reader/items.csv) |
| E32 | Original, tuned by selector | uniform / tuned / simulation / tuned / Tempo / tuned | 128 | 62 / 60 / 64 / 63 / 66 / 62 | [Data](../outputs/Vision/items.csv) |
| E32 | Both event questions | original / tuned | 14 | 1 / 1 | [Data](../outputs/Vision/items.csv) |
| E33 | Screened | original / joint / static | 575 | 391 / 387 / 386 | [Data](../outputs/Joint/answers.csv) |
| E33 | All sources | original / joint / static | 946 | 643 / 642 / 642 | [Data](../outputs/Joint/answers.csv) |
| E33 | Both directions | original / joint / static | 80 | 14 / 14 / 15 | [Data](../outputs/Joint/pairs.csv) |
| E34 | Direction | original / visual / images + numbers / numbers | 268 | 138 / 140 / 186 / 182 | [Data](../outputs/Tracks/trials.csv) |
| E34 | Both direction | original / visual / images + numbers / numbers | 134 | 7 / 8 / 79 / 70 | [Data](../outputs/Tracks/trials.csv) |
| E34 | Both direction x | original / visual / images + numbers / numbers | 110 | 7 / 8 / 79 / 70 | [Data](../outputs/Tracks/trials.csv) |
| E34 | Both direction y | original / visual / images + numbers / numbers | 24 | 0 / 0 / 0 / 0 | [Data](../outputs/Tracks/trials.csv) |
| E34 | Both endpoint | original / visual / images + numbers / numbers | 134 | 0 / 0 / 0 / 0 | [Data](../outputs/Tracks/trials.csv) |
| E34 | Object checks | sign / both masks / still / optical flow | 134 | 101 / 22 / 19 / 13 | [Data](../outputs/Tracks/tracking.csv) |
| E34 | Direction sign | own / neighbor | 98 | 70 / 68 | [Data](../outputs/Tracks/neighbors.csv) |
| E35 | main motion controls | grid / scene | 320 | 317 / 209 | [Data](../outputs/Motion/controls.csv) |
| E35 | main endpoint controls | still / centroid / shifted dot | 160 | 35 / 137 / 127 | [Data](../outputs/Motion/point_controls.csv) |
| E35 | opposite motion controls | grid / scene | 128 | 128 / 59 | [Data](../outputs/Motion/controls.csv) |
| E35 | opposite endpoint controls | still / centroid / shifted dot | 128 | 44 / 113 / 102 | [Data](../outputs/Motion/point_controls.csv) |
| E35 | main all four | images / estimate / guided / exact / wrong / estimate text / exact text / explicit estimate / explicit exact | 640 | 2 / 131 / 157 / 160 / 0 / 86 / 129 / 137 / 163 | [Data](../outputs/Motion/trials.csv) |
| E35 | Strict paired changes | fixes / losses | 640 | 29 / 0 | [Data](../outputs/Motion/trials.csv) |
| E35 | main x direction all four | images / estimate / guided / exact / wrong / estimate text / exact text / explicit estimate / explicit exact | 160 | 1 / 131 / 157 / 160 / 0 / 86 / 129 / 131 / 160 | [Data](../outputs/Motion/trials.csv) |
| E35 | main y direction all four | images / estimate / guided / exact / wrong / estimate text / exact text / explicit estimate / explicit exact | 160 | 1 / 0 / 0 / 0 / 0 / 0 / 0 / 6 / 3 | [Data](../outputs/Motion/trials.csv) |
| E35 | main x endpoint all four | images / estimate / guided / exact / wrong / estimate text / exact text / explicit estimate / explicit exact | 160 | 0 / 0 / 0 / 0 / 0 / 0 / 0 / 0 / 0 | [Data](../outputs/Motion/trials.csv) |
| E35 | main y endpoint all four | images / estimate / guided / exact / wrong / estimate text / exact text / explicit estimate / explicit exact | 160 | 0 / 0 / 0 / 0 / 0 / 0 / 0 / 0 / 0 | [Data](../outputs/Motion/trials.csv) |
| E35 | opposite all four | images / estimate / guided / exact / wrong / estimate text / exact text / explicit estimate / explicit exact | 256 | 0 / 65 / 99 / 102 / 0 / 44 / 81 / 69 / 102 | [Data](../outputs/Motion/trials.csv) |
| E35 | Main individual choices | images / estimate / guided / exact / wrong / estimate text / exact text / explicit estimate / explicit exact | 2,560 | 1277 / 1487 / 1589 / 1600 / 961 / 1439 / 1537 / 1522 / 1659 | [Data](../outputs/Motion/trials.csv) |
| E35 | Exact improves score margin over negated | left-right / up-down / rightmost / lowest | 160 | 160 / 157 / 160 / 11 | [Data](../outputs/Motion/trials.csv) |
| E35 | Positive mean correct margin with exact | left-right / up-down / rightmost / lowest | 160 | 160 / 151 / 155 / 49 | [Data](../outputs/Motion/trials.csv) |
| E35 | Both objects, all four, direction | images / estimate / guided / exact / wrong / estimate text / exact text / explicit estimate / explicit exact | 64 | 0 / 19 / 48 / 51 / 0 / 6 / 33 / 20 / 51 | [Data](../outputs/Motion/trials.csv) |
| E35 | Both objects, all four, endpoint | images / estimate / guided / exact / wrong / estimate text / exact text / explicit estimate / explicit exact | 64 | 0 / 0 / 0 / 0 / 0 / 0 / 0 / 0 / 0 | [Data](../outputs/Motion/trials.csv) |
| E35 | main direction | head / path / guided head / guided path / grid / flow / scene | 320 | 247 / 264 / 311 / 319 / 317 / 60 / 209 | [Data](../outputs/Motion/motion.csv) |
| E35 | main both endpoint masks | still / scene / flow / learned / guided | 160 | 35 / 49 / 26 / 47 / 88 | [Data](../outputs/Motion/tracking.csv) |
| E35 | opposite direction | head / path / guided head / guided path / grid / flow / scene | 128 | 82 / 81 / 123 / 128 / 128 / 28 / 59 | [Data](../outputs/Motion/motion.csv) |
| E35 | opposite both endpoint masks | still / scene / flow / learned / guided | 128 | 44 / 46 / 29 / 36 / 78 | [Data](../outputs/Motion/tracking.csv) |
| E35 | Both objects in a scene | estimate / guided / grid / scene | 64 | 23 / 59 / 64 / 0 | [Data](../outputs/Motion/motion.csv) |
| E36 | Input check, eligible motion | right / down / larger horizontal / signs agree | 160 | 80 / 80 / 80 / 80 | [Data](../outputs/Axes/sources.csv) |
| E36 | Both axes | axis alone / axis with pair / lookup xy / lookup yx / sign xy / sign single | 160 | 159 / 158 / 160 / 160 / 154 / 160 | [Data](../outputs/Axes/both_axes.csv) |
| E36 | Horizontal direction | images / xy / yx / one / polarity / word / positions | 160 | 0 / 160 / 133 / 160 / 4 / 160 / 0 | [Data](../outputs/Axes/results.csv) |
| E36 | Vertical direction | images / xy / yx / one / polarity / word / positions | 160 | 0 / 0 / 0 / 0 / 0 / 59 / 0 | [Data](../outputs/Axes/results.csv) |
| E36 | Vertical sign | xy / yx / one / no legend / text only one | 160 | 154 / 156 / 160 / 160 / 160 | [Data](../outputs/Axes/results.csv) |
| E36 | Horizontal endpoint | xy / one / word / opposite / renamed / positions | 160 | 0 / 0 / 0 / 125 / 0 / 0 | [Data](../outputs/Axes/results.csv) |
| E36 | Vertical endpoint | xy / one / word / opposite / renamed / positions | 160 | 0 / 0 / 0 / 3 / 0 / 0 | [Data](../outputs/Axes/results.csv) |
| E36 | Exact pair choices | down / last on x / last on y | 640 | 640 / 640 / 638 | [Data](../outputs/Axes/answer_words.csv) |
| E36 | Primary gains | A / B / C / D | 160 | 6 / 0 / 160 / 59 | [Data](../outputs/Axes/primary.json) |
| E36 | Primary losses | A / B / C / D | 160 | 0 / 0 / 0 / 0 | [Data](../outputs/Axes/primary.json) |
| E37 | Opposite pairs, all | ID / row / letter / named ID / named row / named letter / operation given / executed | 1,728 | 401 / 156 / 161 / 869 / 669 / 260 / 496 / 183 | [Data](../outputs/Relations/results.csv) |
| E37 | Opposite pairs, start | ID / row / letter / named ID / named row / named letter / operation given / executed | 576 | 248 / 98 / 83 / 327 / 153 / 98 / 239 / 7 | [Data](../outputs/Relations/results.csv) |
| E37 | Opposite pairs, length | ID / row / letter / named ID / named row / named letter / operation given / executed | 576 | 82 / 33 / 44 / 229 / 224 / 71 / 130 / 68 | [Data](../outputs/Relations/results.csv) |
| E37 | Opposite pairs, count | ID / row / letter / named ID / named row / named letter / operation given / executed | 576 | 71 / 25 / 34 / 313 / 292 / 91 / 127 / 108 | [Data](../outputs/Relations/results.csv) |
| E37 | Opposite pairs, components | field / operator / inputs / ordered inputs / exact program / three formats / three named | 1,728 | 1035 / 1678 / 193 / 172 / 161 / 21 / 90 | [Data](../outputs/Relations/results.csv) |
| E37 | Primary pairs fixed | A / B / C / D / E | 1,728 | 67 / 114 / 484 / 183 / 148 | [Data](../outputs/Relations/primary.json) |
| E37 | Primary pairs lost | A / B / C / D / E | 1,728 | 312 / 354 / 16 / 88 / 366 | [Data](../outputs/Relations/primary.json) |
| E37 | Original IDs | id / text-id / visual-id / given-id / follow-wrong | 864 | 217 / 117 / 145 / 449 / 356 | [Data](../outputs/Relations/pairs.csv) |
| E37 | Equal count | id / row / letter / given-id / recipe / program | 288 | 0 / 13 / 0 / 0 / 0 / 58 | [Data](../outputs/Relations/pairs.csv) |
| E37 | Exploratory subset, start | direct ID / original program / distinct IDs / exact with distinct IDs | 480 | 207 / 7 / 208 / 4 | [Data](../outputs/Relations/binding_choices.csv) |
| E37 | Exploratory subset, length | direct ID / original program / distinct IDs / exact with distinct IDs | 480 | 69 / 56 / 399 / 336 | [Data](../outputs/Relations/binding_choices.csv) |
| E37 | Exploratory subset, count | direct ID / original program / distinct IDs / exact with distinct IDs | 480 | 59 / 92 / 434 / 427 | [Data](../outputs/Relations/binding_choices.csv) |
| E37 | Exploratory start order | duration agrees / duration conflicts | 240 | 178 / 30 | [Data](../outputs/Relations/binding_breakdown.csv) |
| E38 | letters, all, exact program | separate / joint / fixes / losses | 8,192 | 2529 / 1868 / 1072 / 1733 | [Data](../outputs/Operators/primary.csv) |
| E38 | letters, all, executed answer | separate / joint / fixes / losses | 8,192 | 3421 / 2981 / 1402 / 1842 | [Data](../outputs/Operators/primary.csv) |
| E38 | letters, start, exact program | separate / joint / fixes / losses | 2,048 | 526 / 254 / 163 / 435 | [Data](../outputs/Operators/primary.csv) |
| E38 | letters, start, executed answer | separate / joint / fixes / losses | 2,048 | 836 / 560 / 241 / 517 | [Data](../outputs/Operators/primary.csv) |
| E38 | quantity first, all, exact program | separate / joint / fixes / losses | 4,096 | 669 / 543 / 189 / 315 | [Data](../outputs/Operators/primary.csv) |
| E38 | quantity first, all, executed answer | separate / joint / fixes / losses | 4,096 | 1622 / 754 / 268 / 1136 | [Data](../outputs/Operators/primary.csv) |
| E38 | quantity first, start, exact program | separate / joint / fixes / losses | 1,024 | 148 / 0 / 0 / 148 | [Data](../outputs/Operators/primary.csv) |
| E38 | quantity first, start, executed answer | separate / joint / fixes / losses | 1,024 | 500 / 57 / 18 / 461 | [Data](../outputs/Operators/primary.csv) |
| E38 | comparison first, all, exact program | separate / joint / fixes / losses | 4,096 | 669 / 865 / 520 / 324 | [Data](../outputs/Operators/primary.csv) |
| E38 | comparison first, all, executed answer | separate / joint / fixes / losses | 4,096 | 1622 / 1452 / 756 / 926 | [Data](../outputs/Operators/primary.csv) |
| E38 | comparison first, start, exact program | separate / joint / fixes / losses | 1,024 | 148 / 72 / 72 / 148 | [Data](../outputs/Operators/primary.csv) |
| E38 | comparison first, start, executed answer | separate / joint / fixes / losses | 1,024 | 500 / 292 / 142 / 350 | [Data](../outputs/Operators/primary.csv) |
| E38 | Start, exact words | plain / q_first / o_first / q_tree / o_tree | 1,024 | 148 / 0 / 72 / 0 / 70 | [Data](../outputs/Operators/results.csv) |
| E38 | Start, final IDs | plain / q_first / o_first / q_tree / o_tree / direct | 1,024 | 500 / 57 / 292 / 47 / 290 / 252 | [Data](../outputs/Operators/results.csv) |
| E38 | Full letter menu | joint / marginal / separate | 8,192 | 1868 / 2083 / 2529 | [Data](../outputs/Operators/results.csv) |
| E38 | Operation supplied, exact | separate / joint / marginal | 4,096 | 1628 / 429 / 745 | [Data](../outputs/Operators/results.csv) |
| E38 | Operation supplied, answers | separate / joint / marginal | 4,096 | 2546 / 1191 / 1521 | [Data](../outputs/Operators/results.csv) |
| E38 | Short log only, exact | separate / joint / plain | 2,048 | 374 / 119 / 1459 | [Data](../outputs/Operators/results.csv) |
| E38 | Exploratory, independent operator then conditioned quantity | exact / answers | 1,024 | 379 / 628 | [Data](../outputs/Operators/word_paths.csv) |
| E38 | Start, allowed top letters without ties | separate / joint | 1,556 | 615 / 402 | [Data](../outputs/Operators/letter_subsets.csv) |
| E38 | Short, later start | start / end / length / count / correct ID | 512 | 0 / 512 / 0 / 0 / 256 | [Data](../outputs/Operators/polarity.csv) |
| E39 | qwen, start rules | separate / prefix / fixes / losses | 960 | 0 / 0 / 0 / 0 | [Data](../outputs/Fluency/primary.csv) |
| E39 | qwen, start IDs | separate / prefix / fixes / losses | 960 | 171 / 193 / 126 / 104 | [Data](../outputs/Fluency/primary.csv) |
| E39 | smol, start rules | separate / prefix / fixes / losses | 960 | 0 / 0 / 0 / 0 | [Data](../outputs/Fluency/primary.csv) |
| E39 | smol, start IDs | separate / prefix / fixes / losses | 960 | 92 / 0 / 0 / 92 | [Data](../outputs/Fluency/primary.csv) |
| E39 | qwen, Every start ID | separate / prefix / joint / reminder / direct | 160 | 0 / 0 / 0 / 0 / 11 | [Data](../outputs/Fluency/scores.csv) |
| E39 | qwen, All four, ID pairs | separate / prefix / joint / reminder / direct | 3,840 | 1403 / 1103 / 512 / 1419 / 1121 | [Data](../outputs/Fluency/scores.csv) |
| E39 | qwen, start ID pairs, direct | names / unrelated / matching / matching with log | 960 | 13 / 111 / 133 / 307 | [Data](../outputs/Fluency/scores.csv) |
| E39 | qwen, question last, start pairs | separate rules / prefix rules / separate IDs / prefix IDs | 960 | 5 / 4 / 108 / 81 | [Data](../outputs/Fluency/robust/scores.csv) |
| E39 | Qwen, identical E38 prompts, start IDs | restricted separate / restricted prefix / full separate / full prefix | 640 | 310 / 354 / 287 / 0 | [Data](../outputs/Fluency/scores.csv) |
| E39 | smol, Every start ID | separate / prefix / joint / reminder / direct | 160 | 0 / 0 / 0 / 0 / 0 | [Data](../outputs/Fluency/scores.csv) |
| E39 | smol, All four, ID pairs | separate / prefix / joint / reminder / direct | 3,840 | 411 / 0 / 0 / 554 / 474 | [Data](../outputs/Fluency/scores.csv) |
| E39 | smol, start ID pairs, direct | names / unrelated / matching / matching with log | 960 | 18 / 83 / 73 / 170 | [Data](../outputs/Fluency/scores.csv) |
| E39 | smol, question last, start pairs | separate rules / prefix rules / separate IDs / prefix IDs | 960 | 0 / 0 / 60 / 129 | [Data](../outputs/Fluency/robust/scores.csv) |

## Checking this edition

Run `python -B research/audit.py check` from the repository root using Python 3.10 or newer. The portable checker reads saved decisions without making model calls. The original archive had an additional full-file audit. See [the storage guide](../evidence/LOCAL.md) for the differences and [the comparison table](../evidence/comparisons.csv) for individual counts. Original release checks involving withheld files use the recorded digests only.
## Checking this edition

Run `python -B research/audit.py check` from the repository root using Python 3.10 or newer. The portable checker reads saved decisions without making model calls. The original archive had an additional full-file audit. See [the storage guide](../evidence/LOCAL.md) for the differences and [the comparison table](../evidence/comparisons.csv) for individual counts. Original release checks involving withheld files use the recorded digests only.
## Checking this edition

Run `python -B research/audit.py check` from the repository root using Python 3.10 or newer. The portable checker reads saved decisions without making model calls. The original archive had an additional full-file audit. See [the storage guide](../evidence/LOCAL.md) for the differences and [the comparison table](../evidence/comparisons.csv) for individual counts. Original release checks involving withheld files use the recorded digests only.
