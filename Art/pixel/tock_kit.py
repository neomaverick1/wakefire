"""tock_kit.py: what the Tock build with: bronze plate and rivets, gears, pipes, belts, springs and keys.
Every thing that goes has its pictures one after another (<name>_0, _1, ...); which one is shown is the game's business (World/Works.cs):
a gear's are a tooth apart in four steps, a belt's a quarter of a slat, a key's an eighth of a turn."""
import math
import numpy as np
from forge import Model, Mat, M, RAMPS, m_mottle, m_planks, m_brick, hash2
import town

PX = 1 / 16.0
TAU = 2 * math.pi


# ---------------------------------------------------------------- stuffs
def brz(t=4.0, **k): return M('bronze', t, m_mottle(6, 0.4), **k)
def iron(t=3.4, **k): return M('iron', t, m_mottle(7, 0.4), **k)
def copper(t=3.6, **k): return M('clay', t, m_mottle(6, 0.4), **k)
def red(t=3.2, **k): return M('red', t, m_mottle(6, 0.35), **k)
def enamel(t=4.6, **k): return M('cream', t, m_mottle(8, 0.2), **k)
def gold(t=3.9, **k): return M('gold', t, None, gloss=0.03, **k)
def dark(t=2.0): return M('dark', t, None)
def ember(t=2.2): return Mat(RAMPS['glow'], t, town.m_coals(), glow=True)


def ring(r, n=20, cx=0.0, cy=0.0):
    return [(cx + math.cos(TAU * k / n) * r, cy + math.sin(TAU * k / n) * r) for k in range(n)]


def cog(r, teeth=12, tooth=0.15, turn=0.0):
    """The outline of a gear, its teeth square; turn: how far round it is, in teeth."""
    pts = []
    for k in range(teeth):
        a0, w = TAU * (k + turn) / teeth, TAU / teeth
        for f, rr in ((-0.28, r), (-0.19, r + tooth), (0.19, r + tooth), (0.28, r)):
            a = a0 + f * w; pts.append((math.cos(a) * rr, math.sin(a) * rr))
    return pts


def rivets(m, pts, y, mat, r=0.045):
    """Round heads on a south face: pts are (x, z)."""
    for (x, z) in pts: m.blob(x, y, z, r, 0.03, r, mat, n=6, rings=4)


# ---------------------------------------------------------------- gears on a wall
def wall_gear(r=1.1, teeth=12, turn=0.0, z=None, mat=None, spokes=6, y=0.0, m=None, x=0.0, thick=0.14):
    """A gear standing on its edge against a wall, its middle at height z: rim, spokes and a hub. teeth must be a whole number of times spokes."""
    own = m is None; m = m or Model(); z = r + 0.25 if z is None else z; mat = mat or 'bronze'
    rim = M(mat, 4.2, m_mottle(6, 0.35)); web = M(mat, 2.3, None); hub = M(mat, 5.0, None, gloss=0.03)
    m.push(at=(x, y, z), rx=90)
    m.part(); m.prism(cog(r, teeth, 0.13 + r * 0.03, turn), 0, thick, M(mat, 3.0, None), top=rim)
    m.part(); m.prism(ring(r * 0.74, 22), thick, thick + 0.01, web, top=web)
    for k in range(spokes):
        a = TAU * (k / float(spokes) + turn / teeth); c, s = math.cos(a), math.sin(a); w = r * 0.11
        m.part(); m.prism([(c * r * 0.16 + s * w, s * r * 0.16 - c * w), (c * r * 0.8 + s * w, s * r * 0.8 - c * w), (c * r * 0.8 - s * w, s * r * 0.8 + c * w), (c * r * 0.16 - s * w, s * r * 0.16 + c * w)],
                          thick + 0.01, thick + 0.05, M(mat, 3.2, None), top=rim)
    m.part(); m.prism(ring(r * 0.27, 14), thick + 0.02, thick + 0.12, M(mat, 3.4, None), top=hub)
    m.part(); m.prism(ring(r * 0.09, 8), thick + 0.12, thick + 0.16, dark(), top=dark(1.2))
    m.pop()
    return m


def gear_pair(frame=0, of=8, seed=0):
    """Two gears on a wall, the small one driving the great one: eight pictures, two teeth on."""
    t = 2.0 * frame / of
    m = wall_gear(1.18, 12, t, z=1.62, spokes=6, x=0.0)
    wall_gear(0.56, 6, -t + 0.5, z=0.98, spokes=3, m=m, x=1.72, mat='iron', y=-0.02)
    return m


def small_gears(frame=0, of=8):
    t = 2.0 * frame / of
    m = wall_gear(0.62, 8, t, z=1.55, spokes=4, x=0.0, mat='verdigris')
    wall_gear(0.40, 6, -t * 1.0 + 0.5, z=0.72, spokes=3, m=m, x=0.62, y=-0.02)
    return m


# ---------------------------------------------------------------- the boiler, and what steam does
def boiler(frame=0):
    """The great boiler: a copper belly in bands, a fire door, a dial, and the pipe that takes the steam away. Picture 0 is the boiler cold; the others are it lit."""
    lit = frame > 0
    m = Model(); cop = copper(3.9, gloss=0.02); band = brz(4.5, gloss=0.03)
    m.part(); m.box(-1.25, 0.1, 0, 1.25, 1.9, 0.22, M('stone', 3.4, m_brick(10, 5)), top=M('stone', 4.2, None))
    m.part(); m.turned(0, 1.0, [(0.98, 0.22), (1.10, 0.36), (1.12, 1.9), (1.0, 2.24), (0.72, 2.52), (0.34, 2.68), (0.18, 2.72)], cop, n=18, cap=band, squash=0.82)
    for z in (0.42, 1.16, 1.86):
        m.part(); m.turned(0, 1.0, [(1.13, z), (1.17, z + 0.03), (1.17, z + 0.12), (1.13, z + 0.15)], band, n=18, squash=0.82)
        for k in range(-4, 5):
            a = k * 0.27; m.blob(math.sin(a) * 1.18, 1.0 - math.cos(a) * 1.18 * 0.82, z + 0.075, 0.035, 0.03, 0.035, gold(4.6), n=5, rings=3)
    # the fire door
    m.part(); m.box(-0.46, -0.02, 0.28, 0.46, 0.24, 1.02, iron(3.0), top=iron(4.2))
    inside = Mat(RAMPS['glow'], (2.2, 2.6, 1.9, 2.4)[frame % 4], town.m_coals(), glow=True) if lit else dark(1.6)
    m.part(); m.box(-0.34, -0.03, 0.36, 0.34, -0.02, 0.90, inside)
    for x in (-0.24, -0.08, 0.08, 0.24):
        m.part(); m.box(x - 0.025, -0.07, 0.36, x + 0.025, -0.03, 0.90, iron(3.8))
    # the dial, its hand at nothing or well up
    m.push(at=(0.62, 0.20, 1.42), rx=90)
    m.part(); m.prism(ring(0.21, 14), 0, 0.05, gold(3.6), top=gold(4.4)); m.part(); m.prism(ring(0.15, 12), 0.05, 0.06, enamel(), top=enamel(5.0))
    m.pop()
    a = math.radians(40 + (frame % 2) * 6) if lit else math.radians(215)
    m.part(); m.beam((0.62, 0.12, 1.42), (0.62 + math.cos(a) * 0.12, 0.12, 1.42 + math.sin(a) * 0.12), 0.035, dark(1.0))
    # the steam's way out
    m.part(); m.limb([(0, 1.0, 2.66), (0, 1.0, 2.95), (0.5, 1.0, 3.12), (1.5, 1.0, 3.12)], 0.15, brz(3.8), n=8)
    m.part(); m.cyl(0, 1.0, 2.70, 2.80, 0.24, band, n=10)
    return m


