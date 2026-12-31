# E39 · Does starting the reply with the model’s own choice help?

Open [the report · local archive](../../evidence/LOCAL.md), [the worked example · local archive](../../evidence/LOCAL.md) or [the evidence viewer · local archive](../../evidence/LOCAL.md). The paired scores are also available as [Markdown](Findings.md) and in the [appendix](Appendix.md). No site account or network connection is needed. Extract the archive before opening the pages. Keep the viewer, its JavaScript, the cases and the image sheets together. Ordinary local browsers support the interactive pages. Some embedded browsers restrict local file access.

This is an independent validation of the **exploratory comparison-first result from E38**. E39 leaves the earlier study intact. It compares small, frozen Qwen3-VL and SmolVLM2 checkpoints on 160 newly selected real recordings. Sixteen other recordings were reserved for testing whether each model could repeat a rule we gave it. Supplementary formats use these same two sets. This is a custom task using the Perception Test validation archive. No model was trained here.

## Inspect one answer

[Open the first later-start question · local archive](../../evidence/LOCAL.md). Select **Read both responses** under **Prefix**. The blue text is the part the harness supplied from an earlier model response. On this recording, J starts at 252 and T starts at 136. The correct rule is larger start time. The model chose larger, then completed the answer with duration. The comparison code returns T, which is wrong.

The raw records use zero-based request numbers within each recording, model and run. From the study folder run the following commands with Python 3.10 or later. The second command exposes the complete text, token IDs, greedy logit values and termination signal.

~~~text
python -B show.py F001 qwen 9 12
python -B show.py F001 qwen 9 12 --json
python -B show.py F001 smol --extra
python -B show.py D001 qwen 0
~~~

Omit the slot numbers to list all requests for the specified recording. Use the first two commands to inspect the shared comparison and the selected continuation in this example. The independently selected quantity is slot 8. Look up other slots in the two compressed trial tables. Slot numbers are local to the run. Use --extra for the question-last comparison.

## What each record means

- A recording has two action types, each with a randomized ID. All its occurrences are combined. First start and final finish are zero-based inclusive frame positions. Duration is the number of active frames excluding gaps. Count is the number of intervals. Each quantity orders the two actions strictly.
- One **question** requests an action with the smaller or larger value of one quantity. One **pair** asks both opposites on the same footage, playback and wording. A pair fails if either question fails. The **strict** score counts recordings on which all applicable pairs succeed. For the main start test that means 12 individual replies to questions per method. A method can need two model calls per question.
- The input log supplies the measurements. Both arguments are fixed for the [executor](execute.py), which only receives the reader’s selected column and comparison, the two IDs and the table. It returns one of the IDs. An exact rule pair is always a correct ID pair. A correct ID pair can contain a mistaken operation. A direct answer has no visible operation.
- A prefix is the opening of the assistant’s response. We collected both possible continuations. The scored path follows only the model’s own comparison. A missing comparison is a failure. The independent and prefix methods share the same first response. The reminder repeats its choice in the question. Joint generates both decisions at once. The diagnostic that supplies the correct rule tests copying.
- A complete reply is parsed by fixed rules. A cutoff at 20 tokens or any unrecognized response fails. The legacy restricted diagnostic alone scores one legal token per decision. The two tie priorities reuse the same logits. The unrestricted legacy diagnostic reads the whole response from that same request. “Natural” here means ordinary short English replies with greedy decoding over the whole vocabulary. Explanations outside the requested form do not receive credit.
- The IDs F001–F160 name test recordings and D001–D016 name development recordings. Forward and reversed versions keep the same images and action names. The table is mirrored for reversal. The frames are annotation-guided in every visual condition. Direct answers without table values still receive the action descriptions.

## Where the evidence lives

