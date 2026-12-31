import cv2
import numpy as np

def solve(frames):
    prev = {"RED": None, "BLUE": None}
    cross = {"RED": None, "BLUE": None}

    for i, f in enumerate(frames):
        b = f[:, :, 0].astype(np.int16)
        g = f[:, :, 1].astype(np.int16)
        r = f[:, :, 2].astype(np.int16)

        red_mask = (r > 80) & (r > g + 40) & (r > b + 40)
        blue_mask = (b > 80) & (b > g + 40) & (b > r + 40)

        for name, mask in (("RED", red_mask), ("BLUE", blue_mask)):
            if mask.any():
                m = cv2.moments(mask.astype(np.uint8), binaryImage=True)
                cx = m["m10"] / m["m00"] if m["m00"] else None
            else:
                cx = None

            if cx is None:
                continue
            side = cx < 128
            if prev[name] is not None and side != prev[name] and cross[name] is None:
                cross[name] = i
            prev[name] = side

    if cross["RED"] is None:
        return "BLUE"
    if cross["BLUE"] is None:
        return "RED"
    return "RED" if cross["RED"] < cross["BLUE"] else "BLUE"