def hammer(frame=0):
    """A drop hammer. Picture 0: standing, and what is under it gone cold. The others: up, up, down, and on its way up again."""
    cold = frame == 0; frame = 0 if cold else frame - 1
    z = (1.28, 1.30, 0.66, 0.98)[frame % 4]
    m = Model(); post = iron(3.4)
    for x in (-0.55, 0.43):
        m.part(); m.box(x, 0.18, 0, x + 0.12, 0.34, 2.1, post)
    m.part(); m.box(-0.66, 0.12, 2.1, 0.66, 0.40, 2.3, brz(4.0), top=brz(4.8))
    m.part(); m.box(-0.03, 0.22, z + 0.5, 0.03, 0.30, 2.1, iron(4.4))
    m.part(); m.box(-0.34, 0.04, z, 0.34, 0.46, z + 0.5, iron(3.0), top=iron(4.6))
    m.part(); m.box(-0.28, 0.02, z + 0.16, 0.28, 0.04, z + 0.34, brz(4.4))
    m.part(); m.box(-0.44, 0.0, 0, 0.44, 0.52, 0.44, M('stone', 3.0, m_mottle(6, 0.5)), top=iron(4.2))
    bar = iron(2.4) if cold else ember(2.4 if frame % 4 == 2 else 1.6)
    m.part(); m.box(-0.24, 0.10, 0.44, 0.24, 0.24, 0.52, bar, top=iron(3.0) if cold else ember(2.8 if frame % 4 == 2 else 2.0))
    if frame % 4 == 2:
        for k in range(7):
            a = k * 0.5 - 0.1; m.part(); m.blob(math.cos(a * 1.3 + 0.4) * (0.42 + 0.05 * k), -0.06, 0.56 + 0.07 * ((k * 3) % 5), 0.035, 0.03, 0.035, Mat(RAMPS['glow'], 3.4, None, glow=True), n=4, rings=3)
    return m


def chimney(seed=0):
    """A pipe out of the floor, elbowed into the wall, with a wheel on it that nobody is to touch."""
    m = Model(); p = brz(3.6)
    m.part(); m.limb([(0, 0.3, 0), (0, 0.3, 1.3), (0.06, 0.34, 1.62), (0.3, 0.42, 1.78), (0.62, 0.46, 1.8)], 0.13, p, n=8)
    for z in (0.04, 0.7, 1.24):
        m.part(); m.cyl(0, 0.3, z, z + 0.09, 0.19, brz(4.6), n=10)
    m.push(at=(0, 0.12, 0.98), rx=90)
    m.part(); m.prism(cog(0.17, 6, 0.07, 0.25), 0, 0.05, red(3.0), top=red(4.0)); m.part(); m.prism(ring(0.06, 8), 0.05, 0.08, gold(), top=gold(4.6))
    m.pop()
    return m


def pipes(w=3.0, seed=0):
    """Two pipes along a wall, flanged every tile."""
    m = Model()
    for (z, r, mat, band) in ((1.95, 0.10, brz(3.5), brz(4.6)), (1.66, 0.075, copper(3.4), brz(4.4))):
        m.part(); m.limb([(0, 0.05, z), (w, 0.05, z)], r, mat, n=8)
        k = 0.4 + (seed % 3) * 0.2
        while k < w:
            m.part(); m.box(k - 0.05, -r - 0.03, z - r - 0.035, k + 0.05, 0.05, z + r + 0.035, band); k += 1.0
    return m


# ---------------------------------------------------------------- a floor that goes
def m_slats(shift, along, mid, half):
    """A belt's slats, a tile each, with a mark on every one that says which way it goes: shift in pixels."""
    sgn = 1 if along in 'EN' else -1
    def f(u, v, P, seed):
        a, c = (u, v) if along in 'EW' else (v, u)
        d = np.mod(a * sgn - shift, 16)
        t = np.where(d == 0, -1.9, np.where(d == 1, 0.7, np.where(d == 15, -0.5, 0.0)))
        off = np.abs(c - mid)
        arrow = (np.abs(d - 9 + off) < 1.6) & (off < 5)
        edge = (off > half - 3)
        t = np.where(edge, t - 0.5, t); t = np.where(edge & (d == 8), t + 1.6, t)
        return t, arrow
    return f


def belt(length=8, along='E', frame=0, wide=2.0):
    """A strip of moving floor, its origin at the north-west corner of the strip: length tiles long, wide across."""
    m = Model(); L, W = float(length), float(wide); rail = brz(4.3, gloss=0.03); side = iron(2.6)
    sx, sy = (L, W) if along in 'EW' else (W, L)
    mid = (-sy / 2 * 16) if along in 'EW' else (sx / 2 * 16); half = W * 8
    top = Mat(RAMPS['iron'], 2.5, m_slats(4 * frame, along, mid, half), ramp2=RAMPS['gold'])
    m.part(); m.box(0, -sy, 0, sx, 0, 0.05, side, top=top)
    if along in 'EW':
        for y in (-sy - 0.02, -0.10): m.part(); m.box(0, y, 0, sx, y + 0.12, 0.13, side, top=rail)
        for x in (0.0, sx - 0.16): m.part(); m.box(x, -sy + 0.1, 0, x + 0.16, -0.1, 0.09, side, top=iron(4.2))
    else:
        for x in (-0.02, sx - 0.10): m.part(); m.box(x, -sy, 0, x + 0.12, 0, 0.13, side, top=rail)
        for y in (-sy, -0.16): m.part(); m.box(0.1, y, 0, sx - 0.1, y + 0.16, 0.09, side, top=iron(4.2))
    return m


