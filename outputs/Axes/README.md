# Reproduce E36

[Read the findings · local archive](../../evidence/LOCAL.md) · [Compare two prompts · local archive](../../evidence/LOCAL.md) · [Read the frozen protocol](protocol.md) · [See the supplementary checks](diagnostics.md)

## What was measured

This is a diagnostic of frozen Qwen3-VL-2B-Instruct. Every comparison uses the same 160 real recordings and one marked object per recording. No new module was trained. The question is where an available, correct number stops helping. The model can see 15 marked-sequence views as individual images, or only the text in a control. We do not evaluate the model's native video sampler.

The reader gets a magenta dot on the eighth image. It gets no mask, source ID or answer key in the prompt. The endpoint numbers come from annotations. Word conditions sometimes put the answer directly in the prompt. Those trials isolate reading and use of given information. They are unsuitable as a measure of independent visual accuracy.

A case fixes recording, requested axis, question and condition. It comprises forward and reverse playback with A/B in one order, then both playbacks with A/B exchanged. The main metric requires all four correct. The optional joint-axis check requires all eight. A tie favors A in the main score. The B-tie sensitivity changes only the tie decision. Sign and endpoint probes are separate calls. A correct sign on one call does not establish the model's internal reasoning on another.

## Look up a particular failure

Open [Explore.html · local archive](../../evidence/LOCAL.md) in a browser after extraction. Keep the adjacent [sheets · local archive](../../evidence/LOCAL.md) directory. Select two conditions and an axis. The aggregate at the top uses the selected motion subgroup. The case filter changes the list below it. Select a presentation to see the direction of playback and both raw scores beside the prompt. Use the mask checkbox to show the annotated region and its center. That overlay was never shown to Qwen. The coordinates were measured before resizing, so an overlay drawn from a smaller mask can deviate slightly.

The address after the hash stores the recording, axis, two question/condition pairs, presentation number, view, mask visibility, subgroup and case filter. For example, [this link · local archive](../../evidence/LOCAL.md) compares the two sign probes on the first recording in reverse playback.

## Recompute from the raw responses

Extract the archive, keep the sibling `Motion` and `Tracks` folders in place and use a clean copy. From `outputs/Axes`, run the following commands. They require no network, API keys or GPU. The original CPU environment used Python 3.10.9, NumPy 2.0.1, Pillow 9.4.0, OpenCV 4.13.0 and markdown-it-py 4.0.0. The final HTML rendering step uses markdown-it-py. Keep Python assertions enabled.

```text
python -B replay.py
```

[replay.py](replay.py) checks the manifest, runs the steps below in order and compares the regenerated files with the saved hashes. It rewrites derived analysis files in the current copy. [verify.py](verify.py) independently reads the raw prompts, chooses the higher logit, recovers each requested word from the annotated centers, checks all primary contrasts and tests the factorial sign effects. It uses neither the question builder nor the main score module.

```text
python -B sanity.py
python -B score.py
python -B effects.py
python -B counterfactual.py
python -B preferences.py
python -B examples.py
python -B session_check.py
python -B verify.py
python -B view.py
python -B pages.py
```

The first command uses known answers constructed in memory. It writes no predictions. A source archive check and a new inference run are optional and separate. The packaged scores remain the record of what Qwen actually returned. Byte-level differences in regenerated files can result from library versions, line endings or hardware. Investigate any differences before using them.

## Evidence files

