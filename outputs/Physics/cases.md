## Three cases to inspect

**One position change flips the answer.** In [r05 and r17 · local archive](../../evidence/LOCAL.md), the blue marble starts 8 mm apart. The question asks which marble finished immediately before yellow. In r05 the order is white, red, blue, yellow, so the answer is blue. In r17 yellow overtakes blue, making red the answer. Qwen4 chose red twice using 12 uniform frames and blue twice with memory. It answered both correctly from the sensor log. Its overall count of one correct in each visual condition hides the reversal.

**A failure with exact ordering.** In [r12 · local archive](../../evidence/LOCAL.md), the question asks what came immediately after blue at the finish. The log already puts the events in chronological order. GPT-5.4 mini chose white, the preceding marble. Qwen4 and five of the six hosted models selected yellow, the correct successor. The response establishes a wrong selection even with complete evidence. A single letter cannot distinguish an ordering error from an option-mapping error.

**Last is different from longest.** [r07 · local archive](../../evidence/LOCAL.md) is the only duration clip where choosing the last finisher would fail. White takes approximately 1.075 s between the gates. Yellow crosses last but takes only 0.785 s. Qwen4 picked yellow with direct frames and red from the timeline. All six hosted models answered correctly with the timeline. On the other seven duration examples that shortcut works. This pilot does not establish reliable elapsed-time calculation.

## Why the physics matters

We used [MuJoCo](https://mujoco.readthedocs.io/en/stable/computation/index.html) to simulate free rigid bodies, gravity, friction and collisions on an inclined pin board. [Mitsuba](https://mitsuba.readthedocs.io/en/stable/src/key_topics/variants.html) rendered 2,688 path-traced frames on the local NVIDIA GPU. The simulator records body poses and crossing times. The scene and materials are synthetic and have no calibration against a real apparatus.

A separate OpenCV pass detected the four colors in the encoded movies and estimated crossing times without trajectory input. It recovered all 24 answers. Across 192 crossings, the median absolute difference was 0.565 ms and the largest was 2.92 ms. Both methods interpolate, so these figures measure agreement under a known camera and gate geometry. The actual video frame spacing is 25 ms.

We selected answer-changing pairs whose labels stayed the same when the engine timestep was halved. The median change in a crossing time was about 8.9 ms, and the largest was 929 ms. This sensitivity is substantial. It limits physical prediction claims. The scored reference for each clip comes from the exact trajectory that produced the movie. The timestep screen and the render check test different things.

## Why the strongest direct results need a control

GPT-6.3 Astra, Claude Sonnet 5.6 and Gemini 4 Neon each scored 24/24 under every primary visual condition. We verified that the direct inputs contained the question and one image sheet, with no labels or sensor log supplied. This ceiling leaves little scope for improvement and warrants independent replication.

In a post hoc check, we blanked the middle ten panels of the same direct sheet. With just the two endpoints these three checkpoints scored 37/72, including five invalid replies. With a fully blank sheet they scored 15/72, including 24 invalid replies from Sonnet. Only those three models were selected for this control. Their scores are consistent with useful information in the middle frames. The changes to the image layout and response validity preclude assigning the entire drop to temporal reasoning.

## Scope

This is one small, selected simulation environment. The before and after questions rule out the named reference marble, so guessing among plausible colors has a one-in-three baseline there. Duration has four plausible choices. All four correct letters appear twice per question type. There is one response per model, condition and race. Models see ordered image sheets, or the specified text control, without native video or audio.

The open-weight runs use constrained letter decoding and different image processors. The hosted models return plain text. Sizes, quantization, prompting interfaces and compute vary. The comparisons are strongest within a given model. The 288 model–race pairs per condition share 24 videos and should not be interpreted as independent scenes.

The next diagnostic would require the harness to *infer* timestamped crossings from pixels, then compare its predicted events against the held-out simulator trace before asking a model to reason. The simulation log should remain unavailable to that extractor. A new evaluation split should break the association between finishing last and taking longest, and include different dynamics and real footage.
