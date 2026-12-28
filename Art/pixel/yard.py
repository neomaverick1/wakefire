"""Swept ground among grass: a yard, a drill square, a market. No ruler was near it: its corners are round, its edge wanders a little,
the grass stands up over the near side of it and hangs over the far one. Where it meets a street or a wall it simply goes under."""
import numpy as np
from scipy import ndimage


def yard(T, mask, seed=3, ramp='dust', base=3.7, wander=5.0):
    import ground3
    from forge import fbm, hash2
    X, Y = T.xx, T.yy
    r = 11; yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; disk = np.hypot(yy, xx) <= r
    P = 2 * r
    m = ndimage.binary_opening(np.pad(mask, P, mode='edge'), structure=disk)[P:-P, P:-P] & mask
    d = np.minimum(ndimage.distance_transform_edt(np.pad(m, P, mode='edge'))[P:-P, P:-P], 60)
    m = m & (d + (fbm(X / 27.0, Y / 19.0, T.seed + seed, 2) - 0.5) * 2.0 * wander > wander * 0.55)
    # what grass is it that stands round it
    out = ndimage.binary_dilation(m, iterations=4) & ~m
    ids, n = np.unique(T.rid[out], return_counts=True)
    names = {T.ramp(k): k for k in ('mead', 'sern', 'lawn', 'grass')}
    grass = next((names[i] for i in ids[np.argsort(-n)] if i in names), 'mead')
    m = ground3.way(T, m, seed, ramp, base, grass, 3, 0.0)
    # the strokes of the broom, long and nearly level, bowed the way an arm goes: none near the edge
    s = T.seed + seed; e = np.minimum(ndimage.distance_transform_edt(m), 60)
    col, row = X // 23, Y // 6
    k = hash2(col, row, s + 5); at = (X - col * 23) - np.floor(k * 9); bow = np.floor((at - 6) ** 2 / 26.0)
    stroke = (at >= 0) & (at < 13) & ((Y - row * 6) == 1 + bow) & (k > 0.88) & (e > 7)
    T.put(m & stroke, ramp, base - 1.0, -0.12)
    return m
