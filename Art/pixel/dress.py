"""What the dungeons are furnished with. Each of the four had people in it, and people leave things about:

the ziggurat   the priests of a moon god, their stargazing, their bulls and what it takes to keep a bull
the king's     everything a man tried who could not sleep: beds, pillows, draughts, sheep, a cradle; and a staff
  tomb         that was never told to stop trying
the crypt      a guardroom, off duty for four hundred years
the barrow     two armies' camp, and the tools of the masons who had to build it for both of them

Units are tiles (x east, y north, z up), the origin is the middle of the front foot; what hangs on a wall has the
wall at y = 0 and stands out from it towards us.   python3 dress.py out.png   draws the lot on one sheet."""
import math
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
import town
from forge import Model, M, hash2, fbm, m_mottle, m_planks, m_ashlar, m_brick, m_rubble, m_stripes

PX = 1 / 16.0
TAU = 2 * math.pi


def rnd(seed):
    return np.random.default_rng(seed)


def _disc(m, x, y, z, r, mat, n=12):
    """A round flat thing hung on a wall, or painted on one."""
    m.face([(x + math.cos(a) * r, z + math.sin(a) * r) for a in np.linspace(0, TAU, n + 1)[:-1]], y, mat, two=True)


def _crescent(m, x, y, z, r, mat, open_=0.55, n=11, turn=0.0):
    """A moon lying on its back, the way it does over this country."""
    out = [(math.cos(a) * r, math.sin(a) * r) for a in np.linspace(math.pi * 1.0, TAU, n)]
    inn = [(math.cos(a) * r * 0.86, math.sin(a) * r * 0.62 + r * open_ * 0.18) for a in np.linspace(TAU, math.pi * 1.0, n)]
    c, s = math.cos(turn), math.sin(turn)
    P = lambda q: (x + q[0] * c - q[1] * s, z + q[0] * s + q[1] * c)
    for i in range(n - 1):
        a, b, d, e = P(out[i]), P(out[i + 1]), P(inn[n - 2 - i]), P(inn[n - 1 - i])
        m.quad((a[0], y, a[1]), (b[0], y, b[1]), (d[0], y, d[1]), (e[0], y, e[1]), mat, two=True)


def _flame(m, x, y, z, s=0.5, frame=0, seed=0, light=1.6):
    town.flame(m, x, y, z, s=s, frame=frame, seed=seed, tongues=3)
    if light:
        m.light(x, y, z + 0.1, light, (1.0, 0.72, 0.38), 0.5)


# ------------------------------------------------------------------ the ziggurat
def m_moons(z0, x0):
    """The month, down a cloth: new, half, full, half, new, in gold; a fringe of it at the foot."""
    def f(u, v, P, seed):
        X, Z = (P[..., 0] - x0) * 16, (z0 - P[..., 2]) * 16
        on = np.zeros(X.shape, bool)
        for k, ph in enumerate((-0.75, -0.3, 0.0, 0.3, 0.75)):
            cz = 4.0 + k * 4.6
            r = 1.9 if ph else 2.4
            q = np.hypot(X, Z - cz)
            on |= (q <= r) & ~(np.hypot(X - ph * 3.4, Z - cz) <= r * 0.95) if ph else (q <= r)
        on |= np.abs(np.abs(X) - 7.2) < 0.7
        return np.where((np.mod(np.round(Z), 7) == 6), -0.35, 0.0), on
    return f


def hanging(ramp='blue', kind='moons', w=1.1, h=1.62, top=2.34, seed=0):
    """A cloth on a rod against a wall, and what is woven in it: the month ('moons'), a bull, bars, or an eye."""
    m = Model()
    rod = M('gold', 3.5)
    m.part(); m.limb([(-w / 2 - 0.12, -0.08, top), (w / 2 + 0.12, -0.08, top)], 0.035, rod, n=5)
    for sx in (-1, 1):
        m.part(); m.blob(sx * (w / 2 + 0.13), -0.08, top, 0.06, 0.06, 0.06, M('gold', 4.2), n=6, rings=4)
    if kind == 'moons':
        marks, r2 = m_moons(top, 0.0), 'gold'
    elif kind == 'bull':
        def marks(u, v, P, seed_):
            X, Z = P[..., 0] * 16, (top - 0.72 - P[..., 2]) * 16
            head = (np.abs(X) < 2.6 - np.clip(Z, 0, 6) * 0.22) & (Z > -2) & (Z < 6)
            horn = (np.abs(np.hypot(X, Z + 5.4) - 4.9) < 0.95) & (Z > -5.5) & (Z < -0.6)
            ear = (np.abs(np.abs(X) - 3.6) < 1.2) & (np.abs(Z + 0.6) < 0.8)
            line = np.abs(np.abs(X) - 7.2) < 0.7
            return np.zeros(X.shape), head | horn | ear | line
        r2 = 'gold'
    elif kind == 'eye':
        def marks(u, v, P, seed_):
            X, Z = P[..., 0] * 16, (top - 0.78 - P[..., 2]) * 16
            lid = np.abs(Z) < 3.4 * (1 - (X / 7.0) ** 2)
            rim = lid & (np.abs(Z) > 3.4 * (1 - (X / 7.0) ** 2) - 1.1)
            pup = np.hypot(X, Z) < 1.7
            ray = (np.abs(Z) > 4.6) & (np.abs(Z) < 7.5) & (np.mod(np.round(X) + 8, 4) == 0) & (np.abs(X) < 7)
            return np.where(lid & ~rim & ~pup, 0.8, 0.0), rim | pup | ray
        r2 = 'gold'
    else:
        def marks(u, v, P, seed_):
            Z = (top - P[..., 2]) * 16
            return np.zeros(Z.shape), np.mod(Z, 9) < 3
        r2 = 'cream'
    cloth = M(ramp, 3.4, marks, ramp2=r2, soft=True)
    g = []
    for j in range(7):
        z = top - 0.02 - h * j / 6
        g.append([(-w / 2 + w * i / 10, -0.07 - 0.05 * (j / 6.0) * (0.5 + 0.5 * math.sin(i * 1.9 + seed)), z) for i in range(11)])
    m.part(); m.sheet(g, cloth)
    m.part()
    for i in range(6):
        x = -w / 2 + 0.05 + (w - 0.1) * i / 5
        m.limb([(x, -0.11, top - h), (x, -0.1, top - h - 0.13)], [0.025, 0.012], M('gold', 3.0, soft=True), n=4)
    return m


def seated(k=0):
    """A ruler of the city, seated, in black stone: a round cap, a shaven face, his hands folded in his lap, and what he
    built written down the front of his skirt."""
    m = Model()
    st = M('basalt', 4.1, m_mottle(9, 0.3))
    lit = M('basalt', 4.7, m_mottle(8, 0.3))
    m.part(); m.box(-0.62, 0.0, 0, 0.62, 1.05, 0.2, M('sandstone', 3.9, m_ashlar(10, 4)), top=M('sandstone', 4.6))
    m.part(); m.box(-0.46, 0.42, 0.2, 0.46, 0.98, 0.98, st, top=lit)                                     # the block he sits on
    m.part(); m.box(-0.38, 0.08, 0.2, 0.38, 0.62, 0.94, M('basalt', 4.3, town.m_cuneiform(4)), top=lit)     # the skirt, with the writing
    m.part(); m.box(-0.22, 0.02, 0.2, -0.04, 0.12, 0.3, lit); m.box(0.04, 0.02, 0.2, 0.22, 0.12, 0.3, lit)     # his feet
    m.part(); m.turned(0, 0.6, [(0.32, 0.92), (0.33, 1.2), (0.4, 1.5), (0.36, 1.62), (0.13, 1.7)], st, n=10, squash=0.62, cap=st)
    for sx in (-1, 1):                                                                                      # arms, folded
        m.part(); m.limb([(sx * 0.38, 0.56, 1.5), (sx * 0.42, 0.4, 1.16), (sx * 0.08, 0.2, 1.06)], [0.11, 0.1, 0.08], st, n=6)
    m.part(); m.blob(0, 0.2, 1.05, 0.13, 0.07, 0.06, lit, n=7, rings=4)
    m.part(); m.blob(0, 0.5, 1.88, 0.22, 0.19, 0.24, M('basalt', 5.3, m_mottle(8, 0.25)), n=10, rings=7)
    m.part(); m.turned(0, 0.6, [(0.24, 2.0), (0.26, 2.05), (0.24, 2.18), (0.12, 2.26)], M('basalt', 3.7, m_brick(3, 2, -0.7, 0.4)), n=10, cap=M('basalt', 4.2))
    for sx in (-1, 1):
        m.part(); m.blob(sx * 0.09, 0.33, 1.88, 0.05, 0.02, 0.036, M('cream', 5.0), n=7, rings=4); m.blob(sx * 0.09, 0.31, 1.88, 0.02, 0.015, 0.024, M('dark', 0.6), n=5, rings=3)
    return m


def lamp_tree(frame=0, arms=3):
    """A bronze lampstand as tall as a man with a saucer lamp at the end of every arm."""
    m = Model()
    br = M('bronze', 3.7)
    m.part()
    for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
        m.limb([(math.cos(a) * 0.26, 0.2 + math.sin(a) * 0.15, 0), (0, 0.2, 0.2)], [0.03, 0.035], br, n=5)
    m.part(); m.turned(0, 0.2, [(0.04, 0.18), (0.035, 0.7), (0.065, 0.74), (0.035, 0.78), (0.03, 1.62)], br, n=7)
    k = 0
    for i, z in enumerate((0.98, 1.3)):
        span = 0.5 - i * 0.14
        for sx in (-1, 1):
            m.part(); m.limb([(0, 0.2, z), (sx * span * 0.7, 0.2, z - 0.04), (sx * span, 0.2, z + 0.1)], [0.024, 0.022, 0.022], br, n=5)
            m.part(); m.turned(sx * span, 0.2, [(0.03, z + 0.08), (0.1, z + 0.13), (0.1, z + 0.15)], M('bronze', 4.2), n=8, cap=M('dark', 1.6))
            _flame(m, sx * span, 0.2, z + 0.14, 0.34, frame + k, k, light=0); k += 1
    m.part(); m.turned(0, 0.2, [(0.03, 1.6), (0.12, 1.66), (0.12, 1.69)], M('bronze', 4.2), n=8, cap=M('dark', 1.6))
    _flame(m, 0, 0.2, 1.68, 0.42, frame, 9, light=0)
    m.light(0, 0.1, 1.3, 3.6, (1.0, 0.74, 0.4), 0.72)
    return m


