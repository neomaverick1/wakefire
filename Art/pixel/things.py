"""things.py: the small things that stand about, each made so that it is known for what it is at fourteen pixels (3.1.9). A shape first (a neck, two ears, a lid,
a handle), then one painted band, and nothing else: seen from above, detail is dirt."""
import math
import numpy as np
from forge import Model, M, RAMPS, m_mottle, m_reeds, m_planks

PX = 1 / 16.0

JAR = {   # kind: outline (radius, height), ears (from, to), painted bands (height from, to, colour, tone)
    0: ([(0.13, 0), (0.24, 0.09), (0.31, 0.27), (0.30, 0.42), (0.21, 0.54), (0.145, 0.60), (0.145, 0.66), (0.215, 0.71)], None, [(0.41, 0.49, 'cream', 4.6)]),
    1: ([(0.05, 0), (0.12, 0.08), (0.215, 0.34), (0.225, 0.50), (0.17, 0.64), (0.085, 0.73), (0.08, 0.88), (0.125, 0.95)], ((0.10, 0.90), (0.205, 0.60)), [(0.54, 0.60, 'cream', 4.6)]),
    2: ([(0.10, 0), (0.18, 0.06), (0.235, 0.18), (0.225, 0.28), (0.16, 0.36), (0.12, 0.40), (0.12, 0.44), (0.17, 0.48)], None, [(0.27, 0.33, 'lapis', 4.2)]),
    3: ([(0.15, 0), (0.27, 0.12), (0.355, 0.38), (0.365, 0.58), (0.30, 0.78), (0.205, 0.88), (0.20, 0.95), (0.275, 1.01)], ((0.33, 0.76), (0.375, 0.56)), [(0.60, 0.66, 'cream', 4.6), (0.71, 0.75, 'red', 3.6)]),
}


def jar(m, mt, x, y, z=0, s=1.0, kind=0, mat=None, n=12, stop=None):
    prof, hold, bands = JAR[kind]; mat = mat or (mt.pot if kind != 1 else mt.pot2)
    lip = M(mat.name, mat.base + 1.1) if getattr(mat, 'name', '') in RAMPS else mat
    m.part(); m.turned(x, y, [(r * s, h * s + z) for r, h in prof], mat, n=n, cap=lip)
    r, h = prof[-1]; m.part()
    if stop: m.turned(x, y, [(r * 0.80 * s, h * s + z), (r * 0.92 * s, h * s + z + 0.05), (r * 0.55 * s, h * s + z + 0.10)], M(*stop), n=n, cap=M(stop[0], stop[1] + 0.8))
    else: m.turned(x, y, [(r * 0.66 * s, h * s + z + 0.004), (r * 0.64 * s, h * s + z + 0.012)], M('dark', 1.2), n=n, cap=M('dark', 1.2))
    R = lambda q: float(np.interp(q, [p[1] for p in prof], [p[0] for p in prof]))
    if s > 0.6:
        for a, b, ramp, tone in bands: m.turned(x, y, [((R(q) + 0.004) * s, q * s + z) for q in (a, (a + b) / 2, b)], M(ramp, tone), n=n)
    if hold and s > 0.6:
        (r0, h0), (r1, h1) = hold; out = max(r0, r1) + 0.075
        for k in (-1, 1):
            m.part(); m.limb([(x + k * r0 * s, y, h0 * s + z), (x + k * out * s, y, (h0 * 0.75 + h1 * 0.25) * s + z), (x + k * r1 * s, y, h1 * s + z)], [0.030 * s, 0.032 * s, 0.030 * s], mat, n=5)


def sack(m, x, y, z=0.0, r=0.29, h=0.40, seed=0, mat=None):
    """A sack with its neck tied, and the end of it standing up like an ear."""
    mat = mat or M('straw', 4.4); k = 0.94 + 0.12 * ((seed * 7) % 5) / 5
    m.part(); m.turned(x, y, [(r * 0.86, z), (r * 1.04, z + h * 0.20), (r * k, z + h * 0.52), (r * 0.60, z + h * 0.86), (r * 0.30, z + h)], mat, n=12, cap=mat, squash=0.80)
    m.part(); m.turned(x, y + 0.03, [(r * 0.40, z + h * 0.94), (r * 0.42, z + h * 1.10)], M('red', 3.2), n=9, cap=M('red', 3.6), squash=0.7)
    m.part(); m.turned(x, y + 0.03, [(r * 0.24, z + h * 1.08), (r * 0.52, z + h * 1.42), (r * 0.40, z + h * 1.46)], mat, n=9, cap=M('straw', 3.2), squash=0.45)


def sacks(seed=0):
    m = Model()
    for i, (x, y) in enumerate(((-0.33, 0.36), (0.33, 0.40))): sack(m, x, y, seed=seed + i)
    return m


