## Did Qwen learn the training exercises?

We trained 1,605,632 low-rank parameters inside the language model for one pass. The model saw 943 exercises from 159 earlier recordings. We assigned 160 recordings to training, but video_1890 yielded no suitable example. We excluded candidates that looked nearly identical. The original weights, the vision encoder and both harnesses stayed fixed. The 118 training steps took 66 seconds on an NVIDIA L4 after model loading.

Each exercise had three possible answers. Frame positions gave us the answer key without using human-written questions or labels. On 36 separate validation recordings, the model scored near the one-in-three chance level.

| Exercise | Original | Fine-tuned |
| --- | ---: | ---: |
| Find the view that fills the gap | 27/72 | 26/72 |
| Find the closest moment | 23/72 | 24/72 |
| Continue a sequence in its current direction | 26/72 | 22/72 |
| All exercises | 76/216 | 72/216 |

**Training changed which letters Qwen chose.** The original model picked B on 212 of 216 questions, although B was correct only 75 times. The tuned model picked A 105 times, B 57 times and C 54 times. It fixed 49 errors and lost 53 correct responses. When we also showed the direction exercises in reverse, each model got both directions right on only 4 of 36 pairs.

### A missing-frame example

[Three context frames above three choices showing a hand lifting a letter card · local archive](../../evidence/LOCAL.md)

In the top row, the hand reaches for the K card and lifts it. Which bottom image fits between the second and third views? C, at bottom right, shows the hand lifting K. The original chose B, showing L. The tuned model chose A, the empty table. We used the underlying frame indices to score this validation example. The model saw no added clock or frame numbers.

Some choices can still look plausible at several points in a repeated action. The loss also rewards the right letter without requiring an explanation of which object moved. This run provides little evidence that the training signal taught a transferable sense of sequence.

*Images from Google DeepMind Perception Test, video_11339, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We sampled, resized and arranged the frames.*