def star_table():
    """Where the priests did their sums: a round clay map of the sky on a table, and a bronze tube on three legs to do them with."""
    m = Model()
    wood = M('cedar', 3.8, m_planks(4, 'h'))
    m.part(); m.box(-0.72, 0.08, 0.5, 0.3, 0.78, 0.58, wood, top=M('cedar', 4.5, m_planks(4, 'h', knots=False)))
    m.part()
    for (x, y) in ((-0.68, 0.1), (0.2, 0.1), (-0.68, 0.7), (0.2, 0.7)):
        m.box(x, y, 0, x + 0.07, y + 0.07, 0.5, M('cedar', 3.2))

    def sky(u, v, P, seed):
        X, Y = P[..., 0] + 0.22, P[..., 1] - 0.43
        r = np.hypot(X, Y); a = np.arctan2(Y, X)
        ray = np.abs(((a / TAU * 8 + 0.5) % 1.0) - 0.5) < 0.05 / np.maximum(r * 3, 0.12)
        dot = hash2(np.floor(X * 18).astype(int), np.floor(Y * 18).astype(int), 5) > 0.84
        return np.zeros(X.shape), (ray | dot | (np.abs(r - 0.2) < 0.02)) & (r < 0.32)
    m.part(); m.cyl(-0.22, 0.43, 0.58, 0.64, 0.35, M('clay', 4.0), n=14, cap=M('clay', 4.4, sky, ramp2='dark'))
    m.part(); m.box(-0.66, 0.16, 0.58, -0.5, 0.34, 0.62, M('clay', 4.8)); m.box(0.08, 0.5, 0.58, 0.26, 0.7, 0.62, M('sandstone', 5.0))
    br = M('bronze', 3.8)
    m.part()
    for a in (0.4, 2.6, 4.7):
        m.limb([(0.62 + math.cos(a) * 0.24, 0.34 + math.sin(a) * 0.16, 0), (0.62, 0.34, 0.92)], [0.026, 0.022], M('cedar', 3.9), n=4)
    m.part(); m.limb([(0.46, 0.18, 0.78), (0.84, 0.56, 1.36)], [0.07, 0.055], br, n=7)
    m.part(); m.limb([(0.62, 0.34, 1.0), (0.66, 0.38, 1.06)], [0.085, 0.085], M('gold', 3.8), n=7)
    return m


def kettledrum():
    """The temple's great drum: a bronze goblet with a bull's hide over the mouth of it, and a stick with a knob."""
    m = Model()
    br = M('bronze', 3.4, m_mottle(6, 0.35))
    m.part(); m.turned(0, 0.5, [(0.42, 0.0), (0.4, 0.06), (0.2, 0.34), (0.16, 0.5), (0.3, 0.7), (0.52, 1.0), (0.55, 1.2), (0.54, 1.26)], br, n=16, cap=M('straw', 4.4, m_mottle(7, 0.35)))
    m.part(); m.turned(0, 0.5, [(0.565, 1.12), (0.575, 1.16), (0.565, 1.2)], M('gold', 3.8), n=16)
    m.part()
    for a in np.linspace(0, TAU, 13)[:-1]:
        m.blob(math.cos(a) * 0.55, 0.5 + math.sin(a) * 0.55, 1.05, 0.035, 0.035, 0.035, M('gold', 3.6), n=5, rings=3)
    m.part(); m.limb([(0.7, 0.16, 0.02), (0.56, 0.34, 1.0)], [0.03, 0.03], M('wood', 4.0), n=5)
    m.part(); m.blob(0.55, 0.35, 1.04, 0.09, 0.09, 0.09, M('red', 3.6), n=7, rings=5)
    return m


def manger(seed=0, w=2.0):
    """A feeding trough, full, and more of the same on the floor round it."""
    m = Model(); r = rnd(seed)
    st = M('sandstone', 3.9, m_ashlar(12, 5))
    m.part(); m.box(-w / 2, 0.05, 0, w / 2, 0.62, 0.46, st, top=M('sandstone', 4.7))
    m.part(); m.box(-w / 2 + 0.1, 0.14, 0.4, w / 2 - 0.1, 0.54, 0.47, M('dark', 1.5))
    hay = [M('straw', 3.4, m_mottle(3, 0.7), soft=True), M('straw', 4.1, m_mottle(3, 0.7), soft=True)]
    for i in range(7):
        x = -w / 2 + 0.24 + (w - 0.48) * i / 6
        m.part(); m.blob(x, 0.34, 0.5, 0.22, 0.17, 0.13 + 0.05 * r.uniform(), hay[i % 2], seed=i, bump=0.3, n=8, rings=5)
    for i in range(9):
        x, y = r.uniform(-w / 2 - 0.1, w / 2 + 0.1), r.uniform(-0.12, 0.06)
        m.part(); m.limb([(x, y, 0.02), (x + r.uniform(-0.2, 0.2), y + r.uniform(-0.06, 0.06), 0.04)], 0.018, hay[1], n=3)
    return m


def hay(seed=0):
    """A stack of cut fodder, tied, and the fork that goes with it."""
    m = Model(); r = rnd(seed + 40)
    a, b = M('straw', 3.3, m_mottle(3, 0.8)), M('straw', 4.0, m_mottle(3, 0.8))
    for i, (x, y, z) in enumerate(((-0.42, 0.34, 0.0), (0.18, 0.36, 0.0), (-0.12, 0.38, 0.4))):
        m.part(); m.box(x - 0.3, y - 0.24, z, x + 0.3, y + 0.24, z + 0.4, a if i % 2 else b, top=M('straw', 4.7, m_mottle(3, 0.8)))
        m.part(); m.box(x - 0.31, y - 0.25, z + 0.17, x + 0.31, y - 0.24, z + 0.21, M('wood', 2.8))
    m.part(); m.limb([(0.66, 0.06, 0.0), (0.52, 0.46, 1.5)], [0.042, 0.04], M('wood', 4.1), n=5)
    m.part()
    for dx in (-0.09, 0.0, 0.09):
        m.limb([(0.66, 0.06, 0.1), (0.66 + dx, 0.02, 0.06), (0.66 + dx, -0.04, 0.0)], 0.032, M('bronze', 3.9), n=4)
    return m


def shovel():
    """A shovel against a wall, and a bucket. Nobody has said what for."""
    m = Model()
    m.part(); m.limb([(-0.19, 0.0, 0.0), (-0.12, 0.2, 1.4)], [0.042, 0.04], M('wood', 4.1), n=5)
    m.part(); m.box(-0.32, -0.03, 0.0, -0.06, 0.02, 0.34, M('bronze', 3.4, m_mottle(4, 0.4)))
    m.part(); m.turned(0.26, 0.14, [(0.15, 0.0), (0.2, 0.34), (0.2, 0.37)], M('wood', 3.7, m_planks(3, 'v', knots=False)), n=9, cap=M('dark', 1.6))
    m.part(); m.limb([(0.08, 0.14, 0.36), (0.26, 0.12, 0.6), (0.44, 0.14, 0.36)], 0.018, M('bronze', 3.4), n=4)
    return m


def scaffold(seed=0):
    """Where the wall was being mended: poles, two boards, a bucket of lime, and a ladder that has seen better."""
    m = Model()
    pole = M('wood', 4.0, m_mottle(5, 0.3))
    m.part()
    for x in (-0.95, 0.95):
        m.limb([(x, -0.06, 0), (x, -0.02, 2.2)], [0.045, 0.035], pole, n=5)
    m.part(); m.limb([(-1.05, -0.05, 1.3), (1.05, -0.05, 1.3)], 0.035, pole, n=5); m.limb([(-1.0, -0.05, 0.3), (0.95, -0.05, 1.28)], 0.028, pole, n=5)
    m.part(); m.box(-1.05, -0.36, 1.32, 1.0, 0.0, 1.38, M('wood', 3.9, m_planks(3, 'h')), top=M('wood', 4.6, m_planks(3, 'h')))
    m.part(); m.turned(-0.5, -0.18, [(0.1, 1.38), (0.14, 1.6), (0.14, 1.62)], M('wood', 3.4), n=8, cap=M('limewash', 5.2))
    m.part(); m.blob(0.36, -0.2, 1.42, 0.13, 0.08, 0.05, M('limewash', 4.6), n=7, rings=3)
    m.part()
    for sx in (-0.16, 0.16):
        m.limb([(0.58 + sx, -0.44, 0), (0.5 + sx, -0.32, 1.5)], 0.026, M('cedar', 3.8), n=4)
    for i in range(5):
        if i != 3:                                                      # one rung short
            z = 0.22 + i * 0.27
            m.limb([(0.42 - z * 0.053, -0.44 + z * 0.08, z), (0.74 - z * 0.053, -0.44 + z * 0.08, z)], 0.02, M('cedar', 4.1), n=4)
    return m


def little_bull():
    """A calf in bronze on a block: a sketch for something bigger."""
    m = Model()
    br = M('bronze', 3.7, m_mottle(5, 0.3))
    m.part(); m.box(-0.44, 0.02, 0, 0.44, 0.44, 0.5, M('sandstone', 4.0, m_ashlar(9, 5)), top=M('sandstone', 4.7))
    m.part(); m.blob(0.02, 0.23, 0.92, 0.32, 0.13, 0.15, br, n=9, rings=6)
    m.part()
    for (x, y) in ((-0.2, 0.15), (-0.18, 0.31), (0.2, 0.15), (0.22, 0.31)):
        m.limb([(x, y, 0.5), (x, y, 0.86)], [0.04, 0.055], br, n=5)
    m.part(); m.blob(-0.38, 0.2, 1.1, 0.13, 0.1, 0.11, br, n=8, rings=5)
    m.part(); m.blob(-0.5, 0.19, 1.05, 0.06, 0.06, 0.05, M('bronze', 4.4), n=6, rings=4)
    m.part()
    for sy in (0.1, 0.3):
        m.limb([(-0.34, sy, 1.2), (-0.36, sy + (0.05 if sy > 0.2 else -0.05), 1.32), (-0.42, sy, 1.38)], [0.03, 0.022, 0.008], M('gold', 4.1), n=4)
    m.part(); m.limb([(0.34, 0.23, 0.98), (0.44, 0.22, 0.8), (0.42, 0.2, 0.66)], [0.02, 0.018, 0.03], br, n=4)
    return m


