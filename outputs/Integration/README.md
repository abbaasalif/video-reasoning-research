# Spatiotemporal video harness

Open **Study.html** locally to compare the actual clips, question wording, model decisions and reversed sequences. The original [shared Drive folder · local archive](../../evidence/LOCAL.md) contains multiple data releases. This experiment uses [the NExT-QA v3 ablations · local archive](../../evidence/LOCAL.md). The [PoV analysis · local archive](../../evidence/LOCAL.md) motivated separate abstention scoring. The [REVEAL paper](https://arxiv.org/pdf/2602.11244v2#page=24) motivated study of cross-frame integration. We did not pool the earlier synthetic experiments, Video-MME, or other NExT-QA releases into these scores.

The harness changes the evidence supplied at inference time. It does not train weights. It is intended for videos in which moving black strips hide portions of a view. It can also locate two known image references on the recovered timeline.

## Use on a new video

With Python 3.10 or newer install the packages in requirements.txt. Run the following from this directory. The default run is local and needs no model keys.

    python -m pip install -r requirements.txt
    python tests.py
    python harness.py clip.mp4 --out demo

The output includes raw, local and maxima directories, plus timeline.json with source frame indices, seconds, strip orientation and observed support. The default uses eight views and a radius of at most 12 decoded frames. Adjust --views and --radius to change cost and temporal resolution. Choose a fresh output directory each time.

For a known pair of scenes, supply two reference images. The matcher compares each with every restored view and returns one-based positions, source-video times and the earlier reference in matches.json. A question mark means both chose the same anchor. Matching assumes both scenes are present, visually distinct, similarly framed and adequately sampled. It has no calibrated rejection threshold for absent scenes. Inspect both matches before trusting the comparison.

    python harness.py clip.mp4 --out matched --reference-a first.jpg --reference-b second.jpg

For a language question, select a provider. This uploads the selected views and question and consumes credits. In reference mode the optional API sees only the measured positions. The local matcher can compare them without any API call. Set OPENAI_API_KEY, ANTHROPIC_API_KEY or GEMINI_API_KEY outside the code. The short names are gpt, claude and gemini.

    python harness.py clip.mp4 --out qa --api gpt --arm compare --question "What did the cyclist do after falling?"

Use --arm local to make only one call. The interactive CLI uses a free-form question. The experiment uses the exact multiple-choice prompts in trial.py. After a fresh run, check replies.jsonl. The API adapters use the same hosted checkpoints as the study.

## Data integrity and split

- We verified all three local inputs against SHA-256 values returned by Drive, recorded in sources.json. No change was made to Drive. The raw video archive is not redistributed. Keep the report, logs and sampled inputs private.
- The 8.28 GB archive contains 652 MP4 files, 94 distinct filenames, 93 represented in all seven settings and one extra file. Both supplied question files have 200 rows. Of these, 117 match complete sources. Each row retains its file group and question ID. The sample loader in the supplied readme reverses the two example paths and uses filename keys that would overwrite multiple questions. Our loader uses the filenames and question-type fields and preserves the candidate list in catalog.jsonl.
- Within each group we sort by SHA-256 of the fixed string integration-v1, filename and question ID separated by vertical bars. We process temporal then spatial and retain the first 25 distinct, unused video filenames per group. One question per source prevents duplicates across the 50. No correctness outcome enters selection. This is a reproducible subset of the supplied sources. It cannot estimate full-benchmark accuracy without additional sampling.
- The 25 temporal items have type TN (11) or CH (14). The 25 spatial-file items have type CW (22) or DO (3). We call the files temporal and spatial for provenance. The question texts include causality, description and actions. The narrower TN subset is the closest test of explicit event order.
- The zero-based source labels are mapped to A–E. F is offered as an abstention and is never the labeled correct option. The archived Gemini 2.5 Pro native-video correctness flag is retained only in labels.jsonl. Model inputs use tasks.jsonl, with an ID, question and six options only. IDs, filenames, labels, historical predictions, timestamps and variant names are not part of the visual QA prompt.

## Reconstruction

For each anchor placed at a bin midpoint, decode the surrounding frame window. The radius is bounded by 12 frames, approximately 0.24 seconds and half of the spacing between anchors. Grayscale values above 16 count as evidence. We identify the strip axis with the greater median variation in projected support across the window. A column or row is treated as visible when more than 3.5% of its pixels pass the threshold. The closest supporting frame supplies that entire strip. Earlier frames win ties. If no frame qualifies, the center strip is retained. Dense or nearly flat views can pass through unchanged. All arms use the same JPEG encoding at quality 95 with 4:4:4 chroma sampling.

The support metric describes observed strips. It is not a measure of the original pixels recovered. Compression, real black objects, low light, camera motion, cuts and fast movement can all cause visible errors. A reconstructed view can combine instants. The method is offline and uses frames on both sides of each anchor. It is unsuitable for causal streaming without a one-sided modification.

## Evaluation

Read experiments.csv for the complete condition map. Independent requests use the same input text within the paired visual comparison. Local preprocessing reads more decoded frames than the raw condition. The number of images sent to the model remains matched. The short-window maximum baseline uses precisely the local method's windows. The reverse QA condition is a diagnostic against the unchanged original key and has no independently relabeled answers.

A separate two-stage test on GPT and Claude asks a model to locate the relevant time with eight views, the question and no options. A fresh final request gets the original eight plus eight local views around the selected index from a 32-anchor timeline. An “after” question shifts this range later. The comparison adds eight evenly distributed views from that timeline. The final requests have the same image count but only the focused strategy pays for the locator. An invalid localization falls back to the uniform schedule.

A follow-up Gemini arm constrains output to one of A–F via the API. It uses the same inputs and options but changes the generation distribution. It was added after seeing malformed answers. We retain the original comparison. The parser accepts a standalone option line, including Markdown wrappers, or a leading option followed by a delimiter and text. A separate strict score counts only whole-response letters after trimming and case normalization. Wrong options, F, unparsed replies and token caps are recorded separately. Capped replies are still parsed. Check outcomes in runs/ for any ambiguities.

The reference-order test uses two interior anchor indices derived from a fixed per-ID seed, one in each half, randomly assigned to A and B. Reference views are restored from the 8× variant. The test sequence comes from the 256-strip variant. GPT gets the references first, then eight frames in presentation order. There are 50 normal and 50 reversed cases, with opposite answers for each pair. A deterministic matcher downsizes each image to 32 × 24, normalizes each channel spatially, and matches each reference independently by mean absolute distance. Only pixels enter the matcher. The subsequent GPT comparison receives measured positions and a smaller-number rule, without images or source indices. The standalone deterministic answer, measured positions and model answers are all saved. This task deliberately uses time-aligned reference images, which makes it easier than unrestricted language grounding. Do not generalize the perfect result to arbitrary events.

Paired intervals resample the 50 sources with replacement 3,000 times using a fixed seed. Rows for smaller subsets use their own denominators. Exact two-sided McNemar tests in paired.csv are unadjusted and exploratory. Each condition is sampled once. Variants share questions. Counting all 350 clips as independent examples would understate uncertainty.

## Reproduce the study

For audits without video decoding, run python score.py in the unzipped study. To fully verify inputs and rebuild, put the three original files in a directory called source, or substitute your own path. Keep cache separate from the deliverables. Video decoding and JPEG versions can affect exact bytes. The original local environment used Python 3.10, NumPy 2.0.1 and OpenCV 4.13.0.92.

    python prepare.py source cache
    python timeline.py source cache
    python evidence.py cache
    python score.py cache
    python ordering.py cache
    python report.py cache

Only run the following commands for new paid calls. Work on a clean copy with the prior runs, focus, order, positions and schema log directories set aside. Existing logs resume by condition and ID. Never mix changed prompts or changed source clips with an existing run. The static report commentary describes this archived study. Revisit it before reporting any new scores.

    python api.py gpt cache
    python api.py claude cache
    python api.py gemini cache
    python api.py gpt cache --focus
    python api.py claude cache --focus
    python api.py gemini cache --schema
    python api.py gpt cache --order
    python api.py gpt cache --order --positions

Use Colab.ipynb with the separate Open-inputs.zip for the open models. Recreate the input bundle with python bundle.py cache Open-inputs.zip. In Colab, run the three small checkpoints on a T4 and Muse separately on an L4. Each checkpoint gets the 50 primary questions in three visual conditions. The notebook is a reproduction aid. The archived logs came from the same inference modules executed via the Colab CLI. They contain the precise checkpoint revisions, device, package versions, generation settings, input hashes, prompts and outputs. Place new response files in runs/ in a clean study copy for scoring.

## Model settings and artifacts

The seven-model study includes 2,250 scored multiple-choice outputs, 100 locator responses, 200 reference-order model outputs and 100 text comparisons. The 200 deterministic order evaluations are recorded separately from these 2,650 model generations. Hosted usage was estimated at $7.25. Colab's compute balance changed from 298.08 to 297.03 units. Both GPU assignments were released.

GPT-5.4 mini uses high-detail image inputs and reasoning effort none. Claude Sonnet 4.6 uses temperature zero. Gemini 3.5 Flash-Lite uses minimal thinking and provider default sampling. The hosted limit is 128 generated tokens. The open checkpoints use greedy generation with 16 output tokens. Qwen2.5-VL 3B, Qwen3-VL 2B and SmolVLM2 2.2B use FP16 on T4. SmolVLM2 uses no image splitting and a 384-pixel longest edge. Muse Glimmer 1.5 30B uses NF4 double quantization on L4, BF16 image projection and compute, a 256-token image ceiling and direct answer template. Processor differences, output limits and quantization affect comparisons. No model executed arbitrary code.

- **predictions.csv**, **failures.csv** and **summary.csv** cover the QA arms. Look up the source question and label by ID in tasks.jsonl and labels.jsonl. The main parsed answer and original text can differ. See the matching JSONL log under runs, focus or schema.
- **paired.csv** reports gains, losses, confidence intervals and paired tests. **locations.csv** holds selected anchors. **order/** includes the reference test scores and GPT image replies. **positions/** holds the text-only comparison logs.
- **cases.csv** orders the 50 questions by the number of models that answered correctly after local restoration. **reversal.csv** shows which individual choices changed, including cases where the aggregate score remained the same.
- **traces.jsonl** contains source and image hashes and per-anchor contributing frame numbers. **anchors.csv** and **visibility.csv** summarize temporal offsets and support. The dense timeline is an intermediate input, not an eighth mask setting.
- **usage.csv** and **order/usage.csv** contain estimates for logged successful requests. Rates in USD per million ordinary input, cached input and output tokens are 0.75 / 0.075 / 4.50 for [OpenAI](https://developers.openai.com/api/docs/models/gpt-5.4-mini), 3 / 0.30 / 15 for [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) and 0.30 / 0.03 / 2.50 for [Gemini](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite). These are estimates, not invoices. Colab compute is separate.
