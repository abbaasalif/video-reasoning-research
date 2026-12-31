# E31 | Can we train Qwen to read the same frames better?

After many small changes to the frame selector, we changed a reader. We started with Qwen3-VL 2B and trained a small update to its language layers. We switched that update on and off while holding the processed images fixed.

## What the update learned from

We reserved 160 older Perception Test videos for training and 36 for a check. One training video gave no suitable exercise. From the remaining 159 we built 943 exercises. Given three context pictures, choose a missing, nearby or next image from three candidates. Their times defined the target. We rejected near-duplicates. The answer was supplied as a letter during training. We used no published question or key.

## Which weights moved

We added small rank-eight updates to the parts of each language attention layer that form queries and values. These control what the layer looks for and what information it carries forward. The original model and the vision components stayed fixed. The new 1,605,632 values trained for one pass, 118 updates. On the 216 separate training-style exercises, accuracy fell from 76 correct to 72. The initial model chose B on 212 of 216. The updated model chose it 57 times.

## What happened on new videos

Two published questions on each of 64 new recordings gave 128 comparisons. With the same sixteen even frames the score went from 59 to 63. With E29 selection it moved from 62 to 65. With E30 selection it rose from 60 to 64, six fixes and two losses. The 95 percent interval for that last change ran from minus 0.78 to plus 7.81 points.

## What failed the stronger tests

Both models solved 18 of 43 sequencing questions. With E30 frames, 13 of those 64 clips also had opposite questions. Pairs solved fell from 2 to 1. In three option orders for the same 128 questions the original scored 60, 63 and 56. The trained reader scored 64, 64 and 60. Its answer changed on 89 questions. Only 27 were right in all orders, up from 26. All sixteen designated before questions concerned letters before a shuffle. They cannot represent every kind of before question. We removed letter targets in E32.

Evidence | design.md | reader.py | comparisons.csv | order_summary.csv

# E32 | What changes when we train vision without letters?

E31 could have taught a preference for particular reply letters. This time the learning algorithm received pictures and their relative timing. No prompt, label word or answer letter entered the fit.

## What moved

We reused the 943 exercises and 216 checks. Each exercise contained three context images and three candidates. Qwen encoded the six crops separately. The loss rewarded similarity to the candidate nearest the intended time, combining whole-image and local comparisons. We also discouraged excessive change from the original representation. We updated the last visual attention output and the projection that passes visual information to language. The language layers stayed fixed.

## What the training check showed

Two passes took 158 updates. On held-out exercises the average matching loss fell from 0.911 to 0.870. Both models still got 142 of 216 top choices correct. Training fixed four matches and broke four. Assigning somewhat more weight to the right answer can improve a loss without moving that answer into first place.

## How we tested transfer

We excluded the 324 earlier Perception Test IDs and selected 64 new recordings. Each of 128 published questions had the same two sheets of eight pictures for the original and updated models within each selector. At evaluation only, we compared the three possible letter scores. No audio or native video stream was provided.

## What happened

On evenly spaced pictures the score fell from 62 to 60. With E29 selection it fell from 64 to 63. With E30 selection it fell from 66 to 62, zero fixes and four losses. The two-sided exact paired probability under equal odds of a fix or loss was 0.125. Keeping only the attention change gave 63. Keeping only the projection change gave 61. These weights had trained together.

## What remained difficult

On fourteen before and after pairs from those same 64 recordings both models solved one pair. Even with the event times supplied, the language reader got 5 of 28 single choices right and selected the last option 21 times. Independent crops may leave motion implicit. E33 let frames interact before the model answered.

Evidence | design.md | reader.py | matching.csv | comparisons.csv

# E33 | Can all sixteen frames inform one another?

We trained a new component between the visual and language parts of Qwen. We then changed datasets to see whether what it learned could help on videos from a different source.

## What the new part did

Each frame supplied 24 visual descriptions. The component processed all 384 descriptions together. A three-dimensional filter combined near neighbors across space and time. Two attention layers let distant positions exchange information. We added the resulting change to Qwen's original visual descriptions. Every existing Qwen weight stayed fixed.

## What we trained

We sampled 16 times from 40 saved views of each of 160 older Perception Test clips. Some sequences played backward. We hid regions and entire frames, exchanged two time positions and asked the module to restore clean features, identify their correct time and detect the swap. Its 1,087,361 values trained for 600 updates. On 36 held-out recordings in that domain the reconstruction error improved by 0.95 percent.

## Why there are two test totals

From 204 numeric TempCompass sources we screened one frame per video before inference. We kept 118 likely live-action clips for the main result, setting aside 26 game or graphic clips and 60 uncertain ones. One frame cannot certify origin. The all-source check includes those 118. Both versions received the same sixteen different pictures in the same order. A control made the new module see repetitions of each individual frame while the language model still saw all sixteen different pictures.

## What happened

On 575 published questions, original Qwen got 391 right, joint processing 387 and the repeated-frame control 386. The joint version fixed six answers and lost ten. On all 946 questions the corresponding counts were 643, 642 and 642.

## What reversal exposed

We also formed 80 pairs on 27 clips where reversing the video changed the answer. Original and joint each scored 92 of 160 single answers. Each solved both directions only 14 times, repeated the same answer 64 times and reversed the correct answers twice. We next made displacement and its sign explicit.

Evidence | protocol.md | joint.py | answers.csv | pairs.csv

# E34 | Can Qwen connect a direction to a visible object?

We taught a module to estimate signed motion. We then compared putting motion into the internal picture representation with writing down the measured movement for the same reader.

## What we trained

We took 960 windows of fifteen frames from 160 older Perception Test recordings, keeping 216 windows from 36 more for validation. OpenCV followed image corners away from the middle frame in both directions. Neighboring tracks supplied approximate paths for 24 regions per window. Only 10,507 of 23,040 training regions had supported estimates at both ends. A recurrent network trained for 800 updates. It processed the path both ways and subtracted the two outputs. Reversing playback flips the sign by design. The sign can still be wrong.

## What the reader saw

On DAVIS 2017, object masks gave us 134 eligible targets in 73 videos. Each had fifteen pictures. A dot on the middle picture identified the object. The question named the axis with the larger movement. We asked about direction, swapped the choices and asked the equivalent question about the first or last image. Each ran in both directions. We corrected ten markers that landed outside the resized masks and repeated all six presentations on those objects. The corrected rows replace the originals.

## What happened

On 268 ordinary direction questions, original Qwen scored 138, the internal update 140, images plus estimated numbers 186 and numbers alone 182. Requiring both playbacks right, images plus numbers solved 79 of 110 horizontal targets and zero of 24 vertical ones. No method solved an equivalent first versus last pair on any of the 134 objects.

## Did the tracker follow the object?

Only 22 of 134 learned paths landed inside the target at both ends. A point that never moved scored 19. The signed motion estimate got 101 directions right. In the boxing example the center moved 21.5 pixels left but the module reported 5.5 pixels right. Supplying it reversed two correct answers. We needed to separate the path, its numerical summary and how Qwen used that number. E35 supplied exact values as a control.

Evidence | protocol.md | tracks.py | tracking.csv | corrections.json
