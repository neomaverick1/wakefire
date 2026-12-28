"""quayside.py: what stands about on a quay, each of it known for what it is at a glance (3.1.11): a fishmonger's slab, a sail hung up to dry."""
import math
import numpy as np
from forge import Model, M, m_planks

PX = 1 / 16.0


def _flat(m, pts, z, mat):
    """A flat shape lying down: pts are (x, y) round its edge."""
    c = np.mean(np.asarray(pts, float), 0)
    for a, b in zip(pts, pts[1:] + pts[:1]): m.tri([(c[0], c[1], z), (a[0], a[1], z), (b[0], b[1], z)], mat, two=True)


def _fish(m, x, y, z, s, turn, back, belly):
    """A whole fish on its side: a fat body with a dark back, a tail with a fork in it, an eye."""
    m.push((x, y, z), rot=turn)
    body = lambda k, lo=-1.0: [(-0.30 * s + 0.60 * s * t, lo * 0.0 + k * 0.082 * s * math.sin(math.pi * min(1.0, 0.12 + 0.88 * t)) ** 0.8) for t in np.linspace(0, 1, 9)]
    top, bot = body(1), body(-1)
    fl = lambda pts, zz, mat: _flat(m, pts, zz, mat)
    m.part(); fl([(-0.26 * s, 0.0), (-0.44 * s, 0.12 * s), (-0.38 * s, 0.0), (-0.44 * s, -0.12 * s)], 0.02, back)
    m.part(); fl(bot + top[::-1], 0.03, belly)
    m.part(); fl([(p[0], p[1] * 0.12) for p in top] + top[::-1], 0.034, back)
    m.part(); fl([(0.17 * s, 0.0), (0.21 * s, 0.0), (0.21 * s, 0.05), (0.17 * s, 0.05)], 0.05, M('dark', 1.4))
    m.pop()


def fish_slab(kind=0):
    """A fishmonger's slab: grey stone with a lip to it, wet, and the catch laid out: two of the day's fish, or one flat one with both its eyes on one side."""
    m = Model()
    m.part(); m.box(-0.90, 0.0, 0, 0.90, 0.90, 0.46, M('stone', 4.0), top=M('stone', 5.2))
    m.part(); m.box(-0.94, -0.03, 0.40, 0.94, 0.93, 0.50, M('stone', 4.8), top=M('stone', 5.8))
    m.part(); m.box(-0.82, 0.09, 0.44, 0.82, 0.82, 0.505, M('water', 3.8), top=M('water', 4.6))
    if kind == 0:
        for (x, y) in ((0.12, 0.65), (0.02, 0.27)): _fish(m, x, y, 0.51, 1.55, 0, M('lapis', 3.2), M('linen', 5.2))
    else:
        fl = lambda pts, zz, mat: _flat(m, pts, zz, mat)
        ring = [(0.05 + 0.50 * math.cos(a), 0.45 + 0.31 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]
        m.part(); fl([(-0.40, 0.45), (-0.70, 0.62), (-0.70, 0.28)], 0.525, M('mud', 4.2))
        m.part(); fl(ring, 0.53, M('mud', 3.6))
        m.part(); fl([(0.05 + 0.36 * math.cos(a), 0.45 + 0.18 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], 0.54, M('mud', 5.0))
        for (ex, ey) in ((0.27, 0.58), (0.24, 0.38)):
            m.part(); fl([(ex - 0.045, ey - 0.045), (ex + 0.045, ey - 0.045), (ex + 0.045, ey + 0.045), (ex - 0.045, ey + 0.045)], 0.55, M('dark', 1.4))
    return m


def sail(m, x0, x1, top, y, foot, bands=9, a=('cream', 4.7), b=('red', 4.4)):
    """Canvas hung off a spar to dry: broad stripes from top to bottom, a soft fold to every pair of them, and a hem that hangs clear of the ground."""
    m.part()
    for k in range(bands):
        g = np.zeros((6, 4, 3))
        for i in range(6):
            t = i / 5.0
            for q in range(4):
                s = (k + q / 3.0) / bands; w = math.cos((k + q / 3.0) * math.pi)
                g[i, q] = (x0 + (x1 - x0) * s, y - 0.08 * t - (0.03 + 0.09 * t) * w, top - (top - foot) * t + (0.045 * w if i == 5 else 0.0))
        m.sheet(g, M(*(b if k % 2 else a), soft=True), two=True)
