## How we kept the comparison fair

We selected 64 full recordings from 3,539 eligible videos in the Perception Test validation split. Selection followed a seeded hash order. We excluded 324 previously used source IDs. The 64 MP4 hashes were distinct and absent from an inventory of 697 earlier file hashes. A second check compared visual fingerprints across 22,752 pairs. Even the most similar of the five pairs rechecked across time differed on 35% of fingerprint bits. Edited excerpts could escape this screen.

The recordings lasted 12.9 to 34.9 seconds, with a median of 21.0 seconds. They were unseen in this project's training and previous comparisons. All come from the same collection as the training videos. Some actions, people, locations and question templates may recur. Qwen's pretraining exposure is unknown.

For each video, the harness had 128 candidate frames. We kept eight common frames spaced across time and added eight more. We either spaced the extra frames evenly, chose them with the earlier simulation-trained selector or chose them with our latest external temporal adapter. The adapter and even spacing shared a median of 11 out of 16 frames. The selectors were fixed and had no access to the answer key.

Each Qwen version saw exactly the same 16 frames, in the same order, with the same timestamps, prompt and answer choices within each comparison. We used two sheets of eight frames totaling 520 visual tokens, without audio. This tests the model as deployed in our frame-based harness. Native video encoding, full-rate motion and free-form generation remain untested. We scored the most likely of three letters only at evaluation time.

The primary comparison uses the temporal adapter and the original question order. Each video contributed two published questions. The 95% intervals use 20,000 paired resamples of whole recordings. They reflect uncertainty from the sampled videos, with just one training run. Tag breakdowns overlap. Additional controls and the 14 event pairs are exploratory.

### Training details

The training signal came from the timing of the footage itself. For each exercise we derived the closest candidate time and compared the three visual matches using a cross-entropy loss at temperature 0.055. Similarity gave equal weight to a pooled image representation and the mean of 24 local token similarities. We penalized changes from the starting visual tokens using one minus cosine similarity.

We used AdamW with a batch of 12, a peak learning rate of 0.00004, ten warmup steps, cosine decay and gradient clipping at 1. Qwen ran in bfloat16, with optimizer updates on full-precision master weights. All four tensors received nonzero gradients in every step. Training accuracy measured during updates rose from 594/943 to 617/943 across the two passes. We used the final weights without selecting on test answers.

[Study design](design.md) · [Reproduction guide](README.md) · [Training log](steps.jsonl) · [Checkpoint details](hardware.json) · [Sources](sources.csv) · [Duplicate screen](duplicates.json)

Google DeepMind [Perception Test](https://github.com/google-deepmind/perception_test) provided the video, benchmark questions and original action annotations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We resized and sampled the images, added time labels for question answering and constructed separate event queries from the action intervals.
