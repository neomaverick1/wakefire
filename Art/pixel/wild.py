"""Open country: the ground outside the towns, that nobody keeps.

meadow()    grass in three or four greens, dry where the sun gets it, growing in tufts and drifts, flowers where they like
track()     a way worn into it by feet: eaten at the edges, pale down the middle, stones coming up through it
fieldwall() a terrace wall of field stones, no two alike, a row of flat ones on top, something growing out of it
crag()      living rock: shoulders and clefts, grass hanging over the edge
and the small things that make a hillside: ferns at the foot of a wall, fallen leaves under a tree, boulders with moss on."""
import math
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from scipy import ndimage
import forge
import town
from forge import Model, M, hash2, fbm, m_mottle, m_clumps

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
TAU = 2 * math.pi


def rnd(seed):
    return np.random.default_rng(seed)


# ------------------------------------------------------------------ drawn by hand: a tuft of grass, a flower, a stone
_G = {'.': None, 'l': 2.0, 'm': 1.0, 'n': 0.4, 'd': -1.1}
TUFTS = [
    ["..l...l..", ".ml.l.ml.", ".mm.lm.m.", "..mmlmm..", "..dnmmd..", "...ddd..."],
    [".l..l....", ".m.lm.l..", "..mlmm...", "..dnmd...", "...dd....", "........."],
    ["...l.....", ".l.l..l..", ".m.ml.m.l", ".mmml.mml", "..mmmlmm.", "..dnmmnd.", "...dddd.."],
    ["....l....", "..l.m.l..", "..mlmml..", "...mmm...", "...dnd...", "........."],
    [".........", "...l.....", ".l.m.l...", ".mlmlm...", "..dnd....", "........."],
]


def _stamp(glyphs, w, h):
    t = np.full((len(glyphs), h, w), np.nan)
    for k, g in enumerate(glyphs):
        for j, row in enumerate(g[:h]):
            for i, c in enumerate(row[:w]):
                if _G.get(c) is not None:
                    t[k, j, i] = _G[c]
    return t


TUFT = _stamp(TUFTS, 9, 7)


