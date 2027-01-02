"""A hole with a broken edge. A drop in the floor is boxed on a straight grid (dkit.PIT), but nobody ever fell through a floor along a ruler: the paving round
it has gone in shards, a few of them still hanging over, a few more gone than had to go. Two drops that touch are one hole. What is boxed does not change."""
import numpy as np
from scipy.ndimage import distance_transform_edt, binary_erosion
import region_art as G
from forge import RAMPS, hash2

IN, OUT = 5.0, 3.4              # how far a shard may hang over the hole, and how far past its line the floor may be gone
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def shards(h, w, ox, oy, seed, step=8):
    """Which shard of the paving every dot belongs to, and where the middles of them are: a loose grid of points, the nearest one wins."""
    Y, X = np.mgrid[0:h, 0:w]; X = X + ox; Y = Y + oy
    c0, r0 = X // step, Y // step; best = np.full((h, w), 1e9); num = np.zeros((h, w), np.int64); cx = np.zeros((h, w)); cy = np.zeros((h, w))
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            c, r = c0 + dc, r0 + dr
            px = (c + 0.12 + 0.76 * hash2(c, r, seed)) * step; py = (r + 0.12 + 0.76 * hash2(c, r, seed + 9)) * step
            d = (X + 0.5 - px) ** 2 + (Y + 0.5 - py) ** 2; on = d < best
            best = np.where(on, d, best); num = np.where(on, r * 100003 + c, num); cx = np.where(on, px, cx); cy = np.where(on, py, cy)
    return num, cx, cy