| What you want to inspect | Where to look |
|---|---|
| Exact user text, including the chat wrapper, both raw A/B scores and selected letter | [predictions.jsonl](predictions.jsonl.gz) |
| One decision with its correct word, selected word and signed margin | [choices.csv](choices.csv) |
| Four matched decisions in a case, plus ties and word changes | [cases.csv](cases.csv) |
| All 148 question, condition and axis combinations | [results.csv](results.csv) |
| The four prespecified vertical comparisons and recording-level uncertainty | [primary.csv](primary.csv), [primary.json](primary.json) and [B wins ties](sensitivity.csv) |
| Additional comparisons, with fixes and losses | [effects.csv](effects.csv) |
| Both coordinates correct on one recording | [both_axes.csv](both_axes.csv) and [joint.csv](joint.csv) |
| Same-recording passes and failures across questions | [stages.csv](stages.csv) and [transitions.csv](transitions.csv) |
| Failure patterns, their frequency and links to the first matching example | [case_notes.csv](case_notes.csv) |
| Split by sign agreement, larger component and balanced cell | [subgroups.csv](subgroups.csv) |
| Effect of independently changing either sign | [shifts.csv](shifts.csv) and [shift_by_video.csv](shift_by_video.csv) |
| Choices for each correct word and behavior under reversal | [answer_words.csv](answer_words.csv), [preferences.csv](preferences.csv) and [preference_by_video.csv](preference_by_video.csv) |
| Effects of question, answer-word or distractor changes | [relations.csv](relations.csv) and [relation_by_video.csv](relation_by_video.csv) |
| Repeated prompts within each condition | [distinct_inputs.csv](distinct_inputs.csv) |
| Panel, source IDs, true centers and unchanged inputs | [sources.csv](sources.csv), [labels.json](labels.json), [inputs.json](inputs.json), [assets.json](assets.json) |
| Model and GPU, execution notes, raw digest, independent checks | [runtime.json](runtime.json), [run_record.json](run_record.json), [receipt.json](receipt.json), [verification.json](verification.json) |
| Earlier session and recovery boundary | [runtime_first.json](runtime_first.json), [run_first.log · local archive](../../evidence/LOCAL.md), [original checkpoint](prefix96.zip), [recovery code](restore96.py) |
| Checks on the two sessions | [runtime_check.json](runtime_check.json), [repeated_text.csv](repeated_text.csv) and [runtime_split.csv](runtime_split.csv) |

The `strict` column counts cases passing all four choices. `strict_B` uses B for ties. `correct` counts individual correct decisions. `original_pair` and `swapped_pair` require both playbacks in one answer order. Strings such as `picks` are four bits in the case order. Read these fields as text so leading zeros survive. Index 1 means vertical for the axis/lookup probes, positive for sign, right/down for direction and last/end for endpoints. Correctness is always judged against the source, including when the prompt supplies a false number.

A positive `delta_pp` means the second condition passed more recordings. The paired bootstrap resamples whole recordings 20,000 times with seed 36911. Holm correction applies only to A–D for the vertical axis. The intervals are individual 95% percentile intervals. The other comparisons are descriptive. At a ceiling or floor the empirical bootstrap can return a zero-width interval. It cannot establish that a future error or success is impossible.

The correct gap equals the score for the correct letter minus the other score. In the sign intervention, `target` is the mean increase in this gap from correcting the requested sign, holding the other field fixed at each of its two possible signs. `other` changes the distractor instead. `other_aligned` changes the sign of the latter statistic when the true signs disagree. A positive aligned value means motion on the other coordinate tends to pull scores in that coordinate's direction. Each recording has four presentations and two matched flips of each field per presentation. The switch denominator for one axis, question and field order is therefore 1,280. The simpler change from a fully accurate pair to one wrong sign has 640 comparisons. Gaps are in raw model units. None of these checks revises a prediction.

## Source, exposure and selection

