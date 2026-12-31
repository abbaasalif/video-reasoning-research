# E38 · Which recordings were used?

We selected [256 validation recordings](sources.csv) from the Perception Test. We excluded the [532 previous IDs](prior.csv) before ranking the published action intervals. The eligible pool had 2,243 recordings. Filling the rarest combination first let us take 32 per cell without reusing any recording. There are 1,087 selected occurrences from 47 action types. Both types repeat in 66 recordings. The dataset flags 25 of the 256 recordings as moving-camera footage. These are diagnostics for annotated actions in this population. They cannot establish robustness to arbitrary cameras, identities or question styles.

[Candidate counts](census.json) · [Intervals and ID mapping](events.csv) · [Source records](selected.json) · [Reference checks](references.py)

## Time checks

The sample contains 3,840 different positions within recordings. Each 15-frame sample includes all selected midpoints and both video endpoints. The 2,174 annotated starts and ends agreed with the microsecond timestamps to within 0.001 frame. We checked decoded presentation times separately. A consistent number does not certify the annotation is complete, or that a person could distinguish each action from the sampled images.

O060, O065, O071, O083, O158 and O195 differed by one to three frames from the reported total. For O200 the initial three-frame guard stopped preparation. We checked all 716 images and their presentation times against the reported frame rate. They are in increasing order. The last annotated endpoint is at frame 690, before both the reported length of 699 and the decoded length of 716. All 16 combinations of playback, quantity and comparison have the same winner with either length. We kept the clip after adding this timing check. We used decoded lengths consistently. No winner changed on any of the seven recordings. No model output was involved in this decision.

[Full O200 check](timing.json) · [Check code](timing.py) · [Sampling](samples.json) · [O200 images · local archive](../../evidence/LOCAL.md)

## Reuse checks

All 256 IDs and file digests are distinct. The exact-file check covered 1,109 available earlier MP4 digests. We screened five-frame image fingerprints in both directions against 1,981 previous entries and the other recordings in this study. No match reached the 0.18 review threshold. The smallest distances were 0.24198 against earlier entries and 0.23704 inside E38. A smaller number means more similar images. These are screening distances.

- [O096 · local archive](../../evidence/LOCAL.md) and [O129 · local archive](../../evidence/LOCAL.md) have a lamp and plant next to a small glass table. They have different opening scenes, actions and timestamps. The first shows a notebook already in hand. In the second the person approaches the table with hands free.
- [O164 · local archive](../../evidence/LOCAL.md) (video_7936, 830 frames) resembles E30 video_7186 (789 frames). The orange object ends up beside the books here and rests on top in the earlier take. [O217 · local archive](../../evidence/LOCAL.md) (video_4885, 847 frames) resembles E26 video_7768 (853 frames). Its table layout and book placement differ. Both comparisons show a similar setup and activity. We reviewed the earlier footage and retained the different takes with a separate analysis that excludes them.

For sensitivity, remove O200 alone, all seven count disagreements, all four recordings with within-panel or cross-panel distance at most 0.30, and the union of the two groups. This extra check is descriptive. Shared actors, nearby takes or similar settings can escape a fingerprint screen. Exposure during foundation-model pretraining is unknown.

[Source verification](source_check.json) · [Nearest matches](overlap.csv) · [Fingerprints](fingerprints.json) · [Sensitivity code](robustness.py)