def outline(floor, rect, ox, oy, seed, straight=None):
    """The hole as it is seen: the boxes of it (rect) less the shards that hang over them, and the shards beside them that have gone too. floor: where there is
    floor to break, the boxes included; straight: where the edge has to stay as it was cut (a bridge lands on it)."""
    beside = floor & ~rect
    if straight is not None: beside = beside & ~straight
    if not beside.any(): return rect.copy()
    near = distance_transform_edt(~beside); away = distance_transform_edt(~rect)
    num, cx, cy = shards(*rect.shape, ox, oy, seed)
    ix = np.clip((cx - ox).astype(int), 0, rect.shape[1] - 1); iy = np.clip((cy - oy).astype(int), 0, rect.shape[0] - 1)
    dist = np.where(rect, near, -away)[iy, ix]                       # (how deep in the hole the middle of the dot's own shard is)
    luck = hash2(num % 100003, num // 100003, seed + 5)
    gone = dist > -2.6 + 6.0 * luck
    hole = np.where(rect, (near > IN) | gone, beside & (away <= OUT) & gone)
    if straight is not None: hole = np.where(straight, rect, hole)
    # (no crumb of floor hangs on nothing, and no dot of the hole stands in the floor by itself)
    for _ in range(2):
        n = sum(np.roll(hole, s, a).astype(int) for a in (0, 1) for s in (1, -1))
        hole = np.where(hole & (n <= 1), False, np.where(~hole & (n >= 3) & (rect | beside), True, hole))
    return hole


def cracks(rgb, floor, hole, ox, oy, seed):
    """The paving that is still there, close to the edge: the lines between its shards, dark, and fewer the further off."""
    num, _, _ = shards(*hole.shape, ox, oy, seed); d = distance_transform_edt(~hole)
    line = (num != np.roll(num, 1, 1)) | (num != np.roll(num, 1, 0))
    k = np.where(line & floor & ~hole & (d < 9), 1 - 0.46 * np.clip(1.25 - d / 9.0, 0, 1) * (hash2(num % 1009, num // 1009, seed + 3) > 0.35), 1.0)
    return (rgb * k[..., None]).astype(np.uint8)


def paint(rgb, hole, ox, oy, base, stone, seed):
    """Looking down into it from the south: its far side, course under course, going down until there is no light on it; then nothing. All there is of the near side
    is its edge, with the light on it."""
    rp = np.array([c[:3] for c in RAMPS[stone]], float); top_ = len(rp) - 1; h, w = hole.shape
    Y, X = np.mgrid[0:h, 0:w]; X = X + ox; Y = Y + oy
    v = np.zeros((h, w), int); below = np.zeros((h, w), int)
    for y in range(1, h): v[y] = np.where(hole[y] & hole[y - 1], v[y - 1] + 1, 0)
    for y in range(h - 2, -1, -1): below[y] = np.where(hole[y] & hole[y + 1], below[y + 1] + 1, 0)
    run = v + below + 1; face = np.clip((run * 0.62).astype(int), 10, 40)
    bh, bw = 7, 15; q = Y - base - 3; row = q // bh; off = (row % 2) * (bw // 2); col = (X + off) // bw; a, b = (X + off) % bw, q % bh
    t = np.clip((v - 3) / face.astype(float), 0, 1)
    tone = 4.1 * (1 - t) ** 1.15 - 0.55 + (hash2(col, row, seed) - 0.5) * 0.9 * (1 - t)
    tone = np.where(b == 0, tone + 0.8 * (1 - t), tone); tone = np.where((b == bh - 1) | (a == bw - 1), tone - 1.4, tone)
    tone = np.where(v < 5, tone - 1.2, tone)
    lev = np.floor(tone + 0.42 + B4[Y & 3, X & 3] * 0.28).astype(int)
    out = rgb.copy(); out[hole] = G.DEEP[:3]
    on = hole & (v >= 3) & (v < 3 + face) & (lev >= 0); out[on] = rp[np.clip(lev, 0, top_)][on]
    def put(where, c): out[hole & where] = c
    put(v == 0, rp[min(top_, 5)]); put(v == 1, rp[min(top_, 4)]); put(v == 2, rp[1])
    side = ~np.roll(hole, 1, 1) | ~np.roll(hole, -1, 1); put(side & (v > 1), rp[1])
    put(below == 0, rp[min(top_, 5)]); put(below == 1, rp[min(top_, 4)]); put(below == 2, (6, 4, 12))
    deep = hole & (v >= 3) & (below >= 3) & ~side
    return out, deep


def cut(F, rm, rects, stone, seed, keep=()):
    """The rooms' own call (dkit.Floor.pit): every drop of the room that touches this one is cut again with it, out of the floor as it was before any of them."""
    g, m = F.g, F.m; M = 12
    x0 = min(r[0] for r in rects) - M; y0 = min(r[1] for r in rects) - M; x1 = max(r[2] for r in rects) + M; y1 = max(r[3] for r in rects) + M
    X0, Y0 = rm.p(x0, y0); X1, Y1 = rm.p(x1, y1); X0, Y0 = max(0, X0), max(0, Y0); X1, Y1 = min(g.a.shape[1], X1), min(g.a.shape[0], Y1)
    s = (slice(Y0, Y1), slice(X0, X1)); h, w = Y1 - Y0, X1 - X0
    if getattr(F, '_was', None) is None: F._was = [g.a.copy(), m.ground_n.copy(), np.zeros(g.a.shape[:2], bool)]
    a0, n0, cutout = F._was; fresh = ~cutout[s]                       # (what is not hole yet is the floor as it is by now)
    a0[s][fresh] = g.a[s][fresh]; n0[s][fresh] = m.ground_n[s][fresh]
    Y, X = np.mgrid[Y0:Y1, X0:X1]; X = X - rm.ox; Y = Y - rm.oy
    def inside(r): return (X >= r[0]) & (X < r[2]) & (Y >= r[1]) & (Y < r[3])
    floor = np.zeros((h, w), bool)
    for r in (rm.floor or [(16, 48, rm.w - 16, rm.h - 16)]): floor |= inside(r)
    rect = np.zeros((h, w), bool); straight = np.zeros((h, w), bool)
    for r in rects: rect |= inside(r)
    for r in keep: straight |= inside(r)
    hole = outline(floor | rect, rect, X0, Y0, seed, straight)
    rgb = cracks(a0[s][..., :3], floor & ~straight, hole, X0, Y0, seed)
    rgb, deep = paint(rgb, hole, X0, Y0, rm.oy + min(r[1] for r in rects), stone, seed)
    g.a[s][..., :3] = rgb
    nn = n0[s].copy(); nn[hole] = (128, 128, 255, 1); nn[deep] = (128, 128, 255, 3); m.ground_n[s] = nn
    cutout[s] |= hole