| Need | Records |
|---|---|
| Plans and ordering | [Main protocol](protocol.md), [original lock](preflight.json), [operation diagnostics](interpretation.md), [addendum](robust/protocol.md), [addendum lock](robust/preflight.json), [registration](registration.json), [descriptive format comparison](comparison.md) |
| Data, exclusions and timing | [Source guide](screen.md), [IDs and attribution](sources.csv), [previous IDs](prior.csv), [replaced candidate](screened_out.json), [duplicate confirmation](duplicate_check.json), [similarity](overlap.csv), [timing check](timing.json) |
| Fixed inputs | [Source labels](selected.json), [intervals](events.csv), [sampled frame indices](samples.json), [inputs](test.json), [donor assignment](assignment.json), [reference construction](references.py) |
| Model and prompts | [Engine](engine.py), [reader](reader.py), [main requests](questions.py), [E38 requests](legacy.py), [other requests](robust/questions.py), [response parser](responses.py), [branch choices](policies.py) |
| Format selection | [Original development scores](dev_scores.csv), [choice](selection.json), [extra scores](robust/dev_scores.csv), [extra choice](robust/selection.json) |
| Archived generations | [Qwen](raw/test/qwen/runtime.json), [SmolVLM2](raw/test/smol/runtime.json), [Qwen extra](robust/raw/test/qwen/runtime.json), [SmolVLM2 extra](robust/raw/test/smol/runtime.json). Compressed blocks sit beside these files. See [test receipt](test_receipt.json) and [extra receipt](robust/test_receipt.json). |
| Core predictions | [Individual questions and call slots](trials.csv.gz), [paired questions](pairs.csv.gz), [scores](scores.csv), [per recording](by_video.csv), [added trials](robust/trials.csv.gz), [added pairs](robust/pairs.csv.gz) |
| Registered results | [Four primary tests](primary.csv), [decision criteria](decision.csv), [other comparisons](secondary.csv), [subgroups](splits.csv), [source sensitivity](sensitivity.csv), [supplement](robust/comparisons.csv), [extra copying control](robust/test_copy.csv) |
| Failures | [Single questions](singles.csv), [earlier and later](polarity.csv), [substitutions](substitutions.csv), [prefix sensitivity](prefix.csv), [field changes](changes.csv), [reversals](reversal.csv), [example links](examples.csv), [paired outcomes](turnover.csv) |
| Follow-up description of errors | [Columns by prefix](prefix_choices.csv), [pair-level errors](component_pairs.csv), [frequent replies](common_replies.csv), [code](patterns.py). Added after the initial Qwen results. No scoring or model inputs changed. |
| Same rule under changes | [Descriptive counts](stability.csv), [paired links](stability_examples.csv), [code](stability.py). This follow-up compares two individual decisions with the same correct rule and ID after swapping or removing images, rephrasing the question or moving it last. It was added after the initial Qwen results. |
| Response and cost | [Format validity](raw_format.csv), [legacy token restrictions](legacy_format.csv), [main bounds](missing.csv), [extra bounds](robust/missing.csv), [same-question formats](formats.csv), [changes in gain](gain_changes.csv), [input and output budgets](budgets.csv), [runtime](runtime.csv), [input checks](input_checks.json) |
| Reproducibility | [Independent recount](../../research/fluency_check.py), [study checker](verify.py), [verification](verification.json), [file hashes](manifest.json), [offline replay](replay.py) |

Each model directory contains one ZIP block per eight recordings and a runtime file with model revision, engine parameters, provenance and block digests. Inside each ZIP, F001.json or its equivalent lists the prompt, assistant prefix, reply, generated token IDs, selected logits and stop reason by slot. The prompt text is the user portion of the message. The engine prepends the ordered images, applies the checkpoint’s chat template and appends any assistant prefix. Hashes of the rendered chat and token IDs are stored separately. The raw records contain alternative branches. They should never be counted as additional independent data.

The trial tables use **reader, id, media, family, play, wording, field, op, method, parser** as identifiers within a run. The pair tables collapse op and retain lo and hi references. Use the main parser unless explicitly checking syntax. In the primary run, matched, text and other mean the correct log plus the matching images, the log alone and the log with reassigned images. Bare, names and wrong mean the two named actions with matching images, no images and unrelated images, respectively, all without a numeric log. Main and robust folders hold different prompt formats for the same sources.

## Reproduce the numbers without a GPU

Keep the top-level outputs and research directories together. The following command needs only the Python standard library. It reads the raw ZIPs, reconstructs the labels from action timestamps and independently verifies the prompt hashes, development choices, paired scores, strict results and main sign tests.

~~~text
python -B research/fluency_check.py
~~~

For a full offline replay, use the environment in which the report was checked, Python 3.10.9, NumPy 2.0.1 and markdown-it-py 4.0.0. Node 20.10 or later enables the two interactive-view checks. The replay works under a fresh temporary directory, keeps the original archive intact and makes no model requests.

~~~text
cd outputs/Fluency
python -B replay.py --dev
python -B replay.py
~~~

