# Can learning from frame timing improve what Qwen sees?

This comparison starts from Qwen3-VL-2B-Instruct at revision 89644892e4d85e24eaac8bacfd4f463576704203. We compare the original model and the same checkpoint with a joint update to the final visual attention output and the projection that sends visual tokens into the language model. Language weights, earlier visual layers and the external frame selectors remain fixed.

## What training can see

The data consist of six image crops per exercise, from 159 development recordings. Another 36 sources are reserved for a visual matching check. They come from the same earlier split as the language fine-tune. Frame numbers determine the relative timing target. No written prompt, answer letter, benchmark annotation or class label goes through the network. Natural text inside the video can remain. Training uses a vision-only forward pass.

The first three views define context. We compare the last three against an estimate of the missing, nearby or next view. Candidates come from the same recording, including reversed context pairs. The objective rewards greater cosine similarity for the view closest to the intended time. Each crop is encoded independently. The ranking rule sees their relationship and supplies gradients. This does not add a temporal attention layer to Qwen. Use two passes, one seed and the final checkpoint, with no selection on evaluation answers.

## Test and controls

Take 64 full-length Perception Test validation recordings in fixed hash order with seed 2179043. Require two distinct three-option questions and at least 130 reported frames. Remove 324 previously used source IDs. No activity-specific sampling or training. Check video hashes against the earlier project inventory. Unknown pretraining exposure or shared people, questions and activities remain possible.

The primary comparison measures the accuracy difference on 128 original questions with the frozen external temporal adapter choosing the frames. Keep a recording together in 20,000 paired bootstrap draws. Report gains and losses. Also compare even spacing and the earlier simulation-trained harness. For all three methods pass the exact same two eight-frame sheets, visual token budget, prompt and choice order to both versions. Compare constrained next-token scores for evaluation only. Reorder choices twice for the primary method to assess position sensitivity. The two additional orders do not provide extra independent questions.

A separate diagnostic uses four annotated first starts with distinct descriptions at least six frames apart. Ask for the nearest first start before and after the same reference, keeping choices fixed. The labels refer to first onsets, even if actions overlap. Report both-correct and unchanged responses. Compare with identical questions supplied with explicit start frames in text. A vision-only change should leave text-only predictions identical. Interval-derived prompts have no independent human adjudication and stay outside the benchmark score.


## Diagnostic comparisons fixed before video evaluation

On the latest harness inputs, restore each learned layer separately to its original state. Also replace each video with the one 31 positions later in the seeded list, wrapping at 64, leaving the questions and choices unchanged. Score against the original answer key to measure sensitivity to replacing the visual evidence. The mismatched inputs are a control for guessing and language cues. Differences can include misleading evidence in the replacement video. These extra runs do not influence training or the primary comparison.

## Additional visual diagnostic

After seeing the held-out development results and before evaluating the 64 new recordings, we added a visual continuation check. The weights and primary comparison were already fixed. Use the 16 evenly spaced views, crop off the added clock strips and resize to 192 × 128. Take three views around each zero-based center 4, 8 and 11 with spacing one, then 6 and 9 with spacing two. The same three candidate views remain fixed for the forward and reversed context. One is the preceding view at that spacing, one the following view and one a farther distractor. We measure how often both continuations are right. The fixed rule uses only the last two context representations for extrapolation. A pixel control applies the same rule directly to RGB values and chooses the lowest mean squared error. Each clip supplies five pairs, so uncertainty is estimated by resampling whole clips.

## Checking for repeated footage

The original videos are checked by source ID and file hash. For an additional approximate screen, compare binary fingerprints of low-frequency DCT coefficients in opening frames for each new versus previous recording and each distinct pair of new recordings. Compare the closest five pairs and any with opening distance at most 0.26 at five positions spanning each video. This can miss edited excerpts. It does not exclude shared locations, actors or overlap with pretraining.
