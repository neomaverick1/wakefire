"""sand the same way: one flat colour, a second just off it in long low shapes, a few short ripples in families, nothing drawn all over"""
import numpy as np
from forge import fbm
import ground, ground3
ground.RAMPS.setdefault('beach', ground.hexes('#5c4230', '#84603c', '#aa8250', '#c39a62', '#d2ac70', '#debc80', '#ecd098', '#fcecba'))
ground.SURF.update(beach='s')


def sand(T, mask, seed=6, base=5):
    X, Y = T.xx, T.yy
    T.put(mask, 'beach', float(base), 0.0)
    n = fbm(X / 60.0, Y / 20.0, T.seed + seed, 2)
    T.put(ground3.blades(T, n < 0.36, seed + 1, 1, 1) & mask, 'beach', base - 1.0, -0.1)
    T.put(ground3.blades(T, n > 0.66, seed + 2, 1, 1) & mask, 'beach', base + 0.9, 0.1)
    rng = np.random.default_rng(T.seed + seed); area = mask.sum() / 256.0
    for _ in range(int(area * 0.10)):
        cx, cy = int(rng.integers(8, T.W - 24)), int(rng.integers(6, T.H - 14))
        if not mask[cy - 4:cy + 12, cx - 4:cx + 20].all(): continue
        for k in range(int(rng.integers(2, 4))):
            x, y, w = cx + int(rng.integers(-3, 4)), cy + k * 3, int(rng.integers(6, 13))
            for i in range(w):
                yy = y + (1 if i < 2 or i > w - 3 else 0)
                if 0 <= x + i < T.W and mask[yy, x + i]: T.tone[yy, x + i] = base - 1.6; T.hgt[yy, x + i] = -0.25