# ---------------------------------------------------------------- springs, keys, marks, the clock
def spring_pad(up=0):
    """A pad on a coil: down and waiting, or thrown up."""
    m = Model(); h = 0.62 if up else 0.17
    m.part(); m.cyl(0, 0.42, 0, 0.06, 0.52, iron(2.8), n=16, cap=iron(3.8))
    n = 4 if up else 1
    for k in range(n):
        z = 0.08 + (h - 0.12) * k / max(1, n); m.part(); m.turned(0, 0.42, [(0.27, z), (0.33, z + 0.03), (0.27, z + 0.07)], iron(5.0, gloss=0.03), n=14)
    m.part(); m.cyl(0, 0.42, h, h + 0.09, 0.46, brz(3.2), n=16, cap=brz(4.6, gloss=0.02))
    m.part(); m.prism([(0, 0.66), (-0.22, 0.38), (-0.08, 0.38), (-0.08, 0.20), (0.08, 0.20), (0.08, 0.38), (0.22, 0.38)], h + 0.09, h + 0.10, red(4.0), top=red(4.4))
    return m


def wind_key(frame=0):
    """A big key on a post, an eighth of a turn a picture: broad on, half round, edge on, half round the other way."""
    m = Model(); m.part(); m.box(-0.30, 0.0, 0, 0.30, 0.50, 0.40, M('stone', 3.3, m_mottle(6, 0.4)), top=M('stone', 4.4, None))
    m.part(); m.box(-0.22, 0.07, 0.40, 0.22, 0.43, 0.56, brz(3.6), top=brz(4.6))
    m.part(); m.cyl(0, 0.25, 0.56, 0.92, 0.07, iron(4.4), n=8)
    m.push(at=(0, 0.25, 1.16), rot=45.0 * frame)
    for s in (-1, 1):
        m.push(at=(s * 0.27, 0.04, 0), rx=90)
        m.part(); m.prism(ring(0.25, 14), 0, 0.09, gold(3.2), top=gold(4.3)); m.part(); m.prism(ring(0.11, 10), 0.09, 0.10, dark(1.6), top=dark(1.4))
        m.part(); m.prism(ring(0.11, 10), -0.01, 0.0, dark(1.6), top=dark(1.4)); m.pop()
    m.part(); m.box(-0.10, -0.06, -0.26, 0.10, 0.06, 0.10, gold(3.8), top=gold(4.8))
    m.pop()
    return m


def mark(lit=0):
    """A round plate let into the floor with two flat feet on it: where somebody is to stand."""
    m = Model()
    m.part(); m.cyl(0, 0.46, 0, 0.035, 0.52, iron(2.8), n=18, cap=brz(3.1 if not lit else 4.2))
    foot = Mat(RAMPS['glow'], 2.0, None, glow=True) if lit else M('gold', 3.8, None)
    for s in (-1, 1):
        m.part(); m.prism([(s * 0.17 - 0.10, 0.28), (s * 0.17 + 0.10, 0.28), (s * 0.17 + 0.11, 0.56), (s * 0.17, 0.66), (s * 0.17 - 0.11, 0.56)], 0.035, 0.045, foot, top=foot)
    if lit: m.light(0, 0.42, 0.2, 1.8, (1.0, 0.76, 0.38), 0.5)
    return m


def great_clock():
    """The works' own clock, on the wall: a white dial in a gear for a rim, eight marks, no hands (they are things of their own)."""
    m = wall_gear(1.34, 16, 0.5, z=1.55, spokes=4, thick=0.10)
    m.push(at=(0, -0.10, 1.55), rx=90)
    m.part(); m.prism(ring(1.14, 28), 0, 0.05, gold(3.4), top=gold(4.2)); m.part(); m.prism(ring(1.02, 26), 0.05, 0.06, enamel(), top=enamel(4.9))
    for k in range(8):
        a = TAU * k / 8; c, s = math.cos(a), math.sin(a); r0, r1, w = (0.76, 0.96, 0.055) if k % 2 == 0 else (0.84, 0.96, 0.035)
        m.part(); m.prism([(c * r0 + s * w, s * r0 - c * w), (c * r1 + s * w, s * r1 - c * w), (c * r1 - s * w, s * r1 + c * w), (c * r0 - s * w, s * r0 + c * w)], 0.06, 0.07, dark(1.4), top=dark(1.2))
    m.pop()
    return m


def clock_hand(k=0, long=True):
    """One of its hands, at the k-th of its eight marks from twelve, the way a clock goes. Its origin is the clock's own foot."""
    m = Model(); a = math.pi / 2 - TAU * k / 8; c, s = math.cos(a), math.sin(a); y = -0.19 if long else -0.17; r, w = (0.84, 0.10) if long else (0.54, 0.15)
    mat = red(3.0) if long else dark(1.0)
    m.push(at=(0, y, 1.55), rx=90)
    m.part(); m.prism([(-c * 0.12 + s * w / 2, -s * 0.12 - c * w / 2), (c * r * 0.72 + s * w / 2, s * r * 0.72 - c * w / 2), (c * r, s * r), (c * r * 0.72 - s * w / 2, s * r * 0.72 + c * w / 2), (-c * 0.12 - s * w / 2, -s * 0.12 + c * w / 2)], 0, 0.02, mat, top=mat)
    m.part(); m.prism(ring(0.10, 10), 0.02, 0.04, gold(3.6), top=gold(4.6))
    m.pop()
    return m


def crank(colour='red'):
    """A handle on a post: a wheel with one grip on it, the colour of the hand it moves."""
    m = Model(); m.part(); m.box(-0.22, 0.05, 0, 0.22, 0.42, 0.62, brz(3.3), top=brz(4.5))
    m.push(at=(0, 0.04, 0.86), rx=90)
    col = red(3.2) if colour == 'red' else dark(2.2)
    m.part(); m.prism(ring(0.27, 16), 0, 0.07, col, top=red(4.2) if colour == 'red' else dark(3.6)); m.part(); m.prism(ring(0.15, 12), 0.07, 0.08, brz(2.4), top=brz(2.6))
    m.part(); m.prism(ring(0.06, 8), 0.08, 0.13, gold(), top=gold(4.8)); m.part(); m.prism(ring(0.065, 8, 0.19, 0.08), 0.07, 0.20, gold(3.4), top=gold(4.8))
    m.pop()
    m.part(); m.box(-0.05, 0.10, 0.55, 0.05, 0.20, 0.9, iron(3.6))
    return m


