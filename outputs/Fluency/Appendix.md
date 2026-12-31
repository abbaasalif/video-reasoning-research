# E39 results and controls

[Read the findings](Findings.md) · [Worked example](reading.md) · [Inspect individual recordings · local archive](../../evidence/LOCAL.md)

All main comparisons use 160 test recordings with the same 15 images and verified action table. Each **pair** asks both opposite questions under identical conditions. A **rule pair** requires two correct operations. An **ID pair** requires two correct event IDs, including those reached using the wrong operation. **Strict** requires every applicable pair on that recording. A change is prefix minus separate, in percentage points, unless labeled otherwise. Brackets give individual 95% intervals.

## Four primary comparisons

| Reader | Measure | Separate | Prefix | Fixed / lost | Change [95% interval] | Adjusted p |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | Both IDs | 171/960 | 193/960 | 126 / 104 | +2.29 [−0.31, +5.10] | 0.6157 |
| Qwen | Both rules | 0/960 | 0/960 | 0 / 0 | 0.00 [0.00, 0.00] | 1.0000 |
| SmolVLM2 | Both IDs | 92/960 | 0/960 | 0 / 92 | −9.58 [−11.88, −7.50] | <0.001 |
| SmolVLM2 | Both rules | 0/960 | 0/960 | 0 / 0 | 0.00 [0.00, 0.00] | 1.0000 |

There are 960 pairs per method, from three wordings and two playback directions on each recording. We resampled whole recordings within eight groups 20,000 times using seed 390639. The paired sign tests use the distribution of possible sign flips of the recording-level differences. The four p values use the Holm correction. A material result needs at least five points in magnitude, an interval excluding zero and adjusted p below .05. Other comparisons are descriptive. [Registered plan](protocol.md) · [Counts and p values](primary.csv) · [Recording-level changes](by_video.csv)

| Reader | Measure | Gained | Lost | Same count | Strict passes of 160 | Strict change |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | Both IDs | 66 | 44 | 50 | 0 → 0 | 0.00 [0.00, 0.00] |
| Qwen | Both rules | 0 | 0 | 160 | 0 → 0 | 0.00 [0.00, 0.00] |
| SmolVLM2 | Both IDs | 0 | 61 | 99 | 0 → 0 | 0.00 [0.00, 0.00] |
| SmolVLM2 | Both rules | 0 | 0 | 160 | 0 → 0 | 0.00 [0.00, 0.00] |

Gained and lost count recordings where the number of passing pairs changed. A recording can gain pairs and still miss one of the six versions.

| Decision requirement | Qwen | SmolVLM2 |
| --- | ---: | ---: |
| Copy the given rule on development | Fail | Fail |
| Copy the given rule on test | Pass | Fail |
| Both primary gains are material | Fail | Fail |
| Neither strict score drops | Pass | Pass |
| Both gains hold on each required subgroup | Fail | Fail |
| Both gains hold across all four quantities | Fail | Fail |
| No other quantity loses five points or more | Fail | Fail |
| Use the prefix as the default | Fail | Fail |

The required subgroups are each wording, each playback and cases where first-start and final-finish order disagree. Development copying requires 90% for separate, prefix and joint. The main test copying requirement covers separate and prefix. The [decision](decision.csv) is fixed for the original response format. The second format cannot replace it.

## What happens when the rule is supplied?

Development has 128 individual copy requests per method per candidate style. The highest-ranked style for each reader was frozen before test generation. The test has 2,560 individual copy requests per method. These count correct operations with the answer explicitly given in the request. A rule can be grammatically valid but wrong. The additional style uses the same development and evaluation panels.

| Reader | Format | Method | Dev correct | Test readable | Test correct | Correct |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Qwen | Original | Separate | 125/128 | 2,560/2,560 | 2,557/2,560 | 99.9% |
| Qwen | Original | Prefix | 128/128 | 2,557/2,560 | 2,555/2,560 | 99.8% |
| Qwen | Original | Joint | 66/128 | 2,560/2,560 | 1,283/2,560 | 50.1% |
| SmolVLM2 | Original | Separate | 51/128 | 2,560/2,560 | 1,013/2,560 | 39.6% |
| SmolVLM2 | Original | Prefix | 128/128 | 2,536/2,560 | 2,535/2,560 | 99.0% |
| SmolVLM2 | Original | Joint | 119/128 | 2,453/2,560 | 2,415/2,560 | 94.3% |
| Qwen | Question last | Separate | 127/128 | 2,558/2,560 | 2,551/2,560 | 99.6% |
| Qwen | Question last | Prefix | 128/128 | 2,558/2,560 | 2,558/2,560 | 99.9% |
| Qwen | Question last | Joint | 128/128 | 2,560/2,560 | 2,560/2,560 | 100.0% |
| SmolVLM2 | Question last | Separate | 4/128 | 929/2,560 | 174/2,560 | 6.8% |
| SmolVLM2 | Question last | Prefix | 36/128 | 1,161/2,560 | 894/2,560 | 34.9% |
| SmolVLM2 | Question last | Joint | 58/128 | 1,500/2,560 | 1,310/2,560 | 51.2% |

