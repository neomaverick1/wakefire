"""marks.py: the one big thing a room or a place is known by. A hall that could be any hall is nobody's: here are a wall of brooms, a flock in stone, a coffin on a tower,
a heap of three hundred years of pillows, the glazed beasts of the temple's walls, a mountain of gold, a king's eye that does not shut.
Each is a model like any other (forge.py); the maps' own scripts say where it stands."""
import math
import numpy as np
from forge import Model, Mat, M, RAMPS, hexes, m_mottle, m_planks, m_brick, hash2

PX = 1 / 16.0
TAU = 2 * math.pi


def gold(t=4.2): return M('gold', t, None, gloss=0.03)
def dark(t=1.4): return M('dark', t, None)
def ring(cx, cz, rx, rz=None, n=14, a0=0.0): return [(cx + math.cos(a0 + TAU * k / n) * rx, cz + math.sin(a0 + TAU * k / n) * (rz or rx)) for k in range(n)]
def rng_(s): return np.random.default_rng(s)


# ---------------------------------------------------------------- the houses of the dead
def broom_wall(n=11):
    """Every broom she ever had, hung in order: the first as tall as a man, the last a stump. There is a peg for the next."""
    m = Model(); w = 5.2
    m.part(); m.box(-w / 2, -0.06, 1.98, w / 2, 0, 2.10, M('wood', 4.2, m_planks(3, 'h')), top=M('wood', 5.0))
    for k in range(n + 1):
        x = -w / 2 + 0.26 + k * (w - 0.52) / n; m.part(); m.box(x - 0.03, -0.16, 2.00, x + 0.03, -0.06, 2.06, gold(4.4))
        if k == n: continue
        l = 0.98 - 0.045 * k; b = 0.50 - 0.041 * k; top = 1.98
        m.part(); m.beam((x, -0.11, top), (x + 0.02, -0.11, top - l), 0.055, M('wood', 4.5 - 0.1 * (k % 3)))
        z = top - l; c = M('reed' if k % 2 else 'straw', 4.3, m_planks(2, 'v', knots=False))
        m.part(); m.face([(x - 0.06, z + 0.04), (x - 0.13 - b * 0.10, z - b * 0.55), (x - 0.10 - b * 0.16, z - b), (x + 0.14 + b * 0.16, z - b), (x + 0.16 + b * 0.08, z - b * 0.55), (x + 0.09, z + 0.04)], -0.13, c)
        m.part(); m.box(x - 0.08, -0.16, z - 0.06, x + 0.11, -0.13, z + 0.03, M(('red', 'lapis', 'fig')[k % 3], 4.0))
    return m


def sheep_row(n=4, seed=0):
    """Some of his flock: in a row, all looking the same way, as stone sheep will."""
    m = Model(); r = rng_(seed)
    for k in range(n):
        x = k * 0.98 + r.uniform(-0.05, 0.05); st = M('stone', 4.5 + r.uniform(-0.3, 0.4), m_mottle(4, 0.5)); f = 1 if r.random() < 0.85 else -1
        m.part(); m.blob(x, 0.10, 0.37, 0.33, 0.13, 0.21, st, seed=seed * 7 + k, bump=0.08, n=11, rings=7)
        m.part()
        for lx in (-0.19, 0.17): m.box(x + lx - 0.04, 0.02, 0, x + lx + 0.04, 0.12, 0.20, M('stone', 3.3))
        m.part(); m.blob(x + 0.34 * f, 0.02, 0.47, 0.12, 0.08, 0.11, M('basalt', 4.3), n=8, rings=5); m.part(); m.blob(x + 0.27 * f, 0.02, 0.58, 0.10, 0.07, 0.06, st, n=7, rings=4)
    return m


def high_coffin():
    """His coffin, six steps up, so that even lying down he would be higher than anybody."""
    m = Model(); steps = 6; w, d = 3.4, 1.30
    for k in range(steps):
        s = 1.0 - 0.105 * k; z0 = 0.245 * k; c = M(('limewash', 'red')[k % 2], 4.2 if k % 2 == 0 else 3.4, m_brick(9, 4) if k % 2 == 0 else None)
        m.part(); m.box(-w / 2 * s, 0.02 + 0.02 * k, z0, w / 2 * s, d * s * 0.8, z0 + 0.245, c, top=M('limewash', 4.9))
        m.part(); m.box(-w / 2 * s, 0.0 + 0.02 * k, z0 + 0.19, w / 2 * s, 0.03 + 0.02 * k, z0 + 0.245, gold(4.2))
    z = 0.245 * steps
    m.part(); m.box(-0.74, 0.14, z, 0.74, 0.60, z + 0.40, M('alabaster', 4.3), top=M('alabaster', 5.0)); m.part(); m.box(-0.80, 0.10, z + 0.38, 0.80, 0.64, z + 0.50, M('alabaster', 4.6), top=M('alabaster', 5.3))
    for x in (-0.5, 0.0, 0.5): m.part(); m.box(x - 0.05, 0.09, z + 0.02, x + 0.05, 0.65, z + 0.51, gold(4.6))
    return m


