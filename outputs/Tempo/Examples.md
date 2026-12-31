# Where the selected frames help and where they fail

[Study results](Findings.md) · [All model scores](Tables.md) · [Error analysis](Diagnostics.md)

We chose these examples after seeing the outcomes. Each picture is one of two actual input sheets. Open a case to see the other sheet, original video, intervals, all answer choices and every response. “Never right” counts readers that missed this question under all seven methods.

## A missing presentation becomes visible

**How many times did the person show objects to the camera?** The published answer is **(A) 7**. [Open v08x in the viewer · local archive](../../evidence/LOCAL.md).

| Readers | Frozen physics | Adapter | Fixes | Losses | Never right |
| --- | --- | --- | --- | --- | --- |
| Hosted | 0 / 6 | 3 / 6 | 3 | 0 | 1 |
| Open weights | 1 / 6 | 1 / 6 | 0 | 0 | 5 |

The person repeatedly holds up objects against a white background. The frozen selector samples six of the seven annotated presentations. At frames 615 and 637 we see the tabletop, and by frame 732 the hand is gone again. The sixth presentation lasts from frame 662 through 724. The adapter selects frame 666, which shows the hand returning with a dark object. All seven presentations now have at least one sampled frame.

**Frozen physics** · second sheet for v08x

[Frozen physics input frames, v08x, sheet 2 · local archive](../../evidence/LOCAL.md)

**Temporal adapter** · second sheet for v08x

[Temporal adapter input frames, v08x, sheet 2 · local archive](../../evidence/LOCAL.md)

The hosted readers all missed the original count. GPT-6.3 Astra, Claude Sonnet 5.6 and Gemini 4 Neon recovered it with the adapter. Uniform sampling also worked for these three readers. Multiple frames changed, so this comparison cannot isolate the effect of frame 666.

## Same count and complete coverage, different answers

**How many times did the person show objects to the camera?** The published answer is **(C) 7**. [Open v55x in the viewer · local archive](../../evidence/LOCAL.md).

| Readers | Frozen physics | Adapter | Fixes | Losses | Never right |
| --- | --- | --- | --- | --- | --- |
| Hosted | 6 / 6 | 3 / 6 | 0 | 3 | 0 |
| Open weights | 5 / 6 | 4 / 6 | 0 | 1 | 0 |

Here both methods cover all seven presentations. The person shows a fork and several plates. Neighboring frames can show the same object twice within one presentation. The same object can also return in a later presentation. The two situations require different counts.

**Frozen physics** · first sheet for v55x

[Frozen physics input frames, v55x, sheet 1 · local archive](../../evidence/LOCAL.md)

**Temporal adapter** · first sheet for v55x

[Temporal adapter input frames, v55x, sheet 1 · local archive](../../evidence/LOCAL.md)

With the adapter, GPT-5.4 mini and Claude Sonnet 4.6 chose three presentations and Gemini 3.5 Flash Lite chose eight. All three had chosen seven with the frozen selector. The evidence includes the relevant intervals, but the final letters do not tell us whether an error came from grouping, visibility or an answer preference.

## Matching a cover to the right container

**Which containers were not matched with the correct covers in the order in which the person attempted to cover them?** The published answer is **(C) first, second**. [Open v61x in the viewer · local archive](../../evidence/LOCAL.md).

| Readers | Frozen physics | Adapter | Fixes | Losses | Never right |
| --- | --- | --- | --- | --- | --- |
| Hosted | 2 / 6 | 0 / 6 | 0 | 2 | 3 |
| Open weights | 3 / 6 | 3 / 6 | 0 | 0 | 3 |

**Temporal adapter** · first sheet for v61x

[Temporal adapter input frames, v61x, sheet 1 · local archive](../../evidence/LOCAL.md)

A thin turquoise lid is visible on a transparent container by frame 94. A green cover sits at an angle on the large blue container by frame 182. The reader must determine which attempts count, decide whether each cover belongs and preserve the order. This is harder to verify from a distant view than a simple change of position. The published key marks the first and second attempts as mismatches.

**How many containers did the person incorrectly match with covers?** The published answer is **(C) 2**. [Open v61y in the viewer · local archive](../../evidence/LOCAL.md).

| Readers | Frozen physics | Adapter | Fixes | Losses | Never right |
| --- | --- | --- | --- | --- | --- |
| Hosted | 1 / 6 | 1 / 6 | 1 | 1 | 3 |
| Open weights | 3 / 6 | 1 / 6 | 0 | 2 | 3 |

These two questions share identical unguided images. One asks about identity and order, the other about the count. The choice sets differ, so a score difference alone cannot isolate order reasoning.

## Small camera motions and ambiguous wording

**Is the camera moving or static?** The published answer is **(B) moving**. [Open v25x in the viewer · local archive](../../evidence/LOCAL.md).

| Readers | Frozen physics | Adapter | Fixes | Losses | Never right |
| --- | --- | --- | --- | --- | --- |
| Hosted | 0 / 6 | 0 / 6 | 0 | 0 | 6 |
| Open weights | 1 / 6 | 1 / 6 | 0 | 0 | 4 |

**Is the camera moving or static?** The published answer is **(A) moving**. [Open v32y in the viewer · local archive](../../evidence/LOCAL.md).

| Readers | Frozen physics | Adapter | Fixes | Losses | Never right |
| --- | --- | --- | --- | --- | --- |
| Hosted | 0 / 6 | 0 / 6 | 0 | 0 | 6 |
| Open weights | 1 / 6 | 1 / 6 | 0 | 0 | 5 |

**Temporal adapter** · second sheet for v32y

[Temporal adapter input frames, v32y, sheet 2 · local archive](../../evidence/LOCAL.md)

Both recordings are labeled “moving” in the source metadata. All six hosted readers chose “static or shaking” under every method, even though the letter assigned to that answer changes between clips. On these small images much of the background stays in place, and the alternative explicitly includes shaking. The benchmark does not give the reader a motion threshold. This is an error against the supplied key, with possible ambiguity about the category. We kept the original score.

Source recordings and questions from Google DeepMind’s [Perception Test](https://github.com/google-deepmind/perception_test), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We resized frames and added timestamps. [Original video IDs](sources.csv) · [All reader choices](examples.csv)
