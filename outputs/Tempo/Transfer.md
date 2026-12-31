# Did the adapter learn transferable temporal information?

[Findings](Findings.md) · [Methods](Methods.md) · [All model scores](Tables.md)

## Masked visual states

We randomly hid short spans of projected DINOv3 features and asked the network to reconstruct them from context. We drew 64 windows per group, then averaged errors per group. Lower mean squared error is better. Zero predicts the normalized mean. Linear interpolation uses the closest visible vectors on either side and carries the available side at a boundary. All inputs are normalized before masking. These values are errors in normalized feature space.

| Source | Groups | Zero | Linear | Permuted training | Ordered training | Beats linear | Beats permuted |
| --- | --- | --- | --- | --- | --- | --- | --- |
| older real | 16 | 0.967 | 1.002 | 0.973 | 0.907 | 13 | 13 |
| simulation | 24 | 1.006 | 0.925 | 1.013 | 0.883 | 11 | 22 |
| new random | 32 | 0.989 | 0.941 | 0.997 | 0.898 | 19 | 29 |
| new temporal | 32 | 0.987 | 0.964 | 0.993 | 0.910 | 20 | 29 |
| all new | 64 | 0.988 | 0.953 | 0.995 | 0.904 | 39 | 58 |

On the new recordings, ordered training reduced average masked error by **5.1% relative to interpolation** and **9.2% relative to permuted training**. It beat interpolation on 39 of 64 recordings. Additional windows from one video do not increase the number of independent recordings. No fitted weights or frame selections changed after these checks.

## Offset prediction

The other two heads estimate features four steps earlier and four later. Here the ordered network did worse than the permuted control on average in every group.

| Source | Permuted training | Ordered training |
| --- | --- | --- |
| older real | 0.625 | 0.698 |
| simulation | 0.597 | 0.652 |
| new random | 0.614 | 0.679 |
| new temporal | 0.622 | 0.689 |
| all new | 0.618 | 0.684 |

This is a bidirectional network. A target four steps away can be visible at its own input position. The network can reduce error by copying an observation from a fixed offset. The shuffled network could exploit that shortcut. These results cannot establish causal future prediction or understanding of temporal direction.

## Does lower error predict better answers?

We measured whether recordings with larger reconstruction benefits also gained more correct answers with the adapter than with the frozen physics selector. The following results use only the 64 new recordings. Positive error reduction favors chronological training. Correlations are Pearson correlations across recordings. Draws resample recordings within each sampling stratum and preserve both questions and all models.

| Error comparison | Mean reduction | 95% interval | Correlation with QA gain | 95% interval |
| --- | --- | --- | --- | --- |
| Masked vs linear | 0.049 | 0.018 to 0.082 | +0.00 | -0.26 to +0.25 |
| Masked vs permuted | 0.091 | 0.076 to 0.106 | +0.01 | -0.23 to +0.26 |
| Offsets vs permuted | -0.066 | -0.072 to -0.060 | -0.01 | -0.23 to +0.22 |

These associations are exploratory. The QA benefit also depends on the temporal coverage objective, how clearly the evidence appears in the images and how the model uses it. Feature reconstruction rewards recovering the visual content of the scene. Answering a question may depend on a single brief or small change.

[Window test summaries](reconstruction_summary.csv) · [Per-source errors](reconstruction.csv) · [Per-video effects](transfer.csv) · [Bootstrap results](transfer_intervals.csv)