def offering(k=0):
    """A clay stand as high as a man's belt with something on it for a god."""
    m = Model()
    cl = M('clay', 3.9, m_mottle(5, 0.35))
    m.part(); m.turned(0, 0.26, [(0.2, 0.0), (0.1, 0.2), (0.08, 0.6), (0.12, 0.76), (0.27, 0.86), (0.29, 0.92)], cl, n=11, cap=M('clay', 3.1))
    m.part(); m.turned(0, 0.26, [(0.112, 0.3), (0.112, 0.36)], M('dark', 2.6), n=10)
    if k == 0:                                                        # bread, flat, and a great deal of it
        for i in range(4):
            m.part(); m.blob(0.01 * i, 0.26, 0.97 + i * 0.07, 0.2 - i * 0.02, 0.18 - i * 0.02, 0.04, M('ochre', 3.4 + (i % 2) * 0.5, m_mottle(3, 0.4)), n=9, rings=4)
    elif k == 1:                                                      # pomegranates
        for (x, y, z) in ((-0.1, 0.2, 1.0), (0.1, 0.2, 1.0), (0.0, 0.34, 1.0), (0.0, 0.24, 1.14)):
            m.part(); m.blob(x, y, z, 0.1, 0.1, 0.09, M('red', 3.6), n=7, rings=5)
    else:                                                             # a goose, plucked, with an opinion
        m.part(); m.blob(0, 0.26, 1.03, 0.2, 0.15, 0.11, M('linen', 4.2, m_mottle(3, 0.3)), n=9, rings=5)
        m.part(); m.limb([(-0.15, 0.24, 1.05), (-0.27, 0.18, 1.0), (-0.3, 0.12, 0.84)], [0.05, 0.04, 0.045], M('linen', 4.0), n=5)
        m.part(); m.blob(-0.3, 0.09, 0.8, 0.05, 0.06, 0.04, M('ochre', 3.8), n=5, rings=3)
    return m


def duck_weights():
    """Three weights in polished stone on a bench, each in the shape of a duck: one you can lift, one two priests can, and one."""
    m = Model()
    m.part(); m.box(-1.0, 0.08, 0.0, 1.0, 0.56, 0.24, M('brick', 4.0, m_brick(6, 3)), top=M('sandstone', 3.9, m_mottle(8, 0.3)))
    for (x, k, ramp, t) in ((-0.74, 0.62, 'alabaster', 4.7), (-0.28, 0.95, 'red', 3.5), (0.46, 1.5, 'basalt', 4.6)):
        st, hi = M(ramp, t, m_mottle(6, 0.25)), M(ramp, t + 0.5)
        w = 0.3 * k
        z = 0.24
        m.part(); m.blob(x + 0.04 * k, 0.32, z + 0.15 * k, w * 0.86, 0.15 * k, 0.15 * k, st, n=12, rings=7)
        m.part(); m.limb([(x + w * 0.6, 0.32, z + 0.18 * k), (x + w * 1.02, 0.32, z + 0.27 * k)], [0.09 * k, 0.02], st, n=6)
        m.part(); m.limb([(x - w * 0.62, 0.3, z + 0.2 * k), (x - w * 0.74, 0.29, z + 0.38 * k)], [0.085 * k, 0.07 * k], hi, n=7)
        m.part(); m.blob(x - w * 0.74, 0.28, z + 0.43 * k, 0.09 * k, 0.085 * k, 0.08 * k, hi, n=8, rings=6)
        m.part(); m.limb([(x - w * 0.95, 0.26, z + 0.42 * k), (x - w * 1.28, 0.25, z + 0.4 * k)], [0.05 * k, 0.025 * k], M('gold', 4.0), n=5)
    return m


def count_table():
    """A counting table: clay tokens sorted into heaps, a tablet half written, and a stool pushed back."""
    m = Model(); r = rnd(21)
    m.part(); m.box(-0.82, 0.1, 0.5, 0.82, 0.78, 0.58, M('cedar', 3.7, m_planks(4, 'h')), top=M('cedar', 4.4, m_planks(4, 'h', knots=False)))
    m.part()
    for (x, y) in ((-0.78, 0.12), (0.71, 0.12), (-0.78, 0.7), (0.71, 0.7)):
        m.box(x, y, 0, x + 0.07, y + 0.07, 0.5, M('cedar', 3.1))
    for (hx, hy, n, c, t) in ((-0.56, 0.42, 9, 'clay', 4.2), (-0.2, 0.46, 6, 'sandstone', 4.8), (0.36, 0.42, 26, 'clay', 3.6)):
        for i in range(n):
            a = r.uniform(0, TAU); q = r.uniform(0, 1) ** 0.7 * (0.09 + 0.006 * n)
            m.part(); m.blob(hx + math.cos(a) * q * 1.3, hy + math.sin(a) * q, 0.61 + max(0.0, (0.1 + 0.005 * n - q)) * 0.75, 0.042, 0.042, 0.034, M(c, t + r.uniform(-0.4, 0.5)), n=6, rings=3)
    m.part(); m.box(-0.06, 0.16, 0.58, 0.14, 0.32, 0.61, M('clay', 4.8), top=M('clay', 4.9, town.m_cuneiform(3)))
    m.part(); m.cyl(-0.2, -0.02, 0.0, 0.3, 0.16, M('cedar', 3.6), n=9, cap=M('reed', 4.2))
    return m


# ------------------------------------------------------------------ the tomb of a man who could not sleep
def great_bed(k=0):
    """One of the king's beds, seen from its side, its head to the west. 0: a slab with a carpet on it. 1: feathers, so many that it has
    come down. 2: a third, still in its ropes."""
    m = Model()
    gold = M('gold', 3.3)
    if k == 2:
        wood = M('cedar', 3.7, m_planks(4, 'h'))
        m.part(); m.box(-1.2, 0.2, 0.0, 1.2, 1.0, 0.72, M('linen', 3.6, m_mottle(7, 0.4)), top=M('linen', 4.4, m_mottle(8, 0.4)))
        m.part()
        for x in (-0.7, 0.0, 0.7):
            m.box(x - 0.03, 0.17, 0, x + 0.03, 1.02, 0.74, M('reed', 3.4))
        m.part(); m.box(-1.22, 0.17, 0.33, 1.22, 0.19, 0.39, M('reed', 3.4))
        m.part(); m.box(0.16, 0.14, 0.42, 0.42, 0.16, 0.62, M('clay', 4.7)); m.limb([(0.3, 0.15, 0.62), (0.34, 0.15, 0.74)], 0.012, M('reed', 4.0), n=3)
        return m
    legs = M('gold', 3.0)
    drop = 0.0 if k == 0 else 0.22
    m.part()
    for (x, y, z) in ((-1.14, 0.12, 0.42), (-1.14, 0.98, 0.42), (1.1, 0.12, 0.42 - drop), (1.1, 0.98, 0.42 - drop)):
        if z > 0.24:
            m.limb([(x, y, 0), (x, y, z)], [0.07, 0.055], legs, n=6); m.blob(x, y - 0.03, 0.05, 0.09, 0.1, 0.05, legs, n=6, rings=3)
    z0, z1 = 0.42, 0.42 - drop
    frame = M('cedar', 3.6, m_planks(4, 'h'))
    for y in (0.08, 0.98):
        m.part(); m.beam((-1.2, y, z0), (1.18, y, z1), 0.08, frame, h=0.14)
    m.part(); m.beam((-1.22, 0.05, 0.62), (-1.22, 1.02, 0.62), 0.08, gold, h=0.6)
    if k == 0:
        m.part(); m.box(-1.14, 0.1, 0.46, 1.12, 0.96, 0.58, M('stone', 4.4, m_mottle(8, 0.3)), top=M('stone', 5.0, m_mottle(9, 0.4)))
        m.part(); m.box(-0.7, 0.08, 0.58, 0.9, 0.98, 0.61, M('red', 3.3, m_stripes(3)), top=M('red', 3.7, m_stripes(4), ramp2='ochre'))
        m.part(); m.box(-1.06, 0.36, 0.58, -0.84, 0.72, 0.74, M('alabaster', 4.8))
    else:
        puff = [M('linen', 4.3, m_mottle(6, 0.3), soft=True), M('linen', 4.9, m_mottle(6, 0.3), soft=True), M('blue', 4.0, m_mottle(6, 0.3), soft=True)]
        for i in range(5):
            for j in range(2):
                x = -0.95 + i * 0.47; y = 0.3 + j * 0.44
                m.part(); m.blob(x, y, 0.62 - drop * i / 4 + 0.05 * (j % 2), 0.31, 0.29, 0.22, puff[(i + j) % 2 if i != 2 else 2], n=9, rings=6, seed=i * 3 + j, bump=0.08)
        for (x, y, z) in ((1.32, 0.3, 0.02), (1.2, 0.02, 0.02), (-0.3, -0.06, 0.02), (0.5, -0.04, 0.02)):
            m.part(); m.blob(x, y, z, 0.07, 0.03, 0.02, puff[1], n=5, rings=3)
    return m


def pillows(seed=0):
    """Pillows: goose, duck, wool, reed, alabaster. He gave each of them one night."""
    m = Model(); r = rnd(seed + 3)
    cl = [('linen', 4.6), ('blue', 3.7), ('red', 3.5), ('cream', 4.4), ('fig', 3.2), ('ochre', 3.8)]
    n = 0
    for z, row in ((0.1, 5), (0.3, 4), (0.5, 2), (0.68, 1)):
        for i in range(row):
            x = (i - (row - 1) / 2) * 0.42 + r.uniform(-0.05, 0.05); y = 0.34 + r.uniform(-0.1, 0.1) + (0.08 if z > 0.2 else 0)
            c, t = cl[int(r.integers(0, len(cl)))]
            m.part(); m.blob(x, y, z, 0.27, 0.2, 0.115, M(c, t, m_mottle(6, 0.25), soft=True), n=10, rings=5, seed=n)
            m.part()
            for (sx, sy) in ((-1, -1), (1, -1)):
                m.blob(x + sx * 0.245, y + sy * 0.12, z, 0.03, 0.03, 0.03, M('gold', 3.8), n=5, rings=3)
            n += 1
    m.part(); m.box(0.72, 0.06, 0, 1.0, 0.24, 0.05, M('alabaster', 4.4)); m.box(0.82, 0.1, 0.05, 0.9, 0.2, 0.2, M('alabaster', 4.4))
    m.part(); m.limb([(0.7, 0.15, 0.3), (0.86, 0.15, 0.21), (1.02, 0.15, 0.3)], [0.045, 0.05, 0.045], M('alabaster', 5.0), n=6)
    return m


