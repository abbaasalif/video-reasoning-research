import cv2
import numpy as np

def solve(frames):
    def get_centroids(frame):
        b, g, r = frame[:,:,0], frame[:,:,1], frame[:,:,2]
        
        # Signed differences to isolate colors
        # Red: r high, g low, b low → r - max(g,b)
        # Blue: b high, r low, g low → b - max(r,g)
        # Yellow has high r AND g, so red_score will be low for yellow
        
        red_score = r.astype(np.int16) - np.maximum(g, b).astype(np.int16)
        blue_score = b.astype(np.int16) - np.maximum(r, g).astype(np.int16)
        
        red_mask = (red_score > 50).astype(np.uint8)
        blue_mask = (blue_score > 50).astype(np.uint8)
        
        def centroid_x(mask):
            cols = np.where(mask.any(axis=0))[0]
            if len(cols) == 0:
                return None
            weights = mask[:, cols].sum(axis=0).astype(np.float64)
            return float(np.average(cols, weights=weights))
        
        return centroid_x(red_mask), centroid_x(blue_mask)
    
    red_sides = []
    blue_sides = []
    
    for frame in frames:
        rx, bx = get_centroids(frame)
        red_sides.append(None if rx is None else (rx < 128))
        blue_sides.append(None if bx is None else (bx < 128))
    
    def first_cross_frame(sides):
        prev = None
        for i, s in enumerate(sides):
            if s is None:
                continue
            if prev is None:
                prev = s
                prev_i = i
            elif s != prev:
                return i
        return None
    
    red_cross = first_cross_frame(red_sides)
    blue_cross = first_cross_frame(blue_sides)
    
    if red_cross is None and blue_cross is None:
        return "RED"
    if red_cross is None:
        return "BLUE"
    if blue_cross is None:
        return "RED"
    return "RED" if red_cross <= blue_cross else "BLUE"
