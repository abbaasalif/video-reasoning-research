import cv2
import numpy as np

def solve(frames):
    h, w, _ = frames[0].shape
    n = len(frames)
    cells = []

    for y in range(h):
        for x in range(w):
            vals = np.array([f[y, x] for f in frames], dtype=np.uint8)
            if np.any(vals != 0):
                cells.append((y, x, vals))

    if not cells:
        return np.zeros((h, w, 3), dtype=np.uint8)

    best_tile = None
    best_score = -1

    for tile in range(1, 129):
        if h % tile or w % tile:
            continue
        gh, gw = h // tile, w // tile
        score = 0
        ok = True
        for by in range(gh):
            for bx in range(gw):
                ys, ye = by * tile, (by + 1) * tile
                xs, xe = bx * tile, (bx + 1) * tile
                patch_vals = []
                for y in range(ys, ye):
                    for x in range(xs, xe):
                        v = np.array([f[y, x] for f in frames], dtype=np.uint8)
                        nz = v[np.any(v != 0, axis=1)]
                        if len(nz):
                            patch_vals.append(tuple(map(int, nz[0])))
                if patch_vals:
                    c = max(set(patch_vals), key=patch_vals.count)
                    score += sum(1 for p in patch_vals if p == c)
                else:
                    ok = False
        if score > best_score and ok:
            best_score = score
            best_tile = tile

    if best_tile is None:
        best_tile = 1

    tile = best_tile
    gh, gw = h // tile, w // tile
    out = np.zeros((h, w, 3), dtype=np.uint8)

    for by in range(gh):
        for bx in range(gw):
            ys, ye = by * tile, (by + 1) * tile
            xs, xe = bx * tile, (bx + 1) * tile
            pix = []
            for y in range(ys, ye):
                for x in range(xs, xe):
                    v = np.array([f[y, x] for f in frames], dtype=np.uint8)
                    nz = v[np.any(v != 0, axis=1)]
                    if len(nz):
                        pix.append(tuple(map(int, nz[0])))
            if pix:
                c = np.array(max(set(pix), key=pix.count), dtype=np.uint8)
                out[ys:ye, xs:xe] = c

    return out