def portraits():
    """The two of them, painted on the day, in one frame each: turned so that they look away from each other. Hers is hung a hand higher. There is a mark on the wall where his was."""
    m = Model()
    for sd, x, z, robe, hair in ((-1, -0.86, 1.28, 'lapis', 'basalt'), (1, 0.86, 1.46, 'red', 'wood')):
        m.part(); m.face(ring(x, z, 0.72, 0.80, 22), -0.02, gold(3.5)); m.part(); m.face(ring(x, z, 0.63, 0.71, 22), -0.05, gold(4.8)); m.part(); m.face(ring(x, z, 0.56, 0.64, 22), -0.07, M('fig' if sd > 0 else 'green', 3.0))
        m.part(); m.face([(x - 0.40, z - 0.46), (x + 0.40, z - 0.46), (x + 0.30, z - 0.16), (x + 0.12, z - 0.06), (x - 0.12, z - 0.06), (x - 0.30, z - 0.16)], -0.09, M(robe, 4.0))
        m.part(); m.face(ring(x + 0.03 * sd, z + 0.16, 0.20, 0.25, 14), -0.11, M('clay', 4.6)); m.part(); m.face([(x + 0.20 * sd, z + 0.18), (x + 0.31 * sd, z + 0.09), (x + 0.20 * sd, z + 0.06)][::sd], -0.12, M('clay', 4.9), two=True)          # (a nose, and where it points)
        m.part(); m.face([(x - 0.22, z + 0.10), (x - 0.24, z + 0.34), (x - 0.08, z + 0.47), (x + 0.10, z + 0.47), (x + 0.24, z + 0.34), (x + 0.10 * sd, z + 0.30), (x - 0.10 * sd, z + 0.22)], -0.13, M(hair, 2.8), two=True)
        m.part(); m.box(x + 0.10 * sd - 0.03, -0.15, z + 0.15, x + 0.10 * sd + 0.03, -0.13, z + 0.20, dark()); m.part(); m.beam((x + 0.05 * sd, -0.15, z + 0.03), (x + 0.16 * sd, -0.15, z + 0.0), 0.03, dark(2.0))
    m.part(); m.face(ring(-0.86, 1.62, 0.10, 0.10, 8), -0.005, M('bone', 3.4))
    return m


def big_knocker():
    """A knocker with nothing behind it but wall: a bull's face as big as a shield, and a ring in its nose that has been polished by three hundred years of hoping."""
    m = Model(); b = M('bronze', 4.0, m_mottle(6, 0.4), gloss=0.03); hi = M('bronze', 5.0, gloss=0.03); z = 1.40
    m.part(); m.face(ring(0, z, 0.94, 0.94, 26), -0.02, M('cedar', 3.3, m_planks(4, 'v'))); m.part(); m.face(ring(0, z, 0.84, 0.84, 26), -0.04, M('cedar', 4.0, m_planks(4, 'v')))
    for k in range(12): a = TAU * k / 12; m.part(); m.face(ring(math.cos(a) * 0.89, z + math.sin(a) * 0.89, 0.055, None, 7), -0.05, gold(4.6))
    for sd in (-1, 1):
        m.part(); m.limb([(0.28 * sd, -0.10, z + 0.34), (0.56 * sd, -0.14, z + 0.44), (0.72 * sd, -0.16, z + 0.66), (0.62 * sd, -0.18, z + 0.88)], [0.11, 0.10, 0.07, 0.02], M('bone', 4.6), n=7)
        m.part(); m.face([(0.30 * sd, z + 0.24), (0.66 * sd, z + 0.22), (0.50 * sd, z + 0.06), (0.28 * sd, z + 0.10)][::sd], -0.12, b, two=True)
    m.part(); m.face([(-0.36, z + 0.42), (-0.38, z + 0.10), (-0.24, z - 0.30), (-0.26, z - 0.54), (0.26, z - 0.54), (0.24, z - 0.30), (0.38, z + 0.10), (0.36, z + 0.42), (0.16, z + 0.54), (-0.16, z + 0.54)], -0.16, b)
    m.part(); m.face([(-0.14, z + 0.40), (0.14, z + 0.40), (0.0, z - 0.16)][::-1], -0.18, hi, two=True)
    for sd in (-1, 1): m.part(); m.face(ring(0.20 * sd, z + 0.12, 0.085, 0.07, 9), -0.19, M('limewash', 5.0)); m.part(); m.face(ring(0.19 * sd, z + 0.11, 0.045, 0.05, 7), -0.21, dark()); m.part(); m.face(ring(0.12 * sd, z - 0.42, 0.06, 0.05, 7), -0.19, dark())
    o, i = ring(0, z - 0.72, 0.32, 0.34, 20), ring(0, z - 0.72, 0.23, 0.25, 20)
    m.part()
    for k in range(20):
        a, b_ = o[k], o[(k + 1) % 20]; c, d = i[(k + 1) % 20], i[k]; m.quad((a[0], -0.24, a[1]), (b_[0], -0.24, b_[1]), (c[0], -0.24, c[1]), (d[0], -0.24, d[1]), gold(4.9 if a[1] > z - 0.72 else 4.2), two=True)
    return m


