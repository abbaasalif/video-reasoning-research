import cv2
import numpy as np

def solve(frames):
    acc = np.zeros_like(frames[0], dtype=np.uint8)
    for f in frames:
        mask = np.any(f != 0, axis=2)
        acc[mask] = f[mask]
    return acc
