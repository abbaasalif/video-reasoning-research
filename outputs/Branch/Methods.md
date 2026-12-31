# What one more view can tell us

[Findings](Findings.md) · [Distribution shift](Transfer.md) · [Viewer · local archive](../../evidence/LOCAL.md) · [Pre-inference design](design.md)

## The question

Two scenes can start the same way, move differently, and return to similar arrangements. An overview can miss the difference. Can we learn where to look from paired physical worlds without fitting a model to the questions in a video benchmark?

[REVEAL](https://arxiv.org/abs/2602.11244) distinguishes weak visual encoding from cases where a prior overrides evidence. [VSTAT](https://arxiv.org/abs/2606.03920) probes state tracking across time and reports that missing visual events can limit reasoning, even with agentic methods. We study a specific retrieval intervention on a new sample of [Perception Test](https://arxiv.org/abs/2305.13786). The scores here do not measure performance on either of the first two benchmarks.

## Creating competing histories

MuJoCo controls six physical bodies on a table. Each has two translation joints and one rotational joint driven by a damped position controller. Integration runs at 2.5 milliseconds per step. Camera pose, motion speed, appearance, interference from other moving bodies and an optional screen vary by scene. The two rollouts in a pair share the initial conditions, appearance, camera and distractor controls. The same controller returns toward its starting target. An object can take another path, a different object can move, or the order of motion can change. The control program generates the worlds. The learner sees rendered pixels only.

[The same physical scene with two different histories, shown at five matched times · local archive](../../evidence/LOCAL.md)

The top and bottom rows start from the same configuration. Watch the left and right objects near the middle of the sequence. The action can differ even if the ending looks similar. The camera and background do not reveal which row is correct.

We trained on 48 paired scenes. Eight other scenes use the four familiar intervention types and eight reserve a curved path intervention. Both histories contain 40 rendered frames. Held-out worlds use new seeds. The underlying renderer, camera family and bodies remain familiar.

## The self-supervised target

For each of 64 training draws per scene, we sample 16 positions with small temporal jitter, optionally reverse time and resample spatial regions. A frozen DINOv3 encoder supplies one pooled feature and six spatial features per frame. The same operation is applied to both branches. A single branch supplies inputs for the predictor. The other branch is used only for creating targets.

Let D be the Euclidean separation of the two concatenated unit-normalized views at one time. Each of the seven parts is scaled by one over the square root of seven. Under an equal prior and independent Gaussian noise with standard deviation 0.18 per dimension, an ideal observer comparing two known histories is correct with probability Φ(D / 0.36). Φ is the standard normal cumulative distribution function. With a retained view at index 4 and a new candidate, squared distances add. The target is the resulting improvement over using the retained view alone. This noise level is a modeling assumption. The training score is not a measured model probability.

The scorer has 50 features describing visual distance from the retained image, distances to endpoints, neighbor changes, the spread of frame differences and relative position. Its 32 hidden ReLU units and scalar output give 1,665 parameters. AdamW trains for 22 epochs. The loss penalizes squared prediction error and within-window ranking errors through centered predictions. The retained index is excluded from the fit and selection. No language model or visual backbone weights change.

## Four training controls

|Head|48 training groups|How alternatives differ|
|---|---|---|
|Physics pairs|New paired simulations|Different physical control histories|
|Shuffled training|The exact same pairs|Target values permuted across candidate times within each example|
|Edited simulations|48 earlier MuJoCo and Mitsuba clips|Reverse, hold, change speed or rotate a subinterval in time|
|Edited real|48 prior real recordings with no questions or labels used|Same edit generator as edited simulations|

The first comparison with shuffling isolates learning a time-specific target. The comparison between the two edited datasets best isolates the input domain. Physical pairs versus edited real footage changes both the domain and the way alternative histories are made. The edited sources have different native lengths. We normalize them to 40 observations in the common transfer diagnostic. All four heads use the same capacity, training-set count and optimizer. One training seed limits how far we can generalize across fits.

## How a new video is handled

We build a visual memory of 128 evenly spaced frames. Each of eight consecutive segments contains 16 indexed frames. The fifth frame of each segment is the shared overview. The uniform baseline adds the thirteenth. Novelty selects the observation farthest in visual feature space from the retained frame. Each learned head instead chooses the highest estimated gain per segment.

The reader-guided route asks the answering model which of eight segments deserves more inspection. It reallocates three extra images into that segment from the lowest-scored other segments. It prefers temporal separation between additional views and then higher scores. A separate reviewer condition uses Claude Sonnet 4.6 to choose a time interval after seeing 48 thumbnails and the answer options without the key. Four extra images target that interval and four fill time gaps. A global or unclear judgment falls back to uniform sampling. The reviewer can implicitly signal the answer through its selection. This is a privileged diagnostic.

An independent Gemini 3.5 Flash Lite pass supplies an evaluation interval when it can localize one. No selector receives that pass. The reviewers share model families with two of the readers and are not human validators. They can disagree or overlook sufficient alternatives. A hit counts any shown frame in the stated interval. It does not prove that the critical detail was legible or that a second needed moment was present.

The action-timeline arm adds published action labels and their times to the exact uniform frames. It uses no answer key. The annotations can reveal relevant information directly or omit the crucial attribute. This tests the benefit of a partial symbolic account of the recording. It is not an oracle for all questions.

The eight-frame overview uses one sheet. Every 16-frame condition uses two sheets, each with eight chronological images, source frame numbers and seconds. The answer is always requested in a fresh context. The model does not see the earlier choice or the method name. We recompute the menu before inference. There is no benchmark-specific parser, crop policy, task router or correction rule. This round isolates temporal selection. It does not test the full previous tracking stack or native video encoders.

## Evaluation and uncertainty

The study freezes inputs and code before answer inference. We do not remove difficult items. Each question has three original alternatives in their original order. A reader supplies ten answers plus one segment choice per question. Reader-side tokenization, decoding and native image costs differ. All frame-matched comparisons are made within a reader. A hosted provider may update its weights behind a model name.

The unit of resampling is the recording. Each bootstrap draw keeps both questions and every complete reader together. Intervals quantify sampling variation across these 48 recordings. They do not cover choice of benchmark, initialization of the scoring heads or model versions. We report raw counts, fixes, regressions and the predeclared three-point adoption rule. The other contrasts are diagnostic. Small slices cannot justify architecture decisions on their own.
