"""What a fishing shore is made of, built for the forge like everything else in Ashkel: racks of
nets hung up to dry, a skiff turned over on two logs, wicker traps, coils of rope, stone anchors
with a hole through them, oars against a rail, fish on a line, the rollers a boat is run down the
beach on, driftwood, reeds at the water's edge, a reed hut with an arched roof, the coast watch's
beacon on its cairn, a stone bench where the view is, and a shelf of clay beehives.

Every builder returns a forge Model whose origin is the middle of its front foot; the body runs
north (+y) and up (+z). Sizes are in tiles.   python3 shore.py [preview.png]"""
import math
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from forge import Model, M, hash2, m_planks, m_mottle, m_reeds, m_rubble, m_ashlar, m_clumps
import town

PX = 1 / 16.0
MT = town.MT


def rnd(seed):
    return np.random.default_rng(seed)


# ------------------------------------------------------------------ marks
def m_net(cell=4):
    """Knotted mesh: the cords of a net, on the slant, darker where they cross."""
    def f(u, v, P, seed):
        a = np.floor(u + v).astype(int) % cell
        b = np.floor(u - v).astype(int) % cell
        cord = (a == 0) | (b == 0)
        knot = (a == 0) & (b == 0)
        t = np.where(knot, 0.9, np.where(cord, 0.25, -1.5))
        return t + (hash2(np.floor_divide(u, 5), np.floor_divide(v, 5), seed) - 0.5) * 0.3, None
    return f


def m_weave(w=2):
    """Wickerwork: withies over and under their stakes."""
    def f(u, v, P, seed):
        k = np.floor_divide(v, w)
        over = ((np.floor_divide(u, 3) + k) % 2) == 0
        t = np.where(over, 0.55, -0.45)
        return np.where((v % w) == 0, t - 0.5, t) + (hash2(np.floor_divide(u, 3), k, seed) - 0.5) * 0.3, None
    return f


def m_bundles(w=4):
    """Reeds tied in bundles: each bundle rounds over, and a binding crosses it now and then."""
    def f(u, v, P, seed):
        k = np.floor_divide(u, w)
        x = (u % w) / float(w)
        t = (0.5 - np.abs(x - 0.5)) * 1.6 - 0.4 + (hash2(k, np.floor_divide(v, 6), seed) - 0.5) * 0.5
        return np.where((v % 9) == 0, t - 0.9, t), None
    return f


CORD = M('straw', 3.3, m_net(4), soft=True)
ROPE = M('straw', 3.9, m_reeds(2), soft=True)
WICKER = M('reed', 3.7, m_weave(2))
REED = M('reed', 4.2, m_bundles(4))
REED_D = M('reed', 3.2, m_bundles(4))
POLE = M('wood', 4.2, town.m_rings(5))
GREY = M('roof', 4.4, m_planks(4, 'h'))        # wood the sea has had: no colour left in it
TAR = M('dark', 3.6, m_planks(3, 'h'))
STONE = M('stone', 4.3, m_mottle(5, 0.5))


# ------------------------------------------------------------------ nets
def _net_sheet(m, x0, x1, y, z_top, drop, sag=0.12, seed=0, n=9, belly=0.18):
    """A net hung over a pole at (y, z_top), falling 'drop' down the south side, bellying out a little."""
    r = rnd(seed)
    rows = 7
    g = np.zeros((rows, n, 3))
    for i in range(rows):
        t = i / (rows - 1.0)
        for k in range(n):
            s = k / (n - 1.0)
            x = x0 + (x1 - x0) * s
            hang = 4 * s * (1 - s)                                  # the middle of the span hangs lower
            z = z_top - sag * hang - drop * t * (0.86 + 0.14 * math.sin(s * 9 + seed))
            yy = y - 0.04 - belly * math.sin(t * math.pi) * (0.6 + 0.4 * hang) - 0.10 * t
            g[i, k] = (x + 0.03 * math.sin(i * 1.7 + k), yy, max(0.03, z))
    m.sheet(g, CORD, two=True)


