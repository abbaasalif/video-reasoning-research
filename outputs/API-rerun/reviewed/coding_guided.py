import cv2
import numpy as np

def fuse(frames):
    result = frames[0].copy()
    for frame in frames[1:]:
        result = cv2.add(result, frame)
    return result
