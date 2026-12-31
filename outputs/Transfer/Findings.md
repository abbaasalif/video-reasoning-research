# Did simulation training transfer to new activities?

**The sampling algorithm transferred better than its learned visual score.** On this 24-video panel, choosing twelve frames with simple pixel differences gave the highest observed QA accuracy. Replacing that difference with a self-supervised estimator cost 14 correct answers. The learned score never won a family outright.

[Inspect all videos and frame selections · local archive](../../evidence/LOCAL.md) · [Full results](Tables.md) · [Frozen protocol](protocol.md) · [Code and replay instructions](README.md) · [Next test](Next-test.md)

| Selection rule | Hosted / 144 | Open / 144 | All / 288 | Accuracy |
|---|---|---|---|---|
| Uniform | 69 | 55 | 124 | 43.1% |
| Raw differences | 87 | 55 | 142 | **49.3%** |
| Learned differences | 74 | 54 | 128 | 44.4% |

Each of 12 checkpoints answered the same 24 questions three times, once per condition. There were **864 new answers on 24 independent video IDs**. Each call saw one sheet of twelve timed views. The original question was attached only after the indices and sheets were frozen. All calls were completed and the stored prompts and image hashes were verified.

> Against the same selection algorithm using raw pixels, learning gained 18 answers and lost 32. The difference was −4.86 percentage points with a 95% video bootstrap interval of −8.68 to −0.69. Against uniform sampling it gained 21 and lost 17, or +1.39 points with an interval of −2.43 to +5.21.

The study is exploratory. The six VSTAT families were excluded from this learner’s training but the same panel has been used in previous experiments. We knew previous aggregate results. Only four videos represent each activity. The bootstrap resamples videos within those families. It cannot tell us how the system will do on an arbitrary new activity. The estimate also omits variability from repeated model calls. The conditions ran in the same order, so time or provider variation can affect comparisons.

## What changed from the race experiment

The earlier pipeline used a foreground detector, two bright lines, a color vocabulary and crossing rules. On the 24 new races the six hosted checkpoints scored 97/144 directly, 130/144 with a motion-derived log, 132/144 with the learned detector’s log and 132/144 with a simulator log. Those results show the value of giving a reader a structured observation in that setting. They cannot establish broad transfer. The [race diagnostic](race_diagnostic.csv) is separate. We stopped expanding it to open checkpoints after the change in direction.

This experiment trained a small model on **unlabeled rendered pixels** from 24 MuJoCo videos of swings, falling blocks and gliding collisions. It learns how much fine detail is likely to change between two frames using low-resolution visual features. It sees no simulator positions, task vocabulary, action labels or answers. A shared algorithm chooses the time samples that minimize predicted information loss. The raw control changes only the difference measure. The 12 vision-language checkpoints remained unchanged.

The memory can search by visual example, re-sample an interval, crop, replace and restore observations with a version history. This experiment evaluates the initial selection and a separate retrieval probe. It does not evaluate a model actively editing its evidence or maintaining object identity.

## Failure patterns

| Activity | Uniform | Raw | Learned | Learned minus raw |
|---|---|---|---|---|
| Cup stacking | 10 | 15 | 7 | −8 |
| Funnel ball | 8 | 16 | 16 | 0 |
| Keyboard | 21 | 25 | 25 | 0 |
| Morse flashes | 33 | 32 | 32 | 0 |
| Number pad | 20 | 23 | 20 | −3 |
| Shuffle puzzle | 32 | 31 | 28 | −3 |

Each row has 48 model answers per condition. On **cup stacking**, the learned score slightly improved average detail loss from 27.69 to 27.61 while the correct count fell by more than half. In clip v109, the question asks which animal is on the bottom cup. Both sheets include frame 642. The raw selector next stores frame 767, while the learned selector jumps to frame 863, 7.37 seconds after frame 642. Six models answered correctly from raw and three from learned. The sheets differ at several other times, so the specific cause is uncertain. Omitting cup stacking altogether still leaves the learned condition six answers behind raw.

**Model responses are another source of uncertainty.** Gemini 4 Neon alone accounts for eight of the fourteen net losses. The hosted models changed 42 of 137 valid answers when shown the byte-identical uniform sheet in the earlier and current runs. Open checkpoints changed zero of 144 on that repeat. They returned the same legal answer under all three current sampling conditions in 125 of 144 cases. This agreement could reflect adequate evidence in every sheet or an answer driven mainly by the question. A mismatched-video control is needed to tell these apart.

The strict parser counted 7, 7 and 8 invalid responses as errors under uniform, raw and learned sampling. A second parser that accepts additional explicit answers gives 128, 146 and 133 correct. The ranking stays the same. The earlier 36-frame run scored 148/288. It had a larger view budget and was collected separately.

## What the simulation measures say

We tested on eight domino cascades and eight rotor scenes generated separately from the three training families. None had a question or a correct option. The two probes answer different questions.

- **Visual reconstruction.** On dominoes, learned sampling reduced detail loss from 3.65 to 3.32 compared with raw. On rotors it barely moved, from 12.589 to 12.588. On the 16 recorded and 8 synthetic VSTAT videos combined it moved from 18.026 to 18.018. In the same VSTAT test, ordinary pixel error grew from 5.36 to 5.66.
- **Motion preservation.** In a separate analysis after freezing, we supplied exact body positions at the chosen times and interpolated the missing positions. Error fell from 0.98 to 0.89 mm on dominoes and rose from 4.99 to 6.20 mm on rotors. This measures what the timestamps preserve under linear interpolation. It gives the reader perfect identities. It cannot show that a model tracked those bodies.

On VSTAT, image retrieval with a fixed raw lookup found a timestamp within one twelfth of the video duration on 69.7% of queries for raw memory and 69.5% for learned memory. A learned lookup on learned memory scored 63.8%. Repeated states can match several times. This remains a limited measure of temporal localization.

## Decision

Keep raw differences as the provisional twelve-frame default and retain uniform sampling as a control. Do not make an activity-specific exception for cups or rotors. The goal of training should be to preserve the evidence needed to reconnect observations through time. [The proposed next experiment](Next-test.md) tests prediction across hidden intervals, identity recovery and calibrated uncertainty with new families sealed before evaluation. No result in this study demonstrates general visual reasoning.

