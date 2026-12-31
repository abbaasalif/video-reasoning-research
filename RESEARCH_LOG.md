# Video reasoning research log

**Last reviewed 31 December 2026 · 39 project entries · 38 with measurements and one superseded prototype**

**Our goal** is to help a model explain what changed, when it changed and which object was involved, even on unfamiliar videos and tasks. A *harness* is the software around the model that selects frames, stores observations or runs code. The *reader* is the model that answers.

**Are we going in circles?** Four successive 16-frame comparisons on real videos finished within one percentage point of uniform sampling. [E35](#e35-motion) and [E36](#e36-axes) found failures even with correct measurements. [E37](#e37-relations) found errors selecting event IDs. [E38](#e38-operators) fixed those IDs and found a promising way to ask for the operation. [E39](#e39-fluency) repeated the gain with restricted tokens. In ordinary English, asking for the comparison first never produced both correct start rules on a pair in the main test. Keep the separate baseline. Check the meaning of rejected replies before training another sampler or reader.

[Search the records offline](research/BROWSE.html) · [Research notes and next tests](research/NOTES.md) · [Evidence checks](research/VALIDATION.md) · [How to add a study](#keeping-this-log-current)

## Read this before proposing a run

| Proposed idea | Start here | What the evidence supports |
|---|---|---|
| Fuse masks, use OpenCV or ask the model to code | [E01](#e01-replication)–[E04](#e04-integration), [E09](#e09-order), [E19](#e19-general) | Recover missing pixels under known masks. Keep human-designed tools and model-written code separate. |
| Add event notes, retrieve by actor, verify a window or retry | [E05](#e05-eventmemory)–[E11](#e11-intervals) | Written notes often hurt. Retries recovered skips. Compare against repeating the same evidence and always guessing when every item is answerable. |
| Supply a timeline, compute before/after or track nested events | [E12](#e12-timeline), [E13](#e13-depth), [E21](#e21-physics), [E29](#e29-branch) | Correct event measurements can help. Some readers still fail to select the right row. Test extraction and execution separately. |
| Track through occlusion, keep competing paths, try ARC-SORT | [E14](#e14-vstat), [E15](#e15-shell), [E18](#e18-identity), [E25](#e25-chronicle), [E26](#e26-pulse), [E34](#e34-tracks), [E35](#e35-motion) | E35 tested two visible targets with opposite motion. Guidance helped. Identity through full occlusion is unresolved. Count lost tracks. |
| Edit visual memory, add tools, evolve guidance or improve sampling | [E16](#e16-workbench)–[E19](#e19-general) | Capturing brief flashes improved. Evolved guidance has no clear gain over fixed memory. Compare with equal-sized uniform input. |
| Train on physics or synthetic videos | [E20](#e20-simpilot)–[E24](#e24-continuity), [E29](#e29-branch) | Useful for known event times and controlled contrast pairs. Real-video benefits from these training targets remain unproven. |
| Use DINOv3, bursts, question-conditioned search or uncertainty | [E25](#e25-chronicle)–[E30](#e30-tempo) | Better tracking or reconstruction did not consistently raise answer accuracy. Pause minor ranking changes. |
| Fine-tune Qwen, change projection, add joint or signed motion features | [E31](#e31-reader)–[E34](#e34-tracks) | No robust improvement in paired temporal answers from these weight changes. Explicit numbers helped on horizontal motion. Test wording and object identity separately. |
| Replace estimated motion with exact displacement | [E34](#e34-tracks), [E35](#e35-motion) | All gains came from left versus right. Keep the tracking test separate. |
| Select an axis, interpret signed numbers or choose the first or last frame | [E36](#e36-axes) | Both printed values were selected correctly on all 160 recordings. Vertical direction and first/last failed even with accurate inputs. E37 followed up with randomized answer formats. |
| Randomize event IDs, change the answer format or execute a model-selected comparison | [E37](#e37-relations) | Direct IDs beat rows and letters. The original four calls failed on duplicate IDs. Requiring distinct IDs helped duration and count, but the reader often interpreted “starts later” as “lasts longer.” Separate correct results from correct operations. |
| Supply both IDs and choose the temporal quantity and comparison together | [E38](#e38-operators) | Joint choices hurt start answers with letters and in both word orders. A separate comparison followed by a conditional quantity helped on average in an exploratory check. Fewer videos passed all versions of the start question. |
| Start the second answer with the model’s own choice, change the reply format or test rephrasing | [E39](#e39-fluency) | On fresh recordings the earlier gain depended on the restricted format. Qwen could copy a correct rule but often chose the wrong comparison. SmolVLM2 often repeated a placeholder. Report the operation, ID, usable replies and strict passes separately. |

## How to interpret the evidence

- **Count independent videos first.** A score of 487/768 in E28 comes from 32 recordings × 2 questions × 12 readers. Reversals, option rotations and extra readers do not create new recordings. Scores below count correct responses unless labeled as pairs, events, paths or links.
- **Compare within a study.** The clips, prompts, decoding, model roster and input formats changed. “New” means unused in the project at that test, subject to available overlap checks. Foundation-model pretraining exposure is unknown. None of these selected samples is an official benchmark-wide score.
- **Use the saved model roster.** The later 12-reader panel comprised GPT-5.4 mini and GPT-6.3 Astra, Sonnet 4.6 and 5.6, Gemini 3.5 Flash-Lite and 4 Neon, Qwen2.5-VL 3B, Qwen3-VL 2B, Qwen3.5 4B, Qwen4 35B-A3B, SmolVLM2 2.2B and Muse Glimmer 1.5 30B. Check the linked protocols for revisions, quantization, partial runs and decoding. E31–E38 tested one Qwen checkpoint. E39 includes Qwen3-VL 2B and SmolVLM2 2.2B.
- **Check the question being answered.** A measurement of frame coverage, a forced sign change or a correct program on a verified log can coexist with poor video answers. A wide interval means uncertainty. A near-zero difference does not establish equivalence.

The original motivations were [cross-frame integration in REVEAL, page 24](https://arxiv.org/pdf/2602.11244#page=24) and [visual state tracking in VSTAT](https://arxiv.org/pdf/2606.03920). The entries below describe our own implementations and archived measurements. IDs follow the research sequence and include development work as well as evaluations.

## Recovering visible evidence

### E01 Replication

*Synthetic mosaic · Original pilot · 32 cases*

**Can a model combine four partial views?** We generated 32 static mosaics with words, random strings and two counting tasks. We compared ordered views, a grid, one view, repeated intact images, OpenCV fusion, generated code and function calls. GPT-5.4 mini went from 12/32 on ordered images to 29/32 on a fused still. Qwen2.5-VL went from 15 to 29 and Qwen3-VL from 13 to 18. GPT's matched text menu and registered functions scored 16 and 32. The registered tools included a tailored counter. Keep this as a recoverable-pixel test. The original Gemini web boards and Claude CLI have separate protocols.

[Design](outputs/Replication/README.md) · [Scores](outputs/Replication/summary.csv) · [Generated programs](outputs/Replication/program_scores.csv) · [Dispatcher](outputs/Replication/functions_trial.py)

### E02 API-rerun

*Synthetic mosaic · Same 32 cases · API replication*

**Does the tool interface explain the pilot?** We reused E01's 32 cases through direct APIs. Claude Sonnet 4.6 scored 12/32 on ordered PNGs, 21 on fusion and 29 with registered tools. Gemini 3.5 Flash-Lite scored 11, 30 and 32 respectively, plus 12 on native video. Gemini's matched text menu also scored 32. Tool selection and preprocessing can help here. The value of a function schema varies by reader. Treat this as a provider and interface check on the same scenes.

[Protocol](outputs/API-rerun/README.md) · [Scores](outputs/API-rerun/summary.csv) · [Tool calls](outputs/API-rerun/tools.csv) · [Code](outputs/API-rerun/direct.py)

### E03 Hard

*Synthetic masks and motion · Seven readers · Added twin control*

**Does fusion preserve motion?** Seven models saw 48 cases with random tiles, overlapping reveals over 8 or 16 frames, or moving disks. Masking and movement were separate tests. Sonnet 4.6 went from 8/48 on frames to 34 with a guided menu. Qwen3-VL stayed at 8. Fusion recovers static images but maps opposite temporal orders to identical pixels. A first-frame shortcut solved every original motion case. We added 16 matched clips with the same endpoints and opposite labels. Muse Glimmer solved all four variants on 4/8 trajectories from frames and GPT on 0/8. Use the matched control for motion claims.

[Design](outputs/Hard/README.md) · [Scores](outputs/Hard/summary.csv) · [Twin control](outputs/Hard/control/summary.csv) · [Generator](outputs/Hard/twins.py) · [Code](outputs/Hard/protocol.py)

### E04 Integration

*NExT-QA · Seven readers · Mask restoration*

**Can we recover strip-masked real video?** We restored eight views with nearby visible strips and tested local reconstruction, pixel maxima, dense focus, reversal and reference matching. Across seven readers on 50 NExT-QA clips in the 256-strip condition, GPT rose from 8/50 raw to 38 local and Qwen2.5-VL from 24 to 38. Reversing restored views still gave them 34 and 37. Use restoration for known corruption. A score gain here alone cannot show that a model used temporal order.

[Design](outputs/Integration/README.md) · [Scores](outputs/Integration/summary.csv) · [Harness](outputs/Integration/harness.py)

## Memory, tracking and answering more questions

### E05 EventMemory

*NExT-QA and Video-MME · Seven readers · Written memory*

**Do written observations help with the same images?** GPT-5.4 mini wrote one note per restored view without seeing the question. Seven readers saw the same 16-view board with or without notes. Across 219 questions on 124 clips, correct answers fell from 739 to 605 of 1,533 and abstentions rose from 405 to 695. NExT-QA lost 144 correct answers while Video-MME gained 10. We also tried retrieval, reversed observations and paired prompts. Avoid appending a full description by default. The dataset split matters.

[Protocol](outputs/EventMemory/README.md) · [Scores](outputs/EventMemory/scores.csv) · [Memory code](outputs/EventMemory/memory.py)

### E06 Adaptive

*NExT-QA and Video-MME · Seven readers · Reused subset*

**Does a verified close-up beat equally many evenly spaced frames?** On 40 existing questions from 36 clips, a locator and verifier searched 128 restored views. Seven readers scored 122/280 on 16 views, 128 with 32 uniform views, 125 with the adaptive window and 89 with the added note. The adaptive difference was −1.07 percentage points, with a 95% interval from −6.56 to +5.02. Starting from the same 16 views, both retry policies scored 137. Only four questions asked “before”. Keep the equal-budget comparison and a repeat-call control.

[Protocol](outputs/Adaptive/README.md) · [Scores](outputs/Adaptive/scores.csv) · [Search](outputs/Adaptive/search.py)

### E07 Actor

*NExT-QA and Video-MME · Twelve readers · Expanded questions*

**Does knowing whom to follow fix the window?** We kept 16 global views and varied 16 more. We compared wide, phrase, actor and tracked views, using a shared GPT locator and bidirectional OpenCV corner tracking with fallback. Twelve readers saw the 40 originals plus 32 new before/after pairs. On the balanced 72-question subset, wide scored 518/864 and tracked 520/864. Tracked performance improved on originals and fell on authored pairs. Identity was unverified. Qwen4 native video changed several input properties and reduced abstention, motivating E08.

[Findings](outputs/Actor/Findings.md) · [Scores](outputs/Actor/scores.csv) · [Tracking](outputs/Actor/tracking.py) · [Within-family comparisons](outputs/Actor/versions.csv)

### E08 Pro

*NExT-QA and Video-MME · Six open readers · Hardware rerun and routing replay*

**Was the format effect repeatable?** We reran the six open checkpoints on an L4 using E07's questions. Qwen4 35B-A3B got 36/104 with sheets and 62 with a 32-frame video. A replay that retried skipped sheet questions on video reached 69 with 166 calls. Wrong answers rose from 6 to 14. All 33 video-only gains followed sheet abstentions. On the 36 questions both formats attempted, sheets scored 32 and video 29. This is useful when coverage matters. The same clips and changed encoding preclude a new generalization claim.

[Findings](outputs/Pro/Findings.md) · [Earlier and rerun policies](outputs/Pro/routing.csv) · [Checkpoints](outputs/Pro/models.csv) · [Code](outputs/Pro/routes.py)

### E09 Order

*Synthetic crossing order · Eight complete moving-gate readers · Partial provider coverage*

**Can models write the needed OpenCV code themselves?** We tested fixed and moving gates, masked views, restricted model-written Python, strategy hints, gap filling and tracking. Eight complete moving-gate readers scored 25/192 direct, 31 with Python, 23 with hints and 34 with tracking. Direct and tracking each solved both directions in 9/96 pairs. Only 81/384 moving-gate programs produced text. A hand-built rule on measured times solved 20/24. The tracking gain depended on Sonnet 4.6. GPT was unavailable and partial Gemini responses are separate. Keep code execution failures in the denominator.

[Findings](outputs/Order/Findings.md) · [Moving gate](outputs/Order/Challenge/totals.csv) · [Coverage](outputs/Order/coverage.csv) · [Programs](outputs/Order/programs.csv) · [Code](outputs/Order/guarded.py)

### E10 Execute

*NExT-QA and Video-MME · Eight fresh readers · Historical replay separate*

**Does executing a before/after rule improve a real answer?** Eight readers reused E07's 104 questions. A hybrid combined focused retries and a rule over model-produced event positions. Direct scored 442/832 and hybrid 497. Of 59 fixes, 56 came from nonanswers. On already attempted questions it fixed three and broke four. Asking for a best guess on the original evidence scored 539/832 in total. Separately, interpolating crossing times improved both-direction success from 89 to 109 of 120 new simulated schedules with code alone. Four unavailable readers appear only in the historical replay.

[Findings](outputs/Execute/Findings.md) · [Main arms](outputs/Execute/results.csv) · [Retry controls](outputs/Execute/control_results.csv) · [Program](outputs/Execute/engine.py)

### E11 Intervals

*NExT-QA and Video-MME · Eight fresh readers · Machine interval annotations*

**Are better timestamps, identity recovery or missing evidence the bottleneck?** Eight readers on E07's questions scored 441/832 direct, 447 with global SigLIP2 search, 490 with a point retry and 494 with a search retry. Two model annotators agreed at 50% temporal overlap on only 23/71 events. Just 7/67 proposed reappearances met the spatial threshold against both annotators. In a separate test with one deliberately hidden neighbor, an explicit visibility check raised both-correct pairs from 44 to 82 of 256 versus direct. This validates a detectable missing tile. Natural ambiguity and human agreement remain open.

[Findings](outputs/Intervals/Findings.md) · [Search](outputs/Intervals/search_scores.csv) · [Missing evidence](outputs/Intervals/gap_scores.csv) · [Reappearance audit](outputs/Intervals/reentry_audit.csv) · [Code](outputs/Intervals/persistent.py)

## Separating perception from reasoning

### E12 Timeline

*Verified timelines · Twelve readers · Controlled reasoning and small real subset*

**Can the reader execute the right operation on a correct log?** Twelve checkpoints received 256 questions on 32 schedules, covering before, after, between and repeated events. We compared frames, verified timestamps, shuffled rows and direct lookup of the correct time. Qwen3-VL scored 58, 65, 67 and 198 of 256 respectively. Astra, Neon and Sonnet 5.6 solved both log orders perfectly. A restricted executor solved all 256 ordered prompts. On 64 fresh schedules, ordering the rows in the requested counting direction lifted Sonnet 4.6 from 107 to 128 of 128. The real-video check retained only five paired clips.

[Findings](outputs/Timeline/Findings.md) · [Completed scores](outputs/Timeline/main_scores.csv) · [Display direction](outputs/Timeline/policy.csv) · [Executor](outputs/Timeline/executor.py)

### E13 Depth

*Text timelines · Twelve readers · Long-context diagnostic*

**Which log operations break at greater depth?** We generated longer text-only logs with overlapping events, nested conditions, changing owners, ties and ambiguous references. A separate solver verified the prompts. Across 480 main items per model, Neon scored 480, Sonnet 5.6 scored 479 and the six open readers together scored 667/2,880 with constrained decoding. In an exploratory 192-row test, precomputing four subtotals raised Astra from 16/24 to 24 and Sonnet 4.6 from 2 to 22. The six open readers went from 44/144 to 47. Use this to test program execution when event and query semantics are supplied.

[Findings](outputs/Depth/Findings.md) · [Dataset](outputs/Depth/DATASET.md) · [Main scores](outputs/Depth/scores.csv) · [Long logs](outputs/Depth/stress_scores.csv) · [Code](outputs/Depth/stress.py)

## Identity, tools and transfer beyond the shell game

### E14 VSTAT

*VSTAT · Six hosted readers and four specialist solvers*

**How far can specialized vision go?** We built category-specific OpenCV detectors and state machines for four families from the [VSTAT paper](https://arxiv.org/pdf/2606.03920). After development exclusions, dense code solved 46/48 die, 48/48 tilt, 24/48 rotating-cup and 1/8 filmed-cup clips. On a 24-question subset, six hosted readers scored 71/144 on frames, 83 with a 60-frame event log and 80 with a dense log. On filmed cups, frames beat dense logs 17 to 6 of 36. A reader can execute a mistaken track faithfully.

[Findings](outputs/VSTAT/Findings.md) · [Model scores](outputs/VSTAT/metrics.csv) · [Solver records](outputs/VSTAT/solver.jsonl) · [Solver](outputs/VSTAT/solve.py)

### E15 Shell

*VSTAT shell game · Twelve readers · Reused games*

**What if the tracker keeps several paths?** We tracked three cup identities jointly with eight hypotheses per direction and bidirectional selection. Over 56 E14 games, the old tracker got 25 right, the new single path 21, forward beam 35, backward beam 37 and combined 39. Filmed success was still 3/8. A later camera-scale adjustment reached 46/48 rotating after error inspection. On 12 games, 12 readers scored 50/144 with frames, 41 with old swaps, 68 with new swaps and 78 with the same swaps composed into four maps. The maps isolate simpler state updates.

[Findings](outputs/Shell/Findings.md) · [Paths](outputs/Shell/tracking.csv) · [Readers](outputs/Shell/model_summary.csv) · [Tracker](outputs/Shell/tracker.py)

### E16 Workbench

*Synthetic flashes and real intervals · Sampling diagnostic and agent pilot*

**Can the model revisit and edit visual evidence?** We implemented a local visual workspace with sampled frames, crops, flow, recall, editable records, replay and bounded search over sampler weights and instructions inspired by Harness². Selection used local scores with frozen model weights. At ten frames per clip, 1 FPS caught 29/144 synthetic flashes, adaptive coverage 59 and learned transient weights 87 across 24 new clips. The mean worst gap grew from 1.00 to 2.14 seconds. A real-interval check reused E11. Agent demonstrations were too small for an accuracy claim.

[Findings](outputs/Workbench/Findings.md) · [Sampler results](outputs/Workbench/evaluation_v2/summary.csv) · [Real intervals](outputs/Workbench/interval_check.csv) · [Policy search](outputs/Workbench/improve.py)

### E17 Compare

*VSTAT shell game · Twelve readers · Reused games*

**Does choosing tools and evolving the policy improve answers?** Twelve readers returned 576 final answers on the 12 E15 games. Direct and tools alone both scored 52/144, visual memory with adaptive sampling 50 and evolved guidance 55. Evolution fixed 21 and lost 18 relative to direct. Its interval spans −8.33 to +11.81 percentage points. Tracking lost 102/131 selected tracks. Parser handling alone moved three answers. Always guessing rightmost would score 72. This small, imbalanced panel cannot support enabling evolution by default.

[Findings](outputs/Compare/Findings.md) · [Scores](outputs/Compare/summary.csv) · [Parser replays](outputs/Compare/replays.csv) · [Policy](outputs/Compare/policy.py)

### E18 Identity

*VSTAT shell game · Twelve readers · Separate tracker comparisons*

**Where did the bigger shell-game gain come from?** We checked starting positions, revised competing tracks between agreeing anchors, selected disputed intervals and suppressed duplicate images. On the same 12 games, direct, tools, memory and evolution scored 46, 58, 78 and 79 of 144. Of the net 33 gains, 32 were on rotating tables. Removing endpoint text reduced evolution to 64. Separate tracker-only checks tried DINOv3 appearance and ARC-SORT. ARC-SORT returned matchable IDs for only 13/58 games, none of nine filmed cases. Neither method fed these model prompts. Keep this as a specialist comparison.

[Findings](outputs/Identity/Findings.md) · [Scores](outputs/Identity/summary.csv) · [Panel tracks](outputs/Identity/tracking.csv) · [Extra 46 clips](outputs/Identity/supplemental.csv) · [Code](outputs/Identity/associate.py)

### E19 General

*VSTAT · Twelve readers · Six new task families*

**What survives removal of task-specific code?** We froze generic region, time, difference, flow and editable-memory tools for 24 new VSTAT clips across stacking, funnel ball, keyboard, Morse, number pad and shuffle puzzle. Twelve readers scored 127/288 on 12 uniform views, 131 adaptive, 127 with model-written Python and 136 with tools. At the larger final panel size, 36 uniform frames scored 148, fixed memory 144 and evolved memory 137. Uniform used one call and memory used four. Python fixed 33 and lost 33. Compare to the larger uniform panel before claiming a gain.

[Findings](outputs/General/Findings.md) · [Frozen design](outputs/General/protocol.md) · [Scores](outputs/General/summary.csv) · [Program audit](outputs/General/programs.csv) · [Code](outputs/General/policy.py)

## Simulation and self-supervision

### E20 SimPilot

*Superseded · No model evaluation*

**Superseded prototype.** We built procedural animation assets, then moved to rigid-body simulation before evaluating any model. There is no score and no independent replication here. Use E21 for simulation results.

[Prototype status](outputs/SimPilot/README.md) · [Generator](outputs/SimPilot/simulate.py)

### E21 Physics

*MuJoCo and Mitsuba · Twelve readers · Verified simulator events*

**Does a perfect view of the right moment solve the question?** We simulated 12 paired MuJoCo marble races, rendered with Mitsuba. A small release change flipped the before, after or duration answer. Twelve readers scored 135/288 on uniform 12, 135 adaptive, 135 memory, 136 uniform 36, 141 on 12 simulator-selected views and 198 with verified event text. Direct solved both variants on 39/144 model–race pairs and text on 76. Selecting exact moments reached full timing coverage with little answer gain. The text condition supplied privileged measurements.

[Findings](outputs/Physics/Findings.md) · [Design](outputs/Physics/protocol.md) · [Scores](outputs/Physics/summary.csv) · [Simulator](outputs/Physics/world.py)

### E22 SelfSupervised

*MuJoCo · Six hosted readers · Pixel-to-event pilot*

**Can pixels supply the event log?** We trained a single-frame foreground detector using change from a temporal median on E21 races. Gate finding, colors, association and crossing rules were engineered. On 24 new races, six hosted readers scored 97/144 on direct views, 130 with a motion-teacher log, 132 with the student's log and 132 with the simulator log. The student added two over the heuristic. Equal totals do not guarantee equal trajectories. We stopped before the open-model extension when the project shifted to generalization. The scored rows live in E23 and count once.

[Protocol](outputs/SelfSupervised/protocol.md) · [Training](outputs/SelfSupervised/learn.py) · [Saved runs · local archive](evidence/LOCAL.md) · [Scored rows](outputs/Transfer/race_diagnostic.csv)

### E23 Transfer

*VSTAT · Twelve readers · Reused transfer panel*

**Can a task-independent learned sampling score transfer?** We trained a visual change estimator on 24 unlabeled simulations of swings, falling blocks and collisions. With the same 12-frame selection algorithm on E19's 24 VSTAT clips, twelve readers scored 124/288 uniform, 142 with raw differences and 128 with learned differences. Learned selection fixed 18 and lost 32 versus raw. This reused panel rules out treating the result as a fresh replication. The visual score must earn its place against cheap pixel differences.

[Findings](outputs/Transfer/Findings.md) · [Scores](outputs/Transfer/scores.csv) · [Matched comparisons](outputs/Transfer/paired.csv) · [Training](outputs/Transfer/train.py)

### E24 Continuity

*VSTAT · Twelve readers · Six new task families*

**Do richer self-supervised objectives help?** We trained a 45,154-parameter network on 48 MuJoCo clips using short point tracks, gap prediction, correspondence, midpoint reconstruction, dynamics and retrieval value. On 24 new VSTAT clips across six other activities, 12 readers scored 85/288 uniform, 89 raw, 91 with random weights and 103 trained. All 14 net gains over raw came from 16 synthetic clips. On the eight recordings, both scored 25/96 with seven fixes and seven losses. Activity type also changed across the split. Keep the synthetic finding separate from real transfer.

[Findings](outputs/Continuity/Findings.md) · [Methods](outputs/Continuity/Methods.md) · [Scores](outputs/Continuity/scores.csv) · [Source split](outputs/Continuity/subgroups.csv) · [Code](outputs/Continuity/learner.py)

## Real video at a fixed frame budget

These six experiments used separate Perception Test recordings. Twelve checkpoints completed each main comparison except E27. Here a reader is the model that answers the question. The selector chooses its images. A selector can inspect more frames than the reader sees.

### E25 Chronicle

*Perception Test · Twelve readers · New evaluation panel*

**Does a longer-lived identity help choose 12 frames?** A time-aware matcher trained on 48 simulations retained velocity, templates and proposed returns across gaps. On 36 new recordings, raw change scored 235/432, the previous selector 234, short memory 227 and persistent memory 224. Only 640/9,069 annotated links had matched boxes at both ends. Persistent memory retained 131 of those identities versus 443 with short memory. Expiry and missed detections limit what more memory can do.

[Findings](outputs/Chronicle/Findings.md) · [Methods](outputs/Chronicle/Methods.md) · [Answers](outputs/Chronicle/scores.csv) · [Tracking](outputs/Chronicle/tracking_summary.csv) · [Code](outputs/Chronicle/tracker.py)

### E26 Pulse

*Perception Test · Twelve readers · New evaluation panel*

**Can DINOv3 features and short bursts recover missed actions?** We changed proposals, added a pretrained detector and trained correspondence metrics on 90,190 simulation triplets. On 48 new recordings, identity retention across all annotated links rose from 1.06% with Chronicle to 17.61% with the new DINOv3 system. Motion and color alone reached 17.67%. Of 576 answers, raw differences got 296 right, motion 293, DINOv3 292, Chronicle 280 and DINOv3 plus two bursts 278. The detector and matching pipeline changed together. Six of twelve frames spent on bursts reduced scene coverage.

[Findings](outputs/Pulse/Findings.md) · [Methods](outputs/Pulse/Methods.md) · [Answers](outputs/Pulse/scores.csv) · [Matched links](outputs/Pulse/tracking_summary.csv) · [Code](outputs/Pulse/pulse.py)

### E27 Inquiry

*Perception Test · Ten complete readers · Partial provider coverage*

**Can the reader ask for the missing evidence?** Readers saw eight overview frames and requested four more twice by time or region. A learned selector ranked DINOv3 features within requests. On 64 questions from 32 new recordings, ten complete readers scored 382/640 uniform, 388 question-blind, 387 interactive with even spacing, 387 interactive with learned ranking and 384 with the other question's requests. Learned interaction fixed 34 and lost 29 versus uniform. Both Gemini endpoints were incomplete. The matched final budget was 16 frames. Planning and decoding still cost more.

[Findings](outputs/Inquiry/Findings.md) · [Methods](outputs/Inquiry/Methods.md) · [Scores](outputs/Inquiry/accuracy.csv) · [Missing calls](outputs/Inquiry/coverage.csv) · [Code](outputs/Inquiry/retrieval.py)

### E28 Resolve

*Perception Test · Twelve readers · Completed revision*

**Can the selector choose evidence that reduces uncertainty?** We trained it on frozen DINOv3 features from 40 simulations with seven possible timings between shared endpoints. It beat the earlier score on eight held-out simulations. On 64 questions from 32 new recordings, the complete 12-reader panel scored 503/768 on the eight-frame overview, 489 on uniform 16, 487 on interactive selection, 490 after reassigning request letters and 478 using the other question's frames. It fixed 49 and lost 51 relative to uniform. The intended gain over both controls failed. Use the completed table below. The 576- and 640-answer versions are earlier snapshots.

[Completed findings](outputs/Resolve-complete/Resolve/Findings.md) · [Methods](outputs/Resolve-complete/Resolve/Methods.md) · [Completed scores](outputs/Resolve-complete/Resolve/accuracy.csv) · [Contrasts](outputs/Resolve-complete/Resolve/contrasts.csv) · [Code](outputs/Resolve-complete/Resolve/uncertainty.py)

### E29 Branch

*Perception Test · Twelve readers · New evaluation panel*

**Do competing physical histories transfer better than timing edits?** We trained a selector on DINOv3 features from paired MuJoCo simulations. On 16 held-out simulated worlds, one selected view improved an ideal observer's expected score by 5.35 points versus 2.48 with uniform selection. For 96 questions on 48 new recordings, uniform 16 scored 706/1,152, learned selection 703 and shuffled training 697. Adding published action intervals to the same uniform images scored 764. The extra text sometimes names the queried action or exposes its count. Real frames changed about 11 times more between samples than the paired simulations. That gap motivates a transfer check, without establishing a cause.

[Findings](outputs/Branch/Findings.md) · [Distribution shift](outputs/Branch/Transfer.md) · [Scores](outputs/Branch/accuracy.csv) · [Paired effects](outputs/Branch/paired.csv) · [Code](outputs/Branch/learn.py)

### E30 Tempo

*Perception Test · Twelve readers · New evaluation panel*

**Will training partly on real footage close the gap?** A 112,480-parameter temporal adapter over frozen DINOv3 reconstructed hidden and nearby visual features using 80 earlier recordings and 88 simulation groups. It selected 16 frames for 128 questions on 64 new recordings. Correct totals were 805/1,536 uniform, 800 frozen Branch, 812 raw feature coverage, 796 shuffled training, 801 trained adapter and 791 guided adapter. Against Branch, 75 fixes and 74 losses yielded +0.07 points with a 95% interval from −1.69 to +1.89. The reader weights stayed fixed.

[Findings](outputs/Tempo/Findings.md) · [Methods](outputs/Tempo/Methods.md) · [Scores](outputs/Tempo/accuracy.csv) · [Paired effects](outputs/Tempo/paired.csv) · [Code](outputs/Tempo/temporal.py)

## Changing how Qwen reads the same evidence

E31–E38 used Qwen3-VL-2B-Instruct. Comparisons within each experiment hold the visual inputs fixed unless the control explicitly changes them. Each study has its own test panel. Development recordings overlap in E31–E34. E35 reuses the frozen E34 weights without further training. E36 uses new recordings from the same source archive and bypasses the tracker. E37 and E38 return to Perception Test with disjoint sets of recordings and the original frozen reader.

### E31 Reader

*Perception Test · Qwen3-VL 2B · New evaluation panel*

**Can a language-side fine-tune teach ordering?** We fitted rank-8 LoRA updates on language attention queries and values using 943 timestamp-derived missing, nearby and next-frame exercises from 159 earlier recordings. Training used answer letters for these exercises. On 128 published questions from 64 new Perception Test clips with identical Tempo frames, original scored 60 and tuned 64. The change was +3.13 points with a 95% interval from −0.78 to +7.81. Both got 18/43 sequencing questions right. Both-direction success fell from 2/13 to 1/13. The tuned model changed answer meaning under choice rotation on 89/128 questions.

[Findings](outputs/Reader/Findings.md) · [Design](outputs/Reader/design.md) · [Scores](outputs/Reader/comparisons.csv) · [Pairs](outputs/Reader/pairs.csv) · [Choice order](outputs/Reader/order_summary.csv) · [Code](outputs/Reader/reader.py)

### E32 Vision

*Perception Test · Qwen3-VL 2B · New evaluation panel*

**What if we remove answer letters and change vision directly?** We tuned the last visual attention output and multimodal projection with a timing-based similarity loss on the same 943 exercises, freezing language. Visual matching stayed at 142/216. On 128 questions from 64 different Perception Test recordings, identical Tempo frames gave 66 correct originally and 62 after tuning. There were zero fixes and four losses. The exact paired test gave p = 0.125. Uniform and simulation-selected frames also declined. Both readers solved 1/14 before/after pairs with Tempo. A small continuation gain did not carry into answers.

[Findings](outputs/Vision/Findings.md) · [Design](outputs/Vision/design.md) · [Scores](outputs/Vision/comparisons.csv) · [Pairs](outputs/Vision/pairs.csv) · [Visual diagnostic](outputs/Vision/matching.csv) · [Code](outputs/Vision/reader.py)

### E33 Joint

*TempCompass · Qwen3-VL 2B · Cross-dataset evaluation*

**Does processing all frames together help?** We trained a 1,087,361-parameter module with 3D convolution and attention over 16 frames using masked reconstruction, time matching and swapped positions. Qwen stayed frozen. Held-out feature error fell 0.95%. On 118 screened, likely live-action TempCompass sources, original scored 391/575, joint 387 and repeated-context control 386. On 80 reversal pairs from 27 sources, both original and joint solved 14 and repeated their choice on 64. All 204 sources gave 643 versus 642 of 946. The larger set contains the screened subset.

[Findings](outputs/Joint/Findings.md) · [Design](outputs/Joint/protocol.md) · [Scores](outputs/Joint/summary.csv) · [Reversal pairs](outputs/Joint/pairs.csv) · [Code](outputs/Joint/joint.py)

### E34 Tracks

*DAVIS 2017 · Qwen3-VL 2B · Mask-derived questions*

**Can Qwen use a signed object motion estimate?** We trained a bidirectional recurrent module on automatically tracked point groups in 160 earlier recordings. We marked 134 objects in 73 new DAVIS 2017 videos, used the same 15 frames forward and backward and derived questions from masks. Original scored 138/268, visual feature injection 140, images plus estimated displacement 186 and numbers alone 182. Both-direction success with images and numbers was 79/110 horizontal and 0/24 vertical. Every method scored 0/134 pairs on equivalent first/last questions. Only 22/134 trajectories stayed on target at both endpoints. A useful horizontal cue is established here. General language alignment and identity remain unresolved.

[Findings](outputs/Tracks/Findings.md) · [Design](outputs/Tracks/protocol.md) · [Scores](outputs/Tracks/summary.csv) · [Tracking](outputs/Tracks/breakdown.csv) · [Corrected trials](outputs/Tracks/trials.csv) · [Code](outputs/Tracks/tracks.py)

### E35 Motion

*YouTube-VOS 2019 · Qwen3-VL 2B · Completed extension of E34*

**Where does the motion answer go wrong?** We froze E34’s tracker and Qwen and tested seven conditions with the same 15 frames per target and two text-only controls. On 160 new videos we required both playback directions and both option orders correct. Images alone passed 2/640 cases, estimated motion 131, mask guidance 157 and exact visible-center motion 160. Exact versus estimated fixed 29 and lost none (+4.53 points, 95% interval +3.13 to +6.09), below our five-point minimum. All fixes were horizontal. With exact motion Qwen always chose down or last on the other three questions, even on M001 where the track stayed on the train. The estimator got 247/320 signs right, direct path subtraction 264 and mask guidance 311. On 64 other videos both opposing signs were correct in 23 scenes, rising to 59 with guidance. The tracker and reader both need work. Test how Qwen maps a measurement to a question before retraining. All 32,256 decisions were verified. The Colab L4 session used about 2.23 compute units.

[Findings](outputs/Motion/Findings.md) · [Interactive results · local archive](evidence/LOCAL.md) · [Explore cases · local archive](evidence/LOCAL.md) · [Design](outputs/Motion/protocol.md) · [Input checks](outputs/Motion/preflight.json) · [Scores](outputs/Motion/results.csv) · [Paired comparison](outputs/Motion/primary.json) · [Tracking and motion](outputs/Motion/motion.csv) · [Trials](outputs/Motion/trials.csv) · [Raw predictions](outputs/Motion/predictions.jsonl.gz) · [Reader](outputs/Motion/reader.py) · [Measurement](outputs/Motion/measure.py) · [Scoring](outputs/Motion/score.py) · [Reproduce](outputs/Motion/README.md)

### E36 Axes

*YouTube-VOS 2019 · Qwen3-VL 2B · Completed extension and partial replication of E35*

**Can Qwen select an axis, read its sign and use it to choose an endpoint?** We froze Qwen3-VL-2B-Instruct and tested 160 new recordings, excluding all 252 screened in E35. Each comparison kept the same 15 frames and marked object. A pass required both playbacks and both choice orders correct. Qwen named both axes on 159/160 recordings and selected both numbers on 160/160 in either field order. It read a single vertical sign on 160/160 yet chose down on all 640 direction questions with that same number. Horizontal direction passed 160/160. On A002, it read −15.528 as negative and answered down. Even given the direction word, it chose last on all 1,280 original rightmost or lowest questions. Leftmost passed 125/160 and highest 3/160. Only the sign versus direction and direction copying versus endpoint gaps met the prespecified vertical criteria. The next test should separate relation selection from answer wording. We verified all 94,720 decisions. After a Colab idle timeout the second L4 resumed from 96 saved recordings. The two sessions used about 6.60 compute units.

[Findings](outputs/Axes/Findings.md) · [Interactive results · local archive](evidence/LOCAL.md) · [Explore cases · local archive](evidence/LOCAL.md) · [Protocol](outputs/Axes/protocol.md) · [Supplement](outputs/Axes/diagnostics.md) · [Sample](outputs/Axes/sources.csv) · [Review](outputs/Axes/review.json) · [Input checks](outputs/Axes/preflight.json) · [Scores](outputs/Axes/results.csv) · [Paired tests](outputs/Axes/primary.csv) · [Ties](outputs/Axes/sensitivity.csv) · [Sign interventions](outputs/Axes/shifts.csv) · [Case index](outputs/Axes/case_notes.csv) · [Predictions](outputs/Axes/predictions.jsonl.gz) · [Prompts](outputs/Axes/questions.py) · [Reader](outputs/Axes/reader.py) · [Runtime](outputs/Axes/run_record.json) · [Audit](outputs/Axes/verification.json) · [Replay](outputs/Axes/README.md) · [Offline package · local archive](evidence/LOCAL.md)

### E37 Relations

*Perception Test · Qwen3-VL 2B · Completed extension of E36 with a separate exploratory analysis*

**Can Qwen select a relationship and report the same event under a different code?** E12 and E29 used verified timelines. E36 separated measurement from interpretation. We excluded all 388 E25–E32 Perception Test recordings and tested 144 new ones with 15 sampled images, annotated facts and randomized IDs. Both opposite questions had to pass. Direct ID scored 401/1,728 pairs (23.2%), row 156 and letter 161. Supplying the winning name gave 869 ID pairs, while supplying only the operation and arguments gave 496. The original four-call program scored 183, fixing 148 and losing 366 versus direct ID, a change of −12.6 points [−15.1, −10.0]. Qwen duplicated an ID on 2,527/3,456 individual questions. On R001, the program compared a distractor and still returned the right earlier event.

**Exploratory follow-up within E37.** After seeing the first block we reserved R025–R144 and recorded a rule before they ran. Requiring different IDs under the same four calls raised paired results from 155 to 1,041/1,440. Direct ID was 335. Compared with direct ID this fixed 823 and lost 117, +49.0 points [45.6, 52.4]. Only 767 pairs used the exact programs. Duration and counting improved. Start order was 207 → 208 of 480, with just four exact pairs. Qwen picked duration on 474/480 “starts later” questions. Keep distinct inputs for comparisons that require them and test selection of the field and operator jointly on fresh clips. This used a verified log and one reader. All 94,464 decisions were checked. One L4 session used about 8.77 compute units.

[Findings](outputs/Relations/Findings.md) · [Interactive results · local archive](evidence/LOCAL.md) · [Explore cases · local archive](evidence/LOCAL.md) · [Plan](outputs/Relations/protocol.md) · [Secondary checks](outputs/Relations/diagnostics.md) · [Recordings](outputs/Relations/sources.csv) · [Screening](outputs/Relations/screen.md) · [Input checks](outputs/Relations/preflight.json) · [Prompts](outputs/Relations/questions.py) · [Reader](outputs/Relations/reader.py) · [Interpreter](outputs/Relations/execute.py) · [Scores](outputs/Relations/results.csv) · [Planned tests](outputs/Relations/primary.csv) · [Tie rules](outputs/Relations/sensitivity.csv) · [Component failures](outputs/Relations/component_errors.csv) · [Name supplied](outputs/Relations/cue_effects.csv) · [Wording](outputs/Relations/polarity.csv) · [Distinct-ID plan](outputs/Relations/binding_plan.md) · [Decoder](outputs/Relations/binding.py) · [Reserved comparison](outputs/Relations/binding_effects.csv) · [Exact programs](outputs/Relations/binding_breakdown.csv) · [Case index](outputs/Relations/case_notes.csv) · [Predictions](outputs/Relations/predictions.jsonl.gz) · [Runtime](outputs/Relations/run_record.json) · [Checks](outputs/Relations/verification.json) · [Replay](outputs/Relations/README.md) · [Offline package · local archive](evidence/LOCAL.md)

### E38 Operators

*Perception Test · Qwen3-VL 2B · Completed extension of E37 on a new panel with a separate exploratory analysis*

**Does choosing the temporal quantity and comparison together help when both event IDs are given?** No joint method met the planned rule. E37 often selected duplicate IDs. Here we supplied and fixed the correct pair in the same executor. We tested frozen Qwen3-VL-2B-Instruct on 256 new recordings after excluding 532 prior IDs. Each main question included 15 annotation-guided frames and a verified table. We balanced start, finish, active duration and count, then varied wording, playback and letter assignment. The study measures operation selection with privileged evidence.

**Both earlier and later must pass.** Separate letters gave 836/2,048 correct start pairs and one joint letter 560, fixing 241 and losing 517, −13.48 points [−17.24, −9.77]. With two token decisions each, separate words gave 500/1,024. Quantity first gave 57, fixing 18 and losing 461, −43.26 [−46.19, −40.33]. Comparison first gave 292, fixing 142 and losing 350, −20.31 [−23.24, −17.29]. The corresponding exact operation counts were 526 versus 254 with letters and 148 versus 0 and 72 with words. All six declines passed the planned threshold under both tie rules. Across all four quantities, comparison first increased exact word pairs from 669 to 865/4,096, but correct answer pairs fell from 1,622 to 1,452.

**What failed.** On O001 J starts later and N finishes later. Independent words chose the latest finish for the later start on every short question, with or without images. They returned N here and got 256/512 pairs right through agreement of the two rankings elsewhere. Supplying the operation still yielded only 429/4,096 exact joint letter pairs versus 1,628 separate. The two-word requests often favored a nonpermitted first token. These are constrained decisions. No claim about free responses or the raw-video task follows.

**Controlling for the number of calls.** The primary letter comparison used one joint call versus two separate calls. Combining two joint mappings gave 348/1,024 start answer pairs versus 403 and 433 with the separate calls under each mapping. Keeping the joint prompt and independently decoding its two components moved start answers only from 560 to 567/2,048. These [secondary comparisons](outputs/Operators/secondary.csv) reuse the same predictions.

**Exploratory recombination.** First asking only for the comparison and then using that prediction to request the quantity raised correct start pairs from 500 to 628/1,024 and exact pairs from 148 to 379. Recordings passing every start wording and playback fell from 65 to 52/256. Keep this as a lead for a fresh test. A timer failed after O001 was saved. We kept its original bytes, resumed at O002 and verified 184,320 decisions with none missing or repeated. The L4 was released after an observed balance change of 16.64 compute units.

[Report · local archive](evidence/LOCAL.md) · [Markdown](outputs/Operators/Findings.md) · [Case viewer · local archive](evidence/LOCAL.md) · [Plan](outputs/Operators/protocol.md) · [Sources](outputs/Operators/sources.csv) · [Screening](outputs/Operators/screen.md) · [Input checks](outputs/Operators/preflight.json) · [Prompts](outputs/Operators/questions.py) · [Reader](outputs/Operators/reader_fixed.py) · [Retry](outputs/Operators/resume.json) · [Code](outputs/Operators/score.py) · [Tests](outputs/Operators/inference.py) · [Primary](outputs/Operators/primary.csv) · [Scores](outputs/Operators/results.csv) · [Controls](outputs/Operators/recoding.csv) · [Format checks](outputs/Operators/format_tokens.csv) · [Exploratory analysis](outputs/Operators/word_intervals.csv) · [Predictions](outputs/Operators/predictions.jsonl.gz) · [Verification](outputs/Operators/verification.json) · [Reproduction](outputs/Operators/README.md) · [Private archive · local archive](evidence/LOCAL.md)

### E39 Fluency

*Perception Test · Frozen Qwen3-VL 2B and SmolVLM2 2.2B · Independent validation and extension of E38*

**Does asking for the comparison first help when the model can answer in ordinary words?** Keep the separate baseline. E38 found an exploratory gain from conditioning the quantity on the reader’s own comparison. It also found fewer recordings passed all versions. We excluded all 788 previous IDs and selected 16 development and 160 test recordings. [E39 · local archive](evidence/LOCAL.md) repeated the restricted result and compared ordinary full-vocabulary replies with a 20-token limit. All formats shared the same test recordings. No model was trained.

**Main results.** All [404,480 primary generations](outputs/Fluency/test_receipt.json) matched their locked prompts. Each reader answered three wordings in two playback orders. Each pair requires both opposite answers. Separate calls asked for the comparison and column independently. The prefix method began the second reply with the reader’s own comparison from the first call. The 15 selected images, action IDs, verified measurements and interpreter stayed fixed. Neither reader produced both correct start rules on any of the 960 pairs with either method. Qwen returned both correct IDs on 171 → 193 pairs, 126 fixes and 104 losses, a change of +2.29 points [−0.31, +5.10]. SmolVLM2 went from 92 → 0 with no readable prefix pairs, −9.58 [−11.88, −7.50]. Neither passed all six start pairs on any recording. [Primary comparisons](outputs/Fluency/primary.csv) · [Criteria](outputs/Fluency/decision.csv).

**What repeated?** In the restricted E38 replication on the two original wordings, Qwen’s exact start pairs rose from 91 to 192 and ID pairs from 310 to 354 of 640. Strict ID passes fell from 46 to 18 of 160. With full English sentences on those wordings, Qwen lost 42 ID pairs. The third wording gained 64, all with at least one wrong rule. Across all four quantities, ID pairs fell from 1,403 to 1,103 of 3,840 for Qwen and from 411 to 0 for SmolVLM2. [Matched formats](outputs/Fluency/formats.csv) · [Scores](outputs/Fluency/scores.csv) · [Contrasts](outputs/Fluency/secondary.csv)

**Where it failed.** On F007, Qwen chose the smaller count when asked for the later start. Both returned V. On F001, choosing the longer duration instead of the later start returned T instead of J. Qwen’s separate choices got 926/960 earlier rules and 0/960 later rules. SmolVLM2 often filled the blank with “quantity.” A post hoc comparison held question and table fixed and swapped the pictures. Qwen changed its selected rule 66 times with separate requests and 576 times with the prefix among 1,716 readable comparisons per method. Without the table, both playback orders were answered correctly on only 13 and eight of 480 comparisons requiring a change, for Qwen and SmolVLM2 respectively. [Examples · local archive](evidence/LOCAL.md) · [Choices](outputs/Fluency/polarity.csv) · [Image and wording changes](outputs/Fluency/stability.csv) · [Reversal](outputs/Fluency/reversal.csv)

**Additional response format.** Moving the question last gave Qwen over 99% copying accuracy with each method. On start questions, exact pairs were 5 → 4 and ID pairs 108 → 81. SmolVLM2 also received a list of phrases. ID pairs rose from 60 to 129 with zero exact pairs. The 121 pairs readable under both methods had the same 60 successes. This tests sensitivity to the interface on the same material. [Supplement](outputs/Fluency/robust/comparisons.csv) · [Both readable](outputs/Fluency/robust/splits.csv) · [Unusable replies](outputs/Fluency/missing.csv)

**Completion retry and cost.** The first connection for the additional test dropped before it created a run directory. All five upload files and the earlier results remained on the same L4. We reconnected and verified the 168 inputs before starting the readers. No test recording was repeated for this retry. All 506,880 test and 7,680 development generations are saved, including alternatives excluded from each method’s cost. There were GPU memory warnings and three top-token differences in 360 sampled test checks. The Colab balance fell by 14.92 units and there were zero active assignments after release. No hosted model API calls. [Runtime](outputs/Fluency/runtime.csv) · [Numerical checks](outputs/Fluency/batch_checks.csv)

**Development only.** Short sentences won on both readers. With the correct operation in the question, Qwen copied 125/128 independently, 128 conditionally and 66 jointly. SmolVLM copied 51, 128 and 119. Neither cleared the planned 90% minimum across all three. An extra check added before test generation moves the instruction ahead of the question. Keep the original protocol and the extra check separate. The first SmolVLM attempt stopped before any model call for a missing processor dependency. We installed it on the L4 and resumed without repeating Qwen.

**Supplementary development check.** With the question last, Qwen copied 127, 128 and 128 rules out of 128 using the original sentence instruction. SmolVLM2’s best additional style listed phrases and gave 4, 36 and 58 correct copies. Only Qwen passed the development check for this format. Both sets of [requests and conditions](outputs/Fluency/registration.json) were fixed before test generation. Both formats use the same 160 test recordings.

**Screening correction before inference.** Perception Test video_10156 and E28 video_5752 have different MP4 digests but all 676 decoded frames match exactly. We retained the original screening evidence, excluded video_10156 and used the first remaining candidate in the same group, video_1684. Reserve both IDs in subsequent studies.

[Plan](outputs/Fluency/protocol.md) · [Selection](outputs/Fluency/panel.py) · [Counts](outputs/Fluency/census.json) · [Data](outputs/Fluency/selected.json) · [Excluded recording](outputs/Fluency/screened_out.json) · [Pixel comparison](outputs/Fluency/duplicate_check.json) · [Development scores](outputs/Fluency/dev_scores.csv) · [Original lock](outputs/Fluency/preflight.json) · [Format addendum](outputs/Fluency/robust/protocol.md)

[Report · local archive](evidence/LOCAL.md) · [Markdown](outputs/Fluency/Findings.md) · [Worked example · local archive](evidence/LOCAL.md) · [Tables · local archive](evidence/LOCAL.md) · [Sources](outputs/Fluency/sources.csv) · [Screening](outputs/Fluency/screen.md) · [Prompts](outputs/Fluency/questions.py) · [Response parser](outputs/Fluency/responses.py) · [Code](outputs/Fluency/score.py) · [Tests](outputs/Fluency/inference.py) · [Predictions](outputs/Fluency/trials.csv.gz) · [Supplement predictions](outputs/Fluency/robust/trials.csv.gz) · [Verification](outputs/Fluency/verification.json) · [Reproduction](outputs/Fluency/README.md) · [Private archive · local archive](evidence/LOCAL.md)

## Keeping this log current

1. **Search first.** Find the same mechanism and comparison above, even if the proposed project has a different name. Use Ctrl+F or run `python research/audit.py find "object tracking"` in the project folder. Check the linked [research notes](research/NOTES.md) for what would change the interpretation.
2. **Record the difference.** Mark the idea as a new hypothesis, replication, ablation, correction or extension. Link the closest IDs. If method, evidence, budget, comparison and endpoint all match, call it a replication and say why another measurement is useful. A retry for missing API results belongs to the existing record.
3. **Keep plans distinct.** Put unfinished proposals in the research notes. When work starts, append a stable ID below the last study, preserve negative results and label unscored or partial work. Record when the same clips move from evaluation into development. Do not renumber earlier studies.
4. **Close the loop.** Add the protocol, code, results and prediction paths, the main comparison and one failure case. Update the summary if the decision changes. In this portable edition, run `python -B research/audit.py check` to verify the saved study register. Add a new study to the full workspace audit first. Only the original workspace supports `python -B research/audit.py refresh`. Run it there, check the new evidence and update the review date before preparing another edition.

### Entry template

```markdown
### E40 ShortName

*Dataset · Reader roster · New panel, replication, correction or other status*

**Question and status.** Which claim would this run change? Planned, running, partial, complete or superseded?
**Closest work.** E__ and E__. What changed, and why does it matter?
**Method.** What was learned, frozen or provided? Record the model revision, seed and decision rule.
**Data.** Record source IDs, train/development/test counts, reuse checks, labels and exclusions.
**Comparison.** State the baseline, same-frame or equal-budget control, frames, calls, cost and primary metric.
**Outcome.** Correct / total, independent videos, paired fixes and losses, uncertainty, missing responses.
**Failure and decision.** Give one traceable example, alternative explanation and condition for revisiting it.
[Protocol](...) · [Code](...) · [Scores](...) · [Predictions](...)
```

The log and notes are maintained in this project. The linked archives include private footage. Keep them local unless sharing has been authorized.