def tallies(k=0, w=3.4):
    """Somebody has kept count on the wall: in fives, each five struck through. Five, and five, and five, from the floor to as high as anybody can reach."""
    m = Model(); r = rng_(60 + k); ink = M('bone', 1.6)
    for j in range(3):
        x = -w / 2 + r.uniform(0, 0.12); z = 1.92 - j * 0.50
        while x < w / 2 - 0.66:
            m.part()
            for q in range(4): xx = x + q * 0.1875; m.box(xx, -0.015, z + r.uniform(-0.03, 0.03), xx + PX, 0, z + 0.34 + r.uniform(-0.03, 0.03), ink)
            m.beam((x - 0.10, -0.02, z + 0.06), (x + 0.72, -0.02, z + 0.29), PX, ink); x += 1.02
    return m


def tablet_tower(seed=3, n=17):
    """Ten to sixty, in the order they will be read, in one pile. It leans. It has been leaning since eleven."""
    m = Model(); r = rng_(seed); z = 0.0; x = 0.0
    m.part(); m.box(-0.66, 0.0, 0, 0.66, 0.62, 0.10, M('wood', 3.6, m_planks(3, 'h')), top=M('wood', 4.6)); z = 0.10
    for k in range(n):
        w = 0.52 - 0.012 * k + r.uniform(-0.05, 0.05); h = r.uniform(0.095, 0.135); x += 0.014 * (k > 4) + r.uniform(-0.035, 0.035); c = M(('clay', 'mud', 'sandstone')[k % 3], 4.2 + r.uniform(-0.3, 0.5))
        m.part(); m.box(x - w, 0.06, z, x + w, 0.50, z + h, c, top=M('clay', 5.0)); m.part(); m.box(x - w * 0.8, 0.045, z + h * 0.35, x + w * r.uniform(0.1, 0.8), 0.06, z + h * 0.55, dark(2.4)); z += h
    return m


def pillow_heap(seed=2):
    """Three hundred years of pillows, one for every year he is owed, as high as he can throw one."""
    m = Model(); r = rng_(seed); cols = (('red', 4.0), ('cream', 4.7), ('lapis', 3.9), ('ochre', 4.3), ('fig', 4.1), ('linen', 4.9), ('green', 4.0), ('limewash', 5.0))
    for lay, (cnt, z, sp) in enumerate(((6, 0.16, 1.42), (5, 0.48, 1.20), (5, 0.80, 0.98), (4, 1.10, 0.74), (3, 1.40, 0.48), (2, 1.68, 0.24), (1, 1.92, 0.0))):
        for q in range(cnt):
            x = (-sp + 2 * sp * q / max(cnt - 1, 1)) + r.uniform(-0.07, 0.07); c, t = cols[(lay * 3 + q * 5) % len(cols)]; tilt = r.uniform(-16, 16)
            m.push(at=(x, 0.10 + 0.04 * (q % 2), z), ry=tilt); m.part(); m.blob(0, 0, 0, 0.38, 0.17, 0.20, M(c, t), n=12, rings=7)
            for sx in (-0.36, 0.36): m.part(); m.blob(sx, -0.05, 0.13, 0.055, 0.04, 0.05, gold(4.4), n=6, rings=4); m.blob(sx, -0.05, -0.12, 0.055, 0.04, 0.05, gold(4.0), n=6, rings=4)
            m.pop()
    return m


# ---------------------------------------------------------------- the temple's walls: beasts as long as a cart, in glazed brick
def _plaque(m, w, h, z0):
    m.part(); m.box(-w / 2, -0.05, z0, w / 2, 0, z0 + h, M('lapis', 3.3, m_brick(8, 4, -0.5, 0.5)), top=M('lapis', 4.6))
    for zz in (z0 + 0.02, z0 + h - 0.13):
        m.part(); m.box(-w / 2, -0.07, zz, w / 2, -0.05, zz + 0.11, gold(3.9)); n = int(w / 0.36)
        for k in range(n): m.part(); m.face(ring(-w / 2 + (k + 0.5) * w / n, zz + 0.055, 0.048, None, 7), -0.085, M('limewash', 5.0))


