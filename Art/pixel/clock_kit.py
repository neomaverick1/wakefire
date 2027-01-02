"""clock_kit.py: the clock on the Lower Town's square, which three peoples built together once.
The hooded people told it the hour (a door in its foot no higher than a knee, twelve small bells behind it), the wind-up people made it go (a key in its side, a pendulum
as long as a man), the stone people struck it (a slab with two hollows to stand on, a chain under the paving, a hammer, a bell, and a perch on the top of it all).
Every piece has the clock's own foot for its origin, so that one may be laid over another; which picture of a piece is up is decided in the game (World/TownClock.cs)."""
import math
import numpy as np
from forge import Model, Mat, M, RAMPS, m_mottle, m_brick, m_glazed
import town
import tock_kit as tk

TAU = 2 * math.pi
PIVOT, LONG = 3.38, 2.34                 # where the pendulum hangs from, and how long it is
FACE, FR = 4.72, 0.86                    # the middle of the dial, and how wide it is from there
SWING = 0.215                            # as far as it goes either way, in radians
AT = 9                                   # the hour it stopped at


def pale(t=4.2): return M('limewash', t, m_mottle(7, 0.35))
def step(t=3.9): return M('stone', t, m_mottle(6, 0.4))
def blue(t=3.2): return M('lapis', t, m_glazed(7, 4, 0.5))
def gold(t=4.0): return M('gold', t, None, gloss=0.03)
def dark(t=0.9): return M('dark', t, None)
def brz(t=4.0): return M('bronze', t, m_mottle(6, 0.35))
def rect(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def ring(r, n=24, cx=0.0, cz=0.0, a0=0.0): return [(cx + math.cos(a0 + TAU * k / n) * r, cz + math.sin(a0 + TAU * k / n) * r) for k in range(n)]


def tower(lit=False):
    """All of it that does not move. lit: as it is when it goes (and as it always is in the dream): the dial with a light behind it."""
    m = Model()
    # the foot, two steps of it
    m.part(); m.box(-1.52, -0.22, 0, 1.52, 1.02, 0.16, step(3.7), top=step(4.4))
    m.part(); m.box(-1.40, -0.08, 0.16, 1.40, 0.96, 0.32, step(4.0), top=step(4.7))
    # the base: glazed blue, a gold band over it; to the left the small door's frame, to the right a plate of bronze with a hole for a key
    m.part(); m.box(-1.28, 0.06, 0.32, 1.28, 0.92, 1.42, blue(), top=blue(4.0))
    m.part(); m.box(-1.34, 0.0, 1.40, 1.34, 0.94, 1.54, gold(3.7), top=gold(4.7))
    m.part(); m.face([(-1.20, 0.34), (-0.74, 0.34), (-0.74, 0.92), (-0.80, 1.04), (-0.97, 1.10), (-1.14, 1.04), (-1.20, 0.92)], 0.04, gold(3.9))
    m.part(); m.face([(-1.14, 0.36), (-0.80, 0.36), (-0.80, 0.90), (-0.86, 0.99), (-0.97, 1.03), (-1.08, 0.99), (-1.14, 0.90)], 0.02, dark(0.5))
    m.part(); m.face(rect(0.72, 0.42, 1.22, 1.20), 0.04, brz(3.3)); m.part(); m.face(ring(0.10, 12, 0.97, 0.80), 0.02, dark(0.4))
    for (x, z) in ((0.78, 0.48), (1.16, 0.48), (0.78, 1.14), (1.16, 1.14)): m.part(); m.face(ring(0.035, 6, x, z), 0.02, gold(4.8))
    # the shaft: lime-washed, blue corners, and up the middle the slot the pendulum hangs in
    m.part(); m.box(-1.06, 0.14, 1.54, 1.06, 0.88, 3.66, pale(), top=pale(5.0))
    for s in (-1, 1):
        x0, x1 = sorted((s * 1.14, s * 0.84)); m.part(); m.box(x0, 0.08, 1.54, x1, 0.20, 3.66, blue(3.3), top=blue(4.2))
        m.part(); m.box(x0 - 0.02, 0.05, 2.52, x1 + 0.02, 0.20, 2.64, gold(3.8), top=gold(4.6))
    arch = lambda w, z0, z1: [(-w, z0), (w, z0), (w, z1 - w * 0.55)] + [(math.cos(TAU * k / 20) * w, z1 - w * 0.55 + math.sin(TAU * k / 20) * w * 0.55) for k in range(1, 10)] + [(-w, z1 - w * 0.55)]
    m.part(); m.face(arch(0.76, 0.36, 3.60), 0.05, gold(3.6)); m.part(); m.face(arch(0.68, 0.40, 3.52), 0.03, dark(0.35))
    # the head: glazed, gold above and below, the dial as wide as it will go, twelve studs round it
    m.part(); m.box(-1.24, 0.02, 3.66, 1.24, 0.94, 5.72, blue(3.0), top=blue(4.0))
    for z in (3.64, 5.64): m.part(); m.box(-1.32, -0.05, z, 1.32, 0.97, z + 0.15, gold(3.8), top=gold(4.8))
    m.part(); m.face(ring(FR + 0.13, 32, 0, FACE), -0.02, gold(4.2)); m.part(); m.face(ring(FR + 0.03, 32, 0, FACE), -0.04, gold(2.6))
    m.part(); m.face(ring(FR, 32, 0, FACE), -0.05, Mat(RAMPS['glow'], 2.9, None, glow=True) if lit else M('linen', 2.1, m_mottle(6, 0.4)))
    if lit: m.part(); m.face(ring(FR * 0.72, 28, 0, FACE), -0.055, Mat(RAMPS['glow'], 3.8, None, glow=True))
    for k in range(12):
        a = math.pi / 2 - TAU * k / 12; r0, r1, w = (FR * 0.66, FR * 0.92, 0.055) if k % 3 == 0 else (FR * 0.78, FR * 0.92, 0.035); c, s = math.cos(a), math.sin(a)
        m.part(); m.face([(c * r0 + s * w, FACE + s * r0 - c * w), (c * r1 + s * w, FACE + s * r1 - c * w), (c * r1 - s * w, FACE + s * r1 + c * w), (c * r0 - s * w, FACE + s * r0 + c * w)], -0.07, dark(0.6) if lit else M('gold', 3.2, None))
    # over it the bell's house: four posts, and on them one slab of granite with the marks of claws along its edge
    for x in (-0.98, 0.98):
        for y in (0.16, 0.78): m.part(); m.box(x - 0.11, y - 0.09, 5.79, x + 0.11, y + 0.09, 6.72, pale(4.0), top=pale(5.0))
    m.part(); m.box(-1.22, -0.02, 6.72, 1.22, 0.96, 6.98, step(3.2), top=step(4.3))
    for x in (-0.52, -0.36, -0.20, 0.20, 0.36, 0.52): m.part(); m.box(x - 0.035, -0.03, 6.86, x + 0.035, 0.18, 6.99, dark(1.4), top=dark(1.2))
    m.part(); m.turned(0.12, 0.45, [(0.50, 5.92), (0.47, 6.00), (0.34, 6.20), (0.30, 6.42), (0.20, 6.58), (0.07, 6.64), (0.07, 6.74)], brz(4.2), n=16, squash=0.7)
    m.part(); m.cyl(0.12, 0.45, 5.90, 5.95, 0.50, gold(4.4), n=16)
    # the chain that works the hammer, down the left-hand corner and into the ground
    for k in range(22):
        z = 0.34 + k * 0.245
        m.part(); m.box(-1.47, 0.16, z, -1.38 if k % 2 else -1.41, 0.24, z + 0.17, M('iron', 3.9 if k % 2 else 3.1, None))
    m.part(); m.box(-1.56, 0.10, 5.66, -0.86, 0.30, 5.80, M('iron', 3.2, None), top=M('iron', 4.2, None))
    if lit:
        m.light(0, -0.2, FACE, 3.4, (1.0, 0.80, 0.42), 0.62)
    return m


def hand(k=0, lit=False):
    """Its one hand, at the k-th of the twelve hours from the top, the way the sun goes."""
    m = Model(); a = math.pi / 2 - TAU * k / 12; c, s = math.cos(a), math.sin(a); r = FR * 0.84; w = 0.15; y = -0.10
    mat = dark(0.5) if lit else M('red', 3.6, None)
    m.part(); m.face([(-c * 0.16 + s * w * 0.5, FACE - s * 0.16 - c * w * 0.5), (c * r * 0.62 + s * w, FACE + s * r * 0.62 - c * w), (c * r, FACE + s * r), (c * r * 0.62 - s * w, FACE + s * r * 0.62 + c * w),
                      (-c * 0.16 - s * w * 0.5, FACE - s * 0.16 + c * w * 0.5)], y, mat)
    m.part(); m.face(ring(0.13, 12, 0, FACE), y - 0.02, gold(4.4))
    return m


def bob(i=6, n=13):
    """The pendulum, at the i-th of thirteen places from its far left to its far right."""
    m = Model(); a = (i - n // 2) / (n // 2) * SWING; x, z = math.sin(a) * LONG, PIVOT - math.cos(a) * LONG; y = 0.0
    m.part(); m.limb([(0, y, PIVOT), (x * 0.5, y, (PIVOT + z) / 2), (x, y, z)], 0.045, gold(3.6), n=6)
    m.part(); m.face(ring(0.33, 20, x, z), y - 0.06, gold(3.4)); m.part(); m.face(ring(0.27, 20, x, z), y - 0.08, brz(4.6)); m.part(); m.face(ring(0.13, 14, x, z), y - 0.10, gold(5.0))
    return m


def hammer(i=0):
    """What strikes: 0 resting against the bell, 1 drawn a little, 2 all the way back."""
    m = Model(); a = (0.15, 0.62, 1.12)[i]; px, pz = -0.80, 5.90; L = 0.62; x, z = px + math.sin(0.95 - a) * L, pz + math.cos(0.95 - a) * L; y = 0.10
    m.part(); m.limb([(px, y, pz), (x, y, z)], 0.05, M('cedar', 3.8, None), n=6)
    m.push(at=(x, y, z), ry=0); m.part(); m.box(-0.16, -0.10, -0.12, 0.16, 0.10, 0.12, M('iron', 3.6, None), top=M('iron', 4.8, None)); m.pop()
    m.part(); m.face(ring(0.08, 10, px, pz), y - 0.12, gold(4.4))
    return m


def small_door(opened=0):
    """The hooded people's door, no higher than a knee: shut, with the mark of their key on it; or open, and twelve small bells on twelve hooks."""
    m = Model(); arch = [(-1.14, 0.36), (-0.80, 0.36), (-0.80, 0.90), (-0.86, 0.99), (-0.97, 1.03), (-1.08, 0.99), (-1.14, 0.90)]
    if not opened:
        m.part(); m.face(arch, 0.0, M('fig', 2.9, None))
        m.part(); m.face(ring(0.07, 10, -0.97, 0.78), -0.02, gold(4.8)); m.part(); m.face([(-1.00, 0.52), (-0.94, 0.52), (-0.95, 0.76), (-0.99, 0.76)], -0.02, gold(4.8))
        return m
    m.part(); m.face(arch, 0.0, dark(0.3))
    for r in range(3):
        for c in range(4):
            x, z = -1.09 + c * 0.082, 0.88 - r * 0.19
            m.part(); m.face([(x - 0.03, z - 0.06), (x + 0.03, z - 0.06), (x + 0.018, z + 0.03), (x - 0.018, z + 0.03)], -0.02, gold(5.0 if (r * 4 + c) == AT - 1 else 3.9))
    m.part(); m.face([(-1.26, 0.34), (-1.15, 0.36), (-1.15, 0.92), (-1.26, 1.00)], -0.02, M('fig', 2.2, None))
    return m


def side_key(f=0):
    """The key in its side, an eighth of a turn a picture, as all of theirs are."""
    m = Model(); a = TAU * f / 8; x, z, y = 0.97, 0.80, -0.10
    m.push(at=(x, y, z), rx=90)
    m.part(); m.prism(tk.ring(0.085, 10), 0.0, 0.26, tk.gold(3.4), top=tk.gold(4.8)); m.pop()
    for s in (1, -1):
        c_, s_ = math.cos(a) * s, math.sin(a) * s; w = max(0.07, 0.20 * abs(math.cos(a)) + 0.06)
        m.part(); m.face([(x + c_ * 0.24 + math.cos(TAU * k / 12) * w, z + s_ * 0.24 + math.sin(TAU * k / 12) * 0.17) for k in range(12)], y - 0.28, tk.gold(4.1)); m.part(); m.face(ring(0.05, 8, x + c_ * 0.24, z + s_ * 0.24), y - 0.30, dark(0.8))
    return m


def hour_stone(k=0, lit=0):
    """One of the twelve round it, let into the paving: blue, a gold eye in it."""
    m = Model(); m.part(); m.cyl(0, 0.16, 0, 0.012, 0.25, M('lapis', 2.4, None), n=12, cap=M('lapis', 3.3 if not lit else 4.8, None))
    top = Mat(RAMPS['glow'], 3.0, None, glow=True) if lit else gold(4.0)
    m.part(); m.prism([(math.cos(TAU * j / 8) * 0.085, 0.16 + math.sin(TAU * j / 8) * 0.085) for j in range(8)], 0.012, 0.02, top, top=top)
    if lit: m.light(0, 0.2, 0.2, 1.5, (1.0, 0.78, 0.40), 0.5)
    return m


def slab(down=0):
    """The stone people's place: a slab with two hollows in it, worn by feet a good deal heavier than his."""
    m = Model(); h = 0.02 if down else 0.09
    m.part(); m.box(-0.62, 0.0, -0.02, 0.62, 0.66, h, step(2.9), top=step(3.9))
    for s in (-1, 1):
        m.part(); m.prism([(s * 0.25 - 0.15, 0.12), (s * 0.25 + 0.15, 0.12), (s * 0.25 + 0.17, 0.42), (s * 0.25 + 0.05, 0.56), (s * 0.25 - 0.05, 0.56), (s * 0.25 - 0.17, 0.42)], h, h + 0.005, dark(2.0), top=dark(1.6))
    return m
