**The self-evolving harness has yet to show a reliable gain.** It scored 55/144 compared with 52/144 direct. It fixed 21 wrong answers and spoiled 18 correct ones. The difference was +2.08 percentage points with a clip-resampled 95% interval of −8.33 to +11.81. A single change in how the parser handled a calibration response moved the result by the same three answers as the entire measured advantage. The corrected and earlier traces are both available.

**The effect depended on the scene.** Relative to direct, evolution gained five answers on rotating tables and lost two on real clips. Excluding the two previously demonstrated videos, the score went from 39/120 to 45/120. A particularly difficult real clip was R10, where just 1/12 checkpoints answered correctly with evolution. Nine of those trials contained a lost track.

**Tracking and action selection deserve attention first.** The evolved runs lost 102 of 131 selected tracks. Another 27 of 144 trials requested the same temporal window twice. Muse Glimmer scored 4/12 across all conditions despite choosing 24 tracks in each assisted condition. Twenty of those tracks were lost in each condition. Qwen4 scored best with tools only (6/12), while Qwen3-VL scored best with memory and adaptive sampling (6/12). In this panel, always responding Right also scores 6/12.

**Recommendation.** Keep direct and tools-only baselines in future experiments. Prioritize verifying the initial object, recovering after loss and balancing spatial targets. The current evidence does not justify enabling self-evolution by default.

[Explore the selected images and original clips · local archive](../../evidence/LOCAL.md) · [Review the per-model changes](changes.csv) · [Check the parser sensitivity](replays.csv)
