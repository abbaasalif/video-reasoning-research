import cv2
import numpy as np

def solve(frames):
    result = np.zeros_like(frames[0])
    for frame in frames:
        result = np.maximum(result, frame)
    return result