# ---------------------------------------------------------------- furniture
def bench(w=2.0, seed=0, what='tools'):
    """A workbench: an iron top on a red chest of drawers, and a job on it that somebody has stopped in the middle of."""
    m = Model(); top = iron(4.0)
    m.part(); m.box(0.04, 0.06, 0, w - 0.04, 0.70, 0.56, red(2.8), top=top)
    n = max(2, int(w / 0.6))
    for k in range(n):
        x0 = 0.10 + k * (w - 0.2) / n; m.part(); m.box(x0 + 0.03, 0.03, 0.10, x0 + (w - 0.2) / n - 0.03, 0.06, 0.28, red(3.6)); m.part(); m.box(x0 + 0.03, 0.03, 0.32, x0 + (w - 0.2) / n - 0.03, 0.06, 0.50, red(3.6))
        xm = x0 + (w - 0.2) / n / 2; rivets(m, [(xm, 0.19), (xm, 0.41)], 0.02, gold(4.6), 0.035)
    m.part(); m.box(0, 0, 0.56, w, 0.76, 0.64, iron(3.0), top=top)
    if what == 'tools':
        m.part(); m.beam((0.22, 0.34, 0.68), (0.72, 0.52, 0.68), 0.07, M('wood', 4.4)); m.part(); m.box(0.64, 0.42, 0.64, 0.86, 0.62, 0.80, iron(4.4), top=iron(5.0))
        m.push(at=(w - 0.52, 0.38, 0.64)); m.part(); m.prism(cog(0.20, 8, 0.07), 0, 0.07, brz(3.6), top=brz(4.8)); m.part(); m.cyl(0, 0, 0.07, 0.11, 0.06, dark(), n=8); m.pop()
        m.part(); m.turned(w - 0.98, 0.42, [(0.09, 0.64), (0.12, 0.70), (0.09, 0.76), (0.12, 0.82), (0.09, 0.88)], iron(5.0, gloss=0.03), n=10)
    elif what == 'kid':                                     # (somebody's head, being mended: a dome, its two eyes out)
        m.part(); m.turned(w / 2, 0.40, [(0.30, 0.64), (0.32, 0.80), (0.26, 0.98), (0.12, 1.08), (0.0, 1.10)], copper(4.0), n=14)
        for s in (-1, 1): m.part(); m.blob(w / 2 + s * 0.11, 0.11, 0.84, 0.065, 0.03, 0.065, dark(1.2), n=8, rings=4)
        m.part(); m.beam((0.14, 0.30, 0.68), (0.46, 0.46, 0.68), 0.06, M('wood', 4.4))
    elif what == 'papers':
        for k in range(3): m.part(); m.box(0.14 + k * 0.5, 0.18 + 0.05 * (k % 2), 0.64, 0.54 + k * 0.5, 0.56, 0.655 + 0.01 * k, M('linen', 4.6, m_planks(3, 'h', knots=False)))
        m.part(); m.cyl(w - 0.18, 0.52, 0.64, 0.82, 0.07, M('lapis', 3.0), n=8, cap=dark())
    return m


def rack(w=1.8, seed=0):
    """Shelves of gears, each on its own pin, by size."""
    m = Model(); side = iron(3.0); back = M('iron', 1.6, None)
    m.part(); m.box(0, 0.30, 0, w, 0.36, 1.7, back)
    for z in (0.10, 0.62, 1.14, 1.66): m.part(); m.box(0, 0.02, z, w, 0.34, z + 0.06, side, top=iron(4.0))
    for x in (0, w - 0.08): m.part(); m.box(x, 0, 0, x + 0.08, 0.36, 1.74, brz(3.8), top=brz(4.6))
    r = np.random.RandomState(seed + 3)
    for row, z in enumerate((0.16, 0.68, 1.20)):
        x = 0.28
        while x < w - 0.24:
            rr = (0.19, 0.16, 0.13)[row] + 0.02 * r.randint(0, 2); mat = ('bronze', 'iron', 'verdigris', 'gold')[r.randint(0, 4)]
            m.push(at=(x, 0.16, z + rr + 0.05), rx=90); m.part(); m.prism(cog(rr, 8, 0.05, r.rand()), 0, 0.07, M(mat, 3.0, None), top=M(mat, 4.3, None)); m.part(); m.prism(ring(rr * 0.35, 8), 0.07, 0.08, dark(1.4), top=dark(1.4)); m.pop()
            x += rr * 2 + 0.17
    return m


def oil_drum(seed=0, tap=True):
    m = Model(); m.part(); m.turned(0, 0.36, [(0.34, 0), (0.37, 0.08), (0.37, 0.86), (0.34, 0.94)], M('verdigris', 3.3, m_mottle(6, 0.5)), n=14, cap=M('verdigris', 4.4, None))
    for z in (0.14, 0.46, 0.78): m.part(); m.turned(0, 0.36, [(0.37, z), (0.40, z + 0.03), (0.37, z + 0.07)], brz(4.2), n=14)
    if tap: m.part(); m.beam((0, 0.02, 0.30), (0, -0.14, 0.30), 0.07, gold(4.4)); m.part(); m.box(-0.07, -0.13, 0.33, 0.07, -0.09, 0.38, red(4.0))
    return m


def hooks(w=2.4, kids=3):
    """A rail along a wall with a hook for everybody's key: some have one on, for the night."""
    m = Model(); m.part(); m.box(0, 0, 1.30, w, 0.10, 1.42, M('wood', 3.6, m_planks(5, 'h'))); k = 0
    x = 0.3
    while x < w - 0.1:
        m.part(); m.beam((x, 0.0, 1.34), (x, -0.10, 1.30), 0.05, iron(4.4))
        if k < kids:
            for s in (-1, 1):
                m.push(at=(x + s * 0.12, -0.08, 1.06), rx=90); m.part(); m.prism(ring(0.12, 10), 0, 0.05, gold(3.2), top=gold(4.2)); m.part(); m.prism(ring(0.05, 8), 0.05, 0.06, dark(1.4), top=dark(1.4)); m.pop()
            m.part(); m.box(x - 0.04, -0.12, 0.90, x + 0.04, -0.07, 1.28, gold(3.8))
        x += 0.6; k += 1
    return m


def drawing_board(seed=0):
    """A tall board on a frame with the oldest drawing in the world pinned to it: a wheel, and something it has not been used for yet."""
    m = Model(); m.part(); m.beam((-0.5, 0.5, 0), (-0.4, 0.3, 1.5), 0.08, M('wood', 3.4)); m.part(); m.beam((0.5, 0.5, 0), (0.4, 0.3, 1.5), 0.08, M('wood', 3.4))
    def lines(u, v, P, sd):
        x, z = P[..., 0] * 16, P[..., 2] * 16; d = np.hypot(x, z - 16.5)
        on = (np.abs(d - 7) < 0.8) | (np.abs(d - 2.5) < 0.8) | ((np.abs(x) < 0.7) & (d < 9)) | ((np.abs(z - 16.5) < 0.7) & (d < 11)) | ((z < 8.5) & (z > 6.5) & (np.abs(x) < 9) & (np.mod(x, 3) < 1.6))
        return np.where(on, 2.4, 0.0), None
    m.part(); m.box(-0.72, 0.12, 0.34, 0.72, 0.20, 1.72, M('lapis', 2.2, lines), top=M('wood', 4.4))
    for (x, z) in ((-0.64, 1.64), (0.64, 1.64), (-0.64, 0.42), (0.64, 0.42)): rivets(m, [(x, z)], 0.10, gold(4.6), 0.05)
    return m


