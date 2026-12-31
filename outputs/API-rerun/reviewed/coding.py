import cv2
import numpy as np

def fuse(frames):
    result = np.zeros_like(frames[0])
    for frame in frames:
        mask = np.any(frame > 0, axis=2)
        result[mask] = frame[mask]
    return result
