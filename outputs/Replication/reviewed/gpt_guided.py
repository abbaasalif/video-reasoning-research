import cv2
import numpy as np

def fuse(frames):
    out = frames[0].copy()
    for f in frames[1:]:
        out = cv2.max(out, f)
    return out