Qwen’s additional format moves the original response instruction before the question. SmolVLM2’s additional format lists the permitted English phrases and also places the question last. Every token is still available. The original and additional selection screens tested two and four candidate formats respectively. [Two formats](dev_scores.csv) · [Four additional formats](robust/dev_scores.csv) · [Extra copy results](robust/test_copy.csv)

## Where the methods succeed

### Qwen with the verified log and matching frames

| Quantity | Method | Pairs | Readable | Exact | Right IDs only | Both IDs | ID rate | Strict IDs of 160 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Start | Separate | 960 | 857 | 0 | 171 | 171 | 17.8% | 0 |
| Start | Prefix | 960 | 857 | 0 | 193 | 193 | 20.1% | 0 |
| Start | Joint | 960 | 960 | 0 | 181 | 181 | 18.9% | 0 |
| Start | Reminder | 960 | 857 | 0 | 166 | 166 | 17.3% | 0 |
| Start | Direct ID | 960 | 960 | — | — | 307 | 32.0% | 11 |
| Finish | Separate | 960 | 960 | 317 | 0 | 317 | 33.0% | 0 |
| Finish | Prefix | 960 | 960 | 0 | 185 | 185 | 19.3% | 0 |
| Finish | Joint | 960 | 960 | 0 | 119 | 119 | 12.4% | 0 |
| Finish | Reminder | 960 | 960 | 316 | 26 | 342 | 35.6% | 0 |
| Finish | Direct ID | 960 | 960 | — | — | 147 | 15.3% | 0 |
| Duration | Separate | 960 | 959 | 615 | 0 | 615 | 64.1% | 0 |
| Duration | Prefix | 960 | 959 | 237 | 188 | 425 | 44.3% | 0 |
| Duration | Joint | 960 | 960 | 16 | 134 | 150 | 15.6% | 0 |
| Duration | Reminder | 960 | 959 | 607 | 4 | 611 | 63.6% | 0 |
| Duration | Direct ID | 960 | 960 | — | — | 315 | 32.8% | 21 |
| Count | Separate | 960 | 959 | 300 | 0 | 300 | 31.2% | 0 |
| Count | Prefix | 960 | 959 | 300 | 0 | 300 | 31.2% | 0 |
| Count | Joint | 960 | 960 | 62 | 0 | 62 | 6.5% | 0 |
| Count | Reminder | 960 | 959 | 300 | 0 | 300 | 31.2% | 0 |
| Count | Direct ID | 960 | 960 | — | — | 352 | 36.7% | 19 |
| All four | Separate | 3840 | 3735 | 1232 | 171 | 1403 | 36.5% | 0 |
| All four | Prefix | 3840 | 3735 | 537 | 566 | 1103 | 28.7% | 0 |
| All four | Joint | 3840 | 3840 | 78 | 434 | 512 | 13.3% | 0 |
| All four | Reminder | 3840 | 3735 | 1223 | 196 | 1419 | 37.0% | 0 |
| All four | Direct ID | 3840 | 3840 | — | — | 1121 | 29.2% | 0 |

### SmolVLM2 with the verified log and matching frames

