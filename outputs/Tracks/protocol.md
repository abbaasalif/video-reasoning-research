# Can Qwen read the direction of a persistent track?

We want to separate three possible failures. A tracker may lose an object. A visual representation may preserve the object while losing its direction. Or direction may be readable numerically while the language model still gives the same answer. We test each step on the same sequences.

## Training without answers

We started from the original [Qwen3-VL-2B-Instruct checkpoint](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct/tree/89644892e4d85e24eaac8bacfd4f463576704203) and kept every Qwen parameter fixed. The only training images come from 160 [Perception Test](https://github.com/google-deepmind/perception_test) recordings used in earlier development. Another 36 recordings from that dataset serve as validation. There are 40 saved time points per recording. Six 15-frame windows per video span different time ranges, creating 960 training and 216 validation windows.

**Automatic motion targets.** Each middle frame supplies 24 spatial anchors on a 4 by 6 grid. We detect Shi–Tomasi corners and follow them in both directions with pyramidal Lucas–Kanade optical flow. Each corner retains its identity. We reject image matches with high photometric error or a round trip of 1.5 pixels or more, and allow the last confirmed observation to bridge up to three time steps. At each anchor we aggregate nearby corners using a median and require two or more supporting points. A training target is a local trajectory. It may follow the background or a moving part. The method requires no object-category labels.

**Learned tracking.** Each anchor keeps its initial appearance, a slowly updated appearance, a recurrent state and an estimated displacement. The same weights follow the anchor forward and backward. Similarity to the stored features and distance to the previous location determine how much attention each new patch receives. Losses cover displacement, spatial correspondence, support visibility, direction sign, feature change and regularization. We alternate original and reversed windows. Subtracting the backward state projection from the forward state projection makes the signed output change sign when playback reverses. This symmetry alone cannot make the sign correct.

We used AdamW for 800 steps, batch size 12, seed 61543, 30 warmup steps, peak learning rate 0.00045, cosine decay and gradient clipping at 1. We used the final state. No benchmark question, answer letter or segmentation label entered training. A region needed estimates at both endpoints for endpoint supervision. Of 23,040 training anchors, 10,507 qualified and only 3,095 also moved more than three pixels. These automatic targets are biased toward easily followed motion.

**What Qwen receives.** For each central patch, we add its signed motion feature to the existing visual merger output. Its norm is capped at one quarter of the original patch norm. The other fourteen frames and all deeper visual inputs remain unchanged. We test one insertion point and one fixed strength.

## New recordings and derived questions

We used the [DAVIS 2017 train and validation archive at 480p](https://davischallenge.org/davis2017/dataset.html). Both official partitions serve exclusively as test footage in this experiment. We sampled 15 frames per sequence, uniformly in frame index, including both endpoints. Each is resized with black padding to 192 × 128. A magenta dot marks a point inside the selected object's middle mask on frame eight. The other frames show no markings. Neither the masks nor the true coordinates at other times go to Qwen.

We measure the center of the visible mask, which can move because of camera motion, occlusion, changing pose or object motion. From 205 object IDs we excluded 38 whose masks covered less than 0.2% of the original image or were absent at either endpoint or the middle. We excluded a further 33 whose larger absolute displacement component was less than 9.6 input pixels. The retained 134 objects span 73 of 90 videos. We ask about the larger displacement axis, horizontal for 110 objects and vertical for 24. The axis is supplied in the question. These are custom probes constructed from published masks. They are not official DAVIS benchmark scores.

Every target is evaluated forward and in exact reverse. One question asks left versus right or up versus down. A second swaps the choices. A third asks whether the first or last frame shows the object farther right or lower. The correct option always changes when playback reverses. There are 804 presentations from 134 objects. Only the 268 original direction presentations enter the main accuracy comparison.

## Alignment controls

- Original Qwen receives the 15 images and question. The visual update condition uses precisely those inputs with the signed feature added at the middle frame.
- The numerical condition supplies original Qwen with the same images plus estimated signed horizontal and vertical displacement and the sign convention. A separate text-only condition receives the numbers and question without images. Neither sees ground truth.
- The motion head reads the learned signed representation directly. Four ridge regressions independently estimate displacement from the original middle features, the updated features, the signed residual alone or the last minus first frozen features. They use only automatically tracked motion from 120 training videos. All are frozen before DAVIS evaluation. The regressions are separate readouts, not independent training data.
- Numerical readouts use the exact coordinates of the visible middle dot to interpolate nearby grid cells. The corresponding numerical methods and OpenCV therefore have a localization advantage over the image-only language reader. The visual update itself is applied densely, with no numerical target coordinate given to Qwen.
- We also measure whether the learned trajectory, the baseline OpenCV track or an unmoving marker lands inside the same annotated object's mask at both endpoints. Missing tracks count as failures. This is a coarse check of identity persistence. A point can hit a large mask by chance or miss it through deformation.

## Statistics

The main contrast is original Qwen versus the visual update, for individual direction accuracy and both-playbacks-correct rate. Report all methods, including failures and ties. A two-choice reader repeating its response scores one of two individually and zero on the pair. A sign-symmetric tracker necessarily flips its answer, so report individual accuracy alongside pair accuracy. Keep all objects and questions from a video together in 20,000 paired bootstrap draws. The exact two-sided randomization test exchanges method names within whole videos. The intervals do not capture training-seed variation. Other tasks, tracking splits and numerical readouts are diagnostic. We did not optimize training against these results.