def amphorae(mt, seed=0):
    """Wine, three jars of it, shoulder to shoulder and stopped with clay."""
    m = Model()
    for i, (x, y, t) in enumerate(((-0.42, 0.34, -7), (0.02, 0.22, 0), (0.44, 0.36, 7))):
        m.push((x, y, 0), ry=t); jar(m, mt, 0, 0, 0, s=1.02 if i == 1 else 0.94, kind=1, mat=mt.pot if (i + seed) % 2 else mt.pot2, stop=('cream', 4.2)); m.pop()
    return m


def pot(mt, big=False, seed=0):
    """What he breaks for what is in it."""
    m = Model(); jar(m, mt, 0, 0.26, 0, s=1.12 if big else 1.14, kind=3 if big else 0, mat=mt.pot if seed % 3 else mt.pot2); return m


def urn(seed=0):
    """Jars the dead were given for the journey: ash-coloured, with a lid, and the lid tied down."""
    m = Model(); k = seed % 2; clay = M('bone', 4.0)
    p = [(0.13, 0), (0.25, 0.14), (0.30, 0.34), (0.24, 0.54), (0.17, 0.62)] if k == 0 else [(0.12, 0), (0.26, 0.10), (0.30, 0.24), (0.25, 0.38), (0.18, 0.44)]
    top = p[-1][1]
    m.part(); m.turned(0, 0.26, p, clay, n=12, cap=clay)
    m.part(); m.turned(0, 0.26, [(p[2][0] + 0.004, p[2][1] - 0.03), (p[2][0] + 0.006, p[2][1] + 0.05)], M('dark', 2.8), n=12)
    m.part(); m.turned(0, 0.26, [(0.23, top - 0.01), (0.24, top + 0.05), (0.13, top + 0.14), (0.05, top + 0.17)], M('bone', 5.0), n=12, cap=M('bone', 5.4))
    m.part(); m.turned(0, 0.26, [(0.045, top + 0.16), (0.075, top + 0.22), (0.03, top + 0.27)], M('bronze', 4.4), n=8, cap=M('bronze', 5.0))
    return m


def grave(seed=0):
    """Where someone ordinary lies: a stone at his head, a heap of earth over him."""
    m = Model(); k = seed % 4; ln = 0.40 + 0.03 * (seed % 3); hy = 2 * ln + 0.02
    so = M('tomb', 3.9 + 0.15 * (seed % 3)); ed = M('stone', 4.6); w0 = 0.34
    m.part(); m.box(-w0, 0.04, 0, w0, 2 * ln, 0.11, ed, top=M('stone', 5.0)); m.box(-w0 + PX, 0.04 + PX, 0.11, w0 - PX, 2 * ln, 0.125, so, top=so)
    st = M('stone', 4.4); hi = M('stone', 5.4); w = 0.30; h = 0.42 + 0.06 * (seed % 3)
    if k == 1:      # a stela with a step in its shoulders
        m.part(); m.box(-w, hy, 0, w, hy + 0.16, h, st, top=hi); m.box(-w * 0.62, hy, h, w * 0.62, hy + 0.16, h + 0.16, st, top=hi)
    elif k == 3:      # a post with a crescent on it: he was the moon god's
        m.part(); m.box(-0.06, hy, 0, 0.06, hy + 0.12, h + 0.16, M('cedar', 4.4), top=M('cedar', 5.0))
        m.part(); m.limb([(-0.26, hy + 0.05, h + 0.40), (-0.21, hy + 0.05, h + 0.22), (0, hy + 0.05, h + 0.14), (0.21, hy + 0.05, h + 0.22), (0.26, hy + 0.05, h + 0.40)], [0.030, 0.050, 0.060, 0.050, 0.030], M('bronze', 4.8), n=6)
    else:      # a round-headed stone
        m.part(); m.box(-w, hy, 0, w, hy + 0.16, h, st, top=hi); a = np.linspace(0, math.pi, 7)
        for i in range(6):
            z0, z1 = h + math.sin(a[i]) * 0.17, h + math.sin(a[i + 1]) * 0.17; m.box(min(math.cos(a[i]), math.cos(a[i + 1])) * w, hy, h, max(math.cos(a[i]), math.cos(a[i + 1])) * w, hy + 0.16, min(z0, z1) + 0.01, st, top=hi)
    if k != 3: m.part(); m.box(-0.15, hy - 0.012, h * 0.62, 0.15, hy, h * 0.62 + PX, M('stone', 2.6)); m.box(-0.10, hy - 0.012, h * 0.62 - 2.2 * PX, 0.10, hy, h * 0.62 - 1.2 * PX, M('stone', 2.6))
    return m