def king_cradle():
    """A cradle, gilded, on rockers, two and a half paces long."""
    m = Model()
    gd, wood = M('gold', 3.4, m_mottle(5, 0.25)), M('cedar', 3.8, m_planks(4, 'h', knots=False))
    for x in (-0.86, 0.86):
        m.part(); m.limb([(x, -0.02, 0.2), (x, 0.24, 0.05), (x, 0.5, 0.0), (x, 0.76, 0.05), (x, 1.02, 0.2)], 0.05, gd, n=5)
        m.part(); m.limb([(x, 0.18, 0.06), (x, 0.14, 0.62)], 0.045, gd, n=5); m.limb([(x, 0.82, 0.06), (x, 0.86, 0.62)], 0.045, gd, n=5)
    m.part()
    m.quad((-1.0, 0.24, 0.26), (1.0, 0.24, 0.26), (1.08, 0.08, 0.78), (-1.08, 0.08, 0.78), wood, two=True)
    m.part(); m.quad((1.0, 0.24, 0.26), (1.0, 0.78, 0.26), (1.08, 0.94, 0.78), (1.08, 0.08, 0.78), wood, two=True)
    m.part(); m.box(-1.0, 0.26, 0.56, 1.0, 0.8, 0.62, M('linen', 4.8, m_mottle(6, 0.4)), top=M('linen', 5.0, m_mottle(6, 0.5)))
    m.part(); m.box(-0.3, 0.2, 0.6, 0.98, 0.84, 0.66, M('blue', 3.5, m_stripes(4), ramp2='gold'), top=M('blue', 3.9, m_stripes(5), ramp2='gold'))
    m.part(); m.limb([(-1.08, 0.08, 0.79), (1.08, 0.08, 0.79)], 0.045, gd, n=5)
    # the hood over his head, and a sun hung from it for him to look at
    g = [[(-1.08 + 0.52 * j / 3.0, 0.5 - math.cos(a) * 0.44, 0.78 + math.sin(a) * 0.44) for j in range(4)] for a in np.linspace(0, math.pi, 9)]
    m.part(); m.sheet(g, M('red', 3.4, m_stripes(4), ramp2='ochre', soft=True))
    m.part(); m.limb([(-0.5, 0.44, 1.2), (-0.36, 0.3, 1.14), (-0.34, 0.24, 1.0)], 0.014, gd, n=3)
    m.part(); m.blob(-0.34, 0.24, 0.93, 0.07, 0.07, 0.07, M('gold', 4.4), n=7, rings=5)
    return m


def remedies(seed=0, w=1.7):
    """Shelves of things to take for it: jars, flasks, a bundle of something, all of them empty."""
    m = Model(); r = rnd(seed + 11)
    wood = M('cedar', 3.4)
    m.part()
    for sx in (-w / 2, w / 2 - 0.06):
        m.box(sx, 0.0, 0, sx + 0.06, 0.32, 1.72, wood)
    for z in (0.1, 0.62, 1.14, 1.66):
        m.part(); m.box(-w / 2, 0.0, z, w / 2, 0.32, z + 0.05, wood, top=M('cedar', 4.2))
    cols = [('clay', 3.8), ('verdigris', 3.4), ('alabaster', 4.8), ('lapis', 3.2), ('clay', 4.4), ('bone', 4.2)]
    for z in (0.15, 0.67, 1.19):
        x = -w / 2 + 0.17
        while x < w / 2 - 0.14:
            c, t = cols[int(r.integers(0, len(cols)))]
            s = r.uniform(0.8, 1.15); kind = int(r.integers(0, 4))
            if r.uniform() > 0.12:
                m.part()
                if kind == 0:
                    m.turned(x, 0.13, [(0.05 * s, z), (0.09 * s, z + 0.1 * s), (0.08 * s, z + 0.2 * s), (0.03, z + 0.26 * s), (0.045, z + 0.3 * s)], M(c, t, m_mottle(4, 0.3)), n=8, cap=M('dark', 1.6))
                elif kind == 1:
                    m.turned(x, 0.13, [(0.075 * s, z), (0.08 * s, z + 0.2 * s)], M(c, t, m_mottle(4, 0.3)), n=8, cap=M('linen', 4.4))
                elif kind == 2:
                    m.turned(x, 0.13, [(0.09 * s, z), (0.1 * s, z + 0.06), (0.02, z + 0.22 * s), (0.02, z + 0.34 * s), (0.035, z + 0.36 * s)], M(c, t), n=8)
                else:
                    m.limb([(x - 0.06, 0.12, z + 0.05), (x + 0.07, 0.12, z + 0.07)], 0.05, M('reed', 3.6, m_mottle(2, 0.6)), n=6)
            x += 0.2 + r.uniform(0, 0.05)
    return m


def sheep_gate():
    """A thing of wood and wire made by a clever man for a tired one: a little gate, and sheep going over it, one at a time."""
    m = Model()
    m.part(); m.box(-0.8, 0.04, 0.42, 0.8, 0.56, 0.5, M('cedar', 3.9, m_planks(4, 'h')), top=M('green', 3.4, m_mottle(4, 0.5)))
    m.part()
    for x in (-0.74, 0.68):
        m.box(x, 0.08, 0, x + 0.07, 0.52, 0.42, M('cedar', 3.3))
    m.part()
    for x in (-0.12, 0.08):
        m.box(x, 0.2, 0.5, x + 0.05, 0.25, 0.78, M('wood', 4.4))
    for z in (0.58, 0.68):
        m.box(-0.14, 0.2, z, 0.15, 0.23, z + 0.035, M('wood', 4.8))
    wool, face = M('linen', 5.0, m_mottle(2, 0.6)), M('dark', 2.6)
    for i, (x, z, tip) in enumerate(((-0.56, 0.68, 0), (-0.02, 1.02, 8), (0.52, 0.68, 0))):
        m.part(); m.blob(x, 0.3, z, 0.14, 0.09, 0.095, wool, n=8, rings=5, seed=i, bump=0.12)
        m.part(); m.blob(x + 0.15, 0.27, z + 0.03, 0.055, 0.05, 0.05, face, n=6, rings=4)
        m.part()
        for dx in (-0.08, 0.07):
            m.limb([(x + dx, 0.26, z - 0.06), (x + dx + (0.05 if i == 1 else 0), 0.26, z - 0.17)], 0.018, face, n=3)
        if i == 1:
            m.part(); m.limb([(x, 0.34, z), (0.0, 0.44, 0.74), (0.0, 0.46, 0.5)], 0.012, M('bronze', 3.6), n=3)
    m.part(); m.turned(0.88, 0.3, [(0.1, 0.4), (0.1, 0.46)], M('bronze', 3.6), n=8); m.limb([(0.8, 0.3, 0.44), (0.98, 0.3, 0.44), (0.98, 0.22, 0.56)], 0.025, M('bronze', 3.9), n=4)
    return m


def colossus():
    """The king, four times his size, seated, his hands on his knees and his eyes wide open: white shell, black stone."""
    m = Model()
    st, lit = M('basalt', 3.9, m_mottle(12, 0.35)), M('basalt', 4.6, m_mottle(10, 0.35))
    gd = M('gold', 3.4)
    m.part(); m.box(-0.95, 0.0, 0, 0.95, 1.2, 0.3, M('stone', 3.8, m_ashlar(12, 5)), top=M('stone', 4.6))
    m.part(); m.box(-0.95, -PX, 0.24, 0.95, 0.0, 0.3, gd)
    m.part(); m.box(-0.74, 0.5, 0.3, 0.74, 1.15, 2.3, M('basalt', 3.3, m_ashlar(14, 8)), top=lit)              # the back of the seat
    m.part(); m.box(-0.74, 0.3, 0.3, 0.74, 0.7, 1.12, st, top=lit)
    for sx in (-1, 1):
        m.part(); m.box(sx * 0.33 - 0.2, 0.06, 0.3, sx * 0.33 + 0.2, 0.42, 1.22, st, top=lit)                   # his shins, and his knees
        m.part(); m.box(sx * 0.33 - 0.19, -0.06, 0.3, sx * 0.33 + 0.19, 0.1, 0.42, lit)                        # his feet
        m.part(); m.limb([(sx * 0.56, 0.42, 2.02), (sx * 0.64, 0.34, 1.56), (sx * 0.36, 0.14, 1.3)], [0.17, 0.14, 0.12], st, n=7)
        m.part(); m.limb([(sx * 0.6, 0.34, 1.68), (sx * 0.62, 0.33, 1.62)], 0.17, gd, n=7)
        m.part(); m.blob(sx * 0.33, 0.1, 1.27, 0.14, 0.11, 0.06, lit, n=7, rings=4)
    m.part(); m.box(-0.3, 0.12, 0.62, 0.3, 0.2, 1.2, M('basalt', 4.4, town.m_cuneiform(4)))
    m.part(); m.turned(0, 0.44, [(0.44, 1.16), (0.46, 1.5), (0.62, 1.96), (0.56, 2.1), (0.2, 2.2)], st, n=11, squash=0.55, cap=lit)
    m.part(); m.turned(0, 0.4, [(0.42, 1.94), (0.46, 2.02), (0.36, 2.1)], gd, n=11, squash=0.6)
    face = M('basalt', 5.2, m_mottle(9, 0.25))
    m.part(); m.blob(0, 0.36, 2.5, 0.35, 0.29, 0.4, face, n=12, rings=8)
    m.part(); m.turned(0, 0.18, [(0.08, 1.86), (0.2, 1.98), (0.27, 2.24)], M('basalt', 2.6, m_brick(3, 2, -0.7, 0.5)), n=8, squash=0.55)      # the beard
    m.part(); m.box(-0.045, 0.02, 2.3, 0.045, 0.1, 2.5, M('basalt', 4.6))
    for sx in (-1, 1):
        m.part(); m.blob(sx * 0.155, 0.1, 2.5, 0.115, 0.03, 0.085, M('cream', 5.4), n=9, rings=6)
        m.part(); m.blob(sx * 0.155, 0.06, 2.5, 0.045, 0.02, 0.05, M('dark', 0.4), n=6, rings=4)
        m.part(); m.beam((sx * 0.03, 0.06, 2.62), (sx * 0.28, 0.1, 2.63), 0.05, M('basalt', 1.6))
    m.part(); m.turned(0, 0.48, [(0.37, 2.7), (0.39, 2.8), (0.34, 3.06), (0.16, 3.2)], gd, n=12, cap=gd)
    m.part()
    for a in np.linspace(0, TAU, 9)[:-1]:
        m.blob(math.cos(a) * 0.39, 0.48 + math.sin(a) * 0.39, 2.78, 0.045, 0.045, 0.045, M('lapis', 4.0), n=5, rings=3)
    return m