def glazed(kind='bull', face=1):
    """One of Ninhal's beasts, walking: 'bull', 'lion', or 'dragon' (a snake's head, a lion's feet before, an eagle's behind, and a sting at the end of it). face: 1 it walks east."""
    m = Model(); w, h, z0 = 3.7, 1.66, 0.52; _plaque(m, w, h, z0); f = face; B = z0 + 0.17
    y = -0.08
    def poly(pts, mat, dy=0.0):
        p = [(x * f, B + z) for x, z in pts]; m.part(); m.face(p, y - dy, mat, two=True)
    def blob(x, z, rx, rz, mat, dy=0.0, n=14): m.part(); m.blob(x * f, y - dy, B + z, rx, 0.05, rz, mat, n=n, rings=7)
    if kind == 'bull':
        hide, blue, horn = M('gold', 3.9, m_mottle(7, 0.3)), M('lapis', 5.0), M('limewash', 5.0)
        for (x, l) in ((-0.98, 0.02), (-0.66, 0.10), (0.42, 0.06), (0.78, -0.02)): poly([(x - 0.11, 0.55), (x + 0.13, 0.55), (x + 0.07 + l, 0.10), (x - 0.06 + l, 0.10)], hide); poly([(x - 0.09 + l, 0.11), (x + 0.10 + l, 0.11), (x + 0.12 + l, 0.0), (x - 0.10 + l, 0.0)], dark(2.0), 0.01)
        blob(-0.08, 0.74, 1.02, 0.33, hide, 0.02, 18); blob(0.62, 0.86, 0.42, 0.34, hide, 0.04); blob(-0.80, 0.78, 0.36, 0.30, hide, 0.03)
        poly([(0.86, 1.06), (1.10, 1.12), (1.44, 0.86), (1.50, 0.66), (1.34, 0.56), (1.08, 0.70), (0.84, 0.72)], hide, 0.07); poly([(1.02, 1.08), (1.12, 1.34), (1.34, 1.38), (1.24, 1.26), (1.18, 1.06)], horn, 0.09)
        poly([(0.96, 1.04), (0.84, 0.98), (0.92, 0.88), (1.02, 0.94)], blue, 0.10); poly([(1.20, 0.94), (1.28, 0.96), (1.27, 0.88), (1.20, 0.86)], dark(0.8), 0.11); poly([(1.38, 0.74), (1.46, 0.74), (1.44, 0.68), (1.38, 0.68)], dark(1.0), 0.11)
        for k in range(6): blob(0.36 + 0.10 * k, 0.62 - 0.02 * abs(k - 2), 0.07, 0.10, blue, 0.09, 8)                                                                           # (the curls under its neck, and along its back)
        for k in range(9): blob(-0.96 + 0.19 * k, 1.04 + 0.05 * math.sin(k * 0.5), 0.07, 0.045, blue, 0.09, 8)
        m.part(); m.limb([(-1.10 * f, y - 0.04, B + 0.90), (-1.34 * f, y - 0.04, B + 0.74), (-1.36 * f, y - 0.04, B + 0.34)], [0.05, 0.04, 0.035], hide, n=6); blob(-1.36, 0.24, 0.08, 0.13, blue, 0.05, 8)
    elif kind == 'lion':
        hide, mane = M('limewash', 4.7, m_mottle(8, 0.2)), M('gold', 3.7, m_mottle(3, 0.8))
        for (x, l) in ((-1.04, -0.10), (-0.66, 0.12), (0.34, -0.10), (0.74, 0.16)): poly([(x - 0.13, 0.52), (x + 0.15, 0.52), (x + 0.10 + l, 0.10), (x - 0.06 + l, 0.10)], hide); blob(x + 0.08 + l, 0.06, 0.16, 0.07, hide, 0.03, 9)
        blob(-0.14, 0.70, 1.00, 0.26, hide, 0.02, 18); blob(-0.84, 0.72, 0.32, 0.27, hide, 0.03); blob(0.74, 0.84, 0.44, 0.46, mane, 0.05, 14); blob(0.94, 1.00, 0.36, 0.34, mane, 0.06, 12)
        poly([(0.96, 1.18), (1.20, 1.16), (1.50, 0.98), (1.52, 0.86), (1.30, 0.86), (1.14, 0.90), (1.28, 0.74), (1.42, 0.72), (1.36, 0.62), (1.08, 0.66), (0.92, 0.84)], hide, 0.09); poly([(1.16, 0.88), (1.48, 0.86), (1.38, 0.73), (1.26, 0.74)], M('red', 3.4), 0.10)
        for x in (1.30, 1.42): poly([(x, 0.87), (x + 0.06, 0.87), (x + 0.03, 0.79)], M('limewash', 5.2), 0.12)
        poly([(1.18, 1.05), (1.28, 1.05), (1.26, 0.98), (1.18, 0.98)], dark(0.8), 0.11); poly([(0.98, 1.16), (0.96, 1.30), (1.10, 1.26), (1.12, 1.15)], hide, 0.11)
        m.part(); m.limb([(-1.12 * f, y - 0.04, B + 0.78), (-1.40 * f, y - 0.04, B + 0.66), (-1.48 * f, y - 0.04, B + 0.90), (-1.34 * f, y - 0.04, B + 1.10)], [0.055, 0.045, 0.04, 0.035], hide, n=6); blob(-1.30, 1.14, 0.11, 0.08, mane, 0.05, 8)
    else:
        sk, sc = M('verdigris', 4.3, m_mottle(3, 0.9)), gold(4.4)
        for (x, l, c) in ((-0.92, 0.06, sc), (-0.58, 0.14, sc), (0.34, 0.06, sk), (0.66, 0.16, sk)): poly([(x - 0.10, 0.52), (x + 0.12, 0.52), (x + 0.07 + l, 0.08), (x - 0.04 + l, 0.08)], c); blob(x + 0.09 + l, 0.05, 0.15, 0.055, c, 0.03, 8)
        blob(-0.14, 0.66, 0.86, 0.20, sk, 0.02, 18); blob(0.54, 0.72, 0.30, 0.24, sk, 0.04); blob(-0.76, 0.68, 0.27, 0.24, sk, 0.03)
        m.part(); m.limb([(0.58 * f, y - 0.06, B + 0.78), (0.82 * f, y - 0.07, B + 1.00), (0.90 * f, y - 0.08, B + 1.24)], [0.18, 0.13, 0.10], sk, n=9); poly([(0.82, 1.34), (1.06, 1.36), (1.40, 1.20), (1.38, 1.12), (1.02, 1.10), (0.84, 1.16)], sk, 0.10)
        poly([(0.90, 1.34), (0.86, 1.48), (0.98, 1.36)], sc, 0.11); poly([(1.02, 1.28), (1.11, 1.28), (1.10, 1.21), (1.02, 1.21)], dark(0.8), 0.12); poly([(1.38, 1.16), (1.60, 1.22), (1.56, 1.16), (1.62, 1.08)], M('red', 4.2), 0.12)
        for k in range(8): poly([(-0.86 + 0.19 * k, 0.84), (-0.74 + 0.19 * k, 0.84), (-0.84 + 0.19 * k, 0.96)], sc, 0.07)
        m.part(); m.limb([(-0.96 * f, y - 0.04, B + 0.72), (-1.28 * f, y - 0.04, B + 0.78), (-1.46 * f, y - 0.04, B + 1.04), (-1.28 * f, y - 0.04, B + 1.28)], [0.10, 0.08, 0.06, 0.05], sk, n=8); poly([(-1.30, 1.24), (-1.14, 1.42), (-1.06, 1.24), (-1.20, 1.20)], sc, 0.08)
    return m


