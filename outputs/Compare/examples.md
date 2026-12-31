## What broke in individual trials

* **A wrong seed can waste both tracking calls.** In [Qwen4's forward view on S46 · local archive](../../evidence/LOCAL.md), the center cup lifts above the ball at F13. The selected region is on the right. Forward flow reached F71, while the backward pass only covered F477 to F408. Qwen4 answered Right correctly with the direct overview and changed to Center with evolution.
* **More calls can repeat the same evidence.** On real clip R06 GPT-5.4 mini requested the final third twice. Both calls returned the same 12 frames from F1012 to F1517. It changed from Right to Center and lost a correct answer.
* **A correct answer can hide uncertain tracking.** On [Astra's forward view on S47 · local archive](../../evidence/LOCAL.md), the region overlaps multiple cups at F117 and only five of the initial 74 points remain. Both trajectories triggered review. The answer changed from Center to the correct Right. This does not establish an unbroken identity track.
* **A choice can become independent of the clip.** SmolVLM2 produced C in every final response. Sonnet 4.6 always answered Right in the direct condition. Qwen4 always selected B in the memory condition. Correct counts alone can mask these behaviors.
* **A constant score can conceal changed answers.** Qwen3.5 got five right in every condition. Evolution fixed two direct errors on R07 and S49 while introducing errors on R10 and S46.

## What to change next

1. **Check the target before tracking it.** Add a separate reveal-localization step, allow tighter model-selected boxes, and test the initial anchor against an independent annotation. The current three fixed regions can miss the cup immediately.
2. **Reject repeated observations and flag uncertain memory.** If the selected time window is identical, use the second call for the largest uncovered interval. On loss, keep alternatives, record the unsupported gap and retrieve one frame on either side of it. Measure reacquisition precision before trusting these cards.
3. **Test whether the visual evidence drives the answer.** Counterbalance both correct screen positions and option letters. Reorder the choices on matched clips and include a no-image baseline. Keep those controls separate from these primary scores.
4. **Isolate the components.** Freeze the same action sequence and frame budget, then turn memory, sampling and guidance on individually. Repeat stochastic conditions on unseen clips. With only two calibration clips, one parsing decision changed the policy. Require gains across a larger separate calibration set before promoting an update.