def chariot():
    """The king's chariot, its pole on the ground, one rein still tied to it."""
    m = Model()
    gd = M('gold', 3.4, m_mottle(5, 0.25))

    def wheel(x, y):
        m.part()
        ring = [(x + math.cos(a) * 0.46, y, 0.48 + math.sin(a) * 0.46) for a in np.linspace(0, TAU, 15)]
        m.limb(ring, 0.055, M('cedar', 3.6), n=5)
        m.part()
        for a in np.linspace(0, TAU, 7)[:-1]:
            m.limb([(x, y, 0.48), (x + math.cos(a) * 0.43, y, 0.48 + math.sin(a) * 0.43)], 0.03, gd, n=4)
        m.part(); m.limb([(x, y - 0.08, 0.48), (x, y + 0.08, 0.48)], 0.09, M('bronze', 4.0), n=7)
    wheel(0.42, 0.86)
    m.part(); m.box(-0.1, 0.2, 0.46, 0.86, 0.78, 0.54, M('cedar', 3.8), top=M('cedar', 4.5, m_planks(4, 'h')))
    m.part(); m.box(-0.14, 0.18, 0.5, -0.06, 0.8, 1.34, M('red', 3.3, m_mottle(6, 0.3)), top=gd)
    m.part(); m.quad((-0.1, 0.19, 0.5), (0.84, 0.19, 0.5), (0.66, 0.19, 0.94), (-0.1, 0.19, 1.34), M('red', 3.5, m_mottle(6, 0.3)), two=True)
    m.part(); m.limb([(-0.1, 0.17, 1.34), (0.66, 0.17, 0.94), (0.84, 0.17, 0.5)], 0.035, gd, n=5)
    m.part(); _disc(m, 0.2, 0.17, 0.86, 0.16, M('gold', 4.0)); _disc(m, 0.2, 0.16, 0.86, 0.06, M('lapis', 3.6), n=8)
    m.part(); m.limb([(-0.05, 0.5, 0.48), (-0.7, 0.5, 0.3), (-1.32, 0.46, 0.06)], [0.06, 0.05, 0.04], M('cedar', 3.9), n=6)
    m.part(); m.limb([(-1.3, 0.16, 0.08), (-1.28, 0.8, 0.08)], 0.045, gd, n=5)
    m.part(); m.limb([(-0.1, 0.4, 1.3), (-0.6, 0.38, 0.6), (-1.1, 0.4, 0.1), (-1.3, 0.3, 0.02)], 0.014, M('wood', 3.0), n=3)
    wheel(0.42, 0.1)
    return m


def fan(seed=0):
    """An ostrich fan on a stand, as tall as two men, for moving the air of a room with nobody in it."""
    m = Model()
    m.part(); m.cyl(0, 0.2, 0, 0.16, 0.17, M('stone', 4.0), n=8, cap=M('stone', 4.6))
    m.part(); m.limb([(0, 0.2, 0.1), (0, 0.18, 1.7)], [0.04, 0.03], M('gold', 3.3), n=6)
    for i in range(9):
        a = math.radians(18 + 144 * i / 8)
        c = ('linen', 4.9) if i % 2 == 0 else ('blue', 4.0)
        dx, dz = math.cos(a), math.sin(a)
        m.part(); m.limb([(dx * 0.12, 0.16, 1.74 + dz * 0.12), (dx * 0.42, 0.15, 1.74 + dz * 0.42), (dx * 0.6, 0.12, 1.74 + dz * 0.58)], [0.05, 0.1, 0.055], M(c[0], c[1], m_mottle(3, 0.3), soft=True), n=6)
    m.part(); m.blob(0, 0.14, 1.76, 0.17, 0.05, 0.13, M('gold', 3.8), n=9, rings=5)
    return m


def sheeted(k=0):
    """Something under a dust sheet. 0: a chair, by the shape. 1: a table, and a thing on it. 2: tall."""
    m = Model()
    cl = M('linen', 4.0, m_mottle(9, 0.45), soft=True)
    if k == 0:
        prof = [(0.44, 0.0), (0.42, 0.3), (0.38, 0.58), (0.2, 0.66)]
        m.part(); m.turned(0.05, 0.42, prof, cl, n=9, squash=0.8, cap=cl)
        m.part(); m.box(-0.34, 0.5, 0.4, 0.4, 0.66, 1.26, cl, top=M('linen', 4.8, m_mottle(6, 0.3)))
        m.part(); m.limb([(-0.34, 0.5, 1.26), (-0.4, 0.4, 0.7), (-0.42, 0.3, 0.02)], [0.05, 0.06, 0.07], cl, n=5); m.limb([(0.4, 0.5, 1.26), (0.46, 0.4, 0.7), (0.5, 0.3, 0.02)], [0.05, 0.06, 0.07], cl, n=5)
    elif k == 1:
        m.part(); m.box(-0.8, 0.12, 0.0, 0.8, 0.78, 0.6, M('linen', 3.8, m_stripes(5), soft=True, ramp2=None), top=M('linen', 4.7, m_mottle(8, 0.4)))
        m.part(); m.blob(0.26, 0.46, 0.62, 0.24, 0.2, 0.3, cl, n=9, rings=6)
        m.part()
        for x in (-0.8, -0.4, 0.0, 0.4, 0.8):
            m.limb([(x, 0.12, 0.6), (x + 0.02, 0.08, 0.3), (x, 0.05, 0.02)], [0.03, 0.045, 0.055], M('linen', 4.3, soft=True), n=4)
    else:
        m.part(); m.turned(0, 0.36, [(0.46, 0.0), (0.38, 0.5), (0.28, 1.1), (0.3, 1.5), (0.2, 1.8), (0.06, 1.92)], cl, n=9, squash=0.8, cap=cl)
        m.part()
        for a in (3.5, 4.2, 4.9, 5.6):
            m.limb([(math.cos(a) * 0.24, 0.36 + math.sin(a) * 0.2, 1.5), (math.cos(a) * 0.34, 0.36 + math.sin(a) * 0.28, 0.6), (math.cos(a) * 0.48, 0.36 + math.sin(a) * 0.38, 0.02)], [0.03, 0.04, 0.05], M('linen', 4.5, soft=True), n=4)
    return m


def barque():
    """A model of a boat on a stand, crewed, rowed by twelve men the height of a thumb, all of them asleep over their oars."""
    m = Model()
    for x in (-0.5, 0.44):
        m.part(); m.box(x, 0.12, 0, x + 0.12, 0.56, 0.5, M('cedar', 3.3), top=M('cedar', 4.2))
    m.part(); m.box(-0.62, 0.28, 0.12, 0.62, 0.4, 0.2, M('cedar', 3.0))
    hull = M('ochre', 3.6, m_planks(3, 'h', knots=False))
    n = 12
    top = [(-1.12 + 2.24 * i / n, 0.72 + 0.4 * abs(2 * i / n - 1) ** 3.0) for i in range(n + 1)]
    g = [[(x, 0.34 - 0.25 * math.sin(math.pi * i / n) ** 0.7 * k, z - (1 - k) * 0.3 * math.sin(math.pi * i / n) ** 0.7) for i, (x, z) in enumerate(top)] for k in (0.0, 0.45, 0.8, 1.0)]
    m.part(); m.sheet(g[::-1], hull)
    m.part(); m.limb([(x, 0.34 - 0.25 * math.sin(math.pi * i / n) ** 0.7, z) for i, (x, z) in enumerate(top)], 0.03, M('red', 3.6), n=4)
    m.part(); m.sheet([[(x, 0.34 + 0.25 * math.sin(math.pi * i / n) ** 0.7 * k, z - 0.03) for i, (x, z) in enumerate(top)] for k in (-1.0, 0.0, 1.0)], M('cedar', 4.4, m_planks(3, 'h', knots=False)))
    for sx in (-1, 1):
        m.part(); m.limb([(sx * 1.1, 0.34, 1.08), (sx * 1.24, 0.34, 1.28), (sx * 1.14, 0.34, 1.42)], [0.05, 0.045, 0.07], M('gold', 3.9), n=6)
    m.part(); m.box(-0.2, 0.22, 0.7, 0.2, 0.5, 1.02, M('red', 3.3), top=M('red', 4.0, m_stripes(3), ramp2='gold'))
    for i, x in enumerate((-0.78, -0.58, -0.38, 0.38, 0.58, 0.78)):
        m.part(); m.blob(x, 0.26, 0.84, 0.055, 0.05, 0.085, M('clay', 4.2), n=6, rings=4); m.blob(x + 0.06, 0.2, 0.9, 0.045, 0.045, 0.045, M('dark', 2.4), n=5, rings=3)
        m.part(); m.limb([(x, 0.16, 0.8), (x + 0.1, -0.1, 0.5)], 0.03, M('wood', 4.6), n=3)
    return m


