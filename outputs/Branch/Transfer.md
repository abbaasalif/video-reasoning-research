# What transferred from the simulations?

[Findings](Findings.md) · [Technical method](Methods.md) · [All scores](Tables.md) · [Raw proxy comparisons](proxy_effects.csv)

We ran three tests. First we measured whether a selected frame separates two physical histories. Then we tested the same selectors on artificial edits to real footage. Finally we asked the models the original questions on unedited videos. These tests have different targets. An improvement of one point on the first test need not imply one point on the last.

## The selector learned a useful physical distinction

Each entry is the expected **gain** in percentage points from one additional view for an ideal observer under the stated noise model. The observer knows both possible histories. The selector sees only one of them. The last column uses the true distance between both alternatives to pick the best view.

| Worlds | Uniform | Novelty | Shuffled | Physics pairs | Edited sim | Edited real | Best possible |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 8 new scene seeds | 2.25 | 3.96 | 2.23 | 5.61 | 4.72 | 4.45 | 6.87 |
| 8 new curved paths | 2.71 | 2.30 | 3.01 | 5.08 | 4.06 | 3.95 | 7.29 |
| All 16 | 2.48 | 3.13 | 2.62 | 5.35 | 4.39 | 4.20 | 7.08 |

On the 16 unseen pairs, learning where to look gained 2.73 points over shuffled training. A paired bootstrap of worlds gives a 95% interval of +1.78 to +3.75. This is a positive result for the particular discrimination task. The 48 draws within each test world share the scene and do not supply independent observations.

[Two different curved paths through a held-out simulated scene · local archive](../../evidence/LOCAL.md)

Both rows begin with the same pixels. Every later comparison uses the same camera in the two histories. An informative observation can distinguish the trajectories even when other frames are similar.

We checked sensitivity after freezing the reader experiment. We trained five more physical and shuffled selectors in temporary folders, changing augmentation draws, initialization and minibatches. All six seeds used the same held-out worlds. At the original noise level, the physical gain ranged from 4.94 to 5.36 points. Each physical fit beat its shuffled control on all 16 worlds and beat uniform on 13 or 14. The average ranking stayed the same when we halved or doubled the evaluation noise. These checks test stability on the same worlds. Only the original seed was used for real QA. [All seeds and noise settings](robustness.csv)

## The visual distributions differ sharply

We reduced every clip to 40 normalized time positions. A recording is the unit of measurement. Step is mean cosine distance between adjacent spatial features. P90 is the mean across clips of the 90th percentile within each clip. Spread averages all pairs of times. These are feature changes and can include lighting, camera movement, deformation and compression. They do not measure physical speed.

| Source, 48 clips each | Step | P90 | Spread | Motion AUC | Appearance AUC |
| --- | --- | --- | --- | --- | --- |
| Paired simulations | 0.0025 | 0.0043 | 0.0083 | 1.000 | 1.000 |
| Earlier simulations | 0.0103 | 0.0174 | 0.0286 | 0.944 | 1.000 |
| Earlier real recordings | 0.0279 | 0.0635 | 0.0711 | 0.566 | 0.444 |
| New real recordings | 0.0277 | 0.0659 | 0.0672 | reference | reference |

The new recordings changed about 11.0 times as much between normalized observations as the paired simulations. A nearest-centroid classifier fit on 42 clips per group and tested on six per group in each of eight folds separated simulation and reality. AUC of 1 means perfect ranking of the two domains in these folds. The motion classifier uses five change descriptors. The appearance classifier uses the pooled global visual feature averaged over time. Each simulated pair contributes one trajectory. No question labels were used.

Earlier recordings and new recordings from the same benchmark were much harder to separate. A value around 0.5 does not prove identical distributions. Source identity, visual content, length and rendering all vary together. Domain separation by itself cannot explain a specific answer error.

## The edit test rewards a timing shortcut

For this test only, we generated two alternatives by changing the order, speed or duration of a subinterval, with 32 draws per source. Only the final row uses unseen real recordings. The first three rows reuse training sources with fresh edits. All values use the same ideal-observer gain as above. The edits are artificial even when applied to real images.

| Input | Uniform | Novelty | Shuffled | Physics pairs | Edited sim | Edited real | Best possible |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Paired simulations | 4.15 | 3.10 | 3.95 | 6.37 | 7.84 | 7.68 | 9.70 |
| Earlier simulations | 6.26 | 4.35 | 6.97 | 8.63 | 10.97 | 11.00 | 14.22 |
| Earlier real recordings | 7.80 | 4.96 | 7.47 | 10.78 | 13.52 | 14.28 | 17.88 |
| New real recordings | 8.50 | 6.00 | 7.74 | 11.20 | 13.40 | 14.80 | 18.96 |

A follow-up check asked whether visual content mattered. We chose the best constant offset using the 48 physical training pairs alone. That offset was 8 on a zero-based 16-position scale. In the replay control, each trial receives the offsets selected for all draws from the same source in turn. Averaging over those offsets preserves the timing distribution and breaks the association with the current draw. This is an exploratory proxy check. Neither extra control was sent to the readers.

| Test | Uniform, offset 12 | Fixed, offset 8 | Replayed offsets | Physics pairs |
| --- | --- | --- | --- | --- |
| 16 held-out worlds | 2.48 | 3.92 | 4.25 | 5.35 |
| 48 edited real clips | 8.50 | 14.49 | 11.02 | 11.20 |

On the physical test, adapting to the draw added 1.09 points over replay (95% interval +0.57 to +1.65). On edited real footage the difference was only +0.18 (−0.22 to +0.57). Always looking near the middle beat the physics selector by 3.29 points on those edits. The edit generator often changes the middle and preserves endpoints. In the actual 384 video segments, the edited-real selector chose offsets 7 through 9 on 351 occasions. That concentration is consistent with learning the edit generator's timing.

## Do the diagnostics predict actual answers?

Each row below is a Pearson correlation across the 48 recordings, with a recording bootstrap interval. Answer gain is physics-pair accuracy minus uniform accuracy, averaging both questions and all models on the same recording. Appearance distance is cosine distance to the mean physical training appearance. The edited proxy gain compares physics pairs with uniform on artificial edits. These analyses are exploratory.

| Predictor | Outcome | Correlation | 95% interval |
| --- | --- | --- | --- |
| Appearance distance | Answer gain | -0.07 | -0.32 to +0.18 |
| Appearance distance | Uniform accuracy | -0.01 | -0.34 to +0.34 |
| Mean feature change | Answer gain | +0.08 | -0.43 to +0.53 |
| Mean feature change | Uniform accuracy | +0.14 | -0.17 to +0.46 |
| Edited proxy gain | Answer gain | -0.09 | -0.46 to +0.32 |
| Edited proxy gain | Uniform accuracy | +0.10 | -0.16 to +0.33 |

The correlation between the edit advantage and the real answer advantage was -0.09 (-0.46 to +0.32). The matched edit-training comparison on unedited questions gave -1.13 points for simulated versus real training (-3.47 to +1.22). These comparisons have one training seed and a single source collection.

The physical objective asks which view separates two modeled histories. The QA objective asks which view separates the meanings of three options. A large visual difference can distinguish paths while offering no evidence about a count, a small label or an earlier state. A tiny change can reverse the correct answer. Our selector never learns that semantic distinction. Use the simulations to check observability and timing, and require independent real answer gains before adopting a selector.

[Per-clip data](per_clip.csv) · [All correlations](correlations.csv) · [Chosen offsets](offsets.csv) · [Position controls](positions.csv) · [Exact model inputs · local archive](../../evidence/LOCAL.md)