def round_door(shut=True):
    """Their front door, in a cliff: a great gear for a leaf, with a wheel in the middle of it."""
    m = wall_gear(0.86, 12, 0.0, z=0.96, spokes=6, thick=0.16)
    return m


# ---------------------------------------------------------------- one big thing for every room
def gear_train(frame=0, of=8):
    """The Front Hall's wall: seven gears and not one of them idle, each turning the next, from the size of a cart's wheel to the size of a plate. Eight pictures, two teeth on."""
    t = 2.0 * frame / of; m = Model()
    for k, (x, z, r, teeth, sp, mat, off) in enumerate(((-3.55, 1.05, 0.62, 8, 4, 'iron', 0.0), (-2.45, 1.62, 0.74, 10, 5, 'bronze', 0.5), (-0.72, 1.48, 1.16, 14, 7, 'bronze', 0.0), (1.02, 1.86, 0.60, 8, 4, 'verdigris', 0.5),
                                                        (2.14, 1.28, 0.78, 10, 5, 'iron', 0.0), (3.36, 1.74, 0.64, 8, 4, 'bronze', 0.5), (1.02, 0.66, 0.44, 6, 3, 'clay', 0.25))):
        wall_gear(r, teeth, (t if k % 2 == 0 else -t) + off, z=z, spokes=sp, m=m, x=x, mat=mat, y=-0.03 * (k % 3))
    return m


def furnace_face(frame=0):
    """The mouth of the great furnace, and it is a mouth: two dampers over it like eyes, iron teeth, and a lip where the metal runs out. Picture 0 is it cold."""
    on = frame > 0; m = Model(); f = (frame - 1) % 4
    m.part(); m.prism([(x, -0.02) for x in (-1.5, 1.5)] + [(1.5, 0.0), (-1.5, 0.0)], 0, 0.1, iron(2.6))
    m.push(at=(0, 0.0, 1.34), rx=90)
    m.part(); m.prism(ring(1.42, 28), 0, 0.16, iron(2.8), top=iron(3.6)); m.part(); m.prism(ring(1.24, 28), 0.16, 0.22, brz(3.2), top=brz(4.1)); m.pop()
    rivets(m, [(math.cos(TAU * k / 18) * 1.33, 1.34 + math.sin(TAU * k / 18) * 1.33) for k in range(18)], -0.19, gold(4.4), 0.055)
    for x in (-0.52, 0.52):          # the eyes: round dampers, open a slit when it is cold
        m.part(); m.face(ring(0.30, 14, x, 1.86), -0.25, iron(4.2)); m.part(); m.face(ring(0.22, 12, x, 1.86), -0.27, Mat(RAMPS['glow'], (2.6, 3.2, 2.8, 3.4)[f], None, glow=True) if on else dark(1.2))
        m.part(); m.box(x - 0.24, -0.30, 1.86 - 0.03 if on else 1.80, x + 0.24, -0.27, 1.86 + 0.03 if on else 1.92, iron(4.6))
        m.part(); m.beam((x - 0.34, -0.29, 2.22 + (0.10 if x > 0 else -0.06)), (x + 0.34, -0.29, 2.22 + (-0.06 if x > 0 else 0.10)), 0.09, iron(4.8))
    mouth = [(-0.86, 1.24), (-0.66, 0.62), (-0.24, 0.40), (0.24, 0.40), (0.66, 0.62), (0.86, 1.24)]
    m.part(); m.face([(x * 1.12, 0.84 + (z - 0.84) * 1.16) for x, z in mouth], -0.24, iron(4.4))
    m.part(); m.face(mouth, -0.26, Mat(RAMPS['glow'], (2.5, 3.0, 2.2, 2.8)[f], town.m_coals(), glow=True) if on else dark(1.0))
    for k in range(6):
        x = -0.62 + k * 0.25; m.part(); m.face([(x - 0.085, 1.25), (x, 1.02), (x + 0.085, 1.25)], -0.28, iron(5.0), two=True)
        if 0 < k < 5: x -= 0.12; m.part(); m.face([(x - 0.075, 0.46), (x + 0.075, 0.46), (x, 0.66)], -0.28, iron(4.8), two=True)
    m.part(); m.box(-0.26, -0.62, 0.20, 0.26, -0.18, 0.34, iron(3.4), top=Mat(RAMPS['glow'], (3.0, 3.6, 2.8, 3.3)[f], None, glow=True) if on else iron(2.2))
    if on: m.light(0, -0.9, 0.9, 4.6, (1.0, 0.60, 0.26), 0.8)
    return m


def bucket_wheel(frame=0, of=8):
    """A mill wheel as high as the room, with a bucket on every spoke, going round over a drop and bringing up nothing in particular, very reliably."""
    m = Model(); n = 8; cz = 1.42; a0 = TAU * frame / (of * n)
    m.push(at=(0, 0, cz), rx=90)
    for r, mat in ((1.26, brz(3.6)), (0.84, iron(3.2))):
        o, i = ring(r, 32), ring(r - 0.13, 32)
        for k in range(32): m.part(); m.prism([o[k], o[(k + 1) % 32], i[(k + 1) % 32], i[k]], 0, 0.12, mat, top=brz(4.3) if r > 1 else iron(4.2))
    for k in range(n):
        a = a0 + TAU * k / n; c, s = math.cos(a), math.sin(a); w = 0.05
        m.part(); m.prism([(c * 0.16 + s * w, s * 0.16 - c * w), (c * 1.24 + s * w, s * 1.24 - c * w), (c * 1.24 - s * w, s * 1.24 + c * w), (c * 0.16 - s * w, s * 0.16 + c * w)], 0.10, 0.16, M('wood', 3.4), top=M('wood', 4.4, m_planks(3, 'h')))
    m.part(); m.prism(ring(0.24, 14), 0.14, 0.24, gold(3.6), top=gold(4.6)); m.pop()
    for k in range(n):
        a = a0 + TAU * k / n; x, z = math.cos(a) * 1.30, cz + math.sin(a) * 1.30
        m.part(); m.box(x - 0.17, -0.40, z - 0.20, x + 0.17, -0.12, z + 0.06, copper(3.8), top=dark(1.4)); m.part(); m.box(x - 0.19, -0.42, z + 0.02, x + 0.19, -0.10, z + 0.09, brz(4.8), top=dark(1.6))
    return m