# ---------------------------------------------------------------- the king's tomb
def gold_mountain(seed=4):
    """Everything he had, in one heap, as the bearers left it when they were told that was enough: coin to the knees and over the head, cups, crowns, a harp, and a goat on top. Somebody had asked for a goat."""
    m = Model(); r = rng_(seed); coin = Mat(RAMPS['gold'], 3.7, m_mottle(2, 1.7)); w = 2.6
    m.part(); m.turned(0, 0.5, [(w, 0.0), (w * 0.93, 0.18), (w * 0.76, 0.52), (w * 0.55, 0.92), (w * 0.33, 1.34), (w * 0.15, 1.66), (0.10, 1.80)], coin, n=22, squash=0.34, cap=coin)
    for k in range(9): a = r.uniform(-2.9, -0.25); q = r.uniform(0.5, 0.95); m.part(); m.blob(math.cos(a) * w * q, 0.5 + math.sin(a) * w * q * 0.34, 0.10 + 1.55 * (1 - q), r.uniform(0.34, 0.60), 0.16, r.uniform(0.12, 0.20), coin, seed=k, bump=0.10, n=11, rings=6)
    def cup(x, y, z, s=1.0, mat=None): m.part(); m.turned(x, y, [(0.11 * s, 0 + z), (0.03 * s, 0.05 * s + z), (0.03 * s, 0.15 * s + z), (0.14 * s, 0.22 * s + z), (0.16 * s, 0.38 * s + z)], mat or gold(4.6), n=9, cap=dark(1.8), squash=0.6)
    def crown(x, y, z):
        m.part(); m.turned(x, y, [(0.20, z), (0.22, z + 0.14)], gold(4.9), n=12, cap=M('red', 3.0), squash=0.6)
        for q in range(7): a = -math.pi * q / 6; m.part(); m.face([(x + math.cos(a) * 0.20 - 0.05, z + 0.13), (x + math.cos(a) * 0.20 + 0.05, z + 0.13), (x + math.cos(a) * 0.22, z + 0.29)], y + math.sin(a) * 0.14 - 0.02, gold(5.2), two=True)
    cup(-1.66, -0.22, 0.30, 1.1); cup(1.50, -0.24, 0.34, 1.2, M('alabaster', 4.8)); cup(-0.66, -0.30, 0.76); cup(0.72, -0.20, 1.02, 0.9, M('lapis', 4.4)); crown(-1.16, -0.06, 0.74); crown(1.06, 0.02, 0.86); crown(0.06, -0.30, 1.04)
    for (x, z, l, c) in ((-1.9, 0.16, 0.9, 'iron'), (1.96, 0.20, 0.8, 'iron'), (0.44, 1.02, 0.8, 'bronze')): m.part(); m.beam((x, -0.1, z), (x + 0.24 * (1 if x < 0 else -1), -0.06, z + l), 0.07, M(c, 4.8)); m.part(); m.beam((x + 0.10 * (1 if x < 0 else -1) - 0.16, -0.1, z + l * 0.34), (x + 0.10 * (1 if x < 0 else -1) + 0.16, -0.1, z + l * 0.34), 0.06, gold(4.6))
    for k in range(26): a = r.uniform(-2.8, -0.35); q = r.uniform(0.15, 0.97); m.part(); m.face(ring(math.cos(a) * w * q, 0.10 + 1.66 * (1 - q) ** 0.9 + 0.05, 0.055, 0.045, 6), 0.5 + math.sin(a) * w * q * 0.34 - 0.20, gold((5.4, 4.9, 4.4)[k % 3]) if k % 5 else M(('red', 'lapis', 'green')[k % 3], 4.6))
    g = gold(4.8); z = 1.78; m.part(); m.blob(0, 0.44, z + 0.34, 0.30, 0.13, 0.16, g, n=11, rings=6); m.part()
    for lx in (-0.18, 0.18): m.box(lx - 0.035, 0.38, z, lx + 0.035, 0.46, z + 0.24, g)
    m.part(); m.blob(0.33, 0.38, z + 0.54, 0.12, 0.08, 0.11, g, n=8, rings=5)
    for sx in (0.28, 0.38): m.part(); m.limb([(sx, 0.38, z + 0.62), (sx - 0.06, 0.38, z + 0.78), (sx - 0.18, 0.38, z + 0.82)], [0.035, 0.03, 0.01], gold(5.3), n=5)
    m.light(0, -0.8, 1.0, 3.8, (1.0, 0.80, 0.36), 0.45)
    return m


