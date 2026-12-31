# Event memory for masked videos

Open Study.html in a browser. All 124 boards, 251 questions, retrieved locations and parsed answers work offline. Keep the page and input ZIP private. They include sampled images of people and children. The top-level report counts correct answers, with invalid responses and abstentions in the denominator. It measures an inference pipeline with fixed tools and fixed weights. It does not measure a model’s ability to invent OpenCV programs.

## Using the harness on a new video

Use a fresh output path. The default is local and needs no key. With Python 3.10 or later run the following commands from this directory.

    python -m pip install -r requirements.txt
    python tests.py
    python harness.py clip.mp4 --out demo

The local path writes a numbered 4 × 4 storyboard and reconstruction trace. Supply a decodable file with 16 or more frames and valid timing. For ordinary full frames the recovery routine can pass through the center frame. It is designed for moving black strip masks. Dark regions, fast motion, severe masking and missing frames can cause errors.

With OPENAI_API_KEY in the environment, --write sends the board to GPT-5.4 mini and saves a 16-row memory. An optional pivot phrase triggers text retrieval. The two optional choices name visual events. The Python comparator returns a letter only if both matches bracket the pivot. Otherwise its result is null. Use --api gpt, claude or gemini with a question to request an additional answer. This sends the board, question and any notes to that provider and incurs usage charges.

    python harness.py clip.mp4 --out events --write --pivot "the rider crosses the line" --direction before --choices "a red flag is raised" "the rider stops beside a tree"
    python harness.py clip.mp4 --out answers --write --pivot "the rider crosses the line" --direction after --api claude --question "What does the rider do after crossing the line?"

The inference CLI uses a free-form question. Use memory.py for the exact study prompts. After observing an error on N057-8, the CLI gained a narrow guard for explicit “start of the video” and “end of the clip” phrases. It uses virtual boundaries 0 and 17. Unit tests cover both. The stored experiments use the original matching procedure. No accuracy gain is attributed to this change.

## Scope and sources