| Quantity | Method | Pairs | Readable | Exact | Right IDs only | Both IDs | ID rate | Strict IDs of 160 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Start | Separate | 960 | 284 | 0 | 92 | 92 | 9.6% | 0 |
| Start | Prefix | 960 | 0 | 0 | 0 | 0 | 0.0% | 0 |
| Start | Joint | 960 | 0 | 0 | 0 | 0 | 0.0% | 0 |
| Start | Reminder | 960 | 403 | 0 | 77 | 77 | 8.0% | 0 |
| Start | Direct ID | 960 | 960 | — | — | 170 | 17.7% | 0 |
| Finish | Separate | 960 | 264 | 30 | 0 | 30 | 3.1% | 0 |
| Finish | Prefix | 960 | 0 | 0 | 0 | 0 | 0.0% | 0 |
| Finish | Joint | 960 | 0 | 0 | 0 | 0 | 0.0% | 0 |
| Finish | Reminder | 960 | 443 | 57 | 0 | 57 | 5.9% | 0 |
| Finish | Direct ID | 960 | 960 | — | — | 95 | 9.9% | 0 |
| Duration | Separate | 960 | 635 | 0 | 159 | 159 | 16.6% | 0 |
| Duration | Prefix | 960 | 0 | 0 | 0 | 0 | 0.0% | 0 |
| Duration | Joint | 960 | 0 | 0 | 0 | 0 | 0.0% | 0 |
| Duration | Reminder | 960 | 684 | 0 | 176 | 176 | 18.3% | 0 |
| Duration | Direct ID | 960 | 960 | — | — | 110 | 11.5% | 4 |
| Count | Separate | 960 | 266 | 27 | 103 | 130 | 13.5% | 0 |
| Count | Prefix | 960 | 2 | 0 | 0 | 0 | 0.0% | 0 |
| Count | Joint | 960 | 4 | 0 | 0 | 0 | 0.0% | 0 |
| Count | Reminder | 960 | 501 | 19 | 225 | 244 | 25.4% | 0 |
| Count | Direct ID | 960 | 960 | — | — | 99 | 10.3% | 2 |
| All four | Separate | 3840 | 1449 | 57 | 354 | 411 | 10.7% | 0 |
| All four | Prefix | 3840 | 2 | 0 | 0 | 0 | 0.0% | 0 |
| All four | Joint | 3840 | 4 | 0 | 0 | 0 | 0.0% | 0 |
| All four | Reminder | 3840 | 2031 | 76 | 478 | 554 | 14.4% | 0 |
| All four | Direct ID | 3840 | 3840 | — | — | 474 | 12.3% | 0 |

“Right IDs only” counts pairs in which a wrong calculation still produced both correct event IDs. For direct replies the calculation is hidden. In the “All four” rows, strict ID success requires all 48 answers. Other rows require all 12 answers for that quantity. [All scores](scores.csv) · [Raw pair decisions](pairs.csv.gz) · [Example links](examples.csv)

## Did the effect depend on how the answer was requested?

Here we keep the two E38 wordings, both playbacks and the same recordings. Each row counts 640 start pairs. The first three Qwen rows read different scores from the same prompts and token records. With restricted words we use the best legal token and resolve exact ties using list order. With full word replies we read complete model text. The sentence format also changes the table headings and the instructions.

| Reader | Format | Readable | Exact rules | ID pairs | ID change | Strict IDs of 160 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | Restricted words | 640 → 640 | 91 → 192 | 310 → 354 | +6.88 [+3.75, +10.00] | 46 → 18 |
| Qwen | Reversed tie priority | 640 → 640 | 59 → 166 | 287 → 340 | +8.28 [+4.69, +11.88] | 38 → 19 |
| Qwen | Full word replies | 602 → 0 | 55 → 0 | 287 → 0 | −44.84 [−47.81, −41.88] | 40 → 0 |
| Qwen | English sentences | 537 → 537 | 0 → 0 | 171 → 129 | −6.56 [−10.00, −3.12] | 0 → 0 |
| Qwen | Question last | 138 → 138 | 0 → 0 | 64 → 36 | −4.38 [−6.88, −2.03] | 0 → 0 |
| SmolVLM2 | English sentences | 199 → 0 | 0 → 0 | 77 → 0 | −12.03 [−15.00, −9.22] | 0 → 0 |
| SmolVLM2 | Question last | 119 → 272 | 0 → 0 | 60 → 129 | +10.78 [+8.44, +13.12] | 0 → 0 |

All arrows go from separate to prefix. Strict success here covers the four old versions per recording. The original E38 material used different recordings with a different mix of pairs. Its primary tie convention gave 500 → 628 correct start ID pairs out of 1,024. Applying the new group weights to the old answers gives 50.08% → 62.73%. This reweighting only uses prior results. [Historical comparison](historical.csv) · [Matched formats](formats.csv)

| Reader | Change in format | Change in rule gain | Change in ID gain |
| --- | --- | ---: | ---: |
| Qwen | Restricted words to Full word replies | −24.38 [−28.12, −20.62] | −51.72 [−55.47, −47.97] |
| Qwen | Full word replies to English sentences | +8.59 [+6.09, +11.25] | +38.28 [+34.06, +42.50] |
| Qwen | English sentences to Question last | 0.00 [0.00, 0.00] | +2.19 [−1.72, +6.09] |
| SmolVLM2 | English sentences to Question last | 0.00 [0.00, 0.00] | +22.81 [+19.68, +26.09] |

The entries subtract the gain in the first format from the gain in the second. Every recording stays together for this calculation. SmolVLM2 changes both grammar and instruction placement. [Descriptive analysis](comparison.md) · [Full changes](gain_changes.csv)

### Question last with all three wordings

