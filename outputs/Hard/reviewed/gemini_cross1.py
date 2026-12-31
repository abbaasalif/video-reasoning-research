import cv2
import numpy as np


def solve(frames):
    r_signs, b_signs = [], []
    for f in frames:
        # Yellow has high R and G, low B. Red has high R, low G/B. Blue has high B, low R/G.
        # Signed channel differences to reject yellow (R-G and B-R)
        r_mask = (
            f[:, :, 2].astype(int)
            - f[:, :, 1].astype(int)
            - f[:, :, 0].astype(int)
            > 40
        )
        b_mask = (
            f[:, :, 0].astype(int)
            - f[:, :, 2].astype(int)
            - f[:, :, 1].astype(int)
            > 40
        )

        r_pts = np.argwhere(r_mask)
        b_pts = np.argwhere(b_mask)

        r_x = np.mean(r_pts[:, 1]) if len(r_pts) > 0 else 128.0
        b_x = np.mean(b_pts[:, 1]) if len(b_pts) > 0 else 128.0

        r_signs.append(1 if r_x > 128 else (-1 if r_x < 128 else 0))
        b_signs.append(1 if b_x > 128 else (-1 if b_x < 128 else 0))

    r_first, b_first = float("inf"), float("inf")
    for i in range(1, len(frames)):
        if (
            r_signs[i] != r_signs[0]
            and r_signs[i] != 0
            and r_signs[0] != 0
            and r_first == float("inf")
        ):
            r_first = i
        if (
            b_signs[i] != b_signs[0]
            and b_signs[i] != 0
            and b_signs[0] != 0
            and b_first == float("inf")
        ):
            b_first = i

    return "RED" if r_first < b_first else "BLUE"
