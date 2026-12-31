# Four frames, one scene • Direct API rerun

Open **API-study.html** offline for both direct API results and all 32 examples. It is a snapshot of 23 December 2026. The original pilot is separate. The synthetic task is based on [REVEAL, Appendix B.3](https://arxiv.org/pdf/2602.11244v2#page=24).

## API status

- Anthropic Messages returned claude-sonnet-4-6. There are 416 scored item-condition observations plus two programming samples. These required 586 successful requests including tool follow-ups.
- Gemini 3.5 Flash-Lite completed all 416 common observations, two code samples and 32 native-video trials. Two 403 events occurred before the correct API credential was supplied. No rejected request is scored. The same 32 scene IDs were used for both providers.
- The separate video/ log contains Google responses to the original lossless 384 × 384 FFV1 AVI files. The two-second clips each contain four unique frames. The runner requested 2 fps with the [videoMetadata field](https://ai.google.dev/api/generate-content). Every clip decodes to the exact four PNGs locally. Google reported 256 video tokens per clip. Internal sampling is unobserved. 
- The Gemini estimate in usage.csv uses [standard prices](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite) per million tokens of $0.30 input, $0.03 cached input and $2.50 output including thinking. Per-model total rows already include all arms, code, follow-ups and the Gemini video supplement.
- The logged Claude scored and code requests cost approximately $1.60. The excluded preflight adds approximately $0.11. This uses [Anthropic standard pricing](https://platform.claude.com/docs/en/about-claude/pricing) of $3 and $15 per million input and output tokens. The estimate omits connectivity checks and any requests without a completed log record. The usage CSV includes both the total and a breakdown. Avoid summing the total with its component rows.

## Recheck without network access

Run from this folder using Python 3.10 with the packages in requirements.txt installed. The files were produced on Windows using Python 3.10.9. No credentials are needed for these commands.

    python -X utf8 test_programs.py
    python -X utf8 analyze.py
    python -X utf8 report.py

The test runs only inspected functions in reviewed/. The analysis checks input hashes, all 24 fusion orders for each scene, exact prompts, chosen operation results, duplicates and the identity of reviewed code. The report script contains the interpretation of these archived runs and should only be used for the archived results. Use the CSVs for future runs.

## Run hosted inference

Use a fresh working folder with copies of the Python scripts, reviewed/ and data/. Leave the archived logs intact. Set GEMINI_API_KEY and ANTHROPIC_API_KEY in the local environment for the respective providers. Never paste keys into this package. Inference consumes provider quota. Each script skips completed trials within its log. Adjust the request rate to your quota.

    python -X utf8 direct.py gemini --rpm 140 --workers 9
    python -X utf8 native_video.py
    python -X utf8 direct.py claude

Google requests used v1beta generateContent with inline PNGs or a separate AVI, default temperature, a 2,048-token cap and minimal thinking. Both providers received identical user prompts for common conditions. Tokenization and decoding defaults differ. Analyze new results with analyze.py after reviewing the newly returned code. For fresh runs use the CSVs. The HTML includes editorial comments specific to this snapshot.

For a new code sample, inspect its contents and update the reviewed module in the working copy before verifying the code. Never execute unreviewed model outputs. The runner only invokes the four predefined operations. Generated source is logged as text.

## Files and definitions

- data/ contains 32 lossless FFV1 clips, PNG frames, stills, grids and a manifest of labels with BGR hashes. benchmark.py regenerates them. Each 384-pixel square is static. Every pixel is revealed once. The common words and invented strings have eight letters. The separated and boundary-crossing counting scenes use the same eight count pairs. No answers or source images are sent in the masked conditions.
- direct.py contains exact prompts and request construction. Each Claude request used temperature 0, no extended thinking and a 2,048-token output cap. The original preflight used 256, and 8 of 35 logged responses hit that cap. All preflight records were excluded. The main run resumed from saved rows when concurrency changed. There are no capped completions in the scored sample.
- The model JSONL stores the user prompts, image hashes, selections, returned text, version, stop reason, timing, token usage and results per call. It omits authentication headers, raw image bytes and provider request IDs. The two code records carry M01 as an indexing convention and use no images.
- The arm named video means four PNGs in a single request, ordered top left, top right, bottom left, bottom right. single gives just the first. reverse reverses the order and repeat repeats the full image four times. grid tiles the masked frames at native resolution. whole and opencv are independent requests with identical pixels.
- FUSE takes a channelwise maximum and GRID tiles the images. COMPONENTS applies the fixed color and area thresholds in count.py after fusion. SUM counts each frame separately, which can double count crossing objects. Each selected operation supplies one result to a fresh tool-free request. Direct responses use one call. A text selection requires the entire normalized reply to be a tool name. Native selection uses the first returned function. Matched prompts differ only in the availability of registered functions. Optional and guided text menus retain the original answer-only wording. Auto and required use a shorter prompt.
- predictions.csv holds per-item scores. summary.csv gives counts by task. score.py preserves the pilot parser. analyze.py also scores a whole-response match and an exploratory final bold or hyphenated letter fallback. A question mark denotes no parse. The relaxed rule only applies to reading tasks. tools.csv counts choices and paired.csv includes paired changes and exploratory, unadjusted two-sided exact McNemar tests. Reused patterns limit the independence of these observations.
- program_scores.csv gives exact matches and pixel errors. Test order is [2,0,3,1]. The strip test assigns each of 128 three-pixel vertical bands cyclically to four frames. The missing test replaces the fourth quadrant with a copy of the first. Overlap copies columns 160 through 191 into frame 1, duplicating a band of visible pixels. The guided addition function brightens duplicated pixels.
- pilot_tools.csv contains the original GPT tool conditions. pilot.csv is a subset of the original pilot for reference. GPT used ordered images, Claude used a CLI with one timeout, Qwen used native video input and Gemini Auto used grouped web boards. Do not interpret these as a controlled ranking.
