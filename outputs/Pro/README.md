# Reproduce the L4 rerun

Read **Findings.md** for the results. Open **Explorer.html** locally to compare individual replies. It works offline without video files. Select a question set above the table, then select a model and a filter below it. The **Other direction** button switches between the two questions about the same anchor scene and resets incompatible filters. Data in this package describe private videos. Keep the files and media private.

## Score without a GPU

Extract the package and work inside Pro. Use Python 3.10 or later with NumPy. Run the scripts in order with assertions enabled. No keys or network access are needed for scoring.

    python review.py
    python routes.py
    python failures.py
    python viewer.py

The first command checks every response against its question ID, view, valid letters, prompt and ordered media hashes. It requires 352 decisions per image checkpoint and 104 additional Qwen4 video decisions on each run. It also checks the device recorded on the new and historical decisions. The two directories runs and prior/runs contain immutable raw responses with model IDs, revision hashes, decoding details, timestamps and dimensions of each request in tokens. A Transformers batch duration is repeated across its members. Do not sum those times by row.

- **scores.csv**, **effects.csv** and **decisions.csv** give view scores, paired changes in percentage points, and every L4 and T4 decision. **models.csv** lists configurations. **by_source.csv** separates the datasets. The pooled rows weight the six open models equally and exclude video.
- **direction.csv** reports both answers correct and repeated letters, including repeated abstentions. **failures.csv** distinguishes repeated substantive answers from non-attempts. The first six count columns partition the 32 pairs. The last column counts questions whose response is the answer to the opposite direction and can overlap those counts. See **failure_cases.csv** for every pair.
- **video.csv** compares the two Qwen4 formats. **routing.csv** and **routing_effects.csv** describe a replay under fixed routing rules. **routed_decisions.csv** and **routed_pairs.csv** show which format supplied the final answer. The replay never consults labels to choose a response. It assumes the cached outputs would be reproduced when called selectively.
- **labels.jsonl** holds the scoring key. **tasks.jsonl** contains human-readable options. **requests.jsonl** and **native.jsonl** are the label-free manifests. In requests, global32 means wide, phrase uses the earlier phrase locator, actor uses the new locator, and tracked uses the actor window with selective magnification.
- **hardware.json**, **telemetry.jsonl** and **runtime.txt** record device and run evidence. Telemetry is sampled and may have gaps. **SHA256SUMS.txt** checks the distributed snapshot before re-scoring.

## Run fresh inference

Upload **GPU-rerun.ipynb** into a new private Colab session. Select an L4 to match the measured run. Upload both frozen archives **Actor-inputs.zip** and **Actor-video.zip** together when prompted. These separately distributed archives contain private images, including children. Keep the score key out of the runtime. The notebook checks both archive digests. It embeds the same inference code as the runner folder, with boot.py used for launch and watch.py supplied separately as the monitoring script. It loads public model weights and uses Colab compute units. No hosted model keys or Drive mount are required.

The device gate allows L4, A100, H100 and G4 (RTX PRO 6000). Check the actual GPU in the first cell. The scheduler tries a different FP8 Qwen4 checkpoint on large recent devices and can use a different Muse precision. Only the L4 configuration has been verified in this rerun. A different model format, processor version, batch size or offload setting can change results. The environment used for Transformers inference appears in the raw replies. The Qwen4 GGUF engine build and its downloads are pinned in runner/prepare_gguf.py.

Download pro-out.zip when inference ends, then disconnect and delete the temporary runtime to stop compute usage. To score a **new L4 run**, make a fresh copy of this folder excluding runs and hardware.json. Keep prior/runs. Run the following command, then the last three commands under offline scoring. The snapshot report, runtime evidence, checksums and viewer device headings apply only to the original L4 run.

    python review.py path/to/pro-out.zip

For input construction, locator code, prior API experiments, original question provenance and the private image viewer, use the separate Actor-study.zip. This rerun reuses its frozen selections and makes no new hosted model calls.
