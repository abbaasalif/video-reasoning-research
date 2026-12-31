import cv2
import numpy as np

def fuse(frames):
    if not frames:
        raise ValueError("frames must contain at least one image")
    stacked = np.stack([np.asarray(frame, dtype=np.uint8) for frame in frames], axis=0)
    fused = np.maximum.reduce(stacked)
    return cv2.convertScaleAbs(fused)