def drum(side):
    """A war drum: a bull's hide drawn over a bowl as wide as a shield, laced down in the camp's colour, on three legs."""
    m = Model()
    m.part()
    for a in (-0.55, -2.59, 1.57): m.limb([(math.cos(a) * 0.40, 0.34 + math.sin(a) * 0.30, 0), (math.cos(a) * 0.22, 0.34 + math.sin(a) * 0.16, 0.36)], [0.045, 0.045], M('cedar', 4.0), n=5)
    m.part(); m.turned(0, 0.34, [(0.14, 0.26), (0.32, 0.36), (0.43, 0.56), (0.45, 0.70)], M(side, 3.9), n=14, cap=M('bronze', 4.6))
    m.part(); m.turned(0, 0.34, [(0.455, 0.66), (0.47, 0.71), (0.44, 0.75)], M('bronze', 4.7), n=14, cap=M('bronze', 5.2))
    m.part(); m.turned(0, 0.34, [(0.38, 0.752), (0.37, 0.765)], M('linen', 4.9), n=14, cap=M('linen', 5.0)); m.part(); m.turned(0, 0.34, [(0.15, 0.768), (0.14, 0.775)], M('straw', 3.6), n=11, cap=M('straw', 3.8))
    return m


def stool(seed=0):
    """Three legs and a round seat."""
    m = Model()
    m.part()
    for a in (-0.55, -2.59, 1.57): m.limb([(math.cos(a) * 0.27, 0.26 + math.sin(a) * 0.22, 0), (math.cos(a) * 0.17, 0.26 + math.sin(a) * 0.13, 0.30)], [0.04, 0.04], M('wood', 3.8), n=5)
    m.part(); m.turned(0, 0.26, [(0.27, 0.28), (0.29, 0.33), (0.27, 0.37)], M('wood', 4.4), n=12, cap=M('wood', 5.2)); return m


def basket(seed=0, full=None):
    """A basket of reed with a hoop over it, and whatever is in it: 'wool', 'bread', 'fish', 'onions', 'figs'."""
    m = Model()
    m.part(); m.turned(0, 0.3, [(0.20, 0), (0.29, 0.12), (0.33, 0.30)], M('reed', 4.2, m_reeds(2)), n=12, cap=M('dark', 2.4), squash=0.80); m.part(); m.turned(0, 0.3, [(0.345, 0.27), (0.36, 0.31), (0.345, 0.35)], M('wood', 4.8), n=12, squash=0.85)
    if full:
        col = {'bread': ('straw', 4.4), 'fish': ('stone', 5.0), 'onions': ('ochre', 4.6), 'wool': ('linen', 5.0), 'figs': ('fig', 3.6)}[full]; m.part()
        for k in range(8):
            a = k * 0.9 + seed; q = 0 if k == 7 else 1; m.blob(math.cos(a) * 0.17 * q, 0.3 + math.sin(a) * 0.12 * q, 0.36 + 0.03 * (k % 2), 0.10, 0.09, 0.08, M(*col), n=7, rings=4, seed=k)
    m.part(); m.limb([(-0.35, 0.3, 0.32), (-0.27, 0.3, 0.66), (0, 0.3, 0.80), (0.27, 0.3, 0.66), (0.35, 0.3, 0.32)], [0.030] * 5, M('wood', 4.6), n=5); return m


def crates(seed=0):
    """Two crates, a big one and a small one beside it: a frame, boards in it, and one board across the corner."""
    m = Model()
    def crate(x, y, s):
        fr, bd = M('wood', 4.8), M('wood', 3.5); a, h = s / 2, s * 0.72
        m.part(); m.box(x - a, y - a, 0, x + a, y + a, h, bd, top=M('wood', 4.2, m_planks(4, 'v', knots=False)))
        m.part()
        for sx in (x - a, x + a - 1.4 * PX): m.box(sx, y - a - 0.02, 0, sx + 1.4 * PX, y - a, h, fr)
        for z in (0, h - 1.2 * PX): m.box(x - a, y - a - 0.02, z, x + a, y - a, z + 1.2 * PX, fr)
        m.beam((x - a + PX, y - a - 0.015, PX), (x + a - PX, y - a - 0.015, h - PX), 0.9 * PX, fr)
        for (x0, y0, x1, y1) in ((x - a, y - a, x + a, y - a + PX), (x - a, y + a - PX, x + a, y + a), (x - a, y - a, x - a + PX, y + a), (x + a - PX, y - a, x + a, y + a)): m.box(x0, y0, h, x1, y1, h + 0.012, M('wood', 5.4), top=M('wood', 5.4))
    crate(-0.30 if seed % 2 == 0 else 0.30, 0.50, 0.92); crate(0.50 if seed % 2 == 0 else -0.50, 0.40, 0.62)
    return m


