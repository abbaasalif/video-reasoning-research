import cv2
import numpy as np

def solve(frames):
    red_centers = []
    blue_centers = []
    
    for frame in frames:
        # Create masks for red and blue disks
        # Red: high R, low G, low B
        red_mask = (frame[:,:,2] > 150) & (frame[:,:,1] < 100) & (frame[:,:,0] < 100)
        # Blue: high B, low G, low R
        blue_mask = (frame[:,:,0] > 150) & (frame[:,:,1] < 100) & (frame[:,:,2] < 100)
        
        def get_center(mask):
            # Use morphological opening to remove small distractors
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
            cleaned = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, kernel)
            contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not contours:
                return None
            largest = max(contours, key=cv2.contourArea)
            if cv2.contourArea(largest) < 100:
                return None
            M = cv2.moments(largest)
            if M['m00'] == 0:
                return None
            cx = M['m10'] / M['m00']
            return cx
        
        red_centers.append(get_center(red_mask))
        blue_centers.append(get_center(blue_mask))
    
    line_x = 128.0
    
    def first_crossing_frame(centers):
        valid = [(i, c) for i, c in enumerate(centers) if c is not None]
        if len(valid) < 2:
            return None
        for k in range(len(valid) - 1):
            i0, c0 = valid[k]
            i1, c1 = valid[k+1]
            # Check if line_x is crossed between these two frames
            if (c0 - line_x) * (c1 - line_x) <= 0:
                # Interpolate crossing frame index
                if c1 == c0:
                    return i0
                t = (line_x - c0) / (c1 - c0)
                return i0 + t * (i1 - i0)
        return None
    
    red_cross = first_crossing_frame(red_centers)
    blue_cross = first_crossing_frame(blue_centers)
    
    if red_cross is None and blue_cross is None:
        return "RED"
    if red_cross is None:
        return "BLUE"
    if blue_cross is None:
        return "RED"
    
    return "RED" if red_cross <= blue_cross else "BLUE"