def crest(k=0):
    """The guard's arms on the wall: a shield as big as a table, two wrench-halberds crossed behind it, and a boss polished every night for as long as there was somebody to polish it."""
    m = Model(); blue = M('lapis', 3.7, m_mottle(8, 0.25), gloss=0.02)
    for sd in (-1, 1):
        a, b = (-1.02 * sd, 0.42), (1.02 * sd, 2.36); m.part(); m.beam((a[0], -0.05, a[1]), (b[0], -0.05, b[1]), 0.085, M('wood', 3.9))
        x, z = b; m.part(); m.face([(x - 0.24, z - 0.02), (x - 0.10, z - 0.16), (x + 0.10, z - 0.16), (x + 0.24, z - 0.02), (x + 0.24, z + 0.24), (x + 0.10, z + 0.14), (x - 0.10, z + 0.14), (x - 0.24, z + 0.24)], -0.10, iron(4.6), two=True)
    m.push(at=(0, -0.08, 1.38), rx=90)
    m.part(); m.prism(ring(0.94, 26), 0, 0.10, gold(3.4), top=gold(4.4)); m.part(); m.prism(ring(0.80, 26), 0.10, 0.14, blue, top=blue)
    for q in range(4):
        a = TAU * q / 4 + (TAU / 8 if k else 0); c, s = math.cos(a), math.sin(a); w = 0.09
        m.part(); m.prism([(c * 0.2 + s * w, s * 0.2 - c * w), (c * 0.80 + s * w * 1.9, s * 0.80 - c * w * 1.9), (c * 0.80 - s * w * 1.9, s * 0.80 + c * w * 1.9), (c * 0.2 - s * w, s * 0.2 + c * w)], 0.14, 0.16, enamel(4.4), top=enamel(4.8))
    m.part(); m.prism(cog(0.30, 10, 0.07), 0.16, 0.24, gold(3.6), top=gold(4.7)); m.part(); m.prism(ring(0.13, 10), 0.24, 0.30, gold(4.0), top=gold(5.3)); m.pop()
    rivets(m, [(math.cos(TAU * q / 12) * 0.87, 1.38 + math.sin(TAU * q / 12) * 0.87) for q in range(12)], -0.20, gold(5.0), 0.05)
    return m


def pigeonholes(k=0):
    """A wall of small drawers, one for every kind of thing that can be written down: brass pulls, and a slip sticking out of any that is full."""
    m = Model(); w, h = 3.2, 1.62; z0 = 0.52; rng = np.random.default_rng(20 + k); nx, nz = 9, 5
    m.part(); m.box(-w / 2 - 0.08, -0.16, z0 - 0.08, w / 2 + 0.08, 0, z0 + h + 0.08, M('wood', 3.0, m_planks(4, 'h')), top=M('wood', 4.6))
    for i in range(nx):
        for j in range(nz):
            x0, zz = -w / 2 + w * i / nx, z0 + h * j / nz; out = 0.10 if rng.random() < 0.10 else 0.0; c = M('wood', 4.0 + rng.uniform(-0.3, 0.5))
            m.part(); m.box(x0 + 0.03, -0.20 - out, zz + 0.03, x0 + w / nx - 0.03, -0.16, zz + h / nz - 0.03, c, top=M('wood', 5.0))
            m.part(); m.box(x0 + w / nx / 2 - 0.045, -0.24 - out, zz + 0.12, x0 + w / nx / 2 + 0.045, -0.20 - out, zz + 0.18, gold(4.6))
            if rng.random() < 0.28: m.part(); m.box(x0 + 0.09, -0.235 - out, zz + 0.20, x0 + w / nx - 0.09, -0.205 - out, zz + 0.34, enamel(4.8))
    return m


def blueprint():
    """A drawing as wide as a cart, blue, in white line: a clock, for three to build."""
    m = Model(); w, h = 4.3, 1.78; z0 = 0.50; ink = M('bone', 5.0)
    m.part(); m.box(-w / 2 - 0.12, -0.05, z0 + h - 0.02, w / 2 + 0.12, 0.0, z0 + h + 0.09, M('wood', 4.2, m_planks(3, 'h'))); m.part(); m.box(-w / 2 - 0.12, -0.05, z0 - 0.09, w / 2 + 0.12, 0.0, z0 + 0.02, M('wood', 3.6, m_planks(3, 'h')))
    m.part(); m.face([(-w / 2, z0), (w / 2, z0), (w / 2, z0 + h), (-w / 2, z0 + h)], -0.06, M('lapis', 3.2, m_mottle(9, 0.25)))
    def line(pts, t=0.034, mat=ink):
        for a, b in zip(pts[:-1], pts[1:]): m.part(); m.beam((a[0], -0.075, a[1]), (b[0], -0.075, b[1]), t, mat)
    def rect(x0, z, x1, zz): line([(x0, z), (x1, z), (x1, zz), (x0, zz), (x0, z)])
    line([(-w / 2 + 0.1, z0 + 0.10), (w / 2 - 0.1, z0 + 0.10), (w / 2 - 0.1, z0 + h - 0.10), (-w / 2 + 0.1, z0 + h - 0.10), (-w / 2 + 0.1, z0 + 0.10)], 0.022, M('lapis', 4.8))
    rect(-0.42, z0 + 0.18, 0.42, z0 + 1.10); rect(-0.56, z0 + 0.18, 0.56, z0 + 0.32)                # the post, its foot
    c = [(math.cos(TAU * k / 18) * 0.31, z0 + 0.92 + math.sin(TAU * k / 18) * 0.31) for k in range(19)]; line(c); line([(0, z0 + 0.92), (0.0, z0 + 1.14)]); line([(0, z0 + 0.92), (0.15, z0 + 0.84)])
    line([(-0.62, z0 + 1.24), (0, z0 + 1.62), (0.62, z0 + 1.24), (-0.62, z0 + 1.24)]); rect(-0.13, z0 + 0.32, 0.13, z0 + 0.56)
    for sx, cx in ((-1, -1.36), (1, 1.36)):                                                          # its parts, drawn bigger on either side
        r = 0.36; line([(cx + math.cos(a) * rr, z0 + 1.06 + math.sin(a) * rr) for a, rr in ((TAU * k / 24, r + (0.07 if k % 4 < 2 else 0)) for k in range(25))]); line([(cx - 0.1, z0 + 1.06), (cx + 0.1, z0 + 1.06)]); line([(cx, z0 + 0.96), (cx, z0 + 1.16)])
        line([(cx - 0.45, z0 + 0.48), (cx + 0.45, z0 + 0.48)], 0.026); line([(cx - 0.45, z0 + 0.36), (cx + 0.2, z0 + 0.36)], 0.026); line([(cx - 0.45, z0 + 0.24), (cx + 0.36, z0 + 0.24)], 0.026)
        line([(sx * 0.66, z0 + 0.9), (cx - sx * 0.46, z0 + 1.06)], 0.022, M('lapis', 5.0))
    for k, c_ in enumerate((M('fig', 4.6), M('red', 4.0), M('stone', 5.0))): m.part(); m.face(ring(0.085, 8, w / 2 - 0.62 + k * 0.20, z0 + 0.24), -0.08, c_)          # (signed three times)
    return m