| Reader | Quantity | Pairs | Rules | Rule change | IDs | ID change | Strict IDs | Joint IDs |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | Start | 960 | 5 → 4 | −0.10 [−0.62, +0.42] | 108 → 81 | −2.81 [−5.42, −0.21] | 0 → 0 | 207 |
| Qwen | Finish | 960 | 152 → 43 | −11.35 [−13.54, −9.27] | 152 → 119 | −3.44 [−5.52, −1.35] | 0 → 0 | 278 |
| Qwen | Duration | 960 | 615 → 237 | −39.38 [−43.85, −34.90] | 665 → 470 | −20.31 [−23.85, −16.77] | 42 → 31 | 550 |
| Qwen | Count | 960 | 339 → 333 | −0.62 [−1.25, −0.10] | 339 → 333 | −0.62 [−1.25, −0.10] | 2 → 2 | 663 |
| Qwen | All four | 3840 | 1111 → 617 | −12.86 [−14.30, −11.46] | 1264 → 1003 | −6.80 [−8.33, −5.23] | 0 → 0 | 1698 |
| SmolVLM2 | Start | 960 | 0 → 0 | 0.00 [0.00, 0.00] | 60 → 129 | +7.19 [+5.62, +8.75] | 0 → 0 | 187 |
| SmolVLM2 | Finish | 960 | 179 → 253 | +7.71 [+5.73, +9.79] | 182 → 253 | +7.40 [+5.42, +9.48] | 0 → 0 | 324 |
| SmolVLM2 | Duration | 960 | 0 → 95 | +9.90 [+7.92, +12.08] | 164 → 242 | +8.12 [+5.31, +10.94] | 2 → 0 | 255 |
| SmolVLM2 | Count | 960 | 13 → 429 | +43.33 [+39.90, +46.67] | 172 → 525 | +36.77 [+34.17, +39.38] | 0 → 3 | 569 |
| SmolVLM2 | All four | 3840 | 192 → 777 | +15.23 [+14.06, +16.41] | 578 → 1149 | +14.87 [+13.52, +16.25] | 0 → 0 | 1335 |

Strict IDs are counts of recordings out of 160. The last column counts pairs for the one-call joint method. [Supplemental comparisons](robust/comparisons.csv) · [Subgroups](robust/splits.csv) · [All supplemental scores](robust/scores.csv)

## Wording, reversal and conflicts

| Reader | Start subset | Pairs | Rule pairs | Rule change | ID pairs | ID change |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | Short | 320 | 0 → 0 | 0.00 [0.00, 0.00] | 171 → 120 | −15.94 [−22.50, −9.06] |
| Qwen | Alternate | 320 | 0 → 0 | 0.00 [0.00, 0.00] | 0 → 9 | +2.81 [+1.25, +4.69] |
| Qwen | New | 320 | 0 → 0 | 0.00 [0.00, 0.00] | 0 → 64 | +20.00 [+15.62, +24.69] |
| Qwen | Forward | 480 | 0 → 0 | 0.00 [0.00, 0.00] | 85 → 89 | +0.83 [−2.08, +3.96] |
| Qwen | Reversed | 480 | 0 → 0 | 0.00 [0.00, 0.00] | 86 → 104 | +3.75 [+0.42, +7.08] |
| Qwen | Orders agree | 480 | 0 → 0 | 0.00 [0.00, 0.00] | 34 → 103 | +14.38 [+11.67, +17.08] |
| Qwen | Orders conflict | 480 | 0 → 0 | 0.00 [0.00, 0.00] | 137 → 90 | −9.79 [−14.38, −5.00] |
| SmolVLM2 | Short | 320 | 0 → 0 | 0.00 [0.00, 0.00] | 77 → 0 | −24.06 [−30.00, −18.44] |
| SmolVLM2 | Alternate | 320 | 0 → 0 | 0.00 [0.00, 0.00] | 0 → 0 | 0.00 [0.00, 0.00] |
| SmolVLM2 | New | 320 | 0 → 0 | 0.00 [0.00, 0.00] | 15 → 0 | −4.69 [−7.50, −2.19] |
| SmolVLM2 | Forward | 480 | 0 → 0 | 0.00 [0.00, 0.00] | 47 → 0 | −9.79 [−12.50, −7.29] |
| SmolVLM2 | Reversed | 480 | 0 → 0 | 0.00 [0.00, 0.00] | 45 → 0 | −9.38 [−12.08, −6.88] |
| SmolVLM2 | Orders agree | 480 | 0 → 0 | 0.00 [0.00, 0.00] | 44 → 0 | −9.17 [−12.08, −6.46] |
| SmolVLM2 | Orders conflict | 480 | 0 → 0 | 0.00 [0.00, 0.00] | 48 → 0 | −10.00 [−13.54, −6.88] |

