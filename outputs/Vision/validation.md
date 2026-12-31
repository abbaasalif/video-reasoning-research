## What changed in the visual features?

We started from the original Qwen3-VL 2B checkpoint. We updated the output of self-attention in the final visual block and the final projection that passes visual features to the language model. The language model and all other weights stayed fixed. Both learned layers changed. Their weight matrices moved by 1.66% and 2.49% of their starting norms, respectively.

Training used **943 exercises from 159 recordings** for two passes on an NVIDIA L4. We used the prior development split for comparability. One additional training recording supplied no usable exercise. We held out 216 exercises from 36 other recordings. The 158 optimizer steps took about 100 seconds excluding loading, validation and evaluation.

The model saw six separate crops per exercise. Frame positions gave the loss a way to identify the right moment. The network received no question text, class labels, answer letters or visible timestamps added by us. For a missing view, the scoring rule averages two visual representations. For a nearby view it uses the last representation. For continuation, it extends the last observed change by half a step. The learned model represents each frame, while the fixed rule combines frames.

| Held-out matching exercise | Simple pixel distance | Original Qwen | Tuned Qwen |
| --- | ---: | ---: | ---: |
| Fill a gap | 49/72 | 49/72 | 49/72 |
| Find the nearest view | 45/72 | 48/72 | 48/72 |
| Continue in the current direction | 47/72 | 45/72 | 45/72 |
| All exercises | 141/216 | 142/216 | 142/216 |

The update fixed four matches and broke four. Average matching loss fell from 0.911 to 0.870. That means the model gave the right match more probability on a geometric-average basis. It did not improve the number of correct top choices. On continuation alone the loss rose slightly, from 0.981 to 0.994.

When context ran forward and backward, each version found both correct continuations in 12 of 36 pairs. Pixel distance got 13 pairs right. The simple rule compared image pixels using the same interpolation or extrapolation as the feature scorer. The high pixel score suggests that visual similarity can solve many exercises. These results do not establish that the model learned to track object identity.

### A failure in reverse

[Three context frames and three candidate frames from a video with letter cards · local archive](../../evidence/LOCAL.md)

Read the top row from left to right. It runs backward through frames 535, 467 and 399. The next sampled moment is frame 332, at bottom right. The original model picked the middle candidate from frame 603. The tuned model picked the left candidate from frame 196. The printed letters are part of the filmed scene. They were never used as answer labels. We display six crops together here for readability. Qwen encoded each separately.

*Google DeepMind Perception Test, video_11339. We sampled and resized the images under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).*