def great_eye(w=3.4):
    """The king's eye, painted as wide as the wall allowed, with every lash. He had it done so that the staff would know."""
    m = Model(); z = 1.36; h = 0.60
    def lens(s, hh): return [(-w / 2 * s + w * s * k / 12, z + math.sin(math.pi * k / 12) * hh) for k in range(13)] + [(w / 2 * s - w * s * k / 12, z - math.sin(math.pi * k / 12) * hh * 0.82) for k in range(1, 12)]
    for k in range(9):
        t = (k + 1) / 10.0; x = -w / 2 + w * t; zz = z + math.sin(math.pi * t) * h; a = (t - 0.5) * 1.5; m.part(); m.beam((x, -0.02, zz), (x + math.sin(a) * 0.34, -0.02, zz + math.cos(a) * 0.30), 0.085, gold(4.4))
    m.part(); m.face(lens(1.06, h * 1.14)[::-1], -0.03, gold(3.9), two=True); m.part(); m.face(lens(0.97, h)[::-1], -0.05, dark(1.2), two=True); m.part(); m.face(lens(0.90, h * 0.84)[::-1], -0.07, M('limewash', 4.9), two=True)
    for r_, c, d in ((0.50, M('lapis', 2.8), 0.09), (0.44, M('lapis', 4.4), 0.11), (0.32, M('blue', 4.8), 0.12), (0.21, dark(0.8), 0.13)): m.part(); m.face(ring(0, z + 0.02, r_, r_ * 0.98, 22), -d, c)
    m.part(); m.face(ring(-0.13, z + 0.17, 0.09, None, 8), -0.15, M('limewash', 5.4)); m.part(); m.face([(-0.10, z - h * 0.78), (0.10, z - h * 0.78), (0.16, z - h * 1.28), (0, z - h * 1.46), (-0.16, z - h * 1.28)][::-1], -0.10, M('lapis', 4.6), two=True)
    return m


def falcon(w=4.0):
    """One of the king's birds, in gold leaf on the wall, its wings as wide as the passage is long. The eyes are two real rubies. They were two."""
    m = Model(); z = 1.52
    for sd in (-1, 1):
        for k in range(8):
            a = math.radians(4 - 9 * k); l = w / 2 * (1.0 - 0.062 * k); x0 = 0.20 * sd; z0 = z + 0.12 - 0.035 * k; x1, z1 = x0 + math.cos(a) * l * sd, z0 + math.sin(a) * l * 0.62; t = 0.11
            c = (gold(4.5), M('lapis', 4.2), M('red', 3.9), gold(4.0))[k % 4]; m.part(); m.face([(x0, z0 + t), (x1 - 0.10 * sd, z1 + t), (x1, z1), (x1 - 0.06 * sd, z1 - t * 0.9), (x0, z0 - t)][::-sd], -0.03 - 0.012 * (8 - k), c, two=True)
    m.part(); m.face([(-0.26, z + 0.26), (-0.34, z - 0.10), (-0.20, z - 0.62), (0, z - 0.80), (0.20, z - 0.62), (0.34, z - 0.10), (0.26, z + 0.26)], -0.16, gold(4.2)); m.part()
    for k in range(3): m.face([(-0.22 + 0.15 * k, z - 0.56), (-0.07 + 0.15 * k, z - 0.56), (-0.16 + 0.17 * k, z - 0.98), (-0.20 + 0.17 * k, z - 0.98)][::-1], -0.14, M('lapis', 3.9), two=True)
    for j in range(3):
        for k in range(3 - j % 2): m.part(); m.face(ring(-0.14 + 0.14 * k + 0.07 * (j % 2), z + 0.04 - 0.19 * j, 0.06, 0.08, 7), -0.18, M('red' if j % 2 else 'lapis', 4.2))
    m.part(); m.face(ring(0, z + 0.44, 0.21, 0.22, 14), -0.18, gold(4.8)); m.part(); m.face([(-0.08, z + 0.44), (0.08, z + 0.44), (0, z + 0.26)][::-1], -0.21, dark(1.6), two=True)
    m.part(); m.face(ring(-0.10, z + 0.50, 0.045, None, 7), -0.21, M('red', 4.8)); m.part(); m.face(ring(0.10, z + 0.50, 0.045, None, 7), -0.21, dark(0.8))
    return m


