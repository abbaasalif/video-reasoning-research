import cv2
import numpy as np


def solve(frames):
    return np.maximum.reduce(frames)
