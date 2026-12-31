import cv2
import numpy as np

def solve(frames):
    h, w = frames[0].shape[:2]
    xs = np.arange(w, dtype=np.int32)
    y0 = int(h * 0.55)

    def center_x(mask):
        ys, xs_ = np.where(mask)
        if xs_.size == 0:
            return None
        return float(xs_.mean())

    reds, blues, ys = [], [], []
    for f in frames:
        b, g, r = cv2.split(f)
        red_mask = (r > 120) & (r > g + 40) & (r > b + 40)
        blue_mask = (b > 120) & (b > g + 40) & (b > r + 40)

        red_mask = cv2.morphologyEx(red_mask.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        blue_mask = cv2.morphologyEx(blue_mask.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))

        num_r, lab_r, stats_r, cen_r = cv2.connectedComponentsWithStats(red_mask, 8)
        num_b, lab_b, stats_b, cen_b = cv2.connectedComponentsWithStats(blue_mask, 8)

        def best_center(num, stats, cen):
            best = None
            best_area = 0
            for i in range(1, num):
                area = stats[i, cv2.CC_STAT_AREA]
                if area > best_area:
                    best_area = area
                    best = cen[i]
            return None if best is None else best[0]

        reds.append(best_center(num_r, stats_r, cen_r))
        blues.append(best_center(num_b, stats_b, cen_b))

    def first_cross(xs_list):
        vals = np.array(xs_list, dtype=np.float32)
        valid = np.isfinite(vals)
        if valid.sum() < 2:
            return None
        t = np.arange(len(vals), dtype=np.float32)
        side = vals - 128.0
        for i in range(len(vals) - 1):
            if not valid[i] or not valid[i + 1]:
                continue
            if side[i] == 0:
                return i
            if side[i] * side[i + 1] <= 0:
                a, b = vals[i], vals[i + 1]
                if a == b:
                    return i
                alpha = (128.0 - a) / (b - a)
                return i + float(np.clip(alpha, 0.0, 1.0))
        return None

    tr = first_cross(reds)
    tb = first_cross(blues)
    return "RED" if tr is not None and (tb is None or tr < tb) else "BLUE"
