from pathlib import Path
p=Path("audit.py")
s=p.read_text(encoding="utf-8-sig")
a,b=s.split("val=lines(",1)
p.write_text(a.replace("r['target']","r['answer']")+"val=lines("+b,encoding="utf8")
p=Path('bundle.py')
s=p.read_text(encoding='utf-8-sig').replace("'review.py'","'review.py','tidy.py','components.py','ship.py','progress.py','launch_remote.py','trial.py','main.md','conclusion.md','validation.md'")
p.write_text(s,encoding='utf8')
p=Path("design.md")
s=p.read_text(encoding="utf-8-sig").replace('Primary comparison: accuracy','The primary comparison measures the accuracy').replace('same two eight-frame sheets, visual tokens, prompt','same two eight-frame sheets, visual token budget, prompt')
p.write_text(s+"""
## Additional visual diagnostic

After seeing the held-out development results and before evaluating the 64 new recordings, we added a visual continuation check. The weights and primary comparison were already fixed. Use the 16 evenly spaced views, crop off the added clock strips and resize to 192 × 128. Take three views around each zero-based center 4, 8 and 11 with spacing one, then 6 and 9 with spacing two. The same three candidate views remain fixed for the forward and reversed context. One is the preceding view at that spacing, one the following view and one a farther distractor. We measure how often both continuations are right. The fixed rule uses only the last two context representations for extrapolation. A pixel control applies the same rule directly to RGB values and chooses the lowest mean squared error. Each clip supplies five pairs, so uncertainty is estimated by resampling whole clips.

## Checking for repeated footage

The original videos are checked by source ID and file hash. For an additional approximate screen, compare binary fingerprints of low-frequency DCT coefficients in opening frames for each new versus previous recording and each distinct pair of new recordings. Compare the closest five pairs and any with opening distance at most 0.26 at five positions spanning each video. This can miss edited excerpts. It does not exclude shared locations, actors or overlap with pretraining.
""",encoding="utf8")