The full replay reads the stored requests and completions, reruns both development choices, verifies the source and temporal controls, regenerates all scored tables and case files and checks the rendered reports. It compares uncompressed CSV data for compressed tables. Some numeric and serialization details can depend on software versions. The timing and dataset screens refer to the archived evidence. The offline replay does not decode the original MP4s or rerun earlier experiments.

## Repeating model inference

Use a fresh working directory with separate result paths for any new measurement. [Warmup](warmup.py) identifies the exact public checkpoint snapshots. [Engine](engine.py) uses inference mode, BF16, SDPA, greedy generation, a maximum batch of 48 and no model training. The original environment was an NVIDIA L4, Python 3.13.18, Transformers 5.24.1, PyTorch 2.14.1+cu130, Pillow 13.0.0 and num2words 0.5.14 for the SmolVLM2 processor. Use the recorded revisions and compatible installed dependencies. Full reruns incur compute charges and can differ numerically across GPU, kernel and batch configurations.

The paired input archives are built by ship.py for each split, first in the study directory and then in robust. Each uses only the corresponding input manifest and the frame sheets named by their SHA-256. The Colab launcher verifies each file and executes reader.py for Qwen and SmolVLM2 in succession. The CLI transport needs an authenticated session. Do not include credentials in scripts or result archives. The launcher preserves completed records, so use a fresh output directory to replicate. The study’s first SmolVLM2 attempt lacked num2words. After installing it, the reader resumed from the saved Qwen development records. [Original log · local archive](../../evidence/LOCAL.md) · [Test log · local archive](../../evidence/LOCAL.md) · [Supplementary log · local archive](../../evidence/LOCAL.md)

For each recording the engine shares identical causal prefix tokens, then branches the cache. Each request is independent of the other questions. Sampled logits were compared with separate single-sequence passes. The agreement rate in [runtime.csv](runtime.csv) describes the sampled first two steps only. Small differences or legal-token ties can change a decoded answer. [Individual checks](batch_checks.csv) give each slot, position, both top token IDs, errors in logits and whether that position was used. Filter for same_top equal to zero to see mismatches.

## Execution record

The eight saved reader processes took 5.30 hours in total on one Colab L4. The first SmolVLM2 development attempt stopped for a missing dependency. Installing num2words 0.5.14 allowed the run to continue with the original Qwen records. When connecting for the supplementary test, the client lost its connection before the remote study folder existed. We confirmed that the five input files were still staged and used the same runtime. That restart created the first test records for the supplement. It adds no observations. No training or calls to hosted model APIs were part of E39.

The [primary log · local archive](../../evidence/LOCAL.md) has 14 CUDA allocator warnings about insufficient memory and the [second log · local archive](../../evidence/LOCAL.md) has 10. Both readers finished without a change in batch limit or a missing case. The [provenance audit](input_checks.json) checks raw block digests, fixed prompt hashes, copied image references, the unchanged evidence controls and the 51,200 Qwen requests with the last two lines reordered. The [runtime table](runtime.csv) distinguishes reader time from total reservation time. Colab showed 200.42 compute units before the allocation and 185.50 after release, a difference of 14.92 units. This is an account balance change, including setup time. The final check showed no active assignments and zero compute units per hour.

The [sampled token checks](batch_checks.csv) matched at 357 of 360 test positions and 78 of 80 development positions. Both primary test discrepancies were in direct, log-only controls. One supplementary discrepancy was the first comparison token on Qwen F128, forward short earlier-start, slot 1. No other question consumes that prediction. Holding all other recorded answers fixed, changing this slot can change at most one pair per affected method. Even if both scores moved in opposite directions, the 27-pair supplementary ID loss would remain negative. The sample is too small to rule out further differences. The two development discrepancies were for SmolVLM2. Each affected just one supplied operation. A change of one copy for the affected style cannot bridge the observed gap in minimum correct copies between the best and second best styles.

## Scope and attribution

The original recordings and annotations are from [Google DeepMind’s Perception Test](https://github.com/google-deepmind/perception_test) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected intervals, resized and sampled frames, sometimes reversed their order or reassigned their source, assigned randomized IDs, wrote questions and computed the results. [Source attribution](sources.csv) identifies the original videos. The study archive contains frames of people. Keep it local. The public checkpoint identifiers and revisions are recorded in the runtime files. The archive does not contain model weights, account credentials, the original full videos or the earlier studies. Links to those studies resolve in the full project.