These groups overlap. “Orders conflict” means that the first action to begin is the last action to finish. In that group, confusing finish order with start order reverses the correct answer. Half the recordings have this property. [All subgroup results](splits.csv)

| Reader | Method | Short question | Single items | Start | Finish | Duration | Count | No field | Exact | Right ID |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | Separate | Earlier | 320 | 320 | 0 | 0 | 0 | 0 | 320 | 320 |
| Qwen | Separate | Later | 320 | 1 | 319 | 0 | 0 | 0 | 0 | 171 |
| Qwen | Prefix | Earlier | 320 | 291 | 5 | 6 | 18 | 0 | 291 | 305 |
| Qwen | Prefix | Later | 320 | 44 | 23 | 131 | 120 | 2 | 0 | 132 |
| SmolVLM2 | Separate | Earlier | 320 | 155 | 99 | 0 | 50 | 16 | 153 | 211 |
| SmolVLM2 | Separate | Later | 320 | 0 | 207 | 0 | 1 | 112 | 0 | 116 |
| SmolVLM2 | Prefix | Earlier | 320 | 0 | 0 | 0 | 0 | 320 | 0 | 0 |
| SmolVLM2 | Prefix | Later | 320 | 0 | 0 | 1 | 10 | 309 | 0 | 5 |

This table counts individual earlier and later questions. The column and comparison can fail separately. For example a reader might choose the start column but the smaller value on a later question. [Single-question breakdown](polarity.csv) · [Changes of column](changes.csv)

### Which part of the calculation went wrong?

| Reader | Method | Questions | Exact | Wrong column | Wrong comparison | Both wrong | Unparsed | Capped |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | Separate | 1920 | 926 | 54 | 539 | 264 | 0 | 137 |
| Qwen | Prefix | 1920 | 426 | 554 | 45 | 758 | 0 | 137 |
| Qwen | Joint | 1920 | 430 | 530 | 57 | 903 | 0 | 0 |
| Qwen | Reminder | 1920 | 926 | 54 | 550 | 253 | 0 | 137 |
| SmolVLM2 | Separate | 1920 | 258 | 402 | 0 | 194 | 823 | 243 |
| SmolVLM2 | Prefix | 1920 | 0 | 11 | 0 | 0 | 1681 | 228 |
| SmolVLM2 | Joint | 1920 | 0 | 59 | 0 | 1 | 1817 | 43 |
| SmolVLM2 | Reminder | 1920 | 44 | 675 | 1 | 263 | 709 | 228 |

The three wrong-operation categories are mutually exclusive. All counts are individual start questions. A response that runs out of tokens fails regardless of the words it contains. [Full single-item scores](singles.csv) · [Raw reply counts](raw_format.csv)

| Reader | Method | Original IDs | Give correct comparison | Give correct column |
| --- | --- | ---: | ---: | ---: |
| Qwen | Separate | 171 | 801 | 54 |
| Qwen | Prefix | 193 | 449 | 54 |
| Qwen | Joint | 181 | 515 | 0 |
| Qwen | Reminder | 166 | 705 | 54 |
| SmolVLM2 | Separate | 92 | 339 | 139 |
| SmolVLM2 | Prefix | 0 | 0 | 139 |
| SmolVLM2 | Joint | 0 | 0 | 0 |
| SmolVLM2 | Reminder | 77 | 206 | 139 |

This error analysis replaces one predicted component with its known value and recomputes the result out of 960 pairs. It leaves the other component unchanged, including any failure to produce it. It cannot establish the effect of giving new information in the prompt. [Component substitutions](substitutions.csv)

| Reader | Quantity | Questions | Same column | Changed column | Unusable branch | Both correct columns |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | Start | 1920 | 701 | 1219 | 0 | 3 |
| Qwen | All four | 7680 | 4504 | 3176 | 0 | 2209 |
| SmolVLM2 | Start | 1920 | 0 | 0 | 1920 | 0 |
| SmolVLM2 | All four | 7680 | 0 | 0 | 7680 | 0 |

We compared both prefills under the same joint request. Only the column is considered here. The requested column should be unchanged by swapping smaller and larger. The primary comparison uses just the model’s own branch. [Prefix sensitivity](prefix.csv)

### What did the reader do with “larger”?

This additional description was motivated by the first Qwen result. We examined all 960 later-start questions per reader. Separate and prefix share the comparison choice. The last five columns count only the cases in which the model actually chose the correct comparison, larger. We never choose a different branch to improve the score.

| Reader | Format | Larger | Smaller | No choice | Start | Finish | Duration | Count | No column |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | Original | 54 | 803 | 103 | 0 | 0 | 54 | 0 | 0 |
| Qwen | Question last | 43 | 383 | 534 | 5 | 15 | 5 | 18 | 0 |
| SmolVLM2 | Original | 141 | 264 | 555 | 0 | 0 | 1 | 10 | 130 |
| SmolVLM2 | Question last | 291 | 0 | 669 | 2 | 289 | 0 | 0 | 0 |

