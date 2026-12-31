# Does training Qwen improve answers on identical visual evidence?

The unit of generalization is a new recording. The protocol is fixed before model predictions. No training, checkpoint selection or frame selection uses the benchmark answers.

## Training and comparison

Use Qwen3-VL-2B-Instruct at revision 89644892e4d85e24eaac8bacfd4f463576704203. Freeze the visual encoder, projection and all original weights. Fit rank-8 updates to query and value projections in each language attention layer. Use bfloat16 for both readers. Switch the new weights on and off within the same model and reuse the same processed inputs in evaluation mode. Compare the next-token logits for A, B and C. Keep the final checkpoint after one pass, without a search over settings.

Take 160 recordings from the 196 older Perception Test videos before Tempo for fitting and 36 for a separate self-supervised check. Keep all Tempo recordings out. No original questions, labels, simulator state, visible frame numbers added by us, or task tags enter training. The top row gives context. Three alternatives below come from the same source. Predict a missing frame, the closest frame or the next frame along a direction that may be reversed. Reject near-identical alternatives by low-resolution pixel difference. Source timing gives the nominal answer. Occlusion and repeated motion can still make it hard to infer from pixels alone.

## Evaluation

Reserve 64 new full recordings from Google DeepMind Perception Test validation. Exclude the 260 previously used IDs. Use seeded hash ranking, two distinct published three-choice questions per clip and at least 130 frames. Select 16 clips containing a before question, 16 with after, then 32 from the remainder. The first question in each of the first two strata is the designated directional item. All 16 designated before items involve letter shuffling. Report that confound. Do not use the directional slices to claim one direction is intrinsically harder. This is an enriched sample within a familiar collection. Unknown pretraining exposure remains possible.

For every question compare 16 uniform frames, the earlier simulation-trained selector and the frozen external temporal adapter. Use the existing Tempo visual index and two 8-frame sheets. Both selectors retain eight common anchor views. Never provide intervals, source labels, correct choices or strata to the selectors. The primary contrast is the tuned versus original reader on the external temporal adapter across 128 published questions. Report the two other within-selector comparisons, the effect of changing selectors, wins and losses, prediction changes and persistent errors. Bootstrap whole recordings 20,000 times for paired 95% percentile intervals. Treat secondary slices as exploratory. Report an approximate two-sided exact sign test on nonzero video differences only as a separate check if needed.

An additional diagnostic uses first starts of four distinct action categories with at least six frames between starts. Choose the quartet with the largest minimum separation. Fix one of its two interior actions as reference. Ask which other onset is closest before and closest after it, reusing the same options. Use both-correct rate and unchanged-answer rate. The questions come from the published intervals, without independent human review. Exclude them from the primary score. First starts can overlap ongoing actions and dataset descriptions can be broad.

For the matched event diagnostic also supply the annotated start numbers in alphabetical label order without images. This separate control tests the same decision with explicit evidence. It does not measure how well the system can obtain those times. It deliberately supplies four starts, while images show the entire scene.

Use the user's Colab environment for Qwen. No hosted model endpoint receives these frames. Compare clip hashes to previously used files and five-frame fingerprints for near duplicates. Store a full per-question record and preserve failures as well as improvements.

## Additional diagnostic after the proxy check

The original reader chose B 212 times in 216 self-supervision validation trials. Before evaluating the published questions, we therefore added two cyclic rotations of the answer order with the temporal adapter frames. Neither model receives any further updates. Map each answer back to its original meaning. Count how often each reader selects the same meaning across all three versions, how often it repeats the same letter, and accuracy averaged across positions. Rotated trials have no effect on the primary comparison and do not increase its sample size.