def net_rack(seed=0, w=3.0, h=1.5):
    """Two pairs of crossed poles, a rail lashed across the forks, and a net hung over it to dry:
    cork floats along the head rope, stones along the foot."""
    m = Model(); r = rnd(seed)
    x0, x1 = -w / 2, w / 2
    y = 0.42
    m.part()
    for x in (x0, x1):
        m.limb([(x - 0.26, y - 0.24, 0), (x + 0.07, y + 0.04, h + 0.16)], [0.055, 0.04], POLE, n=6)
        m.limb([(x + 0.26, y + 0.24, 0), (x - 0.07, y - 0.04, h + 0.16)], [0.055, 0.04], POLE, n=6)
    m.part()
    m.limb([(x0 - 0.22, y, h), (0, y, h - 0.03), (x1 + 0.22, y, h)], 0.045, POLE, n=6)
    m.part()
    for x in (x0, x1):                                             # the lashings
        m.limb([(x, y, h - 0.07), (x, y, h + 0.07)], 0.075, ROPE, n=6, cap=False)
    m.part()
    _net_sheet(m, x0 + 0.12, x1 - 0.12, y, h + 0.04, h * (0.80 + 0.1 * (seed % 2)), seed=seed)
    # floats along the head of it, and the stones that take the foot down
    m.part()
    cork = M('reed', 4.6)
    for k in range(6):
        x = x0 + 0.3 + (w - 0.6) * k / 5.0
        m.blob(x, y - 0.07, h + 0.05 - 0.10 * 4 * (k / 5.0) * (1 - k / 5.0), 0.07, 0.06, 0.055, cork, n=6, rings=3)
    m.part()
    for k in range(4):
        x = x0 + 0.45 + (w - 0.9) * k / 3.0 + float(r.uniform(-0.08, 0.08))
        m.blob(x, y - 0.34, 0.07, 0.085, 0.07, 0.06, STONE, seed=seed + k, bump=0.2, n=6, rings=3, facet=True)
    return m


def net_heap(seed=0):
    """A net thrown down in a heap, floats and all, with the head rope trailing off it."""
    m = Model(); r = rnd(seed)
    m.part()
    m.blob(0, 0.36, 0.13, 0.52, 0.34, 0.17, CORD, seed=seed, bump=0.22, n=10, rings=5)
    m.blob(0.22, 0.28, 0.2, 0.3, 0.24, 0.14, CORD, seed=seed + 3, bump=0.25, n=8, rings=4)
    m.part()
    cork = M('reed', 4.6)
    for k in range(4):
        a = 0.6 + k * 1.1 + seed
        m.blob(math.cos(a) * 0.3, 0.34 + math.sin(a) * 0.18, 0.27 + 0.04 * (k % 2), 0.065, 0.06, 0.05, cork, n=6, rings=3)
    m.part()
    m.limb([(0.4, 0.3, 0.06), (0.72, 0.2, 0.03), (0.9, 0.32, 0.03), (1.0, 0.18, 0.03)], 0.03, ROPE, n=5)
    return m


# ------------------------------------------------------------------ boats and what they need
def skiff_up(seed=0):
    """A skiff turned keel-up on two logs for its bottom to be tarred. The tar goes from the stem as far as the
    middle, where the work stopped: black planks, then bare ones. The pot and the brush are where he put them down."""
    m = Model()
    bare = M('wood', 4.4, m_planks(3, 'v'))
    tar = M('dark', 3.9, m_planks(3, 'v'))
    n = 11
    L = 1.45
    m.part()
    for lx in (-0.8, 0.8):
        m.limb([(lx, -0.06, 0.1), (lx, 1.06, 0.1)], 0.1, POLE, n=7)
    # sections from stem to stern, each an arch from gunwale over the keel to gunwale
    secs = []
    for i in range(n):
        s_ = -1 + 2 * i / (n - 1.0)
        half = 0.50 * (1 - abs(s_) ** 2.6) + 0.015
        rise = 0.44 * (1 - 0.45 * abs(s_) ** 2.2) + 0.02
        ring = []
        for k in range(9):
            a = math.pi * (8 - k) / 8.0                 # (far gunwale first: the planks face outwards)
            ring.append((s_ * L, 0.5 - math.cos(a) * half, 0.2 + math.sin(a) ** 0.85 * rise))
        secs.append(ring)
    g = np.array(secs)                                # (along, around, 3)
    mid = n // 2
    m.part(); m.sheet(g[:mid + 1], tar, two=True)
    m.part(); m.sheet(g[mid:], bare, two=True)
    # the keel, proud of the planks, and the rubbing strake along the gunwale that faces us
    m.part(); m.limb([tuple(g[i, 4] + np.array([0, 0, 0.025])) for i in range(n)], 0.04, M('wood', 3.4), n=5)
    m.part(); m.limb([tuple(g[i, 8] + np.array([0, -0.02, 0.0])) for i in range(n)], 0.03, M('wood', 3.2), n=5)
    # the tar pot and its brush
    m.part(); m.turned(1.3, -0.12, [(0.0, 0.0), (0.14, 0.02), (0.16, 0.16), (0.12, 0.22)], M('clay', 3.4), n=8, cap=M('dark', 1.6))
    m.part(); m.limb([(1.34, -0.1, 0.2), (1.56, -0.2, 0.42)], 0.025, POLE, n=5)
    m.part(); m.blob(1.58, -0.21, 0.45, 0.05, 0.05, 0.06, M('dark', 2.2), n=5, rings=3)
    return m