def sundial():
    """A sundial on a drum of stone, its bronze blade up, throwing no shadow on anything."""
    m = Model()
    st = M('sandstone', 4.0, m_ashlar(9, 5))
    m.part(); m.cyl(0, 0.36, 0, 0.12, 0.42, M('stone', 3.6), n=12, cap=M('stone', 4.4))
    m.part(); m.turned(0, 0.36, [(0.3, 0.12), (0.2, 0.24), (0.18, 0.6), (0.3, 0.74)], st, n=12)

    def hours(u, v, P, seed):
        X, Y = P[..., 0], P[..., 1] - 0.36
        r = np.hypot(X, Y); a = np.arctan2(Y, X)
        ray = np.abs(((a / TAU * 12 + 0.5) % 1.0) - 0.5) < 0.09 / np.maximum(r * 2.2, 0.2)
        return np.zeros(X.shape), (ray & (r > 0.2) & (r < 0.42)) | (np.abs(r - 0.44) < 0.03)
    m.part(); m.cyl(0, 0.36, 0.74, 0.86, 0.52, st, n=16, cap=M('sandstone', 5.0, hours, ramp2='dark'))
    m.part(); m.face([(-0.02, 0.86), (0.3, 0.86), (0.02, 1.3), (-0.04, 1.3)], 0.36, M('bronze', 4.4), two=True)
    m.part(); m.limb([(-0.02, 0.36, 0.86), (0.0, 0.36, 1.32)], 0.04, M('bronze', 3.4), n=4)
    return m


# ------------------------------------------------------------------ the first watch, off duty
def roster():
    """The duty board: a clay tablet the size of a door on the guardroom wall, ruled in rows."""
    m = Model()

    def rows(u, v, P, seed):
        X, Z = P[..., 0] * 16, P[..., 2] * 16
        r = np.floor(Z / 3.0)
        name = (np.mod(np.round(Z), 3) == 1) & (hash2(np.round(X).astype(int), r.astype(int), 7) > 0.36) & (np.abs(X + 2.6) < 6.5)
        peg = (np.mod(np.round(Z), 3) == 1) & (np.abs(X - 7.4) < 0.9)
        line = np.mod(np.round(Z), 3) == 0
        return np.where(line, -0.9, 0.0), name | peg
    m.part(); m.box(-0.68, -0.05, 0.78, 0.68, 0.02, 2.24, M('cedar', 3.3), top=M('cedar', 4.2))
    m.part(); m.quad((-0.6, -0.07, 0.86), (0.6, -0.07, 0.86), (0.6, -0.07, 2.16), (-0.6, -0.07, 2.16), M('clay', 4.5, rows, ramp2='dark'))
    m.part(); m.limb([(0.76, -0.04, 1.2), (0.78, -0.06, 0.7)], 0.012, M('reed', 4.0), n=3); m.limb([(0.78, -0.06, 0.72), (0.79, -0.07, 0.56)], 0.022, M('bone', 4.8), n=4)
    return m


def pegs(k=0):
    """A row of pegs on the guardroom wall. 0: cloaks. 1: lanterns, out. 2: helmets, and one gap."""
    m = Model()
    m.part(); m.box(-0.86, -0.06, 1.72, 0.86, 0.0, 1.84, M('cedar', 3.5, m_planks(4, 'h')), top=M('cedar', 4.3))
    xs = (-0.64, -0.22, 0.2, 0.62)
    for i, x in enumerate(xs):
        m.part(); m.limb([(x, -0.04, 1.78), (x, -0.18, 1.82)], 0.026, M('bronze', 3.4), n=4)
        if k == 0:
            c = (('red', 2.9), ('red', 3.3), None, ('ochre', 2.8))[i]
            if c is None:
                continue
            cl = M(c[0], c[1], m_mottle(5, 0.3), soft=True)
            m.part(); m.turned(x, -0.12, [(0.21, 0.62), (0.19, 1.0), (0.15, 1.4), (0.08, 1.72), (0.04, 1.8)], cl, n=8, squash=0.45)
            m.part(); m.limb([(x - 0.08, -0.2, 1.6), (x - 0.11, -0.22, 0.9), (x - 0.13, -0.2, 0.62)], 0.022, M(c[0], c[1] - 1.0, soft=True), n=4)
        elif k == 1:
            br = M('bronze', 3.0 + (i % 2) * 0.5, m_mottle(3, 0.4))
            z = 1.42 - 0.08 * (i % 2)
            m.part(); m.limb([(x, -0.16, 1.8), (x, -0.17, z + 0.2)], 0.012, M('iron', 3.0), n=3)
            m.part(); m.turned(x, -0.17, [(0.1, z - 0.22), (0.11, z - 0.18), (0.085, z - 0.16)], br, n=7); m.turned(x, -0.17, [(0.09, z + 0.08), (0.11, z + 0.1), (0.03, z + 0.2)], br, n=7)
            m.part(); m.turned(x, -0.17, [(0.075, z - 0.16), (0.075, z + 0.08)], M('dark', 1.8 if i != 2 else 2.6), n=7)
            m.part()
            for a in np.linspace(0.3, TAU + 0.3, 5)[:-1]:
                m.limb([(x + math.cos(a) * 0.09, -0.17 + math.sin(a) * 0.09, z - 0.18), (x + math.cos(a) * 0.09, -0.17 + math.sin(a) * 0.09, z + 0.1)], 0.01, br, n=3)
        else:
            if i == 2:
                continue
            br = M('bronze', 3.2 + (i % 2) * 0.6, m_mottle(4, 0.4))
            m.part(); m.turned(x, -0.2, [(0.17, 1.46), (0.18, 1.62), (0.13, 1.78), (0.03, 1.9)], br, n=9)
            m.part(); m.box(x - 0.045, -0.4, 1.44, x + 0.045, -0.34, 1.62, M('dark', 1.2))
            m.part(); m.box(x - 0.02, -0.38, 1.76, x + 0.02, -0.02, 1.98, M('red', 2.9 + 0.4 * (i % 2), soft=True))
    return m


def bell():
    """The alarm bell in its frame, with a sock over the clapper."""
    m = Model()
    wood = M('cedar', 3.6, m_planks(4, 'v', knots=False))
    for x in (-0.52, 0.44):
        m.part(); m.box(x, 0.1, 0, x + 0.09, 0.2, 1.72, wood); m.beam((x + 0.045, -0.06, 0.05), (x + 0.045, 0.14, 0.6), 0.06, wood)
    m.part(); m.box(-0.6, 0.08, 1.66, 0.6, 0.22, 1.78, M('cedar', 4.0, m_planks(4, 'h', knots=False)), top=M('cedar', 4.6))
    m.part(); m.turned(0, 0.15, [(0.33, 0.74), (0.3, 0.82), (0.22, 1.1), (0.19, 1.36), (0.08, 1.48), (0.03, 1.6)], M('bronze', 3.5, m_mottle(6, 0.4)), n=13)
    m.part(); m.turned(0, 0.15, [(0.345, 0.72), (0.35, 0.76), (0.32, 0.8)], M('bronze', 4.3), n=13)
    m.part(); m.limb([(0.0, 0.08, 0.76), (0.0, 0.06, 0.56)], [0.05, 0.075], M('red', 3.8, m_stripes(2, 'v'), ramp2='cream', soft=True), n=6); m.blob(0.05, 0.03, 0.53, 0.1, 0.075, 0.055, M('red', 3.8, soft=True), n=7, rings=4)
    m.part(); m.limb([(0.36, 0.0, 1.62), (0.4, -0.04, 1.0), (0.36, -0.06, 0.5)], 0.02, M('reed', 4.0), n=4)
    return m


def rubble(k=0, stone='sandstone'):
    """A corner of the roof, on the floor, with the earth that was behind it."""
    m = Model(); r = rnd(k + 60)
    m.part(); m.blob(0, 0.36, 0.04, 0.72, 0.36, 0.2, M('mud', 2.6, m_mottle(4, 0.6), soft=True), n=11, rings=5, seed=k, bump=0.25)
    mats = [M(stone, 3.6, m_mottle(7, 0.5)), M(stone, 4.2, m_mottle(7, 0.5)), M(stone, 3.1, m_mottle(7, 0.5))]
    spots = [(-0.42, 0.3, 0.1, 0.3), (0.3, 0.22, 0.08, 0.26), (0.02, 0.5, 0.18, 0.32), (-0.1, 0.12, 0.05, 0.18), (0.58, 0.44, 0.06, 0.2), (-0.68, 0.16, 0.0, 0.13), (0.7, 0.1, 0.0, 0.12), (0.24, 0.02, 0.0, 0.1)]
    for i, (x, y, z, s) in enumerate(spots):
        m.part(); m.push(at=(x + r.uniform(-0.05, 0.05), y, z), rot=r.uniform(-40, 40), rx=r.uniform(-14, 20), ry=r.uniform(-18, 18))
        m.box(-s / 2, -s * 0.35, 0, s / 2, s * 0.35, s * 0.62, mats[i % 3], top=mats[1]); m.pop()
    if k % 2 == 0:
        m.part(); m.limb([(-0.3, 0.6, 0.3), (-0.12, 0.3, 0.4), (0.12, 0.12, 0.24), (0.3, 0.0, 0.03)], [0.06, 0.05, 0.035, 0.015], M('trunk', 3.4), n=5)
    return m


def roots_down(seed=0, w=1.4, drop=1.5):
    """Olive roots come in over the top of a wall and down the front of it, feeling for water."""
    m = Model(); r = rnd(seed + 80)
    for i in range(7):
        x = (i - 3) * w / 6 + r.uniform(-0.05, 0.05)
        L = drop * r.uniform(0.45, 1.0)
        pts = [(x, 0.0, 2.78)]
        for k in range(1, 6):
            pts.append((x + math.sin(k * 1.7 + i) * 0.09 * k / 2, -0.05 - 0.03 * math.sin(k + i), 2.78 - L * k / 5))
        w0 = r.uniform(0.035, 0.075)
        m.part(); m.limb(pts, np.linspace(w0, 0.01, 6), M('trunk', 3.0 + (i % 3) * 0.5, m_mottle(4, 0.4)), n=5)
        if i % 2 == 0:
            a = pts[2]
            m.part(); m.limb([a, (a[0] + 0.14, -0.08, a[2] - 0.16), (a[0] + 0.2, -0.06, a[2] - 0.36)], [0.03, 0.02, 0.008], M('trunk', 3.6), n=4)
    return m


