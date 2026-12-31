import cv2
import numpy as np


def solve(frames):
    out = np.zeros_like(frames[0])
    for f in frames:
        out = np.where(f > 0, f, out)
    return out
