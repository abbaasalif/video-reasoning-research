# Better visual reconstruction brought one extra correct answer

The self-supervised adapter fixed **75 errors** and lost **74 correct answers** compared with the frozen harness. Across 12 models, the gain was **0.07 percentage points**, with a paired 95% interval from **−1.69 to +1.89**. We would keep uniform sampling as the simple default and retain the frozen harness as a research baseline.

[Explore the exact inputs · local archive](../../evidence/LOCAL.md) · [All 12 models](Tables.md) · [Illustrated examples](Examples.md) · [Error analysis](Diagnostics.md) · [Training tests](Transfer.md) · [Fine-tuning options](Tuning.md)

## What we trained

We trained a 112,480-parameter temporal network on top of frozen DINOv3 visual features. It saw 80 older real recordings and 88 simulated scene groups. Its job was to reconstruct missing visual features and predict nearby features. It never saw questions, task labels, answers or simulator state. A second network trained on shuffled time provided a control.

The trained adapter selects images for a multimodal model. We call that model the reader. We froze all 12 readers and both networks before evaluating on the new panel. We held the question and answer choices fixed and changed which 16 frames the reader saw. The frozen comparison uses our previous Branch selector trained on pairs of simulated histories. [Methods](Methods.md) · [Design recorded before inference](design.md)

## What happened on new videos