[Stress Tests Reveal Fragile Grounding in Video-Language Models, page 24](https://arxiv.org/pdf/2602.11244#page=24) motivated the cross-frame question. Its Sequential Mosaic Test splits a static image into four quadrants shown in succession. All evidence is recoverable by construction. Here scenes move, and a short action may disappear between samples. Direct viewing and memory both consume the same restored montage. This isolates the effect of the extra notes at fixed visual input. It cannot establish whether a model can internally reconstruct the original mosaic. The [shared Drive folder · local archive](../../evidence/LOCAL.md) contains the clips. See sources.json for direct file links and SHA-256 hashes. We evaluated the available matched subset and kept the previous synthetic and NExT-QA pilot results separate. Some clips overlap earlier work.

* NExT-QA uses the two supplied question lists and 256-strip version in the ablation archive. Exact filename matches gave 117 questions on 90 distinct videos. The remaining questions lacked that matched version.
* Video-MME uses the 128-strip, 24-repeat, vertical, forward archive. Matching by video ID recovered 102 questions across 34 videos. Only the supplied questions, choices, labels and metadata are used from the native prediction file. The old predictions never enter the harness.
* The 40 original event questions contain the words before or after. M012-022-1 asks for a waiting interval, so it stays in overall scores only. There are 36 after and 4 before questions. The two datasets contribute 36 and 4 event questions respectively. This grouping includes some causal and explanatory questions. N-TN isolates the 31 NExT-QA TN items. M-temporal combines the supplied Temporal Reasoning and Temporal Perception categories.
* Paired probes were authored from the restored views for scenes with visible transitions. They are illustrative, with one set of annotations and no independent adjudication. The three numbers in probes.tsv are example views, not unique timestamps. The question builder reads the phrases and permutes the two choices with a fixed seed. It never supplies those numbers, labels or order metadata to a model. Each direction has eight A and eight B targets. All prompts have the same visual order, so visual priors remain possible.
* No subtitles file, audio stream or full video was sent to a model. Times come from the encoded clips. OpenCV uses up to 12 frames on either side, capped near 0.24 seconds and limited to avoid overlapping windows. trace.jsonl records the exact source frame sets. An adjacent sample can contain a change that did not occur exactly at the anchor time.

## Conditions

The writer receives the board without questions, choices or targets. It can see neighboring views when describing a frame. It may infer events incorrectly and repeat temporal clues in text. Reversing its observations breaks their alignment with the image and preserves those clues. This is a stress test of dependence on the notes.

| Experiment | Per model | Inputs and scoring |
|---|---:|---|
| Direct and ordered memory | 502 | 219 original questions and 32 probe questions, each once with the board and once with board plus all notes |
| Focus and reversed memory | 144 | 40 original event questions and 32 probe questions under both controls |
| Forced direct and focused | 80 | Remove the extra abstention option on all 40 event questions and require a best guess |
| Pointer only | 24 | Add just the matched location and time window to forced direct. The other 16 reuse forced direct |
| Numeric comparison | 0 calls | For the 32 probes, execute before or after on the three estimated positions. Fall back to the memory response on ties, missing matches or failure to bracket the pivot |
| Claude length sensitivity | 288 extra total | Replay 72 temporal questions in four conditions with a maximum of 512 output tokens |

Focus locates the phrase after the first direction keyword. A shared GPT matcher sees one phrase and a randomized caption list with opaque IDs. For probes the reference and two alternatives are matched independently. It never sees the search direction as a separate instruction. It can still infer time from the phrase or captions. Lookup failures are kept. The comparison method was designed for the two-candidate probes. Many original questions offer reactions, causes or abstract options that would not bracket a visual anchor.

The forced comparisons and Claude length check are follow-ups motivated by observed failures. Treat them as exploratory. The experiment uses one run per model and condition, no weight updates, no tuned thresholds and no held-out replication. Accuracy alone cannot isolate temporal reasoning from recognition, answer priors or a tendency to guess. Conditions share a writer and cannot show that a standalone open model learned a new skill.

## Reproduce the stored measurements

Run from a copy of this directory. Keep the original archives and logs intact. The commands below rescore existing outputs without contacting the providers. Place Event-inputs.zip next to the EventMemory directory or supply its path to report.py.

    python tests.py
    python score.py
    python forced_score.py
    python sensitivity.py
    python failures.py
    python report.py ../Event-inputs.zip

The parser accepts a standalone option letter, including basic formatting, or a leading letter with punctuation. Unparsed or out-of-range text is invalid. Each item has one correct target. The fixed parser can miss answers in long explanations. See the raw logs. changes.csv uses a paired percentile bootstrap with 5,000 draws of whole source videos. The combined row pools equal-sized model runs and keeps the same video together across questions and models. Intervals do not measure generation variance and are descriptive, especially on 4 or 16 clips.

The files scores.csv, decisions.csv, cases.csv, pairs.csv and changes.csv cover the main experiment and numeric comparison. forced/ holds the follow-up, including a reused flag. sensitivity.csv and extended/ cover Claude. failure_modes.csv identifies previously correct items lost through abstention, mistakes or invalid replies. event_errors.csv lists every miss on the original temporal subset. Source items and answer keys are in tasks.jsonl and labels.jsonl. Search by id, model and arm. runs/ contains the unmodified main response fields including prompts and image hashes. writer/ contains all caption and lookup responses. memory.jsonl and retrieval.jsonl contain the compiled notes and search results. The source manifests include the exact provider request text but no API keys.

## Rerun inference

Use a clean copy without the previously completed response directories for any stage you intend to rerun. The runners skip completed identifiers. Never mix a new timeline with old response logs. The cached study prompts can be replayed directly using the boards from the separate input ZIP. Extract that ZIP into a fresh folder and point the local API runners at its cache subdirectory. To rebuild the boards from scratch, place the five original files listed in sources.json together and run the first command. The optional second and third commands regenerate the GPT timeline and lookups using paid calls. To reuse the archived writer outputs, run python memory.py without locate.

    python prepare.py path/to/sources cache
    python writer.py cache
    python memory.py locate
    python force.py
    python bundle.py cache Event-inputs.zip

Set the provider keys outside the code as OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY. The following commands send sampled images and prompts to the chosen provider. Replace gpt with claude or gemini for the other providers.

    python api.py gpt cache
    python force.py gpt cache
    python api.py claude cache --extended

Use Colab.ipynb with Event-inputs.zip for the four open checkpoints. The ZIP excludes labels and answer logs. It contains frozen GPT-generated notes, so the replay needs no hosted API keys. Run on a T4 for the two Qwens and SmolVLM2, and separately on an L4 for Muse. Checkpoint revisions are pinned in open_vl.py. Download the predictions and release the runtime. In a fresh study copy use python split.py path/to/downloaded/runs to verify and separate the 750 responses per checkpoint. Then rescore. The archived runs used the Colab CLI and the same runner. Qwen2.5 ran its 104 follow-up prompts in a second batch. Exact outputs may vary with batch layout and hardware.

GPT uses high-detail input and reasoning effort none, Claude uses temperature zero, and Gemini uses minimal thinking and enum output. The main hosted limit is 128 tokens. Open models use greedy decoding up to 8 tokens. SmolVLM2 has image splitting disabled and a 384-pixel longest edge. Muse uses a 256-image-token ceiling and a direct-answer template, NF4 double quantization and BF16 image projection. The other checkpoints use FP16. These differences limit model ranking.

## Resource use

The 5,750 logged responses comprise 7 × 750 main and follow-up answers, 124 caption records, 88 search responses and 288 longer Claude responses. Hosted usage is estimated at USD 4.87 across these stages. See usage.csv, forced/usage.csv and extended/usage.csv. Calculations reuse the prior study’s rates per million ordinary input, cached input and output tokens. GPT uses USD 0.75 / 0.075 / 4.50, Claude 3 / 0.30 / 15 and Gemini 0.30 / 0.03 / 2.50. These assumptions are for comparison with prior runs. Actual invoices and Colab compute are separate.


Both Colab runtimes were released. The account balance moved from the previous recorded 297.03 units to 295.78, a change of 1.25 units. The final usage check showed zero active assignments.