A reader can correctly choose the larger number and still use duration. It can also select the wrong comparison before the second request. The subset column in the [full table](prefix_choices.csv) distinguishes the actual choices from diagnostic alternatives. [Common raw replies](common_replies.csv) · [Paired component errors](component_pairs.csv)

## Does the visual evidence matter?

With the correct measurements in the log, the model can choose the calculation from the wording alone. The executor already has both numbers. The image controls use identical user text. “Other” gives the same number of images from another recording where neither target action is listed. The log-only condition changes input length. Direct answers without the log test visual evidence separately.

| Reader | Evidence | Rules | IDs | Direct readable | Direct IDs | Direct strict of 160 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | Log + matching | 0 → 0 | 171 → 193 | 960 | 307 | 11 |
| Qwen | Log + other | 0 → 0 | 169 → 221 | 960 | 318 | 12 |
| Qwen | Log alone | 0 → 0 | 0 → 0 | 59 | 24 | 0 |
| Qwen | Matching only | — | — | 960 | 133 | 3 |
| Qwen | Other only | — | — | 960 | 111 | 5 |
| Qwen | Names only | — | — | 140 | 13 | 0 |
| SmolVLM2 | Log + matching | 0 → 0 | 92 → 0 | 960 | 170 | 0 |
| SmolVLM2 | Log + other | 0 → 0 | 101 → 0 | 960 | 170 | 2 |
| SmolVLM2 | Log alone | 0 → 0 | 0 → 0 | 751 | 26 | 0 |
| SmolVLM2 | Matching only | — | — | 960 | 73 | 1 |
| SmolVLM2 | Other only | — | — | 960 | 83 | 2 |
| SmolVLM2 | Names only | — | — | 660 | 18 | 0 |

All pair columns here use 960 start pairs. Arrows compare separate choices with the model’s own prefix. The two action names are supplied even without a table.

| Reader | Change to direct request | Start pairs | Change | All pairs | Change |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen | Matching versus unrelated frames | 111 → 133 | +2.29 [0.00, +4.69] | 408 → 495 | +2.27 [+0.60, +3.96] |
| Qwen | Matching frames versus names | 13 → 133 | +12.50 [+9.17, +16.04] | 47 → 495 | +11.67 [+9.40, +14.01] |
| Qwen | Add the verified log | 133 → 307 | +18.12 [+13.75, +22.60] | 495 → 1121 | +16.30 [+13.07, +19.56] |
| SmolVLM2 | Matching versus unrelated frames | 83 → 73 | −1.04 [−3.23, +1.04] | 197 → 196 | −0.03 [−1.02, +0.94] |
| SmolVLM2 | Matching frames versus names | 18 → 73 | +5.73 [+3.65, +8.02] | 38 → 196 | +4.11 [+2.86, +5.44] |
| SmolVLM2 | Add the verified log | 73 → 170 | +10.10 [+6.88, +13.44] | 196 → 474 | +7.24 [+4.92, +9.64] |

The first two contrasts have no log on either side. The third retains the matching frames and exposes the table. Intervals with reassigned images condition on the single donor assignment. The 3,840 all-quantity pairs reuse the same 160 recordings. [Other contrasts](secondary.csv)

| Reader | Direct request | Must change, switched | Both right | Must stay, switched | Both right |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen | Matching only | 25/480 | 13/480 | 30/480 | 235/480 |
| Qwen | Other only | 29/480 | 13/480 | 21/480 | 233/480 |
| Qwen | Names only | 0/480 | 0/480 | 0/480 | 62/480 |
| Qwen | Log + matching | 96/480 | 93/480 | 31/480 | 237/480 |
| SmolVLM2 | Matching only | 16/480 | 8/480 | 14/480 | 245/480 |
| SmolVLM2 | Other only | 17/480 | 11/480 | 18/480 | 242/480 |
| SmolVLM2 | Names only | 0/480 | 0/480 | 0/480 | 181/480 |
| SmolVLM2 | Log + matching | 38/480 | 25/480 | 26/480 | 223/480 |

For this table only, a row pairs forward and reversed playback of the same question. Reversal turns the final finish into the first start. The correct ID can stay the same when one action begins first and finishes last. Switching by itself does not demonstrate correctness. Reversal without a log or pictures leaves text-identical requests. [Reversal results](reversal.csv) · [Repeated names](name_repeats.csv)

## Does the reader keep the same rule?

This follow-up uses existing answers. We added it after seeing the first Qwen results. Keep the two IDs, numbers, correct answer and requested operation fixed. Change the wording, the images or the response instruction. A model can change its reasoning without changing the winning ID. It can also repeat a wrong operation consistently.

