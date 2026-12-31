import cv2
import numpy as np

def fuse(frames):
    h, w = frames[0].shape[:2]
    masks = [(f.sum(axis=2) > 0).astype(np.uint8) for f in frames]

    # Build overlap scores between quadrant hypotheses
    quads = [
        (slice(0, h//2), slice(0, w//2)),  # TL
        (slice(0, h//2), slice(w//2, w)),  # TR
        (slice(h//2, h), slice(0, w//2)),  # BL
        (slice(h//2, h), slice(w//2, w)),  # BR
    ]

    # Score each frame against each quadrant by how much of the visible area falls there
    scores = np.zeros((4, 4), dtype=np.float32)
    for i, m in enumerate(masks):
        for j, (ys, xs) in enumerate(quads):
            scores[i, j] = m[ys, xs].mean()

    # Best assignment of frames to quadrants
    from itertools import permutations
    best_perm = max(permutations(range(4)), key=lambda p: sum(scores[i, p[i]] for i in range(4)))

    out = np.zeros_like(frames[0])
    for i, q in enumerate(best_perm):
        ys, xs = quads[q]
        out[ys, xs] = frames[i][ys, xs]

    return out
