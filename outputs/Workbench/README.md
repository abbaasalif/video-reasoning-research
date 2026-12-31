# Visual memory workbench

Open [Findings.md](Findings.md) for measured results. Extract the archive first, keeping Workbench and VSTAT next to one another. On Windows double-click Start.cmd or run the commands below in Workbench. Tested with Python 3.10.9, NumPy 2.0.1 and OpenCV 4.13.0. The editor and replay work offline without model keys.

    python -m pip install numpy opencv-python requests
    python server.py --open

Go to http://127.0.0.1:8766/ and stop the foreground server with Ctrl+C. To use other local footage, run `python server.py --port 8767 --open "clip.mp4"`. Use unique simple filenames. Access is loopback only. Keep the session folder private. Source frames, raw images, model prompts and notes persist locally. A mask is an annotation overlay and does not redact footage.

## Inspect and edit

1. Select shell_game_rotate-0047. The editing desk starts with two demo cards. Select the first Cup A card to inspect frame 20. Click investigation entry #4 to inspect optical flow and choose one of the six displayed track samples to move the region to that frame.
2. Drag to redraw a region. Set the time range around the current frame, label, status, confidence and visual note. Attach the viewed result if useful. Save a revision or fork a new hypothesis. Restore creates another revision. The underlying video stays unchanged. A competing revision from another window causes a stale-edit error. Reload to review the current version.
3. Retrieve by words, source-frame appearance, before, after or near the current frame. Before and after apply strictly to whole intervals. Rejected cards remain available under Rejected. Similarity uses Lab thumbnails, a color histogram and horizontal gradients. It is vulnerable to lighting changes and lookalikes.
4. Compare an overview with learned transients or per-clip probes. Use Marked interval and the From and Through fields for a second denser pass. Select a frame chip for the exact source frame. Inspect the gap readout. Budgets are 1–64 with 12 views per contact sheet. 1 FPS uses rounded full seconds starting at the first requested frame, independent of budget. For long footage choose a shorter interval. Time labels assume constant frame rate and the source's nominal fps.
5. Track up to 180 frames in either direction. Review point survival, reverse error and the final box. Template matching holds scale fixed. Compare frames with a difference map or enter an ordered list of allowed OpenCV operations. The source remains available after each operation. Masks, crops and tracking operate on the original video.
6. Use the session menu to replay adaptation-base, adaptation-probe and adaptation-compose. Select shell_game-0001 and real-pilot to inspect occlusion. Model runs are read-only in the browser. The investigation panel lists the last 100 successful calls. Full traces including errors are in sessions/<clip SHA-256>/<session>/agent.jsonl. Model inputs and outputs are in provider.jsonl and tool artifacts in that same folder.

## Run an agent

These commands call a hosted API and can incur charges. Choose a provider with access to the requested deployment. Set OPENAI_API_KEY, ANTHROPIC_API_KEY or GEMINI_API_KEY outside the project. Tags are gpt, astra, claude, sonnet, gemini and neon. Exact deployment IDs are in hosted.py. Only Astra was used in this pilot.

    python agent.py ../VSTAT/videos/shell_game_rotate-0047.mp4 "Where does the lifted cup end up?" --model astra --steps 9
    python agent.py ../VSTAT/videos/shell_game_rotate-0047.mp4 "Check the candidate against its source." --from-desk --steps 9

Runs begin empty unless --from-desk copies active cards to a fresh session. Source revisions and evidence IDs are recorded for provenance. The model can retrieve the copied observations and source crops. Older desk tool outputs are not copied. Treat a handoff as assisted evaluation. The provider can receive notes and visual artifacts. For local/open checkpoints, pass a Python callback to agent.run via generate=your_function and tag='your-model'. It receives a prompt and list of JPEG byte strings and returns a single JSON action as text or a dict. The callback was tested with a scripted adapter. No open checkpoint was run in this pilot.

The tool protocol in agent.py gives each model the same dispatcher. Models see two recent images, the last four returns, and twelve recent card IDs. Older evidence is accessible by recall or artifact call. Only the first complete JSON action is executed. The agent composes allowed operations and cannot submit Python scripts. Frame numbers are zero-based and boxes are normalized left, top, right, bottom. Coordinates are relative to the source. Memory is keyed by file digest and session.

## Improve and reproduce

    python improve.py history
    python improve.py calibrate my_calibration_clip.mp4
    python improve.py refine my_calibration_clip.mp4 --question "Which object moved first?" --model astra --steps 9
    python improve.py rollback 9
    python tests.py
    python evaluate.py my_fresh_results

History, tests, evaluation and calibration run locally. Refine runs three paid investigations. Calibration, refine and rollback each append a new policy version. Use a separate project copy for calibration and evaluation. Do not tune on held-out answers. The session store includes deployed policy history. policies.json is a frozen export. Calibration uses a budget of 12 in the CLI. The synthetic evaluation uses its own clean coach and a budget of 10.

The sampling engine scans all source frames once, caching 96×54-derived motion signals and 20×12 thumbnails. It preserves broad coverage, ranks changes, and suppresses duplicates. Probe alternatives compares a prior, other candidate settings and a composition under the same budget. The proxy combines reconstruction, time distance and short-lived change coverage. Adoption requires at least 2% proxy improvement and a gap check. Regular sampling never commits updates. Refine uses process scores, a 0.2 gain threshold, citation validity and a no-extra-errors check. The scores reward CV and memory use. See improve.py for the formula and Findings.md for limits.

Tests use Node 18+ for the HTTP and simulated DOM check. The private transfer script interval_check.py needs the earlier Intervals folder and local reconstruction arrays. Its per-interval output is included without private media. The test.json files record the chosen frames and event intervals. evaluation_v1_fresh uses compare_v1.py to run the old policy on the new seeds.

## Sources

The four example videos are from [VSTAT](https://huggingface.co/datasets/nyu-visionx/vstat) by Sihyun Yu et al. under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See sources.csv for source URLs and SHA-256 checksums. Files were renamed, subsetted and used for inspection crops, contact sheets, region overlays and tracking experiments. See [the VSTAT paper](https://arxiv.org/abs/2606.03920) and [Google Research Harness²](https://github.com/google-research/harness2/) for research context.
