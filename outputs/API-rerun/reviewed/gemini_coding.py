import cv2
import numpy as np


def fuse(frames):
    result = np.zeros_like(frames[0])
    for frame in frames:
        mask = frame > 0
        result[mask] = frame[mask]
    return result
