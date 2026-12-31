# How to fine-tune a video model

[Study results](Findings.md) · [The external adapter](Methods.md) · [Training diagnostics](Transfer.md)

The weights trained in this study sit between a frozen visual encoder and the frame selector. The reader receives two sheets of images. It cannot inspect the temporal feature vectors directly. Internal tuning would let us change how the reader combines observations that are already visible.

## Which models can we tune?

| Family | Practical route |
| --- | --- |
| Open Qwen vision models | Use a trainable checkpoint such as Qwen3-VL 2B or Qwen2.5-VL 3B. The [official Qwen training framework](https://github.com/QwenLM/Qwen3-VL/tree/main/qwen-vl-finetune) supports multimodal data. [Low-rank adaptation](https://huggingface.co/docs/peft/main/conceptual_guides/lora) keeps the base weights frozen and trains small weight updates. |
| Gemini | [Google Cloud supervised tuning](https://docs.cloud.google.com/gemini/platform/models/capabilities/tuning/supervised-tuning?hl=en) lists video data and Gemini 3.5 Flash-Lite among supported options. Check regional availability, data format and project access before launching. This does not establish tuning access for Gemini 4 Neon. |
| Claude | [Anthropic's API glossary](https://platform.claude.com/docs/en/about-claude/glossary) states that the Claude API does not currently offer fine-tuning. |
| GPT | [OpenAI's supervised tuning guide](https://developers.openai.com/api/docs/guides/supervised-fine-tuning) reports that the self-service API and dashboard closed on December 15, 2026. The GPT inference credentials used here do not provide that training path. |

We did not upload a fine-tuning dataset to a provider or change any of the twelve readers. The open checkpoints differ in size and inference precision. An inference-only quantized export is a poor starting point for a controlled tuning comparison. Use an original training-compatible checkpoint and save each adapter separately.

## The next controlled comparison

Start with one reader such as Qwen3-VL 2B. Freeze the visual tower and projection initially. Insert rank-8 LoRA updates in the language attention projections, then compare with a separate run that trains the multimodal projection. Those are proposed settings, not measured results.

1. Sample unlabeled, source-disjoint recordings across settings. Split by source before creating windows. Mix continuous clips, pauses, changing viewpoints, repeated events and occlusion. Keep entire video collections out of development.
2. Create supervision from observed order and correspondence. For example, hide a short interval and ask which of several views belongs there. Draw hard alternatives from the same recording, ensure unique matches, randomize option positions, and include ambiguous cases. Remove clocks, frame numbers and edit artifacts that reveal the answer. Verify on time-reversed and duplicated controls. These exercises test temporal representation, so still require a separate semantic evaluation.
3. Cross two readers (original and tuned) with two selectors (original and learned). Reuse exact image hashes for each reader pair. Match visual tokens, decoding and answer order. Log training cost, inference time and regressions on general image tasks.
4. Also present independently verified sufficient full-resolution views and event records. If both readers succeed on verified views but fail on selected images, focus on retrieval. If tuning improves accuracy on identical evidence across collections, the reader learned to use that evidence. If both fail despite sufficient views, isolate representation loss from language or premise errors before comparing architectures.

The 64 videos from this study are now evaluation history. Reserve a new, untouched set for the next confirmatory test. Self-supervision should never consume those test recordings during training.
