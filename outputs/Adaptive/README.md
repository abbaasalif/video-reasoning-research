# Adaptive event retrieval for before and after questions

Open **Study.html** locally. It includes all 40 original questions, every answer sheet, initial and refined locations, and model decisions. The explorer works offline. The study and input ZIP contain sampled imagery of people, including children. Keep them private. The previous EventMemory results are untouched.

## Main result

The fresh direct baseline scored 122/280 (43.6%). Doubling uniform coverage scored 128/280 (45.7%). The adaptive close-up scored 125/280 (44.6%). Its difference relative to uniform was −1.07 percentage points, with a 95% clip-bootstrap interval from −6.56 to +5.02. The data do not demonstrate a consistent advantage for selecting a window. The verifier improved on the provisional zoom by six answers, with two of the six net additional hits occurring on identical inputs. Adding a short text note reduced accuracy to 89/280 (31.8%).

In an exploratory replay, uniform first with adaptive retry scored 140/280 (50.0%). Of 86 retries, 12 were correct, 9 were wrong and 65 still abstained. Correct answers increased for after (111 to 132 of 252 model-question decisions) and decreased for before (11 to 8 of 28) relative to the fresh 16-view baseline. Both directions are measured on a small reused sample, especially before, with just four original questions.

The strongest evidence against attributing the retry benefit solely to adaptive retrieval comes from the matched 16-view starting condition. Both 32-view retry strategies produced 137/280. For a one-pass system I would use uniform coverage. When abstentions can be revisited, evaluate the fallback on unseen clips with a matched second uniform pass and an explicit cost for wrong answers. Preserve actor identity in the search query and require usable evidence on the requested side before trusting a local window.

The 2,318 new responses include 2,240 answers and 78 locator calls. Successful hosted responses cost an estimated USD 1.98. The Colab balance moved from 295.78 to 294.64 units across the study, a difference of 1.14 units. The T4 and L4 were released and the final usage check showed zero active assignments.

## Question and comparison

Can locating a reference event and showing the relevant part of the clip improve answers about what happened before or after it? Each of seven models received the same 40 original multiple-choice items, once per condition. The primary comparisons are adaptive versus fresh 16-view direct and adaptive versus 32-view uniform. The second comparison holds the number, layout and dimensions of the images sent to the answer model fixed. It still incurs extra computation for search. No controlled probes or synthetic questions enter these scores. The same clips were examined during earlier development, so this is an exploratory matched comparison.

The [shared data · local archive](../../evidence/LOCAL.md) contain strip-masked videos. These are the previously matched 36 NExT-QA questions on 32 clips and four Video-MME questions on four clips. Among the 40 questions, 36 ask about later events and four ask about earlier events. The original items include causal questions. The TN subset contains 31 NExT-QA next-event questions. A Video-MME question asking about a duration was excluded when the original event subset was defined. Neither dataset is a complete benchmark here.

## Run on another clip

Use Python 3.10 or newer with the packages in requirements.txt. Supply a fresh output directory and at least 128 decodable frames. The default path is local. It writes two uniform contact sheets, views.jsonl, timing and strip provenance in trace.jsonl, and a 128-view frame array. Times refer to the encoded clip.

    python -m pip install -r requirements.txt
    python harness.py clip.mp4 --out local_demo

To locate an event, set OPENAI_API_KEY outside the code. The following command sends reference text and sampled images to GPT-5.4 mini for paid search and verification. It writes the selected views, locations and notes to the new directory. It does not need the rest of the research package or any dataset answer keys.

    python harness.py clip.mp4 --out zoom --retrieve --reference "the rider passes the red flag" --direction after

Use --api gpt, claude or gemini with --question to send the selected views and a question to the named API. The respective keys are OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY. Add --guide to include the verifier’s short note. Without choices, this mode returns a free-form answer.

    python harness.py clip.mp4 --out qa --retrieve --reference "the rider passes the red flag" --direction after --api claude --question "What does the rider do after passing the red flag?"

