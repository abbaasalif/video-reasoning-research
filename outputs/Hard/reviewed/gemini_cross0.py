import cv2
import numpy as np


def solve(frames):
    red_cross_t, blue_cross_t = 999, 999
    for t, frame in enumerate(frames):
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        r_mask = cv2.inRange(hsv, np.array([0, 150, 150]), np.array([10, 255, 255]))
        b_mask = cv2.inRange(
            hsv, np.array([100, 150, 150]), np.array([140, 255, 255])
        )

        for mask, name in [(r_mask, "RED"), (b_mask, "BLUE")]:
            M = cv2.moments(mask)
            if M["m00"] > 100:
                cx = M["m10"] / M["m00"]
                if name == "RED" and red_cross_t == 999 and cx >= 128:
                    red_cross_t = t
                elif name == "BLUE" and blue_cross_t == 999 and cx >= 128:
                    blue_cross_t = t

    return "RED" if red_cross_t <= blue_cross_t else "BLUE"
