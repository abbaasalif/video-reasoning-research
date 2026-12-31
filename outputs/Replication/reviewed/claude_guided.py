import numpy as np

def fuse(frames):
    result = frames[0].copy()
    for frame in frames[1:]:
        result = np.bitwise_or(result, frame)
    return result