| Reader | Method | Change | Both readable | Same right rule | Same wrong rule | Changed rule | Changed ID |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | Separate | Swap images | 1716 | 904 | 746 | 66 | 64 |
| Qwen | Separate | Remove images | 263 | 259 | 3 | 1 | 0 |
| Qwen | Separate | Rephrase | 1648 | 892 | 221 | 535 | 296 |
| Qwen | Separate | Question last | 1029 | 614 | 297 | 118 | 69 |
| Qwen | Prefix | Swap images | 1716 | 346 | 794 | 576 | 300 |
| Qwen | Prefix | Remove images | 263 | 157 | 0 | 106 | 52 |
| Qwen | Prefix | Rephrase | 1648 | 141 | 275 | 1232 | 647 |
| Qwen | Prefix | Question last | 1001 | 174 | 221 | 606 | 299 |
| SmolVLM2 | Separate | Swap images | 675 | 201 | 321 | 153 | 100 |
| SmolVLM2 | Separate | Remove images | 0 | 0 | 0 | 0 | 0 |
| SmolVLM2 | Separate | Rephrase | 304 | 75 | 91 | 138 | 79 |
| SmolVLM2 | Separate | Question last | 292 | 60 | 102 | 130 | 119 |
| SmolVLM2 | Prefix | Swap images | 3 | 0 | 3 | 0 | 0 |
| SmolVLM2 | Prefix | Remove images | 0 | 0 | 0 | 0 | 0 |
| SmolVLM2 | Prefix | Rephrase | 0 | 0 | 0 | 0 | 0 |
| SmolVLM2 | Prefix | Question last | 8 | 0 | 0 | 8 | 2 |

Each row compares 1,920 versions of **single** start questions on the same 160 recordings. Both readable equals the next three columns combined. An ID change requires a rule change. A missing response counts in neither category. Rephrasing compares all three pairs of wordings. The other rows compare one change per wording. These comparisons overlap. Qwen’s final row per method moves the same instruction before the question. SmolVLM2 also changes the reply options. Changes can include numerical effects from batching. [Full counts](stability.csv) · [Paired examples](stability_examples.csv) · [Code](stability.py)

## How much could response handling explain?

| Reader | Format | Endpoint | Both readable | Full change | Readable change | If gaps resolved |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Qwen | Original | Both IDs | 857/960 | +2.29 | +2.57 | [−5.94, +6.98] |
| Qwen | Original | Both rules | 857/960 | 0.00 | 0.00 | [−10.52, +0.21] |
| Qwen | Question last | Both IDs | 398/960 | −2.81 | −6.28 | [−46.15, +36.67] |
| Qwen | Question last | Both rules | 398/960 | −0.10 | −0.25 | [−27.40, +18.44] |
| SmolVLM2 | Original | Both IDs | 0/960 | −9.58 | — | [−52.29, +68.96] |
| SmolVLM2 | Original | Both rules | 0/960 | 0.00 | — | [−1.98, +71.15] |
| SmolVLM2 | Question last | Both IDs | 121/960 | +7.19 | 0.00 | [−56.56, +58.23] |
| SmolVLM2 | Question last | Both rules | 121/960 | 0.00 | 0.00 | [−47.08, +68.75] |

The full score counts unreadable replies as failures. Restricting to both-readable pairs changes the population and can favor either method. The last column is a logical range, separate from sampling uncertainty. It varies unparsed components over all allowed meanings, preserving each valid component and the shared comparison. With an unreadable first step the optimistic bound even allows a continuation that could not be selected at deployment. [Original bounds](missing.csv) · [Other format](robust/missing.csv) · [Code](missing.py)

| Reader | Start pairs | Main parser | Stricter syntax | Stricter change |
| --- | --- | ---: | ---: | ---: |
| Qwen | Both IDs | 171 → 193 | 170 → 193 | +2.40 [−0.21, +5.21] |
| Qwen | Both rules | 0 → 0 | 0 → 0 | 0.00 [0.00, 0.00] |
| SmolVLM2 | Both IDs | 92 → 0 | 2 → 0 | −0.21 [−0.62, 0.00] |
| SmolVLM2 | Both rules | 0 → 0 | 0 → 0 | 0.00 [0.00, 0.00] |

The stricter parser enforces the requested sentence opening and response structure after normalizing case, punctuation and spacing. Both parsers require a complete reply. [Parsing code](responses.py) · [Unrestricted replies on old prompts](legacy_format.csv)

## Do exclusions change the result?