For the exploratory retry policy, add --wide-first followed by four or five choices. The runner appends an abstention option. It tries a uniform answer first. Only an explicit abstention triggers a paid search and a second answer using adaptive views. An invalid reply remains invalid. The response log and decision.jsonl preserve the selected answer.

    python harness.py clip.mp4 --out retry --retrieve --reference "the rider passes the red flag" --direction after --api gpt --question "What does the rider do after passing the red flag?" --wide-first "stops" "turns left" "crosses a bridge" "gets off the bicycle"

## What changes in each condition

| Name | Views available to the answer model | Treatment |
|---|---|---|
| direct | 16 | Archived single JPEG and identical previous prompt, newly answered |
| uniform | 32 | Two 4 × 4 JPEG sheets spanning the full clip |
| proposal | 32 | Narrow window around a first-pass estimate |
| adaptive | 32 | Refined location and a wider window on partial matches |
| guide | 32 | Adaptive images plus a position hint and one adjacent observation |
| forced_uniform | 32 | Uniform images, abstention removed, best guess requested |
| forced_adaptive | 32 | Adaptive images under the same forced instruction |
| forced_guide | 32 | Guided inputs under the forced instruction |

The answer model sees neither the search logs nor absolute times in the image-only conditions. The two-sheet prompts are identical across uniform, proposal and adaptive. The 16-view control has a different layout, image count and instruction about reading order. The prior direct, memory and focus logs were copied for historical context only. The 840 earlier answers are excluded from new call counts.

1. OpenCV recovers each of 128 evenly spaced centers using the nearest visible strip within at most 12 decoded frames or approximately 0.24 seconds, whichever is smaller. Some nearby samples can share pixels. The recovered view is fitted to 320 × 180. The answer tiles fit in 224 × 126 plus an 18-pixel number strip. Residual black lines, low resolution and sampling can conceal actions. No audio track is used.
2. The first GPT call sees 64 views, one every other dense center, and the phrase following the first direction keyword. It proposes a candidate even if uncertain. This deliberately withholds the options and target. Extracting the phrase can also drop the actor or retain ambiguous pronouns.
3. A second GPT call receives 16 larger views around that estimate, without the first call’s conclusion, scores or reasoning. It returns a location, a visual observation, neighboring observations and a visibility rating. It uses the same model, so their errors may correlate. The second pass can reject the match but cannot rediscover a distant event outside its window. Explicit clip boundaries use a deterministic rule with no model call.
4. A visible match uses 32 consecutive dense samples. A partial match takes every second sample in a 64-center window. A rejected match would revert to uniform. The current run has 26 visible, 13 partial and one boundary item. The desired reference tile is 9 for after and 24 for before. Window placement shifts at the clip edges. Partial matches can lie between two sampled views. Internal offsets are zero-based. Displayed sheet numbers are one-based.
5. The adaptive policy was fixed before answer runs. The additional retry modes were built after observing the first hosted comparisons. They replay saved choices using routing.py. The retry uses the same answering model. It adds a second call only on the explicit cannot-answer letter. Such a retry cannot lose an already-correct answer under exact-match scoring. Wrong answers replacing abstentions remain important. No second independent uniform draw was made after a uniform abstention. The direct-first retry variants compare the same first response and the same retry count.

## Grounding audit and scoring

The assistant separately inspected five thumbnails for each refined location at offsets −4, −1, 0, +1 and +4 in the dense bank, clamped at the ends. The inspection used the reference and images, without the new answer predictions. Supported means evidence of the central event was recognizable within that neighborhood. Unclear includes ambiguous actors, actions or timing. This visual check has no independent human annotations and cannot validate exact timestamps. See inspection.tsv for observations. It never changes an answer or chooses a window.