# ------------------------------------------------------------------ two generals
def tent(side='red', w=2.7):
    """A captain's tent, its door tied back: hide over a ridge pole, a stripe of the army's colour, a mat and a lamp inside."""
    m = Model()
    hide = M('straw', 3.6, m_mottle(9, 0.4), soft=True)
    d, h = 1.25, 1.62
    band = M(side, 3.3, m_mottle(6, 0.3), soft=True)
    m.part(); m.box(-w / 2 + 0.1, 0.1, 0, w / 2 - 0.1, d - 0.1, 0.02, M('dark', 1.2))
    # the front: two flaps of hide and the dark between them
    m.part(); m.quad((-0.36, 0.05, 0), (0.36, 0.05, 0), (0.12, 0.05, 1.3), (-0.12, 0.05, 1.3), M('dark', 1.0), two=True)
    for sx in (-1, 1):
        g = [[(sx * (w / 2 * (1 - t) + 0.06 * t), 0.02, h * t * 0.98) for t in np.linspace(0, 1, 6)],
             [(sx * (0.62 * (1 - t) ** 1.3 + 0.05), -0.03 - 0.05 * math.sin(t * 6), h * t * 0.98) for t in np.linspace(0, 1, 6)]]
        m.part(); m.sheet(g, hide)
        b = [[(sx * (w / 2 * (1 - t) + 0.06 * t), 0.0, h * t * 0.98) for t in (0.0, 0.16)], [(sx * (0.62 * (1 - t) ** 1.3 + 0.05), -0.06, h * t * 0.98) for t in (0.0, 0.16)]]
        m.part(); m.sheet(b, band)
        m.part(); m.sheet([[(sx * (0.62 * (1 - t) ** 1.3 + 0.05), -0.06, h * t) for t in (0.1, 0.3, 0.5)], [(sx * (0.62 * (1 - t) ** 1.3 + 0.24), -0.14, h * t - 0.02) for t in (0.1, 0.3, 0.5)]], M('straw', 4.4, soft=True))
    # the roof going back
    for sx in (-1, 1):
        m.part(); m.quad((sx * w / 2, 0.02, 0), (sx * w / 2, d, 0), (0, d, h), (0, 0.02, h), M('straw', 4.2 if sx < 0 else 3.2, m_mottle(9, 0.4), soft=True), two=True)
        m.part(); m.quad((sx * w / 2 * 0.62, 0.0, h * 0.38), (sx * w / 2 * 0.62, d, h * 0.38), (sx * w / 2 * 0.44, d, h * 0.56), (sx * w / 2 * 0.44, 0.0, h * 0.56), M(side, 3.9 if sx < 0 else 2.9, soft=True), two=True)
    m.part(); m.limb([(0, -0.12, h + 0.02), (0, d + 0.06, h + 0.02)], 0.035, M('wood', 4.0), n=5)
    m.part(); m.limb([(0, -0.06, h), (0, -0.06, h + 0.4)], 0.02, M('wood', 4.0), n=4); m.sheet([[(0, -0.07, h + 0.4), (0, -0.07, h + 0.2)], [(0.3, -0.09, h + 0.36), (0.3, -0.09, h + 0.24)]], M(side, 4.0, soft=True))
    for sx in (-1, 1):
        m.part(); m.limb([(sx * (w / 2 + 0.24), -0.1, 0.0), (sx * w / 4, 0.0, h * 0.5)], 0.012, M('reed', 4.0), n=3); m.box(sx * (w / 2 + 0.24) - 0.03, -0.12, 0, sx * (w / 2 + 0.24) + 0.03, -0.06, 0.12, M('wood', 4.4))
    m.light(0, 0.3, 0.4, 1.7, (1.0, 0.7, 0.36), 0.5)
    return m


def plan_table(side='red'):
    """A trestle with the battle on it: a plan scratched in sand, stones for the hills, and a great many little men."""
    m = Model(); r = rnd(5 if side == 'red' else 6)
    wood = M('cedar', 3.7, m_planks(4, 'h'))
    m.part()
    for x in (-0.62, 0.62):
        m.beam((x, 0.1, 0), (x, 0.4, 0.56), 0.06, M('cedar', 3.3)); m.beam((x, 0.78, 0), (x, 0.48, 0.56), 0.06, M('cedar', 3.3))
    m.part(); m.box(-0.82, 0.06, 0.54, 0.82, 0.84, 0.62, wood, top=M('cedar', 4.3, m_planks(4, 'h')))
    m.part(); m.box(-0.74, 0.12, 0.62, 0.74, 0.78, 0.65, M('sandstone', 4.4), top=M('sandstone', 5.0, m_mottle(5, 0.5)))
    m.part(); m.limb([(-0.7, 0.62, 0.66), (-0.2, 0.5, 0.66), (0.2, 0.58, 0.66), (0.7, 0.42, 0.66)], 0.022, M('lapis', 3.6), n=3)
    m.part(); m.blob(-0.44, 0.66, 0.68, 0.13, 0.08, 0.08, M('stone', 3.9), n=7, rings=4, facet=True); m.blob(0.5, 0.66, 0.68, 0.1, 0.07, 0.06, M('stone', 4.4), n=7, rings=4, facet=True)
    for i in range(7):
        x, y = -0.6 + 0.2 * i + r.uniform(-0.02, 0.02), 0.26 + 0.07 * (i % 2)
        c = 'red' if (i < 4) == (side == 'red') else 'blue'
        m.part(); m.cyl(x, y, 0.65, 0.82, 0.032, M(c, 3.8), n=6, r1=0.018); m.blob(x, y, 0.84, 0.032, 0.032, 0.032, M(c, 4.6), n=5, rings=3)
    m.part(); m.limb([(0.66, 0.12, 0.66), (0.98, -0.02, 0.02)], [0.018, 0.02], M('wood', 4.4), n=4)
    return m


def stacked_spears(side='red'):
    """Three spears leaned together, a shield against them, a water skin hung where they cross."""
    m = Model()
    for i, (x0, y0, x1) in enumerate(((-0.42, 0.2, 0.2), (0.44, 0.24, -0.18), (0.04, 0.62, 0.0))):
        p, q = (x0, y0, 0), (x1, 0.34, 1.7)
        m.part(); m.limb([p, q], 0.042, M('wood', 3.8 + 0.3 * (i % 2)), n=5)
        e = tuple(q[k] + (q[k] - p[k]) * 0.16 for k in range(3))
        m.part(); m.limb([q, tuple((q[k] + e[k]) / 2 for k in range(3)), e], [0.045, 0.075, 0.01], M('bronze', 4.1), n=5)
    m.part(); m.limb([(-0.1, 0.24, 1.2), (0.1, 0.24, 1.2)], 0.05, M('reed', 4.2), n=5)
    m.part(); m.blob(0.12, 0.2, 0.92, 0.12, 0.09, 0.19, M('wood', 3.2, m_mottle(4, 0.4)), n=8, rings=6)
    m.part(); m.push(at=(-0.2, -0.02, 0.02), rx=-14)
    _disc(m, 0, 0.02, 0.33, 0.32, M('bronze', 3.4), n=14); _disc(m, 0, 0.0, 0.33, 0.265, M(side, 3.5, m_mottle(4, 0.3)), n=14); _disc(m, 0, -0.02, 0.33, 0.08, M('bronze', 4.5), n=8)
    m.pop()
    return m


def shards(side='red', k=0):
    """One of a general's soldiers, in eleven pieces."""
    m = Model(); r = rnd(k + 90)
    cl, dk = M('clay', 3.9, m_mottle(5, 0.35)), M('clay', 2.6)
    m.part(); m.push(at=(-0.1, 0.4, 0.0), rot=20, rx=0, ry=76)
    m.turned(0, 0, [(0.15, 0.0), (0.14, 0.26), (0.2, 0.5), (0.18, 0.62)], M(side, 3.2, m_mottle(4, 0.35)), n=9, cap=dk); m.pop()
    m.part(); m.blob(0.5, 0.24, 0.13, 0.13, 0.12, 0.14, cl, n=8, rings=6)
    m.part(); m.turned(0.52, 0.25, [(0.145, 0.18), (0.13, 0.26), (0.03, 0.36)], M('bronze', 3.6), n=8)
    m.part(); m.box(0.46, 0.1, 0.1, 0.5, 0.13, 0.14, M('dark', 1.0)); m.box(0.55, 0.1, 0.1, 0.59, 0.13, 0.14, M('dark', 1.0))
    m.part(); m.limb([(-0.62, 0.16, 0.05), (-0.42, 0.1, 0.07), (-0.3, 0.2, 0.06)], [0.05, 0.055, 0.06], cl, n=6)
    m.part(); m.limb([(0.12, 0.06, 0.05), (0.32, 0.02, 0.06)], [0.06, 0.05], cl, n=6)
    for i in range(8):
        x, y = r.uniform(-0.8, 0.8), r.uniform(-0.02, 0.6)
        m.part(); m.push(at=(x, y, 0.0), rot=r.uniform(0, 180), rx=r.uniform(-20, 20)); m.box(-0.06, -0.04, 0, 0.06, 0.04, 0.035, cl if i % 3 else M(side, 3.4)); m.pop()
    return m


def masons():
    """Bricks, a hod, a trough of mud gone hard, a line on two pegs, and the bill."""
    m = Model()
    br = M('mud', 4.0, m_brick(5, 3, -0.8, 0.6))
    for i, (x, z, n) in enumerate(((-0.5, 0.0, 3), (-0.42, 0.22, 2), (-0.5, 0.44, 1))):
        m.part(); m.box(x - 0.16 * n * 0.9, 0.24, z, x + 0.16 * n * 0.9, 0.62, z + 0.22, br, top=M('mud', 4.8, m_brick(5, 5, -0.8, 0.6)))
    m.part(); m.box(0.14, 0.2, 0, 0.82, 0.56, 0.2, M('cedar', 3.5, m_planks(4, 'h')), top=M('cedar', 4.1)); m.box(0.2, 0.25, 0.16, 0.76, 0.51, 0.205, M('mud', 3.0, m_mottle(4, 0.6)))
    m.part(); m.limb([(0.5, 0.38, 0.2), (0.62, 0.36, 0.62)], 0.024, M('wood', 4.4), n=5); m.box(0.42, 0.34, 0.18, 0.56, 0.42, 0.24, M('bronze', 3.8))
    m.part(); m.box(-0.02, 0.06, 0, 0.16, 0.12, 0.3, M('clay', 4.7, town.m_cuneiform(3)))
    m.part(); m.limb([(-0.95, 0.02, 0), (-0.95, 0.02, 0.2)], 0.02, M('wood', 4.6), n=4); m.limb([(0.98, 0.04, 0), (0.98, 0.04, 0.2)], 0.02, M('wood', 4.6), n=4); m.limb([(-0.95, 0.02, 0.17), (0.98, 0.04, 0.17)], 0.008, M('cream', 4.8), n=3)
    return m