| Reader | Start pairs | All | Drop 5 timing | Drop 3 similar | Drop all 8 | Equal weights |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | Both IDs | +2.29 | +1.83 | +2.65 | +2.19 | +2.20 |
| Qwen | Both rules | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| SmolVLM2 | Both IDs | −9.58 | −9.57 | −9.77 | −9.76 | −9.95 |
| SmolVLM2 | Both rules | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

All numbers in this table are percentage point changes. Five recordings have one- or two-frame mismatches in reported length but no change in the correct winners. Three look similar to earlier settings. The alternative weighting gives each of the eight sampling groups equal influence. The smallest groups contain four recordings apiece. [Before inference](screen.md) · [Sensitivity](sensitivity.csv)

## Compute and experimental accounting

| Reader | Method | Questions | Calls per question | Input tokens | Generated tokens |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen | Separate | 7680 | 2.00 | 1196.98 | 11.76 |
| Qwen | Prefix | 7680 | 1.98 | 1196.93 | 9.30 |
| Qwen | Joint | 7680 | 1.00 | 607.99 | 6.12 |
| Qwen | Reminder | 7680 | 1.98 | 1197.91 | 11.63 |
| Qwen | Direct ID | 7680 | 1.00 | 568.99 | 2.00 |
| SmolVLM2 | Separate | 7680 | 2.00 | 2948.53 | 11.21 |
| SmolVLM2 | Prefix | 7680 | 1.65 | 2444.70 | 8.08 |
| SmolVLM2 | Joint | 7680 | 1.00 | 1484.26 | 8.28 |
| SmolVLM2 | Reminder | 7680 | 1.65 | 2446.01 | 8.58 |
| SmolVLM2 | Direct ID | 7680 | 1.00 | 1445.26 | 2.00 |

These means describe the scored path. An unusable first answer ends the prefix and reminder paths early. Unused alternatives are excluded from the method budgets and included in the runtime accounting below. Token totals include image tokens in the input and any stopping token in the output. Tokenizers and image processors differ between readers. [Budget table](budgets.csv)

| Reader | Run | Saved replies | Capped | Image tokens | Minutes | Peak GB | Top token checks |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | Original dev | 1,280 | 1 | 360 | 0.7 | 7.97 | 8/8 |
| SmolVLM2 | Original dev | 1,280 | 0 | 1215 | 1.1 | 19.11 | 7/8 |
| Qwen | Question last dev | 2,560 | 436 | 360 | 1.2 | 7.42 | 32/32 |
| SmolVLM2 | Question last dev | 2,560 | 1 | 1215 | 2.3 | 16.85 | 31/32 |
| Qwen | Original test | 215,040 | 22609 | 360 | 78.5 | 8.12 | 167/168 |
| SmolVLM2 | Original test | 189,440 | 8375 | 1215 | 186.1 | 19.48 | 143/144 |
| Qwen | Question last test | 51,200 | 799 | 360 | 19.8 | 8.09 | 23/24 |
| SmolVLM2 | Question last test | 51,200 | 0 | 1215 | 28.0 | 19.20 | 24/24 |

The Colab L4 run collected 404,480 primary test replies, 102,400 additional test replies and 7,680 development replies. This includes both continuation branches. Each reader was frozen. Runtimes refer to the saved reader processes. They exclude provisioning, file transfers, the earlier dependency error and local scoring. The first two sampled token positions compare shared causal prefix inference with full single-sequence passes. The highest logit can change under BF16 arithmetic. These checks cover a subset of prompts. [Runtime records](runtime.csv) · [Exact prompt checks](input_checks.json) · [Reproduce](README.md)

### Where did the top token change?

| Reader | Run | Split | Recording | Slot | Step | Evidence | Prompt | Part | Used |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SmolVLM2 | primary | dev | D002 | 21 | 1 | matched | copy length | order | Yes |
| SmolVLM2 | extra | dev | D001 | 141 | 2 | matched | copy length | order | Yes |
| Qwen | primary | test | F160 | 629 | 1 | text | short start | direct | Yes |
| SmolVLM2 | primary | test | F128 | 469 | 1 | text | short start | direct | Yes |
| Qwen | extra | test | F128 | 1 | 1 | matched | short start | order | Yes |

The table lists every mismatch in the sampled checks. Slot numbers start at zero. Steps here start at one. “Used” means that the token position occurs in the recorded generation, which can include an end token. “Text” indicates the table alone. The check compares next-token predictions on the same prefix. It does not provide a complete alternative answer. No score was changed. [All sampled checks](batch_checks.csv) · [Reconstruction](provenance.py)

The additional data are separate takes from an existing public validation archive. They can share people and settings with earlier work. The timing checks verify the published annotations and arithmetic without a new human judgment of every event. The experiment cannot establish which recordings appeared during model pretraining, performance on another dataset or the need for architectural changes.