def pulley(frame=0, of=8):
    """A great wheel under the roof with a chain over it, and the chain goes down the Shaft, and down, and down."""
    m = Model(); z = 1.86; t = frame / of
    wall_gear(0.72, 12, t * 2, z=z, spokes=4, m=m, x=0, mat='iron')
    for x, sg in ((-0.74, 1), (0.74, -1)):
        for q in range(12):
            zz = z + 0.1 - q * 0.22 + sg * t * 0.44 % 0.22; flat = (q + frame // 4) % 2 == 0; w = 0.085 if flat else 0.04
            m.part(); m.box(x - w, -0.22, zz - 0.09, x + w, -0.18, zz + 0.09, iron(4.4 if flat else 3.4))
    return m


# ---------------------------------------------------------------- what of theirs stands out of the meadow overhead
def _joint(m, x, y, z, r, t=4.6): m.part(); m.cyl(x, y, z, z + 0.11, r, brz(t), n=12)


def stack(k=0):
    """A chimney that came up through a meadow by feel: it went round whatever it met. On top a tin hat, for the rain. k: 0 the tall one, 1 the short one that leans."""
    m = Model(); p = brz(3.7)
    m.part(); m.blob(0, 0.05, 0.03, 0.55, 0.30, 0.10, M('green', 3.2, town.m_clumps(4)), n=12, rings=4)
    if k == 0:
        m.part(); m.limb([(0, 0.15, 0), (0, 0.15, 0.82), (0.07, 0.15, 0.98), (0.26, 0.15, 1.12), (0.33, 0.15, 1.28), (0.33, 0.15, 1.86), (0.26, 0.15, 2.02), (0.06, 0.15, 2.14), (0.0, 0.15, 2.3), (0.0, 0.15, 2.86)], 0.215, p, n=12)
        for (x, z) in ((0, 0.10), (0, 0.72), (0.33, 1.30), (0.33, 1.74), (0, 2.30), (0, 2.74)): _joint(m, x, 0.15, z, 0.285)
        top, tx, r = 2.86, 0.0, 0.50
        m.push(at=(0.33, -0.07, 1.55), rx=90); m.part(); m.prism(cog(0.20, 7, 0.07, 0.25), 0, 0.05, red(3.1), top=red(4.1)); m.part(); m.prism(ring(0.07, 8), 0.05, 0.08, gold(), top=gold(4.6)); m.pop()
    else:
        m.part(); m.limb([(0, 0.15, 0), (-0.05, 0.15, 0.5), (-0.16, 0.15, 0.9), (-0.34, 0.15, 1.22), (-0.42, 0.15, 1.58)], 0.17, p, n=12)
        for (x, z) in ((0, 0.08), (-0.17, 0.86), (-0.42, 1.46)): _joint(m, x, 0.15, z, 0.235)
        top, tx, r = 1.58, -0.42, 0.40
    m.part(); m.cyl(tx, 0.15, top, top + 0.03, r * 0.50, dark(0.8), n=12)
    for a in (0.5, 2.6, 4.7): m.part(); m.limb([(tx + math.cos(a) * r * 0.42, 0.15 + math.sin(a) * r * 0.30, top), (tx + math.cos(a) * r * 0.62, 0.15 + math.sin(a) * r * 0.42, top + 0.26)], 0.035, iron(3.8), n=5)
    m.part(); m.turned(tx, 0.15, [(r, top + 0.22), (r * 0.94, top + 0.29), (r * 0.30, top + 0.46), (0.05, top + 0.56), (0.0, top + 0.60)], brz(4.3), n=16, squash=0.55)
    return m


def periscope(frame=0):
    """A pipe with a window in the end of it, and somebody at the other end. 0 it looks at you; 1 it blinks; 2, 3 it looks to one side, to the other."""
    m = Model(); p = brz(3.9)
    m.part(); m.blob(0, 0.05, 0.03, 0.48, 0.28, 0.09, M('green', 3.2, town.m_clumps(4)), n=12, rings=4)
    m.part(); m.limb([(0, 0.25, 0), (0, 0.25, 1.05), (0, 0.18, 1.30), (0, 0.02, 1.42)], [0.17, 0.17, 0.20, 0.27], p, n=12)
    for z in (0.08, 0.62): _joint(m, 0, 0.25, z, 0.235)
    z = 1.42
    m.part(); m.face([(a, b) for (a, b) in ring(0.36, 18, 0, z)], -0.10, brz(4.8))
    m.part(); m.face(ring(0.29, 18, 0, z), -0.12, dark(1.0))
    if frame == 1:
        m.part(); m.face(ring(0.26, 16, 0, z), -0.14, brz(4.0)); m.part(); m.box(-0.24, -0.17, z - 0.05, 0.24, -0.15, z + 0.01, dark(1.4))
    else:
        dx = {0: 0.0, 2: -0.09, 3: 0.09}[frame]
        m.part(); m.face(ring(0.25, 16, 0, z), -0.14, M('linen', 5.4, None)); m.part(); m.face(ring(0.13, 12, dx, z), -0.16, M('ochre', 4.4, None)); m.part(); m.face(ring(0.07, 10, dx, z), -0.18, dark(0.4))
        m.part(); m.face(ring(0.03, 6, dx - 0.05, z + 0.07), -0.20, M('linen', 6.4, None))
    return m


# ---------------------------------------------------------------- the flues: chimneys that come up out of a drop, a grating on each, and steam under it
def flue(w=2.0, d=1.5, deep=2.5, seed=0):
    """The top of a chimney, w by d, and its front as far down as deep: brick in courses with an iron band round it now and then, each course darker than the one over it, till there is no light on it at all."""
    m = Model(); c = 0.3125; n = int(round(deep / c)); x = w / 2.0 - 0.06
    for k in range(n):                                                          # (k: courses from the top)
        z = deep - 0.19 - k * c; lo = max(0.0, z - c); t = 3.9 * (1 - k / max(1.0, n + 0.5)) ** 1.25 - 0.2
        if z <= 0: break
        band = k % 4 == 3
        m.part(); m.box(-x - (0.03 if band else 0), 0.04 - (0.03 if band else 0), lo, x + (0.03 if band else 0), d - 0.04, z, M('iron', t + 0.5, None) if band else M('brick', t, m_brick(7, 5)), top=M('brick', t, None))
    m.part(); m.box(-w / 2.0, 0.0, deep - 0.19, w / 2.0, d, deep, brz(3.3), top=brz(4.2))                         # (the coping, and a lit edge to it)
    m.part(); m.box(-w / 2.0 + 0.10, 0.10, deep, w / 2.0 - 0.10, d - 0.10, deep + 0.005, M('brick', 2.6, None), top=M('brick', 3.0, m_mottle(6, 0.5)))
    for sx in (-1, 1):
        for y in (0.06, d - 0.06): m.part(); m.blob(sx * (w / 2.0 - 0.06), y, deep + 0.01, 0.045, 0.045, 0.03, gold(4.8), n=6, rings=3)
    return m


def vent(frame=0):
    """A grating in a bronze frame. Picture 0: cold. 1: something is going on down there. 2: it is on its way. 3: here it is."""
    m = Model(); hot = (0.0, 1.1, 2.5, 4.6)[frame]
    m.part(); m.box(-0.75, 0.0, 0, 0.75, 1.10, 0.06, brz(3.0), top=brz(4.2 if frame < 3 else 5.2))
    under = Mat(RAMPS['glow'], hot, town.m_coals() if frame < 3 else None, glow=True) if frame else dark(0.7)
    m.part(); m.box(-0.62, 0.13, 0.06, 0.62, 0.97, 0.065, under, top=under)
    for k in range(6):
        x = -0.52 + k * 0.208; m.part(); m.box(x - 0.04, 0.13, 0.065, x + 0.04, 0.97, 0.11, iron(2.8), top=iron(4.0 + 0.3 * frame))
    m.part(); m.box(-0.62, 0.51, 0.11, 0.62, 0.59, 0.14, iron(3.0), top=iron(4.6))
    for sx in (-1, 1):
        for y in (0.065, 1.035): m.part(); m.blob(sx * 0.685, y, 0.06, 0.04, 0.04, 0.03, gold(4.8), n=6, rings=3)
    return m


def organ(seed=0):
    """Where the flues come up through the wall: nine of them in a row, the tall ones in the middle, each with a mouth cut in it. The foundry says they are chimneys."""
    m = Model(); tall = (1.45, 1.75, 2.05, 2.35, 2.72, 2.35, 2.05, 1.75, 1.45)
    m.part(); m.box(-2.28, -0.02, 0, 2.28, 0.34, 0.34, iron(2.8), top=iron(4.0))
    for k, h in enumerate(tall):
        x = (k - 4) * 0.47; r = 0.185; p = brz(3.9, gloss=0.03) if k % 2 == 0 else copper(4.0, gloss=0.03)
        m.part(); m.turned(x, 0.14, [(r * 0.62, 0.34), (r, 0.58), (r, h)], p, n=12, cap=dark(0.9))
        m.part(); m.turned(x, 0.14, [(r, h - 0.10), (r + 0.035, h - 0.08), (r + 0.035, h), (r, h + 0.01)], gold(4.2), n=12, cap=dark(0.9))
        m.part(); m.box(x - 0.11, -0.075, 0.66, x + 0.11, -0.02, 0.80, dark(0.6)); m.part(); m.box(x - 0.125, -0.095, 0.80, x + 0.125, -0.02, 0.86, gold(5.0))
    m.part(); m.box(-2.20, -0.10, 1.10, 2.20, -0.03, 1.24, red(3.3), top=red(4.4))
    rivets(m, [((k - 4) * 0.47 + 0.235, 1.17) for k in range(8)], -0.11, gold(5.0), 0.04)
    return m


def notice(seed=0):
    """An enamel plate on a wall, in a bronze frame: three lines on it, square and even."""
    m = Model()
    m.part(); m.box(-0.62, -0.05, 0.98, 0.62, 0.02, 1.92, brz(3.4), top=brz(4.8))
    m.part(); m.box(-0.54, -0.07, 1.06, 0.54, -0.05, 1.84, enamel(4.9), top=enamel(5.2))
    for (z, a, b) in ((1.66, -0.40, 0.22), (1.44, -0.40, 0.38), (1.22, -0.40, 0.06)): m.part(); m.box(a, -0.08, z, b, -0.07, z + 0.07, M('lapis', 2.4, None))
    for sx in (-1, 1):
        for z in (1.02, 1.88): m.part(); m.blob(sx * 0.58, -0.06, z, 0.04, 0.03, 0.04, gold(4.8), n=6, rings=3)
    return m


def brushes(seed=0):
    """A long brush, a longer one, and the longest one, against a wall."""
    m = Model(); pole = M('wood', 4.2, None); hair = M('dark', 3.6, m_mottle(4, 0.9))
    def brush(x0, x1, top, r):
        m.part(); m.beam((x0, -0.10, 0.02), (x1, 0.02, top), 0.065, pole)
        m.part(); m.blob(x1, 0.0, top + r * 0.55, r, 0.12, r * 0.85, hair, seed=int(top * 10), bump=0.35, n=12, rings=8)
        m.part(); m.cyl(x1, 0.0, top - 0.06, top + 0.05, 0.075, brz(4.4), n=8)
    brush(-0.55, -0.42, 1.25, 0.20); brush(-0.12, 0.04, 1.72, 0.24); brush(0.34, 0.56, 2.28, 0.28)
    for (k, z) in enumerate((1.02, 1.10, 1.18)): a = (z - 0.02) / 2.26; m.part(); m.box(0.34 + 0.22 * a - 0.07, -0.13 + 0.12 * a, z, 0.34 + 0.22 * a + 0.07, -0.02 + 0.12 * a, z + 0.045, M('cream', 4.4, None))
    return m


def jet(cv, ax, ay, frame, of=7):
    """Steam out of a grating, seven pictures: a spurt, a column with a head on it, and then only the head, going to pieces."""
    now = 0.035 + 0.062 * frame; rng = np.random.default_rng(11); H, W = cv.a.shape[:2]; Y, X = np.mgrid[0:H, 0:W]
    tones = np.array([(92, 104, 140), (140, 156, 188), (190, 204, 224), (228, 238, 248), (252, 255, 255)], np.uint8)
    thin = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[Y & 3, X & 3] / 16.0
    puffs = []
    for k in range(26):
        born = 0.009 * k; t = now - born; side = rng.uniform(-1, 1); fast = rng.uniform(0.82, 1.1); fat = rng.uniform(0.8, 1.25)
        if t <= 0: continue
        up = 54.0 * fast * (1 - math.exp(-6.2 * t)) * (1 - 0.012 * k); r = (2.6 + 15.0 * t) * fat; r = min(r, 7.6 * fat)
        life = max(0.0, min(1.0, (0.30 + 0.006 * k - t) / 0.14)) if t > 0.12 else 1.0
        if life <= 0: continue
        puffs.append((up, ax + side * (7.0 + 9.0 * min(1.0, up / 50.0)), ay - 8 - up, r * (0.55 + 0.45 * life), life))
    for (up, x, y, r, life) in sorted(puffs):
        dx, dy = (X + 0.5 - x) / r, (Y + 0.5 - y) / r; q = dx * dx + dy * dy; on = (q <= 1.0) & (thin < 0.25 + life)
        lit = 2.1 - 1.5 * dx * 0.55 - 1.5 * dy * 0.85 - 0.9 * q + 0.35 * (thin - 0.5)
        cv.a[on, :3] = tones[np.clip(np.round(lit), 0, 4).astype(int)][on]; cv.a[on, 3] = 255