def _cells(T, cw, ch, seed, jx, jy):
    """A jittered grid: for every pixel its cell, and where it lies in the picture that cell may carry."""
    X, Y = T.xx, T.yy
    row = Y // ch
    xx = X + (row % 2) * (cw // 2)
    col = xx // cw
    a = xx - col * cw - np.floor(hash2(col, row, T.seed + seed) * jx).astype(int)
    b = Y - row * ch - np.floor(hash2(col, row, T.seed + seed + 1) * jy).astype(int)
    return col, row, a, b


def tufts(T, mask, dens, seed=1, lift=0.0, cw=13, ch=10, ramp=None, base=2.4):
    """Tufts of grass over a mask, as thick as dens says (0..1, a number or a picture)."""
    col, row, a, b = _cells(T, cw, ch, seed, cw - 9, ch - 7 + 1)
    pick = hash2(col, row, T.seed + seed + 2)
    # what the ground is like in the middle of the cell decides for the whole of it
    if isinstance(dens, np.ndarray):
        cy = np.clip(row * ch + ch // 2, 0, T.H - 1); cx = np.clip(col * cw - (row % 2) * (cw // 2) + cw // 2, 0, T.W - 1)
        dens = dens[cy, cx]; ok = mask[cy, cx]
    else:
        ok = mask
    on = mask & ok & (pick < dens) & (a >= 0) & (a < 9) & (b >= 0) & (b < 7)
    k = (hash2(col, row, T.seed + seed + 3) * len(TUFT)).astype(int)
    v = np.full(mask.shape, np.nan)
    v[on] = TUFT[k[on], b[on], a[on]]
    hit = on & ~np.isnan(v)
    if ramp:                                    # something else's ground: the tuft brings its own colour
        T.rid[hit] = T.ramp(ramp); T.tone[hit] = base
    T.tone[hit] += v[hit] + lift
    T.hgt[hit] += np.where(v[hit] > 0, 0.7, 0.0)
    return hit


def meadow(T, mask, seed=1, ramp='lawn', base=3.0, dry='dry', dryness=0.67, bare=0.80, thick=0.5, flowers='wy', stones=0.10, soil='earth', bloom=0.60):
    """Grass that has been left to itself. dryness, bare: above what level of the noise it goes yellow, and goes altogether."""
    X, Y = T.xx, T.yy
    s = T.seed + seed
    dith = BAYER[Y % 4, X % 4]
    big = fbm(X / 62.0, Y / 42.0, s, 3); mid = fbm(X / 17.0, Y / 12.0, s + 1, 2)
    lev = (big - 0.5) * 4.2 + (mid - 0.5) * 1.5
    tone = base + np.floor(lev + dith) * 0.5 + 0.25
    T.put(mask, ramp, tone, 0.5 + (mid - 0.5) * 0.5)
    d = fbm(X / 74.0, Y / 48.0, s + 5, 2) + (mid - 0.5) * 0.34
    yel = mask & (d + (hash2(X // 2, Y // 2, s + 6) - 0.5) * 0.07 > dryness)
    T.put(yel, dry, 1.9 + np.floor((d - dryness) * 9 + dith) * 0.42, 0.5 + (mid - 0.5) * 0.4)
    turn = mask & ~yel & (d + (hash2(X // 2, Y // 2, s + 7) - 0.5) * 0.09 > dryness - 0.045)
    T.put(turn, 'moss' if ramp == 'lawn' else dry, 3.1 + (mid - 0.5) * 1.6 if ramp == 'lawn' else 1.6, 0.5 + (mid - 0.5) * 0.4)
    e = fbm(X / 40.0, Y / 27.0, s + 8, 2) + (mid - 0.5) * 0.3
    gone = mask & (e + (hash2(X // 2, Y // 2, s + 9) - 0.5) * 0.06 > bare)
    T.put(gone, soil, 2.7 + (mid - 0.5) * 1.6, 0.1)
    # the blades: a tick of light over a tick of shade, wherever they please, thicker where it is thick
    col, row, a, b = _cells(T, 5, 4, seed + 11, 4, 2)
    on = mask & ~gone & (hash2(col, row, s + 12) < 0.20 + 0.34 * (mid > 0.5)) & (a == 0)
    T.tone[on & (b == 0)] += 0.95; T.tone[on & (b == 1)] += 0.45; T.tone[on & (b == 2)] -= 0.7
    # tufts, in drifts
    drift = fbm(X / 34.0, Y / 22.0, s + 14, 2)
    tufts(T, mask & ~gone, np.clip((drift - 0.42) * 3.4, 0.03, 0.85) * thick * 1.5, seed + 20)
    # flowers, in drifts of their own, a colour to each
    if flowers:
        col, row, a, b = _cells(T, 11, 9, seed + 31, 8, 5)
        fd = fbm(X / 30.0, Y / 20.0, s + 32, 2)
        cy = np.clip(row * 9 + 4, 0, T.H - 1); cx = np.clip(col * 11 - (row % 2) * 5 + 5, 0, T.W - 1)
        fon = mask & ~gone & mask[cy, cx] & (hash2(col, row, s + 33) < np.clip((fd[cy, cx] - bloom) * 5.5, 0, 0.75))
        which = np.floor(fbm(X / 80.0, Y / 60.0, s + 34, 1)[cy, cx] * 2.99).astype(int) % len(flowers)
        for k, c in enumerate(flowers):
            nm = {'w': 'flower_w', 'y': 'flower_y', 'r': 'flower_r'}[c]
            m = fon & (which == k)
            pet = m & (((a == 1) & (b == 0)) | ((a == 0) & (b == 1)) | ((a == 2) & (b == 1)) | ((a == 1) & (b == 2)))
            eye = m & (a == 1) & (b == 1)
            T.put(pet, nm, 1.0 + (b <= 1), 1.2)
            T.put(eye, 'flower_y' if c != 'y' else 'flower_r', 1.0, 1.2)
            T.tone[m & (a == 1) & ((b == 3) | (b == 4))] -= 1.4
    if stones:
        col, row, a, b = _cells(T, 29, 21, seed + 41, 22, 15)
        on = mask & (hash2(col, row, s + 42) < stones)
        sh = {(1, 0): 5.0, (2, 0): 4.6, (0, 1): 4.4, (1, 1): 4.0, (2, 1): 3.6, (3, 1): 2.6, (0, 2): 2.2, (1, 2): 2.0, (2, 2): 1.6}
        for (i, j), t in sh.items():
            T.put(on & (a == i) & (b == j), 'rock', t - 0.6, 1.0)
        T.tone[on & (b == 3) & (a >= 1) & (a <= 3)] -= 1.0
    return gone


def track(T, mask, seed=3, ramp='dust', base=3.55, edge='earth', eat=6.0, stones=0.5):
    """A way nobody paved and nobody mends. The grass takes back as much of its edge as it can."""
    X, Y = T.xx, T.yy
    s = T.seed + seed
    d = T.edge_dist(mask)
    way = mask & (d + (fbm(X / 21.0, Y / 13.0, s, 2) - 0.5) * eat * 2.2 + (fbm(X / 5.0, Y / 4.0, s + 8, 2) - 0.5) * eat * 0.8 > eat * 0.3)
    way = ndimage.binary_opening(way, iterations=1)
    big = fbm(X / 26.0, Y / 18.0, s + 2, 2); mid = fbm(X / 7.0, Y / 5.0, s + 3, 2)
    e = T.edge_dist(way)
    mid_ = np.clip(e / 7.0, 0, 1)
    tone = base - 0.75 + mid_ * 1.15 + np.round((big - 0.5) * 3.0) * 0.4 + (mid - 0.5) * 0.9
    # two ruts where the carts went, wandering a little
    rut = way & (np.abs(e - 4.2 - (fbm(X / 30.0, Y / 30.0, s + 6, 1) - 0.5) * 2.4) < 0.9) & (big > 0.42)
    T.put(way, ramp, tone, -0.15 + (mid - 0.5) * 0.3)
    T.tone[rut] -= 0.65
    lip = way & (e <= 1.0)
    T.put(lip, edge, 2.2 + (mid - 0.5), 0.0)
    # stones trodden level with it, and stones that have worked loose along the edge
    if stones:
        col, row, a, b = _cells(T, 15, 11, seed + 11, 9, 6)
        r0 = 1.6 + hash2(col, row, s + 12) * 1.9
        q = np.hypot((a - 3) / 1.35, b - 2.2) / r0
        on = way & (hash2(col, row, s + 13) < 0.22 * stones) & (e > 1.5)
        t = 3.7 + (hash2(col, row, s + 14) - 0.5) * 1.4
        T.put(on & (q < 1.0), 'path', t - 0.6 * (b > 3) + 0.5 * (b < 1), 0.7)
        T.tone[on & (q >= 1.0) & (q < 1.35)] -= 0.8
    # what grows along it
    near = (T.edge_dist(~way) <= 7) & ~way & mask | (ndimage.binary_dilation(way, iterations=5) & ~way)
    tufts(T, near, 0.42, seed + 20)
    return way


def leaves(T, x, y, rx, ry, seed=1, ramp='dry', n=0.09, tone=3.2):
    """What a tree has let go of, round its foot."""
    X, Y = T.xx, T.yy
    r = np.hypot((X - x) / float(rx), (Y - y) / float(ry))
    c = (r < 1) & (hash2(X // 2, Y, T.seed + seed) < n * (1.25 - r))
    T.put(c, ramp, tone + hash2(X // 2, Y, T.seed + seed + 1) * 1.6, 0.9)
    T.tone[np.roll(c, 1, 0) & ~c & (r < 1)] -= 0.5


def shade_under(T, x, y, rx, ry, k=0.8):
    """Ground a thing has stood on for a hundred years: darker, and nothing much grows there."""
    X, Y = T.xx, T.yy
    r = np.hypot((X - x) / float(rx), (Y - y) / float(ry)) + (fbm(X / 7.0, Y / 5.0, T.seed + 9, 2) - 0.5) * 0.5
    on = r < 1
    T.tone[on] -= np.round((1 - r[on]) * 3) / 3.0 * k


# ------------------------------------------------------------------ stone
def m_fieldstone(w=9, h=6, seed2=0):
    """Stones out of a field, fitted by somebody who had all winter: each rounded, lit on its shoulder, dark where they meet."""
    def f(u, v, P, seed):
        seed = seed + seed2
        gx, gy = np.floor_divide(u, w), np.floor_divide(v, h)
        best = np.full(u.shape, 1e9); second = np.full(u.shape, 1e9); who = np.zeros(u.shape, np.int64)
        bx = np.zeros(u.shape); by = np.zeros(u.shape)
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                cx = (gx + ox) * w + ((gy + oy) % 2) * (w * 0.5) + hash2(gx + ox, gy + oy, seed) * w * 0.55
                cy = (gy + oy) * h + 0.25 * h + hash2(gx + ox, gy + oy, seed + 1) * h * 0.45
                dx, dy = (u + 0.5 - cx) / (w * 0.5), (v + 0.5 - cy) / (h * 0.5)
                d = np.maximum(np.hypot(dx, dy) * 0.6, np.maximum(np.abs(dx), np.abs(dy)) * 0.62)
                nearer = d < best
                second = np.where(nearer, best, np.minimum(second, d))
                who = np.where(nearer, (gx + ox) * 7919 + (gy + oy) * 104729, who)
                bx = np.where(nearer, dx, bx); by = np.where(nearer, dy, by)
                best = np.where(nearer, d, best)
        t = (hash2(who, 0, seed + 3) - 0.5) * 1.5
        t = t + np.where((by > 0.25) & (bx < 0.55), 0.7, 0.0) + np.where((bx < -0.45) & (by > -0.3), 0.35, 0.0) - np.where((by < -0.5), 0.75, 0.0) - np.where((bx > 0.6), 0.35, 0.0)
        return np.where((second - best) < 0.135, -2.3, t), None
    return f


def m_crag(w=13, h=17):
    """Living rock: tall shards leaning on each other, lit down their left sides, split across here and there."""
    def f(u, v, P, seed):
        row = np.floor_divide(v + (fbm(u / 21.0, 0.0 * u, seed + 9) * h).astype(np.int64), h)
        vv = (v + (fbm(u / 21.0, 0.0 * u, seed + 9) * h).astype(np.int64)) - row * h
        lean = ((vv - h / 2) * (hash2(row, 3, seed) - 0.5) * 0.7).astype(np.int64)
        uu = u + lean + (hash2(row, 1, seed) * 40).astype(np.int64) + (fbm(u / 9.0, v / 6.0, seed + 4) * 3).astype(np.int64)
        col = np.floor_divide(uu, w); a = uu - col * w
        cut = 2 + (hash2(col, row, seed + 5) * (w - 5)).astype(np.int64)          # each block split again, not in the middle
        side = a >= cut
        b = np.where(side, a - cut, a); ww = np.where(side, w - cut, cut)
        t = (hash2(col * 2 + side, row, seed + 6) - 0.5) * 1.5
        t = t + np.where(b == 0, 0.9, 0.0) + np.where(b >= ww - 1, -1.6, 0.0) + np.where((b > ww * 0.6) & (b < ww - 1), -0.35, 0.0)
        t = t + np.where(vv == h - 1, 0.9, 0.0) + np.where(vv == h - 2, 0.4, 0.0) + np.where(vv <= 1, -1.4, 0.0)
        crack = (hash2(col * 2 + side, row, seed + 7) > 0.62) & (np.abs(vv - (3 + hash2(col, row, seed + 8) * (h - 6)).astype(np.int64)) < 1)
        return np.where(crack, t - 1.1, t), None
    return f


def _fringe(m, length, h, seed, depth=0.3, gr='green', tone=3.0, every=0.42, long_=0.22):
    """Grass over the top of something, hanging down its front in tongues."""
    r = rnd(seed + 77)
    g = [M(gr, tone, m_clumps(4), soft=True), M(gr, tone + 0.5, m_clumps(4), soft=True)]
    x = 0.0
    while x < length:
        w = float(r.uniform(0.7, 1.5)) * every
        drop = float(r.uniform(0.05, 0.16)) + (float(r.uniform(0.1, 0.45)) if r.uniform() < long_ else 0.0)
        out = float(r.uniform(0.05, 0.13))
        m.part(); m.blob(min(x + w * 0.5, length), -out * 0.4, h - drop * 0.45, w * 0.72, out + 0.05, drop * 0.7 + 0.07, g[int(r.integers(0, 2))], n=8, rings=5, seed=int(x * 7) + seed)
        x += w
    m.part(); m.box(0, -0.02, h - 0.03, length, depth, h + 0.02, M(gr, tone - 1.1, m_mottle(5, 0.8), soft=True))


def fieldwall(length, h=1.15, seed=0, grass=True, tone=3.7, ramp='stone', growth=0.5):
    """A terrace wall of field stones, running east from the origin."""
    r = rnd(seed); m = Model()
    st = M(ramp, tone, m_fieldstone(9, 6, seed % 97)); cap = M(ramp, tone, m_mottle(6, 0.5))
    m.part(); m.box(0, 0, 0, length, 0.3, h - 0.12, st, top=cap)
    # the foot course, bigger, a finger further out
    x = 0.0
    while x < length:
        w = float(r.uniform(0.7, 1.5)); hh = float(r.uniform(0.2, 0.34))
        m.part(); m.box(x + 0.02, -float(r.uniform(0.05, 0.12)), 0, min(length, x + w), 0.05, hh, M(ramp, tone - 0.3 + float(r.uniform(-0.3, 0.3)), m_fieldstone(11, 7, int(x * 5))), top=cap)
        x += w
    # flat ones along the top, not quite level and not quite in line
    x = 0.0
    while x < length:
        w = float(r.uniform(0.42, 0.95)); z = h - 0.13 + float(r.uniform(-0.02, 0.03)); o = float(r.uniform(0.03, 0.12))
        m.part(); m.box(x + 0.02, -o, z, min(length, x + w - 0.02), 0.3, z + 0.13, M(ramp, tone + 0.1 + float(r.uniform(-0.35, 0.35)), m_mottle(5, 0.5)), top=M(ramp, tone + 0.15 + float(r.uniform(-0.3, 0.3)), m_mottle(6, 0.7)))
        x += w
    # what has rolled off it, and what has rooted in it
    for i in range(int(length * 0.22)):
        x = float(r.uniform(0.3, length - 0.3)); s = float(r.uniform(0.09, 0.19))
        m.part(); m.blob(x, -0.2 - s, s * 0.5, s * 1.25, s, s * 0.8, M(ramp, tone + float(r.uniform(-0.4, 0.4)), m_mottle(4, 0.4)), n=8, rings=5, facet=True, seed=i)
    for i in range(int(length * 0.16 * growth * 2)):
        x = float(r.uniform(0.2, length - 0.2)); z = float(r.uniform(0.2, h - 0.25))
        m.part()
        for a in np.linspace(math.pi * 1.1, math.pi * 1.9, 5):
            m.limb([(x, -0.05, z), (x + math.cos(a) * 0.14, -0.14, z + 0.06), (x + math.cos(a) * 0.26, -0.18, z + math.sin(a) * 0.12)], [0.035, 0.035, 0.012], M('green', 3.4 + float(r.uniform(-0.4, 0.7)), soft=True), n=4)
    if grass:
        r2 = rnd(seed + 5); x = float(r2.uniform(0, 2))
        g = M('green', 3.5, m_clumps(4), soft=True)
        while x < length - 0.6:                                          # ivy and grass come over it in places, not all along
            w = float(r2.uniform(0.35, 1.5)); drop = float(r2.uniform(0.12, 0.62)) * growth * 1.6
            k = max(2, int(w / 0.28))
            for i in range(k):
                q = (i + 0.5) / k; dd = drop * (1 - abs(q - 0.5) * 1.5) + 0.08
                m.part(); m.blob(x + w * q, -0.1, h - dd * 0.4, 0.2, 0.1, dd * 0.7 + 0.06, g, n=8, rings=5, seed=i + int(x * 9))
            x += w + float(r2.uniform(0.8, 3.4))
    return m


def crag(length, h=2.0, seed=0, rock='tomb', tone=3.6, grass=True, gr='green', foot=True, step=1.0):
    """A face of living rock running east from the origin: shoulders that stand out of it, clefts between them, ledges with
    something growing on, and the grass coming over the top."""
    r = rnd(seed + 9); m = Model()
    st = lambda d=0.0: M(rock, tone + d, m_crag(int(r.integers(10, 17)), int(r.integers(13, 21))))
    top = lambda d=0.0: M(rock, tone + 1.2 + d, m_mottle(7, 0.6))
    m.part(); m.box(0, 0, 0, length, 0.3, h, st(-0.7), top=top())
    # shoulders: many-sided, wider at the foot, each its own height
    layers = 3 if h > 2.4 else 2
    for k in range(layers):
        x = float(r.uniform(-0.6, 0.2))
        while x < length:
            w = float(r.uniform(0.9, 2.3)) * (1.25 if k == 0 and h > 2.4 else 1.0) * step
            hh = h * float(r.uniform(*((0.2, 0.5) if k == layers - 1 else (0.45, 0.8) if k == layers - 2 else (0.8, 1.0))))
            o = (0.1, 0.24, 0.4)[k + 3 - layers] * float(r.uniform(0.7, 1.35))
            a, b = max(0.0, x), min(length, x + w)
            if b - a > 0.3:
                c1, c2 = a + (b - a) * float(r.uniform(0.12, 0.3)), b - (b - a) * float(r.uniform(0.12, 0.3))
                pts = [(a, 0.02), (a + 0.02, -o * 0.45), (c1, -o), (c2, -o * float(r.uniform(0.75, 1.0))), (b - 0.02, -o * 0.4), (b, 0.02)]
                m.part(); m.prism(pts, 0, hh, st(float(r.uniform(-0.45, 0.35))), top=top(float(r.uniform(-0.3, 0.3))))
                if grass and hh < h * 0.92 and r.uniform() < 0.55:                # a ledge, and what the wind has put on it
                    n = int(r.integers(1, 4))
                    for i in range(n):
                        m.part(); m.blob(c1 + (c2 - c1) * (i + 0.5) / n, -o * 0.55, hh + 0.03, 0.17, 0.09, 0.09, M(gr, 3.4 + float(r.uniform(-0.4, 0.6)), m_clumps(4), soft=True), n=7, rings=4, seed=i)
            x += w * float(r.uniform(0.75, 1.5))
    if foot:
        for i in range(int(length * 0.3)):
            x = float(r.uniform(0.2, length - 0.2)); s = float(r.uniform(0.1, 0.27))
            m.part(); m.blob(x, -0.34 - s * 0.6, s * 0.45, s * 1.2, s * 0.9, s * 0.8, M(rock, tone + 0.3 + float(r.uniform(-0.4, 0.4)), m_mottle(4, 0.5)), n=8, rings=5, facet=True, seed=i)
    if grass:
        _fringe(m, length, h, seed, gr=gr)
    return m


def boulder(seed=0, s=1.0, moss=True, rock='stone'):
    """A stone too big to move, so the field goes round it."""
    m = Model(); r = rnd(seed + 5)
    st = M(rock, 3.8, m_mottle(8, 0.55))
    m.part(); m.blob(0, 0.42 * s, 0.24 * s, 0.62 * s, 0.4 * s, 0.5 * s, st, n=9, rings=6, facet=True, seed=seed, bump=0.16)
    m.part(); m.blob(0.46 * s, 0.24 * s, 0.1 * s, 0.3 * s, 0.22 * s, 0.24 * s, M(rock, 3.4, m_mottle(6, 0.5)), n=8, rings=5, facet=True, seed=seed + 1, bump=0.12)
    if moss:
        m.part(); m.blob(-0.1 * s, 0.5 * s, 0.6 * s, 0.4 * s, 0.24 * s, 0.13 * s, M('olive', 3.6, m_clumps(4), soft=True), n=9, rings=5, seed=seed)
    for i in range(5):
        a = r.uniform(math.pi * 1.05, math.pi * 1.95); x, y = math.cos(a) * 0.62 * s, 0.36 * s + math.sin(a) * 0.38 * s
        m.part()
        for q in (-0.5, 0.0, 0.5):
            m.limb([(x, y, 0), (x + q * 0.12, y - 0.02, 0.12), (x + q * 0.24, y - 0.04, 0.2)], [0.035, 0.03, 0.012], M('green', 3.8, soft=True), n=4)
    return m


def fern(seed=0, s=1.0, ramp='green'):
    """Long grass, or something like it, in a clump."""
    m = Model(); r = rnd(seed + 15)
    for i in range(11):
        a = r.uniform(0, TAU); L = r.uniform(0.3, 0.62) * s
        x0, y0 = math.cos(a) * 0.08 * s, 0.2 * s + math.sin(a) * 0.06 * s
        m.part(); m.limb([(x0, y0, 0), (x0 + math.cos(a) * L * 0.35, y0 + math.sin(a) * L * 0.22, L * 0.75), (x0 + math.cos(a) * L * 0.8, y0 + math.sin(a) * L * 0.45, L * 0.72 + r.uniform(-0.1, 0.12))],
                         [0.045, 0.04, 0.012], M(ramp, 3.2 + r.uniform(-0.5, 1.1), soft=True), n=4)
    return m


def bramble(seed=0, s=1.0):
    """A bramble, spreading, with fruit on it that you should ask somebody about first."""
    m = Model(); r = rnd(seed + 25)
    for i in range(12):
        x, y = r.uniform(-0.62, 0.62) * s, (0.4 + r.uniform(-0.26, 0.26)) * s
        k = 1.0 - abs(x) * 0.55 / s
        m.part(); m.blob(x, y, (0.12 + 0.2 * k * r.uniform(0.6, 1.1)) * s, 0.25 * s, 0.19 * s, (0.13 + 0.12 * k) * s, M('olive', 3.0 + r.uniform(-0.4, 0.8), m_clumps(4), soft=True), n=8, rings=5, seed=i, bump=0.16)
    for i in range(10):
        x, y = r.uniform(-0.56, 0.56) * s, (0.12 + r.uniform(0, 0.2)) * s
        m.part(); m.blob(x, y, (0.18 + r.uniform(0, 0.32)) * s, 0.05, 0.05, 0.05, M('red' if i % 3 else 'fig', 4.0), n=5, rings=3)
    return m


def scarecrow():
    """A scarecrow in somebody's second-best tunic, and the crows, asleep along both of its arms."""
    m = Model()
    m.part(); m.limb([(0, 0.2, 0), (0.02, 0.2, 1.62)], 0.055, M('wood', 3.6), n=6)
    m.part(); m.limb([(-0.78, 0.2, 1.2), (0.78, 0.2, 1.26)], 0.05, M('wood', 3.8), n=6)
    cl = M('red', 3.3, m_mottle(6, 0.4), soft=True)
    g = [[(-0.62 + 1.24 * i / 8, 0.12 - 0.05 * math.sin(i * 1.7), 1.22 - 0.02 * j) for i in range(9)] for j in (0, 6)]
    m.part(); m.turned(0, 0.2, [(0.34, 0.42), (0.3, 0.7), (0.24, 1.0), (0.26, 1.2), (0.1, 1.28)], cl, n=9, squash=0.6, cap=cl)
    for sx in (-1, 1):
        m.part(); m.limb([(sx * 0.2, 0.18, 1.16), (sx * 0.56, 0.18, 1.2)], [0.13, 0.11], cl, n=6)
        m.part(); m.limb([(sx * 0.6, 0.18, 1.2), (sx * 0.76, 0.16, 1.12)], [0.07, 0.02], M('straw', 4.0, soft=True), n=5)
    m.part(); m.blob(0.01, 0.18, 1.5, 0.19, 0.17, 0.2, M('straw', 3.9, m_mottle(3, 0.6)), n=9, rings=6)
    m.part(); m.turned(0.01, 0.2, [(0.36, 1.6), (0.17, 1.64), (0.13, 1.8), (0.04, 1.84)], M('reed', 3.4, m_mottle(4, 0.4)), n=10)
    m.part(); m.blob(-0.07, 0.01, 1.52, 0.026, 0.02, 0.026, M('dark', 1.0), n=5, rings=3); m.blob(0.08, 0.01, 1.52, 0.026, 0.02, 0.026, M('dark', 1.0), n=5, rings=3)
    for (x, z) in ((-0.68, 1.36), (-0.4, 1.37), (0.46, 1.4), (0.72, 1.42)):
        m.part(); m.blob(x, 0.16, z, 0.1, 0.085, 0.12, M('dark', 3.2, m_mottle(3, 0.5)), n=8, rings=5)
        m.part(); m.blob(x + 0.03, 0.08, z + 0.07, 0.06, 0.05, 0.05, M('dark', 3.9), n=6, rings=4)
    return m


def lunch():
    """Somebody's lunch on a flat stone: a round of bread, an onion, a jar, and a note."""
    m = Model()
    m.part(); m.prism([(-0.62, 0.1), (0.5, 0.02), (0.66, 0.36), (0.3, 0.66), (-0.5, 0.6)], 0, 0.2, M('stone', 3.7, m_mottle(6, 0.4)), top=M('stone', 4.5, m_mottle(7, 0.4)))
    m.part(); m.quad((-0.44, 0.14, 0.21), (0.34, 0.1, 0.21), (0.4, 0.52, 0.21), (-0.4, 0.54, 0.21), M('cream', 4.4, town.m_mottle(4, 0.3)))
    m.part(); m.blob(-0.16, 0.36, 0.26, 0.2, 0.16, 0.075, M('ochre', 3.7, m_mottle(3, 0.5)), n=10, rings=5)
    m.part(); m.blob(0.14, 0.26, 0.27, 0.075, 0.07, 0.075, M('cream', 5.0), n=7, rings=5); m.limb([(0.14, 0.26, 0.33), (0.2, 0.27, 0.46)], [0.03, 0.012], M('green', 4.4), n=4)
    m.part(); m.turned(0.36, 0.42, [(0.07, 0.2), (0.11, 0.32), (0.09, 0.46), (0.045, 0.52), (0.06, 0.58)], M('clay', 4.0), n=8, cap=M('dark', 1.6))
    m.part(); m.box(-0.5, 0.02, 0.2, -0.26, 0.08, 0.42, M('clay', 4.9, town.m_cuneiform(3)))
    return m


def gull_post(seed=0):
    """A mooring post with a gull asleep on top of it, on one leg."""
    m = Model()
    m.part(); m.limb([(0, 0.14, 0), (0, 0.14, 0.95)], [0.1, 0.085], M('wood', 3.6, m_mottle(4, 0.5)), n=8)
    m.part(); m.turned(0, 0.14, [(0.115, 0.55), (0.12, 0.6), (0.115, 0.65)], M('reed', 4.0), n=8)
    m.part(); m.limb([(0.01, 0.14, 0.95), (0.01, 0.14, 1.07)], 0.032, M('ochre', 4.2), n=4)
    m.part(); m.blob(0.02, 0.14, 1.2, 0.19, 0.12, 0.13, M('linen', 4.9, m_mottle(4, 0.25)), n=10, rings=6)
    m.part(); m.limb([(0.1, 0.09, 1.23), (0.3, 0.12, 1.17)], [0.08, 0.02], M('stone', 3.7), n=6)
    m.part(); m.blob(-0.09, 0.08, 1.33, 0.075, 0.07, 0.07, M('linen', 5.2), n=7, rings=5)
    m.part(); m.limb([(-0.02, 0.03, 1.32), (0.08, 0.03, 1.27)], [0.035, 0.012], M('ochre', 4.4), n=4)
    return m


def boundary():
    """A boundary stone, taller than a man, leaning, written on both faces."""
    m = Model()
    m.part(); m.push(at=(0, 0.3, 0), ry=5)
    m.prism([(-0.36, -0.14), (0.34, -0.16), (0.4, 0.14), (-0.3, 0.18)], 0, 1.5, M('stone', 3.6, town.m_cuneiform(5)), top=M('stone', 4.6))
    m.turned(0.02, 0.0, [(0.36, 1.5), (0.33, 1.66), (0.2, 1.8), (0.02, 1.86)], M('stone', 4.1, m_mottle(6, 0.4)), n=9, squash=0.45); m.pop()
    m.part(); m.blob(-0.3, 0.12, 0.06, 0.24, 0.14, 0.14, M('olive', 3.5, m_clumps(4), soft=True), n=8, rings=5); m.blob(0.34, 0.14, 0.05, 0.18, 0.12, 0.12, M('olive', 3.2, m_clumps(4), soft=True), n=8, rings=5)
    m.part(); m.blob(0.1, 0.34, 1.78, 0.2, 0.1, 0.07, M('olive', 3.7, m_clumps(4), soft=True), n=7, rings=4)
    return m


def open_grave():
    """A grave, dug, with the earth beside it and the spade left standing in the earth."""
    m = Model()
    m.part(); m.quad((-0.5, 0.06, 0.012), (0.5, 0.06, 0.012), (0.5, 1.3, 0.012), (-0.5, 1.3, 0.012), M('dark', 0.4))
    for (x0, y0, x1, y1) in ((-0.62, 0.0, 0.62, 0.09), (-0.62, 1.26, 0.62, 1.38), (-0.62, 0.0, -0.48, 1.38), (0.48, 0.0, 0.62, 1.38)):
        m.part(); m.box(x0, y0, 0, x1, y1, 0.07, M('mud', 2.7, m_mottle(3, 0.8)), top=M('mud', 3.3, m_mottle(3, 0.9)))
    r = rnd(4)
    for i in range(9):
        m.part(); m.blob(1.02 + r.uniform(-0.2, 0.2), 0.3 + i * 0.11, 0.1, 0.32, 0.26, 0.2 + r.uniform(0, 0.12), M('mud', 2.9 + r.uniform(-0.3, 0.6), m_mottle(3, 0.8)), n=8, rings=5, seed=i, bump=0.2)
    m.part(); m.limb([(1.04, 0.66, 0.24), (1.12, 0.74, 1.5)], 0.045, M('wood', 4.0), n=5); m.limb([(1.0, 0.74, 1.5), (1.24, 0.74, 1.5)], 0.045, M('wood', 4.2), n=5)
    m.part(); m.box(0.92, 0.62, 0.22, 1.18, 0.68, 0.5, M('bronze', 3.4))
    return m


def plinth():
    """A plinth for a statue. No statue."""
    m = Model()
    st = M('stone', 3.8, town.m_ashlar(10, 5))
    m.part(); m.box(-0.62, 0.0, 0, 0.62, 1.0, 0.18, st, top=M('stone', 4.4)); m.box(-0.5, 0.1, 0.18, 0.5, 0.9, 0.86, M('stone', 4.0, m_mottle(8, 0.35))); m.box(-0.58, 0.04, 0.86, 0.58, 0.96, 1.0, M('stone', 4.4), top=M('stone', 4.9, m_mottle(8, 0.3)))
    m.part(); m.box(-0.36, 0.06, 0.34, 0.36, 0.1, 0.72, M('bronze', 3.8, town.m_cuneiform(3)))
    m.part(); m.blob(-0.1, 0.44, 1.02, 0.1, 0.08, 0.03, M('linen', 4.9), n=6, rings=3); m.blob(0.2, 0.6, 1.02, 0.07, 0.06, 0.025, M('linen', 4.7), n=6, rings=3)      # (the birds have been)
    return m


def draped():
    """A statue under a sheet, one arm up."""
    m = Model()
    cl = M('linen', 4.1, m_mottle(9, 0.45), soft=True)
    m.part(); m.box(-0.5, 0.06, 0, 0.5, 0.86, 0.3, M('stone', 3.9, town.m_ashlar(9, 5)), top=M('stone', 4.5))
    m.part(); m.turned(0, 0.44, [(0.4, 0.3), (0.32, 0.8), (0.26, 1.3), (0.3, 1.62), (0.16, 1.78), (0.17, 1.95), (0.08, 2.08)], cl, n=10, squash=0.75, cap=cl)
    m.part(); m.limb([(0.22, 0.36, 1.56), (0.5, 0.26, 1.66), (0.62, 0.2, 2.02)], [0.13, 0.11, 0.07], cl, n=6)
    m.part(); m.sheet([[(0.2, 0.3, 1.5), (0.44, 0.22, 1.6), (0.62, 0.18, 2.0)], [(0.26, 0.24, 1.0), (0.46, 0.18, 1.08), (0.66, 0.14, 1.3)], [(0.28, 0.2, 0.62), (0.5, 0.14, 0.66), (0.72, 0.1, 0.78)]], M('linen', 4.5, m_mottle(6, 0.4), soft=True))
    m.part()
    for a in (3.6, 4.3, 5.0):
        m.limb([(math.cos(a) * 0.24, 0.44 + math.sin(a) * 0.2, 1.4), (math.cos(a) * 0.34, 0.44 + math.sin(a) * 0.28, 0.8), (math.cos(a) * 0.43, 0.44 + math.sin(a) * 0.34, 0.32)], [0.03, 0.04, 0.05], M('linen', 4.8, soft=True), n=4)
    return m


def wreath():
    """A wreath on a stand of canes, white flowers, and a ribbon with something written on it."""
    m = Model(); r = rnd(8)
    for sx in (-1, 1):
        m.part(); m.limb([(sx * 0.42, 0.1, 0), (sx * 0.06, 0.24, 1.3)], 0.04, M('wood', 3.8), n=5)
    m.part(); m.limb([(0, 0.62, 0), (0, 0.26, 1.26)], 0.04, M('wood', 3.2), n=5)
    for i in range(16):
        a = i / 16 * TAU
        m.part(); m.blob(math.cos(a) * 0.36, 0.06, 0.84 + math.sin(a) * 0.38, 0.14, 0.1, 0.13, M('olive', 3.4 + r.uniform(-0.4, 0.6), m_clumps(4), soft=True), n=7, rings=5, seed=i)
        if i % 2:
            m.part(); m.blob(math.cos(a) * 0.36, -0.05, 0.86 + math.sin(a) * 0.38, 0.07, 0.04, 0.07, M('linen', 5.0), n=6, rings=4); m.blob(math.cos(a) * 0.36, -0.09, 0.86 + math.sin(a) * 0.38, 0.025, 0.02, 0.025, M('ochre', 4.6), n=5, rings=3)
    m.part(); m.sheet([[(-0.3, -0.12, 0.62), (0.0, -0.14, 0.54), (0.3, -0.12, 0.62)], [(-0.3, -0.12, 0.42), (0.0, -0.14, 0.34), (0.3, -0.12, 0.42)]], M('red', 3.8, town.m_cuneiform(3), soft=True))
    return m


def mist_sprites(res):
    """Four banks of mist, long and low: threads of it that wander, thicken and come apart, in three thicknesses with a
    ragged grain where one gives way to the next."""
    from PIL import Image
    W, H = 176, 34
    X, Y = np.meshgrid(np.arange(W), np.arange(H))
    for k in range(4):
        r = rnd(50 + k)
        mid = H * 0.55 + 3.6 * np.sin(X / 23.0 + r.uniform(0, 6)) + 2.4 * np.sin(X / 9.5 + r.uniform(0, 6))      # it does not lie straight
        thick = 6.0 + 5.0 * fbm(X / 26.0, 0.0 * X, 400 + k * 3, 2)
        v = fbm(X / 30.0, Y / 4.4, 300 + k * 7, 3) * 0.7 + fbm(X / 9.0, Y / 2.6, 330 + k, 2) * 0.3
        ends = np.clip(1.25 - np.abs(X - W / 2.0) / (W * 0.44), 0, 1) ** 0.8
        q = (v * 1.75 - 0.28) * ends - (np.abs(Y - mid) / thick) ** 1.6 * 0.42
        lev = np.floor(np.clip(q * 3.4, 0, 3.4) + (BAYER[Y % 4, X % 4] - 0.5) * 0.95)
        a = np.array([0, 78, 142, 205])[np.clip(lev, 0, 3).astype(int)]
        a[(X < 3) | (X >= W - 3) | (Y < 1) | (Y >= H - 1)] = 0
        out = np.zeros((H, W, 4), np.uint8); out[..., :3] = 255; out[..., 3] = a
        Image.fromarray(out).save(f"{res}/Objects/mist_{k}.png")


def scatter(m, items):
    """A list of (what, x, y, seed[, size]) set down on a map: stones, ferns, brambles that are only there to be there."""
    for it in items:
        what, x, y, sd = it[:4]; s = it[4] if len(it) > 4 else 1.0
        key = f"wild_{what}_{sd}" + (f"_{int(s * 100)}" if s != 1.0 else "")
        build = {'boulder': lambda: boulder(sd, s), 'fern': lambda: fern(sd, s), 'bramble': lambda: bramble(sd, s), 'dry': lambda: fern(sd, s, 'straw')}[what]()
        box = {'boulder': (-int(10 * s), -int(12 * s), int(12 * s), -1), 'bramble': (-int(10 * s), -int(9 * s), int(10 * s), -1)}.get(what)
        m.model(key, build, x, y, box=box)


def preview(out):
    from PIL import Image, ImageDraw
    import ground
    T = ground.Terrain(512, 300, 4)
    meadow(T, T.all(), 3)
    p = T.stroke([(0, 150), (120, 142), (260, 160), (400, 146), (512, 152)], 17) | T.stroke([(260, 150), (262, 300)], 20)
    track(T, p, 5)
    leaves(T, 400, 90, 40, 24, 3)
    rgb, _ = T.render()
    im = Image.fromarray(rgb).convert('RGBA')

    def put(mod, x, y, seed=0):
        d = forge.draw(mod, seed=seed, shadow=True)
        if d.shade is not None:
            sh = np.zeros((*d.shade.shape, 4), np.uint8); sh[d.shade] = (8, 8, 24, 90); s = Image.fromarray(sh); im.alpha_composite(s, (max(0, int(x - d.sx)), max(0, int(y - d.sy))))
        i = Image.fromarray(d.rgba); X, Y = int(x - d.ax), int(y - d.ay)
        im.alpha_composite(i, (max(0, X), max(0, Y)), (max(0, -X), max(0, -Y)))
    put(crag(16, 1.7, 3), 0, 34); put(crag(16, 5.6, 4), 256, 100)
    put(fieldwall(14, 1.15, 5), 0, 120); put(fieldwall(14, 1.15, 6), 288, 268)
    put(boulder(1), 40, 200); put(boulder(2, 1.5), 100, 210); put(fern(1), 150, 190); put(fern(2, 1.4), 176, 200); put(bramble(1), 60, 262); put(bramble(2), 120, 268); put(town.olive(0), 210, 200)
    im = im.convert('RGB').resize((im.width * 3, im.height * 3), Image.NEAREST)
    ImageDraw.Draw(im).text((4, 4), 'INTERNAL TEST', fill=(255, 210, 90)); im.save(out); print(out, im.size)


if __name__ == '__main__':
    preview(sys.argv[1])
