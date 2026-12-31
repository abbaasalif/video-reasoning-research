## How independent was the test?

We reserved 64 full real recordings from [Perception Test](https://github.com/google-deepmind/perception_test) after excluding all 260 previously used source IDs. None matched the file hashes of 633 distinct earlier recordings. A five-frame visual fingerprint differed by at least 31.4% of bits from earlier videos and by at least 37.8% within the new panel. This heuristic can miss related scenes.

The recordings were unseen in our experiments. Some activities and question templates recur in this dataset. We cannot rule out exposure during Qwen pretraining. This is a within-collection transfer test. The reported numbers also depend on a 2B model, two low-resolution sheets, multiple-choice scoring, a single pass and one seed. We did not compare changes to the vision encoder or multimodal projection.

## What to test next

1. **Check learning before spending another test set.** Use the development split to test whether reversing motion changes the chosen frame. Score candidate identity across answer permutations. Include a no-image control and cases where timing alone cannot decide the answer.
2. **Train on visual matches directly.** Compare the language-only update with a separate small update to the visual projection. Rank candidate frame embeddings against context, randomize presentation order and downweight ambiguous windows. Keep the objective independent of downstream question types.
3. **Separate selection, perception and reasoning.** On a new collection, compare uniformly sampled frames, the frozen harness, human-verified clear views and a verified timeline. Hold frames fixed across readers. Balance before and after within activities, vary wording, and include unanswerable cases. Repeat over training seeds and score by recording.

Better frame selection alone did not fix these errors. This experiment also leaves open whether better supervision, higher-resolution inputs or changes to the reader would help. It provides no basis for concluding that a new architecture is required.

[Study design](design.md) · [Complete comparison table](comparisons.csv) · [Paired event evidence](event_audit.csv) · [Answer rotations](rotated_answers.csv) · [Source credits](sources.csv)