def rollers(n=4, w=1.5):
    """The logs a boat is run down the beach on, left where the last boat left them."""
    m = Model()
    m.part()
    for i in range(n):
        y = 0.12 + i * 0.62
        sk = 0.10 * ((i * 37) % 5 - 2) / 2.0
        m.limb([(-w / 2 + sk, y - sk * 0.4, 0.085), (w / 2 + sk, y + sk * 0.4, 0.085)], 0.085, GREY, n=7)
    return m


def oars():
    """A rail on two posts with a pair of oars stood against it, blades up, and a boathook."""
    m = Model()
    m.part()
    for x in (-0.62, 0.62):
        m.limb([(x, 0.34, 0), (x, 0.34, 0.8)], [0.065, 0.055], POLE, n=6)
    m.part(); m.limb([(-0.8, 0.34, 0.74), (0.8, 0.34, 0.74)], 0.045, POLE, n=6)
    blade = M('wood', 4.9, m_planks(2, 'v'))
    loom = M('wood', 4.0)
    for i, (x, tip) in enumerate(((-0.34, -0.1), (0.02, 0.06))):
        top = (x + tip, 0.3, 1.5)
        m.part(); m.limb([(x, 0.0, 0.03), top], [0.035, 0.03], loom, n=5)
        # the blade: a long leaf, flat to us
        bx, bz = top[0], top[2]
        dx = tip * 0.25
        pts = [(bx - 0.035, bz), (bx + 0.035, bz), (bx + 0.12 + dx, bz + 0.2), (bx + 0.12 + dx * 2, bz + 0.62), (bx + dx * 2, bz + 0.74), (bx - 0.12 + dx * 2, bz + 0.62), (bx - 0.12 + dx, bz + 0.2)]
        m.part(); m.face(pts, 0.28, blade, two=True)
        m.part(); m.face([(bx - 0.012 + dx, bz + 0.1), (bx + 0.012 + dx, bz + 0.1), (bx + 0.012 + dx * 2, bz + 0.66), (bx - 0.012 + dx * 2, bz + 0.66)], 0.275, M('wood', 3.6), two=True)
    m.part()
    m.limb([(0.42, 0.0, 0.03), (0.4, 0.3, 1.7)], [0.03, 0.025], loom, n=5)
    m.limb([(0.4, 0.3, 1.7), (0.5, 0.3, 1.82), (0.6, 0.3, 1.72), (0.58, 0.3, 1.6)], 0.022, M('bronze', 4.2), n=4)
    return m


def coil(seed=0):
    """A coil of rope laid down flat, turn inside turn, the way a sailor leaves one, with the end led off it."""
    m = Model()
    lay = [M('straw', 3.0, m_reeds(2), soft=True), M('straw', 3.9, m_reeds(2), soft=True)]
    for j, rad in enumerate((0.46, 0.34, 0.22, 0.1)):
        pts = [(math.cos(a) * rad, 0.4 + math.sin(a) * rad * 0.7, 0.06) for a in np.linspace(0, 2 * math.pi, 17)]
        m.part(); m.limb(pts, 0.062, lay[j % 2], n=6, cap=False)
    for j, rad in enumerate((0.4, 0.28)):
        pts = [(math.cos(a) * rad, 0.4 + math.sin(a) * rad * 0.7, 0.17) for a in np.linspace(0, 2 * math.pi, 17)]
        m.part(); m.limb(pts, 0.06, lay[(j + 1) % 2], n=6, cap=False)
    m.part(); m.limb([(0.42, 0.3, 0.16), (0.62, 0.14, 0.06), (0.84, 0.2, 0.05), (0.98, 0.08, 0.05)], 0.045, lay[1], n=5)
    return m


