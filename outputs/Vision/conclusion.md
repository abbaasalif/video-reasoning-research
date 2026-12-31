## Does a small improvement in motion matching transfer?

After the development check, we added a stricter visual test on all 64 new videos. We removed the printed timestamps from evenly spaced frames. Each example showed the same candidates twice. Reversing the context changed which candidate should come next. The test uses no words or answer letters. Each recording contributed five pairs.

| Representation | Individual continuations correct | Both directions right | Same frame picked twice |
| --- | ---: | ---: | ---: |
| Pixel distance | 399/640 | 126/320 | 128/320 |
| Original Qwen | 410/640 | 128/320 | 108/320 |
| Tuned Qwen | 416/640 | 132/320 | 104/320 |

The tuned representation fixed 14 continuations and lost eight. The difference was **+0.94 percentage points**, with a 95% paired interval from −0.31 to +2.19 points. The small gain is compatible with sampling variation. It did not translate into better answers on the published questions.

[Motion results by time spacing](motion.csv) · [Raw motion scores](motion.jsonl) · [Development results](matching.csv)

## What to try next

1. **Use a task that requires following an identity over time.** Take unlabeled videos, hide a short interval and require the model to reconnect visible regions across it. Include similar-looking distractors from the same scene. Check tracks in both directions and omit uncertain matches. Reject training exercises that a single frame or a simple pixel comparison can solve reliably.
2. **Let the trained component see motion.** In this run Qwen encoded crops separately. A fixed formula compared the last two views. Train a small temporal module on ordered clips, then test it with identical frames shuffled or reversed. Keep the vision-only update from this run as a control.
3. **Separate ordering from reading a multiple-choice prompt.** On new recordings, have independent reviewers verify event times. Test the same queries using a sorted timeline, an unsorted timeline and a direct prediction of the event name. Compare with a deterministic time lookup. This would reveal whether the model can use an accurate timeline without relying on option position.
4. **Require transfer before deployment.** Repeat across training seeds, reserve recordings from another video collection, and compare with frozen Qwen using identical inputs. Measure paired direction success as well as published accuracy. Retain the original checkpoint until a gain survives these checks.

This experiment tested two visual layers in one 2B model. It does not show that a general harness has reached its limit or that broader model training is necessary. It does show why a lower visual matching loss alone is a weak criterion for selecting a video reasoning system.
