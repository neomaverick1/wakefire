"""A coast that nobody ruled: the line between land and sea rounded and wandering, wet sand along it, a line of foam that follows it, shallow water in steps
going down into the dark. lay(T, land) paints it and returns where the sea is now, for the walls that keep him out of it."""
import numpy as np
from scipy import ndimage
import ground
from forge import fbm, hash2
ground.RAMPS.setdefault('sea', ground.hexes('#0c1838', '#13264f', '#1a3a70', '#255794', '#3f82ba', '#80badb', '#def4f6'))
ground.RAMPS.setdefault('crag', ground.hexes('#120e18', '#1f1824', '#32282f', '#4a3a3c', '#66524a', '#84705c', '#a28e72', '#beac8a', '#d8caa6'))
ground.SURF.update(sea='a', crag='c')


def soften(mask, r=9, seed=1, amp=4.0, wide=30.0):
    """The same land with its corners worn off and its sides not quite straight."""
    p = 24; m = np.pad(mask, p, mode='edge')
    d = ndimage.distance_transform_edt(m) - ndimage.distance_transform_edt(~m)
    d = ndimage.gaussian_filter(d, r * 0.55)[p:-p, p:-p]
    H, W = mask.shape; Y, X = np.mgrid[0:H, 0:W]
    return d + (fbm(X / wide, Y / wide, seed, 2) - 0.5) * 2 * amp > -0.6


def paint(T, sea, seed=7, deep=36.0):
    """The sea itself: flat blues in steps going down into the dark, a line of foam that follows the land, a broken ring outside it, a few long low swells."""
    d = ndimage.distance_transform_edt(sea); X, Y = T.xx, T.yy
    n = (fbm(X / 22.0, Y / 16.0, T.seed + seed, 2) - 0.5) * min(6.0, deep * 0.20)
    for lim, tone in ((1e9, 1.0), (deep * 0.85, 2.0), (deep * 0.46, 3.0), (deep * 0.19, 4.0)):
        T.put(sea & (d + n < lim), 'sea', tone, -1.2)
    if deep > 20:
        sw = sea & (d > deep * 0.72) & (np.abs(((Y + 5 * np.sin(X / 23.0 + T.seed)) / 15.0 + (fbm(X / 80.0, Y / 40.0, T.seed + seed + 5, 2) - 0.5) * 2.0) % 1.0 - 0.5) < 0.035) & (hash2(X // 19, Y // 9, T.seed + 3) > 0.52)
        T.put(sw, 'sea', 2.0, -1.2)
        ring = sea & (np.abs(d + n * 0.4 - 9.0) < 0.62) & (hash2(X // 9, Y // 7, T.seed + 3) > 0.34); T.put(ring, 'sea', 5.0, -1.1)
    T.put(sea & (d > 1.5) & (d <= 2.7), 'sea', 5.0, -1.0); T.put(sea & (d <= 1.5), 'sea', 6.0, -0.9)


def lay(T, land, seed=1, wet='beach', hard=None):
    """land: where it is dry. hard: a mask of what has no beach (a cliff, a quay): the water meets it with foam and nothing else."""
    sea = ~land; paint(T, sea, seed)
    e = ndimage.distance_transform_edt(land)
    beach = land if hard is None else land & ~hard
    if wet in T.names:
        on = beach & (T.rid == T.ramp(wet))
        T.put(on & (e <= 4.5), wet, 2.6, -0.1); T.put(on & (e <= 1.4), wet, 1.4, -0.2)
    return sea


def fall(T, rock, sea, seed=5, steps=5):
    """A cliff looked down on from over its edge (its face is turned away from us, to the side): ledges one under the other, each with a lit lip, a face that falls
    away from it, a black line where the next begins; broken across into blocks. rock: all of it, from the grass to the water."""
    X, Y = T.xx, T.yy
    up = ndimage.distance_transform_edt(rock | sea); down = ndimage.distance_transform_edt(~sea)
    k = up / (up + down + 1e-6)
    k = np.clip(k + (fbm(X / 26.0, Y / 22.0, T.seed + seed, 2) - 0.5) * 0.20 + (hash2(Y // 7, X // 40, T.seed + seed + 9) - 0.5) * 0.035, 0, 0.9999)
    cut = np.array([0.0, 0.17, 0.37, 0.58, 0.80, 1.0]) if steps == 5 else np.linspace(0, 1, steps + 1)
    b = np.searchsorted(cut, k, side='right') - 1; f = (k - cut[b]) / (cut[b + 1] - cut[b])
    # the blocks along each ledge
    L = 13 + (hash2(b, 3, T.seed + seed) * 9).astype(int); yy = Y + (hash2(b, 5, T.seed + seed) * 40).astype(int) + np.round((f - 0.3) * 3).astype(int)
    blk = yy // L; r = yy % L; wid = L - (hash2(blk, b, T.seed + seed + 2) * 5).astype(int); crack = (r == 0) | (r == wid)
    j = (hash2(blk * 2 + (r > wid), b + 11, T.seed + seed + 4) - 0.5) * 1.3
    lip = f < 0.40
    tone = np.where(lip, 7.0 - 0.75 * b, 4.9 - 0.62 * b - 1.2 * (f - 0.4)) + j * np.where(lip, 0.5, 1.0)
    tone = np.where(f < 0.12, tone + 0.9, tone)
    tone = np.where(crack & ~(f < 0.2), tone - 2.2, tone)
    T.put(rock, 'crag', tone, np.where(lip, 0.6, 0.0))
    d = ndimage.distance_transform_edt(rock)
    edge = rock & ((np.roll(b, -1, 1) > b) | (np.roll(b, -1, 0) > b)); T.tone[edge] = 0.6; T.hgt[edge] = -0.3
    T.tone[rock & (up <= 1.5)] = 1.0                                       # (the line under the grass that hangs over it)
    # what grows on the ledges
    g = rock & lip & (b >= 1) & (b <= 3) & (fbm(X / 9.0, Y / 9.0, T.seed + seed + 6, 2) > 0.70) & (f > 0.06)
    name = 'mead' if 'mead' in T.names else 'grass'
    T.put(g, name, 3.0, 0.4); T.tone[g & ~np.roll(g, 1, 0)] = 5.0; T.tone[g & ~np.roll(g, -1, 0)] = 1.5