def anchors(seed=0):
    """Stone anchors: slabs of sea-worn sandstone, broad at the foot and narrow at the head, with a hole cut through the
    head for the rope. One lies flat, one leans on it, and their ropes are still through them."""
    m = Model()
    slab = M('sandstone', 4.0, m_mottle(4, 0.7, specks=0.03, speck_t=0.6))
    edge = M('sandstone', 3.2, m_mottle(4, 0.6))
    def anchor(at, rx, rot, s=1.0):
        m.push(at, rot=rot, rx=rx)
        pts = [(-0.3 * s, 0.0), (0.3 * s, 0.0), (0.33 * s, 0.12 * s), (0.2 * s, 0.62 * s), (0.1 * s, 0.76 * s), (-0.1 * s, 0.76 * s), (-0.2 * s, 0.62 * s), (-0.33 * s, 0.12 * s)]
        m.part()
        for (a, b) in zip(pts, pts[1:] + pts[:1]):
            m.quad((a[0], 0.0, a[1]), (b[0], 0.0, b[1]), (b[0], 0.15, b[1]), (a[0], 0.15, a[1]), edge, two=True)
        m.face(pts, 0.0, slab, two=True)
        m.face(pts[::-1], 0.15, slab, two=True)
        hole = [(math.cos(a) * 0.075 * s, 0.56 * s + math.sin(a) * 0.075 * s) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
        m.part(); m.face(hole, -0.006, M('dark', 1.8), two=True)
        # the rope through it, knotted
        m.part(); m.limb([(0.0, -0.05, 0.56 * s), (0.0, 0.2, 0.56 * s)], 0.035, ROPE, n=5)
        m.pop()
    anchor((-0.1, 0.62, 0.02), -84, 12, 1.0)          # flat on its back
    anchor((0.34, 0.5, 0.0), -38, -16, 0.92)          # leaning on it
    m.part(); m.limb([(-0.1, 0.1, 0.16), (-0.4, 0.02, 0.05), (-0.62, 0.12, 0.04), (-0.8, 0.0, 0.04)], 0.04, ROPE, n=5)
    m.part(); m.limb([(0.42, 0.14, 0.4), (0.62, 0.0, 0.06), (0.86, 0.06, 0.04)], 0.04, ROPE, n=5)
    return m


def traps(seed=0):
    """Wicker fish traps, long baskets on their sides, each with its hoops and the funnel a fish can get into and not out of."""
    m = Model()
    hoop = M('reed', 2.6)
    def trap(x, y, z, rot, s=1.0):
        m.push((x, y, z), rot=rot, ry=90)
        prof = [(0.05 * s, -0.5 * s), (0.2 * s, -0.4 * s), (0.25 * s, -0.1 * s), (0.25 * s, 0.3 * s), (0.22 * s, 0.42 * s)]
        m.part(); m.turned(0, 0, prof, WICKER, n=10, cap=None)
        for zz in (-0.4, -0.1, 0.18, 0.42):
            rr = 0.205 if zz < -0.3 else 0.26 if zz < 0.4 else 0.23
            m.part(); m.turned(0, 0, [(rr * s, (zz - 0.025) * s), (rr * s + 0.012, zz * s), (rr * s, (zz + 0.025) * s)], hoop, n=10, cap=None)
        m.part(); m.turned(0, 0, [(0.22 * s, 0.42 * s), (0.06 * s, 0.2 * s)], M('dark', 2.0), n=10, cap=None)      # the funnel, going in
        m.pop()
    trap(-0.2, 0.5, 0.26, 62)
    trap(0.42, 0.4, 0.26, 108, 0.92)
    return m


def fish_line(n=7, w=2.4):
    """Two posts, a line, and the catch split and hung on it by the tail. It has had forty nights."""
    m = Model()
    m.part()
    for x in (-w / 2, w / 2):
        m.limb([(x, 0.3, 0), (x, 0.3, 1.5)], [0.055, 0.045], POLE, n=6)
    line = [(-w / 2, 0.3, 1.42), (0, 0.3, 1.32), (w / 2, 0.3, 1.42)]
    m.part(); m.limb(line, 0.02, ROPE, n=4, cap=False)
    fish = M('bone', 3.9, m_mottle(3, 0.5))
    dark = M('tomb', 3.0)
    for k in range(n):
        s = (k + 0.5) / n
        x = -w / 2 + w * s
        z = 1.42 - 0.10 * 4 * s * (1 - s)
        ln = 0.34 + 0.06 * ((k * 5) % 3)
        m.part()
        pts = [(x - 0.035, z), (x + 0.035, z), (x + 0.1, z - ln * 0.45), (x + 0.03, z - ln), (x - 0.03, z - ln), (x - 0.1, z - ln * 0.45)]
        m.face(pts, 0.27, fish, two=True)
        m.part(); m.face([(x - 0.012, z - 0.04), (x + 0.012, z - 0.04), (x + 0.012, z - ln * 0.9), (x - 0.012, z - ln * 0.9)], 0.265, dark, two=True)
    return m


def driftwood(seed=0):
    """A branch the sea has had for a year and given back white."""
    m = Model(); r = rnd(seed)
    wood = M('bone', 4.2, town.m_rings(5))
    L = 0.85 + 0.2 * (seed % 3)
    m.part()
    m.limb([(-L, 0.2, 0.07), (-L * 0.3, 0.26, 0.1), (L * 0.4, 0.2, 0.08), (L, 0.3, 0.06)], [0.085, 0.075, 0.06, 0.035], wood, n=6)
    m.limb([(-L * 0.2, 0.26, 0.11), (0.0, 0.42, 0.28), (0.12, 0.5, 0.46)], [0.05, 0.035, 0.02], wood, n=5)
    if seed % 2:
        m.limb([(L * 0.4, 0.2, 0.09), (L * 0.55, 0.05, 0.22), (L * 0.75, 0.0, 0.3)], [0.04, 0.03, 0.015], wood, n=5)
    return m


def reeds(seed=0, n=11, h=1.25):
    """Reeds standing in a clump at the water's edge, some of them in seed."""
    m = Model(); r = rnd(seed)
    stalk = M('palm', 3.4, soft=True)
    head = M('trunk', 3.8, soft=True)
    m.part()
    tops = []
    for i in range(n):
        x = float(r.uniform(-0.42, 0.42)); y = 0.18 + float(r.uniform(0, 0.3))
        hh = h * float(r.uniform(0.7, 1.05))
        lean = float(r.uniform(-0.22, 0.22))
        m.limb([(x, y, 0), (x + lean * 0.4, y, hh * 0.6), (x + lean, y, hh)], [0.028, 0.022, 0.012], stalk, n=4)
        if i % 3 == 0: tops.append((x + lean, y, hh))
    m.part()
    for (x, y, z) in tops:
        m.blob(x, y, z + 0.04, 0.045, 0.045, 0.13, head, n=5, rings=4)
    return m


# ------------------------------------------------------------------ buildings
def reed_hut(w=3.0, d=2.6, h=2.0, seed=0):
    """A fisherman's hut built the way the marsh people build: arches of bundled reed set in a row,
    reed mats laced over them, and a doorway in the south end with a mat rolled up over it."""
    m = Model()
    mat = M('reed', 4.0, m_reeds(3))
    n = 9
    # the vault: mats over the arches
    rows = []
    for j in range(5):
        y = 0.12 + (d - 0.12) * j / 4.0
        ring = []
        for k in range(n):
            a = math.pi * k / (n - 1.0)
            ring.append((-math.cos(a) * w / 2, y, math.sin(a) ** 0.82 * h))
        rows.append(ring)
    m.part(); m.sheet(np.array(rows), mat, two=True)
    # the arches themselves, standing proud of the mats
    for j in range(5):
        y = 0.1 + (d - 0.12) * j / 4.0
        pts = [(-math.cos(a) * (w / 2 + 0.03), y, math.sin(a) ** 0.82 * (h + 0.03)) for a in np.linspace(0, math.pi, 11)]
        m.part(); m.limb(pts, 0.085 if j in (0, 4) else 0.06, REED, n=6, cap=False)
    # the south end: a wall of reed with the door in it
    m.part()
    wall = []
    for k in range(n):
        a = math.pi * k / (n - 1.0)
        wall.append((-math.cos(a) * w / 2, math.sin(a) ** 0.82 * h))
    m.face(wall, 0.1, REED_D, two=True)
    m.part(); m.face([(-0.42, 0), (0.42, 0), (0.42, 1.3), (0.3, 1.45), (-0.3, 1.45), (-0.42, 1.3)], 0.08, M('dark', 1.4), two=True)
    m.part(); m.limb([(-0.5, 0.05, 1.5), (0.5, 0.05, 1.5)], 0.09, M('reed', 4.6, m_reeds(2)), n=6)      # the door mat, rolled up
    m.part()
    for x in (-0.5, 0.5):
        m.limb([(x, 0.06, 0), (x, 0.06, 1.5)], 0.06, REED, n=5)
    # the ridge binding, and a stone on a rope either side to keep the roof on in a blow
    m.part(); m.limb([(0, 0.1, h + 0.05), (0, d, h + 0.05)], 0.05, ROPE, n=5)
    m.part()
    for x in (-w / 2 - 0.02, w / 2 + 0.02):
        m.blob(x, d * 0.5, 0.1, 0.11, 0.1, 0.09, STONE, seed=seed, bump=0.2, n=6, rings=3, facet=True)
    return m


def beacon(lit=False, frame=0):
    """The coast watch's beacon: a drum of field stone as high as a man's chest, with an iron basket on it."""
    m = Model()
    st = M('stone', 4.2, m_rubble(6))
    cap = M('stone', 4.7, m_rubble(7, 0.8, -1.0))
    m.part(); m.cyl(0, 0.7, 0, 0.95, 0.7, st, n=12, cap=cap, r1=0.62)
    m.part(); m.cyl(0, 0.7, 0.95, 1.05, 0.5, cap, n=12, cap=cap)
    iron = M('iron', 3.2)
    m.part()
    for a in np.linspace(0, 2 * math.pi, 7)[:-1]:
        x, y = math.cos(a) * 0.3, 0.7 + math.sin(a) * 0.3
        m.limb([(x * 0.6, 0.7 + (y - 0.7) * 0.6, 1.05), (x, y, 1.5)], 0.02, iron, n=4)
    for z, rr in ((1.5, 0.3), (1.28, 0.24)):
        pts = [(math.cos(a) * rr, 0.7 + math.sin(a) * rr, z) for a in np.linspace(0, 2 * math.pi, 13)]
        m.limb(pts, 0.02, iron, n=4, cap=False)
    # laid ready: split wood standing in the basket, pale, with nothing dark among it
    m.part()
    wood = M('wood', 4.6, town.m_rings(4))
    for k, a in enumerate(np.linspace(0, 2 * math.pi, 8)[:-1]):
        x, y = math.cos(a) * 0.15, 0.7 + math.sin(a) * 0.15
        m.limb([(x, y, 1.12), (x * 0.5, 0.7 + (y - 0.7) * 0.5, 1.62 + 0.05 * (k % 2))], 0.04, wood, n=5)
    if lit:
        town.flame(m, 0, 0.7, 1.3, s=1.5, frame=frame, seed=5)
        m.light(0, 0.6, 1.6, 4.0, (1.0, 0.7, 0.36), 0.8)
    return m


def bench():
    """A slab on two blocks, worn in the middle, where the view is."""
    m = Model()
    st = M('sandstone', 4.3, m_mottle(6, 0.4))
    m.part()
    for x in (-0.6, 0.6):
        m.box(x - 0.15, 0.12, 0, x + 0.15, 0.5, 0.36, st, top=st)
    m.part(); m.box(-0.9, 0.06, 0.36, 0.9, 0.56, 0.47, M('sandstone', 4.6, m_mottle(8, 0.3)), top=M('sandstone', 5.0, m_mottle(8, 0.3)))
    return m


def hives(n=5):
    """Clay beehives the way Ashkel keeps them: jars laid on their sides on a shelf of stone, under a roof of reed,
    each stopped with a clay disc with a hole the size of a bee."""
    m = Model()
    st = M('stone', 4.2, m_rubble(6))
    w = n * 0.42 + 0.3
    m.part(); m.box(-w / 2, 0.1, 0, w / 2, 0.8, 0.42, st, top=M('stone', 4.7, m_rubble(7, 0.8, -1.0)))
    clay = M('clay', 4.3, m_mottle(4, 0.4))
    lid = M('clay', 4.9)
    for i in range(n):
        x = -w / 2 + 0.36 + i * 0.42
        m.push((x, 0.14, 0.62), rx=-90)
        m.part(); m.turned(0, 0, [(0.17, 0.0), (0.19, 0.2), (0.19, 0.5), (0.15, 0.62)], clay, n=9, cap=None)
        m.pop()
        m.part(); m.face([(x + math.cos(a) * 0.17, 0.62 + math.sin(a) * 0.17) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], 0.13, lid, two=True)
        m.part(); m.face([(x - 0.03, 0.5), (x + 0.03, 0.5), (x + 0.03, 0.56), (x - 0.03, 0.56)], 0.125, M('dark', 1.6), two=True)
    # the roof: a mat of reed on four posts, pitched to the back
    m.part()
    for x in (-w / 2 + 0.06, w / 2 - 0.06):
        m.limb([(x, 0.12, 0.42), (x, 0.12, 1.12)], 0.04, POLE, n=5)
        m.limb([(x, 0.78, 0.42), (x, 0.78, 0.98)], 0.04, POLE, n=5)
    g = np.array([[(-w / 2 - 0.12, 0.0, 1.16), (0, 0.0, 1.19), (w / 2 + 0.12, 0.0, 1.16)],
                  [(-w / 2 - 0.12, 0.92, 0.98), (0, 0.92, 1.01), (w / 2 + 0.12, 0.92, 0.98)]])
    m.part(); m.sheet(g, M('reed', 4.3, m_reeds(3)), two=True)
    return m


# ------------------------------------------------------------------ a look at all of it
def preview(out):
    import forge
    from PIL import Image, ImageDraw, ImageFont
    things = [('net_rack', net_rack(0)), ('net_rack b', net_rack(1, 2.4, 1.35)), ('net_heap', net_heap(0)), ('skiff_up', skiff_up()), ('rollers', rollers()),
              ('oars', oars()), ('coil', coil()), ('anchors', anchors()), ('traps', traps()), ('fish_line', fish_line()),
              ('driftwood', driftwood(0)), ('driftwood b', driftwood(1)), ('reeds', reeds(0)), ('reed_hut', reed_hut()), ('beacon', beacon()),
              ('beacon lit', beacon(True)), ('bench', bench()), ('hives', hives())]
    scale = 3
    cells = []
    for name, model in things:
        d = forge.draw(model, seed=1)
        im = Image.fromarray(d.rgba, 'RGBA')
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        cells.append((name, im))
    cols = 6
    cw = max(im.width for _, im in cells) + 16; ch = max(im.height for _, im in cells) + 30
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cw, rows * ch + 30), (16, 16, 22))
    dr = ImageDraw.Draw(sheet)
    big = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
    dr.text((6, 4), 'INTERNAL TEST  -  draft props, not in the game yet', fill=(255, 200, 60), font=big)
    for i, (name, im) in enumerate(cells):
        x = (i % cols) * cw; y = 30 + (i // cols) * ch
        ground = (196, 166, 110) if i % 2 == 0 else (52, 112, 60)
        sheet.paste(Image.new('RGB', (cw - 4, ch - 18), ground), (x + 2, y))
        sheet.paste(im, (x + (cw - im.width) // 2, y + ch - 20 - im.height), im)
        dr.text((x + 6, y + ch - 16), name, fill=(200, 200, 210), font=font)
    sheet.save(out); print(out, sheet.size)


if __name__ == '__main__':
    preview(sys.argv[1] if len(sys.argv) > 1 else '/tmp/shore.png')
