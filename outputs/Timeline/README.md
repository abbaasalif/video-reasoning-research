# Separating event extraction from temporal queries

[Study · local archive](../../evidence/LOCAL.md) · [Results](Findings.md) · [Checkpoints](coverage.csv) · [Per-question answers](decisions.csv)

This private archive includes images of people and children. Keep it local or in an approved private environment. All path examples assume this directory as the working directory. The model requests contain no answer keys. Only the prompt and referenced images are sent to the model. IDs, metadata and scores remain outside the conversation.

## Paired design

Each of 32 schedules has 20 frames, ten disk crossings of a moving vertical line and three flashes. Twelve are the clean clips from Order/Challenge. Twenty were newly generated with a fixed seed. Every schedule also runs backward. The reverse of a schedule is a dependent observation. There are four separate questions per presentation, or 256 decisions per condition per checkpoint. Option permutations vary across questions and stay fixed across conditions. All controlled questions are answerable. Chance under uniform guessing is 25%. This experiment isolates operation execution given complete evidence. It does not evaluate abstention.

* **Frames** show all 20 numbered images in one 5 by 4 grid. There are no masks and no missing frames. The model must locate disk center contacts and the three flashes.
* **Ordered** presents only the 13 time-stamped event records. A crossing and a flash may share a timestamp. The model gets no images, code tools, selected interval, occurrence counts by color or marked target.
* **Shuffled** permutes the same rows. The original timestamps, question, option mapping and target are unchanged. The introduction states the ordering. Sorting or otherwise comparing timestamps is required. A shuffled success can also reflect a different strategy or stochasticity.
* **Lookup** was added as a positive control during the run. It replaces the temporal question with the target timestamp on the ordered log, preserving the answer and choices. This intentionally makes it easier. Its purpose is to check basic row retrieval and option mapping.

Before and after count crossings outward from the middle flash, at ordinals one through four. There are 16 instances per direction and ordinal. Between asks for the first or second crossing strictly inside one adjacent pair of flashes. Repeated event asks for the next crossing after the second or third occurrence of a named color. There are 46 second and 18 third occurrences. Each answer is a color. Multiple crossings can have that color, so a correct choice does not prove selection of the exact frame. Some questions in the same clip can have the same answer. Each request is a separate conversation.

## Verification

The lossless FFV1 clips were decoded with OpenCV. An HSV detector reconstructed disk centers from bounding boxes, the vertical line from neutral pixels and flashes from the area of bright white pixels. It had no access to the planned crossing schedule. The recovered rows were required to match every renderer event and flash exactly. The original 24 clips were also matched to prior pixel hashes. A second check uses median color locations on the actual compressed image sheets. The two timeline arms never receive images.

Each target was computed by an ordinal Python query and by a separate SQLite query. A third program, executor.py, interprets the literal text sent to the model without access to labels or generator metadata. It reproduces all 768 controlled text answers including color and exact time. This is a closed-grammar reference program. It demonstrates that the information suffices for these templates. It is not an additional language model.

## Real-video pilot

The 32 existing authored question pairs came from earlier masked and reconstructed NExT-QA and Video-MME clips. Each of two separate Sonnet checkpoints saw one description per call on a 32-sample sheet with no option list, temporal question, other descriptions, target or previous prediction. The fields named earlier, pivot and later are local bookkeeping. Their names never entered the prompts. Both passes marked earliest and latest support and quality. Each event required overlapping annotations, at least one clear rating, no absent rating and strictly ordered nonoverlapping unions across events. Candidate view numbers are midpoints of the intersecting ranges, rounded down. Six clips passed. A further visual inspection removed N002 because the hands at its selected pivot were below the mouth. See screen.jsonl and checks/ for all inclusions and exclusions.