We evaluated 128 original questions on 64 real [Perception Test](https://github.com/google-deepmind/perception_test) videos. Each model answered each question under seven methods and made one shared request for a time segment. We checked **10,752 answers and 1,536 planning responses** against the frozen prompts and images. The six open models ran on a Colab L4.

| Method | Correct out of 1,536 | Accuracy | What changes |
| --- | --- | --- | --- |
| Uniform | 805 | 52.41% | Fixed spacing |
| Frozen physics harness | 800 | 52.08% | Original simulation-trained selector |
| Raw coverage | 812 | 52.86% | Coverage using unadapted visual features |
| Shuffled time | 796 | 51.82% | Coverage after training on permuted sequences |
| Temporal adapter | 801 | 52.15% | Coverage after training on ordered sequences |
| Guided physics | 806 | 52.47% | Frozen selector with reader guidance |
| Guided adapter | 791 | 51.50% | Ordered adapter with the same guidance |

[Paired changes in percentage points for the full panel, hosted and open models, and the guided comparison](effects.svg)

The adapter and frozen selector shared an average of **8.75 of 16 frames**. They always shared eight anchors. Despite this change in evidence, only 199 of 1,536 parsed answers changed. Scores rose on 22 videos, fell on 22 and tied on 20. The advantage was zero on the random half of the sample and one answer on the half enriched for temporal questions.

**Training added no reliable benefit to coverage.** Using the same coverage rule with raw features yielded 11 more correct answers than the adapter. The adapter beat shuffled training by five. Both comparisons include zero in their uncertainty intervals. The best observed method, raw coverage, beat uniform by 0.46 points with an interval of −1.11 to +2.02. None of these results meets our [replacement rule](design.md) of a three-point gain with positive lower bounds over each prespecified baseline.

| Readers | Frozen physics | Temporal adapter | Fixes / losses | Change in points | Paired 95% interval |
| --- | --- | --- | --- | --- | --- |
| Six hosted | 499 / 768 | 502 / 768 | 51 / 48 | +0.39 | −2.34 to +3.12 |
| Six open weights | 301 / 768 | 299 / 768 | 24 / 26 | −0.26 | −1.95 to +1.43 |

**Gemini 4 Neon** showed the largest improvement over frozen physics, from 106 to 114 correct out of 128. It also got 113 with raw coverage and 112 with uniform sampling. Its one-answer edge over raw coverage has an interval of −2.34 to +3.91 points. This is a model-specific observation among many comparisons. **Qwen4** fixed seven answers and lost seven. **Muse Glimmer** fixed four and lost three. [Every model and paired interval](Tables.md) · [Frame overlap](shared.csv)

## What did the network learn?

On held-out real footage, chronological training reduced masked reconstruction error by **5.1% relative to linear interpolation** and **9.2% relative to shuffled training**. It beat the shuffled network on 58 of 64 recordings. Its offset prediction error was worse, 0.684 versus 0.618. The network sees both temporal directions, so this task permits copying a visible neighbor.

Across recordings the correlation between improvement over interpolation and gain in correct answers was **0.003** (95% interval −0.26 to +0.25). The training signal measures how well the adapter fills gaps in visual features. A question can turn on a small detail or the boundary between two repeated events. Recovering the overall appearance does not establish that the adapter preserves those details. Because we mixed simulations and real footage in this fit, this study cannot isolate the contribution of simulation alone. [Reconstruction and transfer](Transfer.md)

## Where readers still fail

**Brief actions and repeated events.** The adapter sampled inside 358 of 444 annotated action intervals, compared with 339 for frozen physics and 367 for uniform sampling. For the 127 intervals lasting at most one second, the corresponding counts were 53, 55 and 58. Even on the 22 videos where the adapter covered more actions than frozen physics, it fixed 22 errors and introduced 21. The annotations measure timing. They do not establish that a frame clearly shows the needed detail.

Two questions ask how often someone displayed an object. The correct count is seven in each. On [the first recording · local archive](../../evidence/LOCAL.md), the adapter recovered a missed presentation and the panel went from 1 to 4 correct. On [the second · local archive](../../evidence/LOCAL.md), both methods covered every presentation and the score fell from 11 to 7. [Compare the actual images](Examples.md)

| Overlapping benchmark tags | Questions | Frozen correct | Adapter correct | Uniform correct |
| --- | --- | --- | --- | --- |
| Sequencing | 33 | 220 / 396 | 215 / 396 | 210 / 396 |
| Action counting | 22 | 115 / 264 | 118 / 264 | 118 / 264 |
| Object counting | 21 | 131 / 252 | 128 / 252 | 130 / 252 |
| Occlusion | 6 | 33 / 72 | 33 / 72 | 34 / 72 |

**Persistent errors.** Of 735 adapter errors, 540 persisted across all seven methods. In 464 cases the reader gave the same wrong letter every time. On 110 of 128 questions at least one reader answered correctly under every method while another missed every time. The five unguided methods each sent identical JPEGs across readers. This suggests testing how readers use the evidence. It cannot establish which readers actually understood the scene or exclude chance and answer preferences. [Error analysis by reader](Diagnostics.md)

**Planning and formatting.** Guided retrieval lost 15 correct answers relative to guided physics. Qwen3-VL 2B requested the first segment 124 times out of 128 and SmolVLM2 did so 112 times. Claude Sonnet 4.6 failed the strict planning parser on all 128 requests, so both methods reverted to their unguided selections. Of these responses, 127 had a final line resembling a segment number. We kept the original parser. Restricting the comparison to valid plans gives −0.78 points. Six Claude answers and ten Qwen2.5-VL answers were invalid and counted as wrong. Dropping pairs with invalid answers leaves the primary difference at +0.07 points. [Segment requests](segments.csv) · [Valid pairs](valid_pairs.csv)

## What this study can support

The videos were unseen in our project. We excluded 196 previous Perception Test sources and checked file hashes and visual fingerprints against earlier recordings. The benchmark itself was familiar, and we cannot check model pretraining exposure. The 64 videos are the independent sampling units. The paired intervals use 20,000 draws within two sampling strata and keep both questions and all readers together. They describe this fixed model panel and one training seed. The per-model and subgroup comparisons are exploratory.

Only three questions explicitly say “after” and none say “before.” This is a broad test of visual question answering. It cannot settle whether the adapter improves before-and-after reasoning. Readers received silent, timestamped image sheets. Native video, larger crops, audio and internal weight updates remain untested. Open and hosted models also differ in decoding constraints and preprocessing.

## Should we fine-tune a reader?

**Yes, that is the next experiment I would run.** The result gives little reason to expect another version of this coverage objective alone to solve persistent errors. It does not establish a need for a new model architecture.

Start with a training-compatible Qwen3-VL checkpoint. Train small low-rank updates on temporal order and correspondence using separate unlabeled videos. Cross the unchanged and tuned reader with both frame selectors. For each reader comparison, require identical input images. Add an independently verified high-resolution evidence condition and a verified event timeline. Reserve a new source collection with balanced temporal queries.

If better images help both readers, prioritize evidence retrieval and presentation. If the tuned reader improves on the same images across collections, internal training has added value. If both still fail with verified evidence, compare visual representation and reasoning separately before changing the architecture. [Fine-tuning plan and provider support](Tuning.md) · [Reproduction instructions](README.md)
