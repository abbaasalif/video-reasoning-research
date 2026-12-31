# What the adapter changes

[Findings](Findings.md) · [Frozen design](design.md) · [Training checks](Transfer.md) · [Internal fine-tuning](Tuning.md)

We asked whether modeling the surrounding video improves the choice of what a frozen reader sees. All twelve readers share one temporal network. Only the selected images, timestamps and question cross the reader interface. Our use of “adapter” refers to a trained module on top of a visual encoder, outside the answering model.

## Training data

The inputs are cached spatial features from earlier experiments. The adapter sees no questions, task names, answers, action intervals or simulator state. Splits keep all trajectories, times, regions and draws from a source group together. The physical pairs share a scene and count as one group each.

| Source | Training groups | Validation groups | Observations per trajectory |
| --- | --- | --- | --- |
| Paired physical scenes from Branch | 48 | 16 | 40 |
| Earlier rendered simulations | 40 | 8 | 80 |
| Earlier real footage from Resolve and Inquiry | 40 | 8 | 148 |
| Earlier real footage from Branch | 40 | 8 | 128 |

There are 168 training groups, 40 validation groups and 64 new test recordings. The validation groups are withheld from this adapter fit. Some older inputs informed the previous harness. The new video comparison is the independent test of both selectors. The [training record](training.json) identifies each source group and the exact frozen assets.

## Self-supervised learning

A frozen DINOv3 ViT-S/16 encoder produces visual features. Each time step has six pooled spatial cells and one global feature. We project each 384-dimensional feature to 96 coordinates using a fixed random matrix. A training draw selects a source group, one history, one spatial stream and a contiguous stretch covering at least 32 observations. It samples 32 positions across that stretch, optionally in reverse. The features are centered in time and normalized by root mean square magnitude per stream.

The adapter starts with a linear projection of the 96 feature coordinates and a mask flag. Seven residual temporal convolution blocks use 64 channels with kernel width three and dilations 1, 2, 4, 8, 4, 2 and 1. Each output therefore draws on up to 45 time positions. A shared 64-dimensional hidden state feeds three prediction heads. The full training network contains **112,480 parameters**. The final readout is only needed for the learning objectives and diagnostics.

We seed masked positions with probability 0.115 and expand each by one step in both directions. Overlap and boundaries change the exact masked fraction. Hidden vectors become zero. Visible vectors receive Gaussian noise with standard deviation 0.08. The first target is the clean vector at a masked time. The other two are the clean vectors four steps earlier and later, averaged over all valid prediction positions. The training loss adds masked mean squared error to half the mean of the two offset errors. AdamW runs 1,400 updates with batch size 48, learning rate 0.002, weight decay 0.01 and gradient norm clipping at 1.0. This amounts to 67,200 augmented windows per fit. The seed is 40711 and we take the final checkpoint.

A second copy has the same starting weights, source draws, corruption procedure and optimizer. Its 32 positions are permuted independently within each window before corruption and training. This control tests whether exposure to ordered time helps. Random time reversal in the ordered fit preserves local continuity. The objectives do not require a model to know the original forward direction.

Both training and evaluation are bidirectional. The model can use observations on either side and may see an offset target elsewhere in the input. Normalization includes the complete window before masking. The offset test measures contextual reconstruction and is unsuitable as a causal forecast. At inference we apply the same network to all 128 indexed observations of each stream with no mask or noise. This introduces a change in sequence length and corruption.

## Keeping the comparison fair

Each recording is decoded and indexed at 128 equally spaced frame positions. All methods keep the fifth position of each 16-position segment. Each returns eight more views. The two final sheets contain eight chronological images apiece. Each cell fits within 202 by 122 pixels before the timestamp strip. The question and choices stay in their original order. No hidden labels or model-specific answer corrections enter the final prompt.

- **Uniform** takes the thirteenth position in each segment as the second observation.
- **Frozen physics** uses the unchanged Branch simulation checkpoint and its 50 visual features to choose each additional observation. The same DINOv3 index is supplied to every learned policy.
- **Raw coverage** uses the normalized projected features directly. **Temporal adapter** and **shuffled time** substitute their contextual states. All three then use the identical deterministic coverage rule.
- **Guided physics** and **guided adapter** use the same request from the answering model. Given eight overview images, the question and alternatives, the reader chooses one segment for more detail. The route removes three low-scoring additional views from other segments and reallocates them to the requested segment. It preserves all eight anchors. Invalid segment requests use the corresponding unguided choice.

For coverage, concatenate the seven state vectors per frame after temporal centering and global scale normalization. The distance between two observations is their mean squared feature difference plus 0.35 times their squared temporal separation measured in units of eight indexed positions. Within each segment, every indexed time is initially represented by its distance to the anchor. A candidate reduces that distance wherever it is closer. The score is the average reduction over the segment. Select the highest-scoring candidate. The guided methods use the original Branch allocation logic, preferring separation before score when placing additional views.

Changing from the physics selector to the adapter also changes the selection objective. Comparisons with raw coverage and permuted training isolate the incremental value of the learned temporal features. These comparisons match frame count. They do not equalize indexing cost, training cost or model-specific visual tokenization.

## Reader settings

The six hosted readers use the [API runner](hosted.py) with provider-specific decoding and token limits. We parse a segment digit or an answer letter from the returned text. The six open models run on an NVIDIA L4 in Colab. We constrain their next token to one valid digit or answer letter. The [Transformers runner](open_vl.py) records the pinned model revisions, precision and preprocessing. SmolVLM2 uses a 384-pixel longest edge without image splitting. Muse Glimmer uses 4-bit NF4 weights with a 256-token image limit per sheet. [Qwen4](gguf.py) uses a Q4_K_M GGUF checkpoint with a separate vision projector and constrained decoding in llama.cpp.

The settings are held fixed within each reader across methods. Matching JPEG inputs does not give every reader the same internal resolution, generation budget or precision. Interpret the paired changes within readers. The raw reader ranking is specific to this deployment. In [the call log](calls.csv), open-model timings can include an entire batch and a zero token count may indicate unavailable telemetry.

## Test population and uncertainty

We used a seeded sampling procedure over full validation recordings from [Perception Test](https://arxiv.org/abs/2305.13786), excluding all 196 previously used source IDs from this collection and requiring two distinct original questions and at least 130 reported frames. There were 3,667 eligible sources. The first 32 were chosen in hash order. From those remaining, we selected 32 with at least one temporal skill tag. The [protocol](design.md) gives the tags and sampling rule. The pooled estimate weights the two strata equally. It is not a representative estimate for the full benchmark.

We compared file hashes with the older studies and computed five-frame visual fingerprints against 569 distinct previous files. The smallest bit disagreement was 36.6% against older videos and 27.3% within the new set. These are heuristic checks. Unknown pretraining exposure, related scenes or shared participants remain possible. We report recording-level uncertainty. Two questions from the same video and all answers from the same panel stay together during resampling.

The [source table](sources.csv) gives credits and changes. We extracted 444 published action intervals for an offline audit only. They never enter the model inputs. Coverage of an action interval does not guarantee visibility of the detail required by a question. The main task is silent multiple-choice video QA using image sheets. The experiment does not test native video inputs, audio, high-resolution interactive cropping or internally fine-tuned readers.