# ------------------------------------------------------------------ the king's mews
def hoods():
    """A shelf of hoods for birds of prey, in sizes, on turned blocks."""
    m = Model()
    m.part(); m.box(-0.82, -0.24, 1.0, 0.82, 0.0, 1.07, M('cedar', 3.7, m_planks(4, 'h')), top=M('cedar', 4.5))
    for i, (x, s, c) in enumerate(((-0.6, 0.6, 'red'), (-0.24, 0.8, 'blue'), (0.16, 1.05, 'red'), (0.58, 1.4, 'fig'))):
        m.part(); m.cyl(x, -0.12, 1.07, 1.07 + 0.1 * s, 0.035, M('wood', 4.2), n=5)
        z = 1.07 + 0.2 * s
        m.part(); m.blob(x, -0.12, z, 0.1 * s, 0.09 * s, 0.12 * s, M(c, 3.4, m_mottle(3, 0.3)), n=8, rings=5)
        m.part(); m.limb([(x, -0.12, z + 0.1 * s), (x, -0.11, z + 0.2 * s), (x + 0.03, -0.1, z + 0.27 * s)], [0.03 * s, 0.02 * s, 0.035 * s], M('gold', 4.0), n=4)
    return m


def cage(bent=True):
    """A bird cage as tall as a man. The bars are bent, from inside."""
    m = Model()
    br, hi = M('bronze', 3.7), M('bronze', 4.5)
    m.part(); m.cyl(0, 0.4, 0, 0.12, 0.46, M('cedar', 3.5), n=16, cap=M('straw', 3.9, m_mottle(3, 0.7)))
    m.part(); m.limb([(-0.3, 0.46, 0.95), (0.3, 0.46, 0.95)], 0.035, M('wood', 4.2), n=5)
    for i, x in enumerate((-0.44, -0.29, -0.13, 0.13, 0.29, 0.44)):              # the near bars; the middle ones have been leaned on
        y = 0.4 - math.sqrt(max(0.0, 0.46 ** 2 - x * x))
        out = (0.0, 0.0, -0.17, 0.17, 0.0, 0.0)[i] if bent else 0.0
        m.part(); m.limb([(x, y, 0.1), (x + out, y - abs(out) * 0.8, 0.62), (x + out * 0.6, y, 1.14), (x * 0.5, y * 0.4 + 0.24, 1.5), (0, 0.4, 1.64)], 0.034, hi if i in (0, 1) else br, n=4)
    for z in (0.13, 1.14):
        m.part(); m.limb([(math.cos(a) * 0.47, 0.4 + math.sin(a) * 0.47, z) for a in np.linspace(math.pi, TAU, 9)], 0.036, hi, n=4)
    m.part(); m.limb([(math.cos(a) * 0.09, 0.4, 1.74 + math.sin(a) * 0.09) for a in np.linspace(0, TAU, 9)], 0.034, hi, n=4)
    for (x, y) in ((-0.2, -0.02), (0.26, 0.02), (0.05, -0.12)):
        m.part(); m.blob(x, y, 0.03, 0.08, 0.03, 0.02, M('linen', 4.6), n=5, rings=3)
    return m


# ------------------------------------------------------------------ the summit
def god_sandals():
    """A pair of sandals, side by side, each as long as a fishing boat."""
    m = Model()
    sole, strap = M('cedar', 3.8, m_mottle(7, 0.4)), M('gold', 3.6)
    for k, x in enumerate((-0.62, 0.5)):
        pts = [(x + sx * w, 0.1 + y) for (sx, w, y) in ((-1, 0.2, 0.0), (1, 0.2, 0.0), (1, 0.25, 0.5), (1, 0.32, 1.15), (1, 0.26, 1.6), (0, 0.0, 1.76), (-1, 0.26, 1.6), (-1, 0.32, 1.15), (-1, 0.25, 0.5))]
        m.part(); m.prism(pts, 0, 0.16, M('cedar', 3.2), top=sole)
        m.part(); m.limb([(x - 0.3, 1.0, 0.16), (x - 0.14, 1.24, 0.42), (x, 1.42, 0.44), (x + 0.14, 1.24, 0.42), (x + 0.3, 1.0, 0.16)], 0.05, strap, n=5)
        m.part(); m.limb([(x, 1.62, 0.16), (x, 1.42, 0.45)], 0.045, strap, n=5)
        m.part(); m.limb([(x - 0.24, 0.4, 0.16), (x - 0.12, 0.44, 0.5), (x + 0.12, 0.44, 0.5), (x + 0.24, 0.4, 0.16)], 0.05, strap, n=5)
        m.part(); m.blob(x, 1.42, 0.5, 0.09, 0.09, 0.07, M('lapis', 4.0), n=7, rings=4)
    return m


def god_cup():
    """A cup of beaten gold that a man could bathe in, two thirds full of something that has gone flat."""
    m = Model()
    gd = M('gold', 3.4, m_mottle(8, 0.3))
    m.part(); m.turned(0, 0.8, [(0.44, 0.0), (0.4, 0.08), (0.16, 0.24), (0.14, 0.42), (0.4, 0.6), (0.68, 0.94), (0.76, 1.36), (0.78, 1.4)], gd, n=18)
    m.part(); m.turned(0, 0.8, [(0.7, 1.2), (0.7, 1.21)], M('ochre', 3.4, m_mottle(6, 0.6)), n=18, cap=M('ochre', 3.7, m_mottle(7, 0.7)))
    m.part(); m.turned(0, 0.8, [(0.735, 1.08), (0.75, 1.14)], M('lapis', 3.6, m_brick(4, 3, -0.8, 0.5)), n=18)
    return m


# where each one stands: a box from its origin, in pixels (x0, y0, x1, y1; up the map is minus), and what hangs instead
BOX = {'seated': (-10, -14, 10, 0), 'lamp_tree': (-5, -5, 5, 0), 'star_table': (-12, -11, 14, 0), 'kettledrum': (-9, -13, 9, 0), 'manger': (-16, -9, 16, 0),
       'hay': (-12, -9, 12, 0), 'shovel': (-6, -4, 8, 0), 'scaffold': (-16, -6, 16, 0), 'little_bull': (-7, -7, 7, 0), 'offering': (-5, -6, 5, 0),
       'great_bed': (-19, -14, 19, 0), 'pillows': (-16, -9, 16, 0), 'king_cradle': (-16, -13, 16, 0), 'remedies': (-14, -6, 14, 0), 'sheep_gate': (-13, -8, 15, 0),
       'colossus': (-15, -18, 15, 0), 'chariot': (-20, -13, 14, 0), 'fan': (-4, -5, 4, 0), 'sheeted': (-8, -9, 8, 0), 'barque': (-13, -8, 13, 0),
       'bell': (-9, -5, 9, 0), 'rubble': (-11, -9, 11, 0), 'tent': (-21, -19, 21, 0), 'plan_table': (-13, -12, 13, 0), 'stacked_spears': (-8, -8, 8, 0),
       'shards': (-10, -7, 10, 0), 'masons': (-15, -9, 14, 0), 'cage': (-8, -12, 8, 0), 'god_sandals': (-15, -28, 15, 0), 'god_cup': (-11, -19, 11, 0), 'sundial': (-8, -11, 8, 0), 'duck_weights': (-16, -8, 16, 0), 'count_table': (-13, -11, 13, 0)}
HUNG = {'hanging', 'roster', 'pegs', 'roots_down', 'hoods'}
MOVES = {'lamp_tree': 4}                                # the ones with a fire in them, and how many pictures it has


SHEET = [
    (hanging, ('blue', 'moons')), (hanging, ('red', 'bull')), (hanging, ('fig', 'eye')), (hanging, ('red', 'bars')), (seated, (0,)), (lamp_tree, (0,)), (star_table, ()), (kettledrum, ()),
    (manger, (0,)), (hay, (0,)), (shovel, ()), (scaffold, (0,)), (little_bull, ()), (offering, (0,)), (offering, (1,)), (offering, (2,)), (duck_weights, ()), (count_table, ()),
    (great_bed, (0,)), (great_bed, (1,)), (great_bed, (2,)), (pillows, (0,)), (king_cradle, ()), (remedies, (0,)), (sheep_gate, ()), (colossus, ()), (chariot, ()), (fan, (0,)),
    (sheeted, (0,)), (sheeted, (1,)), (sheeted, (2,)), (barque, ()), (sundial, ()),
    (roster, ()), (pegs, (0,)), (pegs, (1,)), (pegs, (2,)), (bell, ()), (rubble, (0,)), (rubble, (1,)), (roots_down, (0,)),
    (tent, ('red',)), (tent, ('blue',)), (plan_table, ('red',)), (stacked_spears, ('blue',)), (shards, ('red', 0)), (masons, ()), (hoods, ()), (cage, ()), (god_sandals, ()), (god_cup, ()),
]


def preview(out, only=None, scale=3, cols=10):
    from PIL import Image, ImageDraw
    import forge
    ims = []
    for f, a in SHEET:
        nm = f.__name__ + ('_' + '_'.join(str(q) for q in a) if a else '')
        if only and not any(o in nm for o in only):
            continue
        d = forge.draw(f(*a), seed=0, shadow=True)
        ims.append((nm, Image.fromarray(d.rgba)))
    w, h = max(i.width for _, i in ims) + 4, max(i.height for _, i in ims) + 12
    rows = -(-len(ims) // cols)
    sh = Image.new('RGB', (min(cols, len(ims)) * w, rows * h), (62, 58, 72)); dr = ImageDraw.Draw(sh)
    for k, (nm, i) in enumerate(ims):
        x, y = (k % cols) * w, (k // cols) * h
        sh.paste(i, (x + (w - i.width) // 2, y + h - i.height - 2), i)
    sh = sh.resize((sh.width * scale, sh.height * scale), Image.NEAREST); dr = ImageDraw.Draw(sh)
    for k, (nm, i) in enumerate(ims):
        dr.text(((k % cols) * w * scale + 3, (k // cols) * h * scale + 2), nm, fill=(255, 210, 90))
    dr.text((3, sh.height - 12), 'INTERNAL TEST', fill=(255, 210, 90))
    sh.save(out); print(out, sh.size, len(ims))


if __name__ == '__main__':
    preview(sys.argv[1], only=sys.argv[2:] or None)