We used [YouTube-VOS 2019](https://youtube-vos.org/dataset/vos/) as held-out evaluation footage from its training partition. [The pinned mirror](https://huggingface.co/datasets/yinloonga/YouTube_VOS_2019/tree/7a0eb80c729b0dbbceaea15950e86ed606ab21ed) and [digest](../Motion/source.json) identify the exact 9,258,444,800-byte archive. We cannot establish whether Qwen saw any source during pretraining. The earlier full mask inventory was reused. We excluded all 252 sources screened for E35. The E36 sample is disjoint in the project checks, with conservative manual exclusions. It is not a new dataset family.

[panel.py](panel.py) selects one object per source and ranks eligible videos using seed 36911. Among 702 eligible sources, 208 entered the visual review. See [candidate order](candidates.csv), [manual decisions](review.json), [local feature matches](similarities.csv), [screening outcomes](screening.csv) and [final checks](panel_checks.json). RDx means motion to the right and down with a larger absolute horizontal displacement. The other seven labels follow the same rule. The eight groups have 20 recordings each. The 15 samples are spread across annotated views, whose spacing depends on the recording. No whole-video frame rate is assumed.

[verify_panel.py](verify_panel.py) recomputes the original visible centroids from 2,400 raw masks and checks the marked JPEGs. [preflight.py](preflight.py) locked the [input hashes](preflight.json), checked the answer permutations and compared 10,240 prompts with the original E35 templates. The original full masks and videos stay in the archive. Smaller masks are packaged for inspection and an independent sign check.

In a separate copy with access to the source, place the verified `train.tar` in `work/motion` under the project root. From `outputs/Motion` use `python -B -c "import corpus; corpus.main_index()"` to create its index. Run `python -B verify_panel.py` from the Axes folder for the independent original-mask audit. To repeat selection, use an empty output copy with the code, [review decisions](review.json), the supplied E35 dependency files and no old predictions or lock files. Run `panel.py census`, `panel.py screen`, `overlap.py`, `material.py`, `verify_panel.py` and `preflight.py` in order. The saved review is specific to the recorded candidate hash. Do not change an exclusion after examining predictions.

## Runtime interruption

The first Colab runtime reported an inactivity timeout while its background reader was running. Its last local backup contains A001–A096. The replacement started from those exact files, with A097 as the first recording to compute. Results that may have been computed after A096 in the first session were inaccessible and never compared with new answers. The final score uses exactly one response per prompt and presentation. The recovery step verifies the previous records, environment and input hashes. The launcher now waits for the reader to exit in the active cell. The frozen reader, input rendering and scoring contract are unchanged.

[verify.py](verify.py) compares all 56,832 decisions from the first session with [the preserved archive](prefix96.zip). The second runtime reports elapsed time for its own execution only. See [run_record.json](run_record.json) for both periods. The partial archive is needed only as audit evidence for this recorded run. A new run can start at A001 without it. Use the analysis scripts through `examples.py` for a new run. The historical verification deliberately requires the original recovery boundary.

## Optional new GPU run

Use a clean output copy. The commands below describe the original experiment and incur GPU charges. A new run is unnecessary to audit the saved outputs.

1. Create an empty `work/axes` scratch folder. Run [ship.py](ship.py) from `outputs/Axes` to verify the lock and prepare the model inputs and four chunks. The prior [transfer manifest](axes36-upload.json) documents the original transmission. ZIP metadata can change on a fresh build. Compare individual entry hashes.
2. Use a supported Colab GPU and the versions in [runtime.json](runtime.json). In Colab run [warmup.py](../Tracks/warmup.py) and wait for `ready` in `/content/weights.log`. This fetches the pinned [Qwen weights](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct/tree/89644892e4d85e24eaac8bacfd4f463576704203). The base weights are outside the local package.
3. Copy the four `axes36-*.bin` chunks and the new manifest to `/content`. Run [launch.py](launch.py). It verifies all 164 files before starting [reader.py](reader.py). The frozen model receives independent, full forward passes in groups of four. There is no cross-prompt cache or sampling. Two next-token logits are read at the answer position.
4. Monitor `/content/axes36/run.log` and `runtime.json`. The first recording, every eighth and the final checkpoint are compressed atomically. Preserve resumable copies. A complete output must contain all 160 recordings. Download `/content/axes36/axes36.zip` into `work/axes` and use [receive.py](receive.py) to validate and extract the raw decisions. Release your GPU after successful transfer. The optional [transfer.py](transfer.py) helper uses an existing Colab CLI session named `axes36`.
5. Run the analysis commands above, from `sanity.py` to `examples.py`, before interpreting a new result. The written findings, verification of the recovery boundary and frozen manifest describe the original run only.

This study includes video frames for private research review. Keep copies local and respect the source terms. The full research log, unrelated studies and runtime credentials are outside the package.