def tablet_wall(k=0, w=4.0):
    """Shelf over shelf of tablets to the top of the wall: every request for the key, and under each a gap where the answer goes."""
    m = Model(); r = rng_(70 + k); z0, rows = 0.44, 5
    m.part(); m.box(-w / 2 - 0.06, -0.05, z0 - 0.06, w / 2 + 0.06, 0, z0 + rows * 0.35 + 0.04, M('cedar', 2.4, m_planks(4, 'h')), top=M('cedar', 4.4))
    for j in range(rows):
        z = z0 + j * 0.35; m.part(); m.box(-w / 2 - 0.06, -0.22, z - 0.04, w / 2 + 0.06, 0, z, M('cedar', 3.8, m_planks(3, 'h')), top=M('cedar', 4.8)); x = -w / 2 + 0.04
        while x < w / 2 - 0.12:
            ww = r.uniform(0.07, 0.13); hh = r.uniform(0.19, 0.27); lean = r.random() < 0.10
            if r.random() < 0.9: m.part(); m.box(x, -0.18, z, x + ww, -0.05, z + hh * (0.8 if lean else 1.0), M(('clay', 'sandstone', 'mud', 'red')[r.integers(0, 4) if r.random() < 0.9 else 3], 4.1 + r.uniform(-0.4, 0.6)))
            x += ww + 0.018
    return m


# ---------------------------------------------------------------- out of doors
def first_olive(seed=5):
    """The oldest olive on the hill: the watchmen who built the shrine hung their cloaks in it. A trunk as wide as a cart that has turned round itself three times on the way up,
    split down the front into a hollow as big as a man, and a head as wide as a house."""
    import town
    r = rng_(seed); m = Model(); bark = M('trunk', 3.9, town.m_rings(5)); lit = M('trunk', 4.9, town.m_rings(4)); leaf = M('olive', 3.5, town.m_clumps(5), soft=True)
    # the roots, like knuckles
    for k, (x, y, e, w) in enumerate(((-1.5, -0.25, -2.5, 0.30), (-0.9, -0.55, -1.5, 0.24), (1.5, -0.2, 2.45, 0.30), (0.85, -0.6, 1.35, 0.22), (-1.2, 0.5, -2.2, 0.26), (1.3, 0.5, 2.1, 0.26))):
        m.part(); m.limb([(x * 0.55, y * 0.4 + 0.2, 0.62), (x * 0.85, y * 0.8 + 0.1, 0.26), (e, y, 0.02)], [w * 1.25, w, 0.08], bark, n=8)
    # the trunk: five ropes of it, turned about each other, standing apart at the front
    for k, a in enumerate((2.75, 2.05, 1.45, 0.85, 0.30)):
        pts = []; rr = []
        for i in range(8):
            t = i / 7.0; b = a + t * 1.15; w = 1.12 - 0.34 * math.sin(math.pi * min(1, t * 1.1)) + 0.16 * t
            pts.append((math.cos(b) * w, 0.28 + math.sin(b) * 0.55, 2.75 * t)); rr.append(0.52 - 0.17 * t + 0.03 * math.sin(k * 2 + t * 9))
        m.part(); m.limb(pts, rr, lit if k in (0, 1) else bark, n=9)
    for s, x0 in ((-1, -1.02), (1, 1.05)):                            # (the two lips of the hollow, in front of the rest)
        m.part(); m.limb([(x0, -0.28, 0), (x0 * 0.92, -0.34, 0.8), (x0 * 0.62, -0.32, 1.55), (x0 * 0.12 + s * 0.06, -0.22, 2.1), (-s * 0.35, 0.0, 2.8)], [0.44, 0.36, 0.33, 0.30, 0.24], lit if s < 0 else bark, n=9)
    m.part(); m.blob(0.0, 0.02, 0.82, 0.62, 0.10, 0.86, dark(0.5), n=16, rings=9)
    m.part(); m.blob(0.02, -0.10, 0.10, 0.62, 0.16, 0.12, M('green', 3.3, town.m_clumps(4)), n=12, rings=5)      # (the grass in it worn flat)
    # the branches
    for (x1, x2, z1, z2, w) in ((-1.5, -3.5, 2.9, 3.75, 0.34), (1.6, 3.6, 2.85, 3.6, 0.34), (-0.6, -1.3, 3.2, 4.5, 0.30), (0.7, 1.5, 3.2, 4.4, 0.30), (2.1, 3.3, 2.55, 2.75, 0.2)):
        m.part(); m.limb([(x1 * 0.35, 0.3, 2.35), (x1, 0.28, z1), (x2, 0.3, z2)], [w, w * 0.7, 0.09], bark, n=8)
    # the head: three great shelves of it and a crown, with the sky between them
    for (cx, cz, sx, sz, n) in ((-3.1, 4.15, 1.75, 0.62, 9), (3.15, 4.0, 1.75, 0.60, 9), (0.0, 4.75, 2.25, 0.85, 12), (-1.5, 5.45, 1.35, 0.5, 6), (1.7, 5.35, 1.35, 0.5, 6), (0.1, 6.0, 1.2, 0.42, 5)):
        m.part()
        for i in range(n):
            a = TAU * i / n + r.uniform(-0.3, 0.3); q = r.uniform(0.62, 1.0)
            rr = r.uniform(0.62, 0.86)
            m.blob(cx + math.cos(a) * sx * q, 0.3 + math.sin(a) * 0.5, cz + math.sin(a) * sz * q * 0.8 + r.uniform(-0.1, 0.1), rr, rr * 0.8, rr * 0.72, leaf, seed=seed * 11 + int(cx * 10) + i, bump=0.12, n=9, rings=5)
        m.blob(cx, 0.3, cz + 0.2, sx * 0.62, 0.5, sz * 0.9, leaf, seed=seed * 7 + int(cz * 10), bump=0.12, n=10, rings=5)
    return m


