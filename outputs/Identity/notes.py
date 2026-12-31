from pathlib import Path
p=Path('README.md')
s=p.read_text(encoding='utf-8-sig').replace('python metrics.py\npython render.py','python metrics.py\npython reference.py\npython findings.py\npython render.py')
if '## Additional diagnostics' not in s:
    s+="""
## Additional diagnostics

* baseline_match.csv checks all 144 prior and current direct prompts and ordered image lists. Running baseline.py again requires the earlier Compare/runs folder. All returned model identifiers match. Hosted model output caps differ where needed for completion, particularly Gemini Neon. The new run uses a 16,384 token cap for Neon and parses explicit terminal choices. No final answers were unparseable. API models can still vary across requests.
* intervals.csv uses source frame numbers. Segments and DINO link indices in tracks and extra are relative to the per-video tracking offset. The stitched arrays use the verified starting index to address the target. Coordinates are in a 384 by 216 image on filmed clips and 160 by 160 after any center crop on rotating clips. Ranks 0, 1 and 2 run from left to right. In the viewer the chart follows the target in normalized tracker coordinates, including the center crop when used.
* adherence.csv counts observed agreement with the tracker and separates recovery, following a wrong estimate and overriding a correct estimate. Only the two memory conditions and their control display a revised path. The direct and tools rows compare endpoints after the fact.
* bias.csv includes macro recall across final positions and option-letter frequencies. changes.csv compares improvement over each run's own direct condition. reference.csv compares each method with fixed baselines and includes six-clip scene intervals. posthoc.csv is a retrospective simulation of a direct fallback. It reuses predictions and is separate from actual model inference.
* runs and control include 1,728 model responses. The hidden control appends 144 final answers to the 576 original final answers. Action counts and costs for the control cover the new final turn only. Trials list the associated actions inherited from evolution. Temporal intervals are tracker disagreements, not human-verified identity switches.
"""
p.write_text(s,encoding='utf8')
