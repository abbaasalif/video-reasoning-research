import cv2
import numpy as np

def solve(frames):
    h, w = frames[0].shape[:2]
    result = np.zeros((h, w, 3), dtype=np.uint8)
    mask = np.zeros((h, w), dtype=bool)
    
    for frame in frames:
        # Find non-black pixels in this frame
        gray = np.any(frame > 0, axis=2)
        # Update result where we have new non-black pixels (or any pixels)
        result[gray] = frame[gray]
        mask |= gray
    
    return result
