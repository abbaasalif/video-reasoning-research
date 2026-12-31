import cv2
import numpy as np


def fuse(frames):
    return np.maximum.reduce(frames)
