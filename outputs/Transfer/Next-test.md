# A stronger transfer test

The current system learns the visual cost of compressing time. It cannot represent the persistent object behind a hand, attach an earlier observation to a later one or infer that two similar frames belong to different repetitions. Those are candidate capabilities for a different training objective. We have not established which one caused a particular wrong answer.

## Keep the inference interface fixed

The learner should accept pixels, timestamps and a memory budget. It should return time-indexed regions, uncertainty and retrieval links backed by source frames. An answer model can read these observations, request more detail and revise the evidence. No family labels, object counts, color names, hand-authored events or simulator identities should be available to the learner. Keep the raw-difference optimizer and uniform sampling as controls. Give each arm equal access to extra frames, editing and model calls when testing active retrieval.

## Change the prediction target

1. Hide short and long intervals from a video. Predict representations of the missing regions from earlier and later observations, with separate forward and backward predictions. Use a frozen or slowly updated teacher on the unmasked video as a target. Predicting features alone can collapse to a constant, so measure variance and retrieval among distractors.
2. Learn temporal correspondence across the gap. Use agreement between independent augmented views of the same observation as a positive signal. Include near-identical states from other moments as candidates. Mark unresolved matches as uncertain. A repeated appearance may be a valid match, which makes a hard negative label unreliable.
3. Test whether retaining an observation reduces uncertainty about a later observation after a gap. Allocate memory to this expected reduction and keep a fixed fraction for time coverage. Freeze the rule before reading evaluation questions. This training objective requires no question-answer key.
4. Keep simulator trajectories in a separate evaluator. Measure reacquisition after a gap, temporal-order reversals, repeated-event retrieval and calibration against simulator states. Training directly on hidden simulator identities would be synthetic supervision and should have a separate experimental arm.

## Decide what counts as progress

- Include previously unused real videos and families. Freeze clip lists and source hashes independently from the development process. Use separate generators, object inventories, camera motions and renderers for the simulation transfer tests where feasible.
- Use one set of parameters for every test family. Rotate whole development families out to estimate variability, then conduct one sealed evaluation. Report each family and the weakest family alongside the mean.
- Compare trained, untrained and raw controls with the same optimizer, view count and model. Include a mismatched-video control for evidence dependence and a repeated identical-input control for output variability.
- Treat a gain on visual reconstruction as a diagnostic only. Require an improvement over the strongest same-budget control on the predeclared QA outcome with uncertainty computed over independent videos. If the benefit disappears when a single family is removed, restrict the claim to that family.

