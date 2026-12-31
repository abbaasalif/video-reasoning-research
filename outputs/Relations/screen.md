# E37 recording checks before scoring

We used [144 validation recordings](sources.csv) with distinct IDs and full MP4 digests. We removed all [388 earlier Perception Test IDs](prior.csv) before selection. Nearest five-frame fingerprint distances were 0.32593 to the 1,837 earlier entries and 0.21728 within this panel. Neither reached the 0.18 review threshold. [Distances](overlap.csv) · [Input checks](preflight.json)

The closest pair was [R024 · local archive](../../evidence/LOCAL.md) and [R104 · local archive](../../evidence/LOCAL.md). Both show the same kitchen setup. The objects on the table, timing and lengths differ. Their source IDs are video_1140 and video_10251, with 940 and 840 frames. We retain both recordings by the fixed rule. As a sensitivity check, repeat the five contrasts excluding both. A distinct ID cannot ensure different actors or locations and cannot rule out exposure during model pretraining.

The original frame counts for R009, R072, R077, R099 and R140 differed from the container by one or two. We used decoded lengths for reversal. We verified all three pairwise relations among the three types with both lengths. No winner or tie changed. The maximum disagreement between an annotated endpoint and its time converted to frames was less than 0.09 frames. All 668 intervals have a midpoint in the sample. A covered action may still be visually obscured. Camera view, occlusion and ambiguous label names can make the frames-only control difficult.

[Source intervals](selected.json) · [Sampling](samples.json) · [Reference calculation](references.py) · [Protocol](protocol.md)
