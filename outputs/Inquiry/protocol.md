# Inquiry • locked comparison

Do two rounds of question-conditioned visual retrieval improve accuracy at a fixed budget? The primary estimate is interactive SSL minus uniform, averaged equally across the 12 models and 32 new recordings. Use both questions on every recording. Report percentage points and percentile intervals from 20,000 paired bootstrap draws of whole recordings, seed 701. Preserve all models, questions and treatments in each draw. Model comparisons and additional contrasts are exploratory. Do not select a winner for deployment from these data.

## Boundary

Use Perception Test validation recordings, full-length source with cut mapping −1, excluding source IDs used by Chronicle and Pulse and checking exact file hashes against earlier video files. Require two distinct question stems with three choices. Use SHA-256 ranks with seed 474219 for recordings and questions. Take the first 32 eligible recordings and the first two eligible questions per recording. No task, answer, duration, content or difficulty filters. Unknown exposure in pretraining. No fitting on evaluation clips or benchmark annotations. No real-video development split.

Freeze the DINOv3 encoder, detector, inherited association weights, simulation-trained selector, tracking and crops, prompts, budget, API configurations, parser and routing before inference. The new training signal is reconstruction gain in generic simulated sequences. The plain-language question goes only to the frozen multimodal reader for planning and answering. No prompt examples, detector class queries, category router, question-specific training, human hinting, fallback to another model or task-dependent selection.

## Five conditions

|Condition|First four extra frames|Last four extra frames|
|---|---|---|
|Uniform|Fixed global spread|Complementary global spread|
|Blind SSL|Learned global selection|Learned global selection in separate pool|
|Interactive even|Requested time, evenly spaced|Requested time or region, evenly spaced|
|Interactive SSL|Requested time, learned selection|Requested time or region, learned selection|
|Partner replay|The same model's interactive SSL frames for the other question|Reuse that other question's second selection|

All conditions share the same eight evenly spaced full frames including endpoints. Index 148 instants. Use disjoint alternate interior positions for each turn within seven overview gaps. Every path gives exactly 16 distinct source frames, equal rendered area, and three sheets. Fixed global spread approximates uniform coverage by filling the seven gaps and adding one early observation. Regional requests use the second tile of the first retrieval as reference, a 60% width and height crop, and a nearby track when available. Global time requests use the overview as the selector's reference memory on each pass. Regional requests also include the first retrieval. The reader sees all retained images at each turn.

The first planner sees the stem and eight frames. The next sees the stem and 12 frames. Fixed and blind routes discard both actions. Interactive routes execute both. Replay borrows both choices from the partner. Share the identical first call across routes and reuse partner planning. Four second calls and five fresh final calls produce ten actual requests per question and model. Thus an ordinary path shows 8 + 12 + 16 tiles. Replay is a paired counterfactual with borrowed planning. Only the final call sees the original choices. It receives no planner text, condition label or previous answer. This matches visual budget at the reader, not preprocessing cost, native token counts, API expense or runtime.

## Diagnostics

Compare interactive SSL with blind SSL for the value of directing retrieval, with interactive even for the value of learned ranking, and with partner replay for question specificity. Measure actual media differences, fallback actions, changes of window, regional requests, accuracy on matched media, gains, losses and persistent failures. Report full denominators. Same-media repeat disagreement measures response variability. Do not treat a regression alone as a verified tracking or reasoning failure. A changed route need not be useful. A shared route can serve both questions.

Use the first successful response to each unique request. Resume only missing requests after transport or execution errors. Invalid actions use H, invalid final answers score zero. Missing calls are incomplete. Open checkpoints use constrained one-letter decoding, hosted models use the same requested alphabet with provider-specific decoding. No retries based on answer correctness.