The five retained clips are M014, M015, M029, N007 and N011. The same board is used for fresh visual inference. The timeline contains three checked snapshots, including the two correct option descriptions for opposite questions. We verified their order against the stored answer keys. The three descriptions make two distractors easy to dismiss. These are model-assisted checks by related models plus visual review by the assistant. They are neither independent human labels nor continuous interval ground truth. Interpret the ten items as selected examples only. They are excluded from controlled accuracy and uncertainty calculations. The pilot cannot estimate a causal fraction of original benchmark failures.

## Follow-up on display order

After seeing a concentration of fourth-before errors, we froze a new test with 64 new schedules and no reverse copies. Each was checked against its lossless pixels, the SQL reference and the prompt-only executor. Only text enters this test. Before and after both ask for the fourth crossing from the middle flash. For each of the 128 questions, change the display from earliest first to latest first while preserving all timestamps, choices and targets. The two prompts also specify the displayed row order. The two answers for a schedule may coincide. The direction-matched policy displays latest first for before and earliest first for after. The opposite policy does the reverse. Neither policy sees ground truth. Compare these policies separately from using chronological order for every question. This exploratory test changes both how rows are arranged and their ordering instruction. It cannot reveal internal model steps.

## Scoring and uncertainty

The first response is retained for all main conditions. The parser accepts a terminal option, a terminal explicit answer, or a final line with a letter and color. The letter controls scoring. An invalid or missing option in a completed response is an error. API quota failures are omitted from score denominators and listed in coverage.csv. Lookup and order follow-ups were separate runs. Raw responses, stop reasons, decoding settings and token usage are retained. Output length and instructions vary by backend. Hosted calls use the original study adapters, with 768 tokens for Sonnet 4.6 and 2,048 at low effort for Sonnet 5.6. The 38 Sonnet 4.6 responses that hit the ceiling were rerun once at 4,096 tokens, irrespective of correctness. The order follow-up allows 4,096 tokens for both Claude checkpoints. The later GPT and Gemini runs used the same frozen tasks. See the provider settings below.

Open checkpoints use the revisions in open_vl.py and prepare_gguf.py. Decoding is greedy with a 16-token cap in the initial run. Qwen4 uses llama.cpp with Q4_K_M weights and reasoning disabled. Muse uses NF4 on L4. The other models use FP16 or BF16. To separate formatting failures from incorrect selections we also rerun every open item with decoding restricted to one valid answer letter. Qwen4 uses a grammar and the Transformers models restrict the next token. This removes output-format failures but can also prevent useful intermediate work. These policies have separate tables. The open display-order follow-up uses restricted decoding.

In effects.csv, fixed means wrong to right and lost means right to wrong. Paired changes use 10,000 bootstrap resamples of whole base schedules, keeping all questions, time reversals and checkpoints together. The checkpoints are treated as fixed. Intervals describe schedule variation on this generator. They do not account for training overlap, sampling noise in the providers, multiple exploratory comparisons or variation over model families. An all-correct bootstrap interval degenerates and does not prove perfection on unseen data. The selected pilot is too small for inference. direction_pairs.csv requires both before and after correct, limited to cases where the two true colors differ. The order_* tables refer to the separate 64-schedule study.

## Reproduce offline

Use Python 3.10 or later, NumPy, OpenCV with FFV1 support and requests. The archive includes the video inputs. Run each line from this folder. The scoring scripts read existing responses without making network calls.

~~~sh
python freeze.py
python lookup.py
python direction.py
python audit.py
python executor.py
python score.py
python main_results.py
python terminal.py
python order_effect.py
python diagnose.py
python budget.py score
python tables.py
python viewer.py
node viewer_test.js
python validate.py
~~~

The optional browser-free viewer smoke test needs Node.js. The study viewer is local HTML and uses relative cache paths. The labels, per-clip timelines and actual prompts are JSON Lines. Answers and effects are CSV. Initial runs are in runs/ and control/. expanded/ contains the longer retries. fixed/ contains the constrained pass. direction/ contains the new order experiment. checks/ contains blind annotation calls. Relative input paths outside this folder are used only when an original source file is missing.

## New inference