def swing(frame=0, n=8):
    """A plank on two ropes, from a branch nobody can see from underneath. It goes by itself."""
    m = Model(); a = math.sin(TAU * frame / n) * 0.42; L = 2.15; top = 2.75
    rope = M('straw', 3.2, None); wood = M('wood', 4.4, m_planks(4))
    x = math.sin(a) * L; z = top - math.cos(a) * L
    for s in (-0.34, 0.34):
        m.part(); m.limb([(s * 0.9, 0.0, top), (s + x * 0.5, 0.0, (top + z) / 2 + 0.02), (s + x, 0.0, z + 0.03)], [0.045, 0.045, 0.045], rope, n=5)
    c, q = math.cos(a * 0.8), math.sin(a * 0.8)
    m.part(); m.limb([(x - 0.5 * c, 0.0, z - 0.5 * q * 0.5), (x + 0.5 * c, 0.0, z + 0.5 * q * 0.5)], [0.085, 0.085], wood, n=6)
    return m


def fieldpier(depth, h=1.22, seed=0, w=0.62, ramp='stone', tone=3.7):
    """Where a terrace wall steps back to follow the hill: a pier of the biggest stones they had, as deep as the step. Its foot is at the origin, it runs away from us."""
    from wild import m_fieldstone
    r = rng_(seed); m = Model(); st = M(ramp, tone, m_fieldstone(13, 10, seed % 89)); cap = M(ramp, tone, m_mottle(5, 0.5))
    m.part(); m.box(-w / 2, 0, 0, w / 2, depth + 0.3, h - 0.1, st, top=cap)
    y = -0.05
    while y < depth + 0.28:
        d = float(r.uniform(0.34, 0.5)); o = float(r.uniform(0.02, 0.08))
        m.part(); m.box(-w / 2 - o, y, h - 0.11, w / 2 + o, min(depth + 0.32, y + d - 0.03), h + 0.06 + float(r.uniform(-0.02, 0.03)), M(ramp, tone + float(r.uniform(-0.3, 0.3)), m_mottle(5, 0.5)), top=M(ramp, tone + 0.1 + float(r.uniform(-0.3, 0.3)), m_mottle(5, 0.5)))
        y += d
    return m


def olive_lights(leaves, n=30, seed=3, frames=4):
    """What the first olive has in it in the dream: every lamp the watch ever lost, lit, each on its bit of string. leaves: where its own picture is green (h, w). Gives the
    function that paints them, picture by picture, on a canvas of the tree's own size."""
    r = rng_(seed); ys, xs = np.nonzero(leaves); spots = []
    while len(spots) < n and len(ys):
        k = int(r.integers(0, len(ys))); x, y = int(xs[k]), int(ys[k])
        if y < 8 or y + 9 >= leaves.shape[0] or not leaves[y + 4, x] or any(abs(x - a) < 11 and abs(y - b) < 10 for (a, b, _, _) in spots): ys = np.delete(ys, k); xs = np.delete(xs, k); continue
        spots.append((x, y, int(r.integers(2, 6)), int(r.integers(0, frames))))
    HOT, WARM, LOW, RIM = (255, 246, 196, 255), (255, 206, 104, 255), (226, 138, 58, 255), (92, 52, 44, 255)

    def paint(cv, ax, ay, fi):
        for (x, y, s, ph) in spots:
            up = (fi + ph) % frames
            for j in range(s): cv.px(x, y + j, RIM)
            y0 = y + s
            for (dx, dy) in ((-1, 0), (0, 0), (1, 0), (-2, 1), (2, 1), (-2, 2), (2, 2), (-1, 3), (0, 3), (1, 3)): cv.px(x + dx, y0 + dy, RIM)
            for dx in (-1, 0, 1):
                for dy in (1, 2): cv.px(x + dx, y0 + dy, HOT if dx == 0 and up != 2 else WARM if up != 2 else LOW)
            if up == 0: cv.px(x, y0 + 1, HOT); cv.px(x - 1, y0 + 2, HOT)
    return paint