Models must choose one letter. The parser accepts a standalone letter with basic formatting or a leading letter and punctuation. Invalid or out-of-alphabet replies and explicit abstentions are misses. Forced choice uses only the substantive alternatives. Score differences pair the same model and item. The combined row is micro-accuracy across 280 responses per condition. Each model contributes 40. Paired percentile intervals resample all questions and models for a source clip together, with replacement, 5,000 times using seed 932. The sample covers 36 unique clips. Four before items cannot establish a reliable direction-specific effect. No multiplicity correction, repeated-seed experiment or held-out test was performed. Shared retrieval makes the seven models dependent.

## Replay and audit

Use a clean copy of the study. These commands make no API calls. The input ZIP is separate to simplify Colab uploads. The archived report already embeds the answer boards.

    python tests.py ../Adaptive-inputs.zip
    python score.py
    python report.py ../Adaptive-inputs.zip

To rerun the four open checkpoints, use Colab.ipynb and Adaptive-inputs.zip. They contain the same model runner and cached requests as the CLI runs. There is no answer key in the ZIP and no hosted key is required for cached inference. Use a T4 for Qwen2.5-VL 3B, Qwen3-VL 2B and SmolVLM2 2.2B, and an L4 separately for Muse Glimmer 1.5 30B. Save the output logs before disconnecting. The runner pins checkpoint revisions, uses greedy generation with an eight-token limit and disables remote model code. The small models use FP16. Smol uses a 384-pixel longest edge and no splitting. Muse uses 4-bit NF4, BF16 compute and image projection, and a 256-token image ceiling. The processing budget can differ by model.

For fresh hosted answers, extract Adaptive-inputs.zip and pass the extracted cache directory to the API runner. Use gpt, claude or gemini. Move any prior response logs out of runs in your working copy before rerunning a model. The API and GPU runners skip completed request IDs. Calls incur costs and send the sampled images and question to the named provider.

    python api.py gpt path/to/extracted/cache

GPT-5.4 mini uses high-detail images and reasoning effort none. Claude Sonnet 4.6 uses temperature zero. Gemini 3.5 Flash-Lite uses minimal thinking and a constrained letter enum. Main output caps are 128 tokens on hosted providers. Structured GPT lookup calls use 400. The JSONL files include returned versions, stops and usage. These settings differ, so within-model changes are the main comparison.

To rebuild retrieval from source, place the two ZIP archives listed in sources.json together. source_clips.jsonl lists exact verified MP4 member hashes. For the previous_boards argument use the cache directory from the prior Event-inputs.zip, which contains one original local.jpg per video ID. To rerun search with paid GPT calls, use a clean copy without find.jsonl and verify.jsonl. Use the archived retrieval files to reproduce the exact input set by skipping the search command.

    python dense.py path/to/sources dense_cache
    python search.py dense_cache
    python build.py dense_cache previous_boards
    python tests.py ../Adaptive-inputs.zip dense_cache

Do not mix new windows with old model outputs. Fresh retrieval can change the number of unique images. The Colab notebook checks the count in the archived bundle. The report narrative and inspection comments describe the frozen study.

## Files

- scores.csv gives accuracy and counts. changes.csv gives paired differences, gains, losses, changed predictions and intervals. transitions.csv distinguishes wrong, invalid, abstained and correct outputs.
- cases.csv is a side-by-side, one-row-per-model-and-question view. decisions.csv has one record per condition including prior and replayed results. routing.csv identifies second looks and their outcomes.
- retrieval.csv lists candidate times, verifier ratings, requested-side coverage, window changes and inspection comments. selection.jsonl holds the exact offsets, seconds and optional hints. dense_trace.jsonl records provenance for every dense frame.
- find.jsonl and verify.jsonl contain raw structured model replies. requests.jsonl and runs/ record the answer prompts, image hashes, returned text and settings. prior.jsonl contains the earlier comparative records.
- usage.csv gives logged token counts and estimated USD for successful hosted requests. The same rates as the prior study were used per million ordinary input, cached input and output tokens. GPT uses 0.75 / 0.075 / 4.50, Claude 3 / 0.30 / 15 and Gemini 0.30 / 0.03 / 2.50. These are estimates. Colab compute and any separately billed retries are excluded.