def torch(m, flame, frame=0):
    """The fire that stands beside a door: a bowl of bronze as wide as two hands, on a shaft with a knot in it, on three feet."""
    br, hi = M('bronze', 4.1), M('bronze', 5.2)
    m.part()
    for a in (-0.60, -2.54, 1.57): m.limb([(0, 0.18, 0.20), (math.cos(a) * 0.15, 0.18 + math.sin(a) * 0.12, 0.10), (math.cos(a) * 0.21, 0.18 + math.sin(a) * 0.17, 0.0)], [0.040, 0.035, 0.045], br, n=5)
    m.part(); m.turned(0, 0.18, [(0.055, 0.14), (0.050, 0.62), (0.095, 0.68), (0.050, 0.74), (0.050, 1.10), (0.085, 1.16)], br, n=9)
    m.part(); m.turned(0, 0.18, [(0.085, 1.14), (0.21, 1.24), (0.27, 1.38)], M('bronze', 3.3), n=12); m.turned(0, 0.18, [(0.275, 1.36), (0.29, 1.41), (0.25, 1.44)], hi, n=12, cap=M('glow', 1.6))
    flame(m, 0, 0.18, 1.40, 1.0, frame, seed=3, tongues=4)
    return m


def sandals(seed=0, sock=False):
    """Sandals, set out in a row, and no two of them a pair: a sole, a strap over the toes and one round the heel. (On one row there is a sock.)"""
    m = Model(); r = np.random.default_rng(seed + 5)
    for i in range(4):
        x = -0.60 + 0.40 * i; a = math.radians(float(r.uniform(-14, 14))); y = 0.34 + 0.05 * (i % 2); dx, dy = math.sin(a), math.cos(a); q = lambda u, v=0.0, h=0.0: (x + dx * u + dy * v, y + dy * u - dx * v, h)
        if sock and i == 2:
            m.part(); m.limb([q(0.26, 0, 0.09), q(0.02, 0, 0.09), q(-0.18, 0.02, 0.09), q(-0.24, 0.15, 0.08)], [0.10, 0.095, 0.10, 0.075], M('linen', 5.0), n=8); m.part(); m.limb([q(0.20, -0.09, 0.15), q(0.20, 0.09, 0.15)], [0.03, 0.03], M('red', 3.8), n=5); continue
        so = M('wood', (4.9, 4.2, 4.6, 5.1)[i]); st = M(('red', 'cedar', 'lapis', 'red')[(i + seed) % 4], 3.3)
        m.part(); m.limb([q(-0.24, 0, 0.03), q(-0.08, 0, 0.03), q(0.12, 0, 0.03), q(0.25, 0, 0.03)], [0.095, 0.085, 0.120, 0.090], so, n=9)
        for u, w in ((0.10, 0.125), (-0.15, 0.10)): m.part(); m.limb([q(u, -w, 0.06), q(u, 0, 0.15), q(u, w, 0.06)], [0.036, 0.040, 0.036], st, n=5)
    return m


def tortoise(seed=0):
    """A tortoise as big as a loaf: a high shell in plates, a wrinkled neck out to one side, four feet."""
    m = Model(); sh = M('green', 3.6); sk = M('straw', 3.4)
    m.part()
    for x, y in ((-0.22, 0.10), (0.20, 0.10), (-0.20, 0.42), (0.20, 0.42)): m.blob(x, y, 0.05, 0.085, 0.07, 0.06, sk, n=7, rings=4)
    m.part(); m.turned(0, 0.26, [(0.31, 0.06), (0.33, 0.11), (0.29, 0.15)], M('straw', 4.3), n=14, squash=0.82)
    m.part(); m.turned(0, 0.27, [(0.29, 0.13), (0.26, 0.25), (0.16, 0.34), (0.05, 0.37)], sh, n=14, cap=M('green', 4.8), squash=0.82)
    m.part()
    for k in range(6):
        a = k * math.pi / 3 + 0.3; m.limb([(math.cos(a) * 0.10, 0.27 + math.sin(a) * 0.08, 0.365), (math.cos(a) * 0.22, 0.27 + math.sin(a) * 0.18, 0.29), (math.cos(a) * 0.285, 0.27 + math.sin(a) * 0.235, 0.17)], [0.018] * 3, M('green', 2.0), n=4)
    m.part(); m.limb([(-0.28, 0.20, 0.12), (-0.40, 0.17, 0.17), (-0.47, 0.16, 0.19)], [0.055, 0.050, 0.075], sk, n=7); m.part(); m.blob(-0.52, 0.12, 0.215, 0.022, 0.02, 0.022, M('dark', 1.0), n=5, rings=3)
    return m