These steps incur API or GPU charges. Use a fresh copy with empty prediction folders for a full rerun. Existing IDs are skipped. For an API checkpoint use the tag in coverage.csv and its corresponding environment variable OPENAI_API_KEY, GEMINI_API_KEY or ANTHROPIC_API_KEY. For example, python hosted.py claude 0 runs the main questions, python lookup.py claude runs the control, python expand.py claude retries cutoffs and python direction.py claude runs the follow-up. The script verify_views.py is only needed to repeat the model annotation step.

For Colab, python pack_input.py builds the label-free main input archive. Run python constrain.py after lookup.py and direction.py to build the second input. In a fresh private supported GPU runtime upload the files to /content/timeline-input.zip and /content/timeline-control.zip. Run boot.py and then boot_control.py in that order on the same runtime. The latter uses the cached weights and cache directory from the former. Save /content/sync.zip and /content/ctrl.zip. The first includes the main runs. Use import_control.py with the path to the second archive to split the control runs, then repeat the offline scoring commands. Keep credentials and answer files out of the GPU uploads.


## Additional checks

The response-budget test in budget.py was designed after seeing the Qwen cutoffs. It selects one chronological query per base schedule with eight questions per operation. The ordinal and query type are balanced for the before and after subset. Reproduce its inputs with python budget.py. Upload the resulting archive as /content/timeline-budget.zip and run boot_budget.py on the same runtime after the other passes. The two model files in the runs directory inside budget.zip go in the local budget directory. This test keeps the question, prompt and model settings unchanged except for the increased response budget. For completed responses only, the secondary parser strips a trailing checkmark and tries an explicit first-line answer if the terminal parser failed. It never inspects the true letter. See budget_answers.csv.

The first response archive contains the original adapter outputs. The display-order and longer-budget tests are separate follow-ups. usage.csv lists main, annotation, lookup, expanded and restricted requests. order_usage.csv covers the additional direction test. The longer-budget outputs include per-call token counts. Colab reported 269.60 units before allocation and 265.96 after the L4 was released. The observed balance change was 3.64 units. No runtime was left assigned.

## GPT and Gemini completion

We resumed only the missing checkpoints using the frozen request and media files. OpenAI used the Responses API with high image detail. GPT-5.4 mini used no reasoning effort with a 128-token cap and GPT-6.3 Astra used low effort with 1,024. Gemini 3.5 Flash-Lite used minimal thinking with 128 output tokens. Gemini 4 Neon used low thinking with 3,072. A single longer retry was allowed for token-limited main or lookup responses, regardless of correctness. The original and expanded tables are separate. The order follow-up uses 2,048 output tokens for GPT and 4,096 for Gemini. No answer constraints or model tools were added to the hosted prompts. Gemini output usage includes reported thinking tokens. The events directory retains earlier quota failures and any subsequent transient errors.

Each hosted checkpoint has 798 frame and timeline trials, 256 matched lookup controls and 256 display-order follow-ups. The 798 trials consist of three presentations of each of 256 controlled and ten pilot questions. The full study has 1,310 distinct trials per checkpoint. The additional annotation calls, cutoff retries, budget check and constrained reruns are counted separately. The same clips and labels were reused. No extra GPU session was needed.

The main_* CSVs combine expanded hosted scores with constrained open scores. Interpret between-checkpoint comparisons cautiously because generation limits and reasoning settings differ. The same parsing and scoring rules are used across all providers. The primary parser is unchanged. As a sensitivity check on all checkpoints, terminal.py additionally recognizes explicit terminal phrases such as “the correct option is D”. The files terminal_changes.csv and terminal_sensitivity.csv show whether this affects reported scores. The main_residuals table gives overlapping failure counts for valid paired outputs. A valid wrong answer and a missed parse are counted separately there. Complete run and retry counts are in completion.csv. For a new hosted checkpoint, the existing scripts hosted.py, lookup.py, expand.py and direction.py accept the corresponding tag. The exact successful model IDs appear in usage.csv.
