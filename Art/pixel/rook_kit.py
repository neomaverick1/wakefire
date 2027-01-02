"""What the Rook have round them on the roofs: the spire, pinnacles, the storm bells, the herald's poles, a hut with its door bricked up, two hollows worn by somebody's
feet. Granite gone blue with rain, moss in the joints, and bronze gone green. They did not build any of it. They have only been sitting on it since it was new.
Models for forge: x east, y north, z up, in tiles. f is a picture's number for what moves."""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gates
from forge import Model, M, Mat, RAMPS, m_ashlar, m_mottle, m_brick, m_rubble, hash2

PX = 1 / 16.0


def m_old(marks, green=0.16, low=0.0, high=99.0):
    """A surface with the weather in it: moss in some of the joints and along the foot of things, and a run of wet here and there."""
    def f(u, v, P, seed):
        t, on = marks(u, v, P, seed)
        h = hash2(np.floor(u / 3.0), np.floor(v / 2.0), seed + 77)
        moss = (t < -0.5) & (h < green * 2.2) | (h < green * 0.10)
        wet = (hash2(np.floor(u / 5.0), 3, seed + 5) > 0.86) & (np.mod(u, 5) < 2)
        t = np.where(wet, t - 0.55, t)
        t = np.where(moss, -0.2 + 0.8 * hash2(u, v, seed + 9), t)
        return t, moss
    return f


def granite(tone=3.9, green=0.16): return M('stone', tone, m_old(m_ashlar(13, 7), green), ramp2='weed')
def plain(tone=4.2): return M('stone', tone - 0.3, m_mottle(7, 0.7))
def slab(tone=4.9): return M('stone', tone - 0.85, m_old(m_mottle(6, 0.7), 0.20), ramp2='weed')          # (wet: never as pale as a stone in the sun)
def old_bronze(tone=4.2): return M('bronze', tone, m_mottle(5, 0.5), gloss=0.03)
def green_bronze(tone=3.6): return M('verdigris', tone, m_mottle(5, 0.6), gloss=0.02)


def pointed(m, x, y, w, z0, z1, mat, n=6):
    """A tall opening with a pointed head, flat on the wall at y."""
    rise = w * 0.95; r = w; pts = [(x - w / 2, z0), (x + w / 2, z0), (x + w / 2, z1 - rise)]
    for k in range(1, n + 1):                                        # (two arcs that lean on each other)
        a = (math.pi / 3) * k / n; pts.append((x - w / 2 + r * math.cos(a), z1 - rise + r * math.sin(a) * rise / (r * math.sin(math.pi / 3))))
    for k in range(n - 1, -1, -1):
        a = (math.pi / 3) * k / n; pts.append((x + w / 2 - r * math.cos(a), z1 - rise + r * math.sin(a) * rise / (r * math.sin(math.pi / 3))))
    m.part(); m.face(pts, y, mat)


def needle(m, x, y, z, w, h, mat, tip=True):
    """Four sides going up to a point, with a knob of old bronze on it."""
    m.part(); m.turned(x, y, [(w * 0.72, z), (w * 0.60, z + h * 0.12), (w * 0.34, z + h * 0.52), (w * 0.10, z + h * 0.94), (0.0, z + h)], mat, n=4, smooth=False)
    if tip:
        m.part(); m.blob(x, y, z + h, 0.10, 0.10, 0.11, old_bronze(4.4), n=7, rings=5)


def pinnacle(h=2.6):
    """One of the small stone points that stand along the edge of the roofs: a place to put a tail round."""
    m = Model(); g = granite(3.9)
    m.part(); m.box(-0.36, 0, 0, 0.36, 0.62, h * 0.42, g, top=slab())
    m.part(); m.box(-0.44, -0.06, h * 0.42, 0.44, 0.68, h * 0.42 + 0.18, plain(4.5), top=slab(5.1))
    needle(m, 0, 0.30, h * 0.42 + 0.18, 0.44, h * 0.58 - 0.18, granite(4.2, 0.22))
    for k in (-1, 1):
        for j in range(2):
            m.part(); m.blob(k * (0.26 - 0.10 * j), 0.18, h * 0.58 + h * 0.17 * j, 0.07, 0.07, 0.09, plain(4.8), n=6, rings=4)
    return m


def spire():
    """The old one's: four storeys of it, each narrower than the one under it, older than the wall it stands on."""
    m = Model(); g = granite(3.7); dark = M('dark', 1.2); dim = Mat(RAMPS['glow'], 0.9, glow=True)
    # the foot: a square tower with a step to it, buttresses at the corners, and a tall door nobody has shut
    m.part(); m.box(-2.3, 0, 0, 2.3, 2.0, 0.34, plain(3.6), top=slab(4.6))
    m.part(); m.box(-1.9, 0.22, 0.34, 1.9, 1.9, 3.3, g, top=slab(4.7))
    for k in (-1, 1):
        for (x, w, h) in ((1.86, 0.52, 2.9), (0.98, 0.34, 2.5)):
            m.part(); m.box(k * x - w / 2, 0.0, 0.34, k * x + w / 2, 0.3, h, granite(4.1), top=slab(5.0))
            m.part(); m.box(k * x - w / 2 + 0.05, 0.02, h, k * x + w / 2 - 0.05, 0.3, h + 0.16, plain(4.6), top=slab(5.2))
    pointed(m, 0, 0.20, 1.16, 0.34, 2.36, plain(4.9)); pointed(m, 0, 0.18, 0.92, 0.34, 2.22, dark); pointed(m, 0, 0.16, 0.50, 0.34, 1.50, dim)
    m.part(); m.box(-2.05, 0.12, 3.3, 2.05, 1.95, 3.52, plain(4.6), top=slab(5.1))
    for k in (-1, 1): needle(m, k * 1.82, 0.5, 3.52, 0.34, 1.35, granite(4.2, 0.24))
    # the second: two openings with a bell in the dark of each
    m.part(); m.box(-1.34, 0.5, 3.52, 1.34, 1.8, 5.5, g, top=slab(4.7))
    for k in (-1, 1):
        pointed(m, k * 0.62, 0.48, 0.80, 3.8, 5.2, plain(4.9)); pointed(m, k * 0.62, 0.46, 0.62, 3.8, 5.08, dark)
        m.part(); m.turned(k * 0.62, 0.42, [(0.0, 4.78), (0.11, 4.76), (0.15, 4.5), (0.21, 4.36), (0.0, 4.36)], green_bronze(4.0), n=8)
    m.part(); m.box(-1.46, 0.42, 5.5, 1.46, 1.84, 5.7, plain(4.6), top=slab(5.1))
    for k in (-1, 1): needle(m, k * 1.26, 0.72, 5.7, 0.26, 1.0, granite(4.3, 0.24))
    # the third, and the point itself, with its lead of green bronze and the sign on top: a ring with a wing to it
    m.part(); m.box(-0.84, 0.76, 5.7, 0.84, 1.62, 6.7, granite(4.0), top=slab(4.9)); pointed(m, 0, 0.74, 0.5, 5.9, 6.6, dark)
    needle(m, 0, 1.15, 6.7, 1.0, 3.5, green_bronze(3.4), tip=False)
    for j in range(4):
        for k in (-1, 1):
            m.part(); m.blob(k * (0.60 - 0.135 * j), 0.92, 7.05 + 0.72 * j, 0.09, 0.09, 0.11, green_bronze(4.4), n=6, rings=4)
    m.part(); m.beam((0, 1.15, 10.1), (0, 1.15, 10.9), 0.07, old_bronze(4.2))
    m.part(); m.blob(0, 1.1, 10.55, 0.17, 0.10, 0.17, old_bronze(4.8), n=9, rings=6)
    m.part(); m.tri([(0.08, 1.1, 10.62), (0.72, 1.1, 10.86), (0.10, 1.1, 10.42)], old_bronze(4.6), two=True)
    return m


def storm_bell(f=0):
    """A bell as big as a boy, hung between two stones, with a plate under it that hands have worn: 0 at rest, 1 and 2 swung."""
    m = Model(); g = granite(4.0); sw = (0, -1, 1)[f % 3] * 0.20
    for k in (-1, 1):
        m.part(); m.box(k * 0.66 - 0.17, 0, 0, k * 0.66 + 0.17, 0.44, 1.72, g, top=slab(5.0))
        needle(m, k * 0.66, 0.22, 1.72, 0.22, 0.52, granite(4.3, 0.24), tip=False)
    m.part(); m.box(-0.92, 0.06, 1.44, 0.92, 0.38, 1.66, M('cedar', 4.0, m_mottle(5, 0.5)), top=M('cedar', 4.7))
    m.part(); m.box(-0.56, -0.08, 0, 0.56, 0.5, 0.12, plain(3.9), top=slab(4.8))
    c, s = math.cos(sw), math.sin(sw)
    prof = [(0.0, 1.38), (0.13, 1.36), (0.22, 1.20), (0.27, 0.86), (0.37, 0.58), (0.42, 0.50), (0.0, 0.50)]
    n = 12; br = old_bronze(4.4); gr = green_bronze(4.0)
    for i in range(len(prof) - 2):
        (r0, z0), (r1, z1) = prof[i], prof[i + 1]
        m.part()
        for a in range(n):
            a0, a1 = 2 * math.pi * a / n, 2 * math.pi * (a + 1) / n
            def q(r, z, an):
                x = r * math.cos(an); dz = z - 1.44
                return (x * c - dz * s, 0.20 + r * math.sin(an) * 0.9, 1.44 + x * s + dz * c)
            m.quad(q(r1, z1, a0), q(r1, z1, a1), q(r0, z0, a1), q(r0, z0, a0), gr if i == 2 else br)
    m.part(); m.blob(-0.94 * -s * 1.0 - 0.0 + s * 0.0 + (0.98 * s), 0.20, 0.50, 0.08, 0.08, 0.10, M('iron', 3.6, None, gloss=0.02), n=7, rings=5)
    return m


def pole(rod=True):
    """Where a herald comes down: a socket of stone on the edge of the roof, and in it (if it has one) a rod of bronze with a bent tip, as tall as two men."""
    m = Model(); g = granite(4.1)
    m.part(); m.box(-0.34, 0, 0, 0.34, 0.56, 0.34, g, top=slab(5.0)); m.part(); m.box(-0.22, 0.08, 0.34, 0.22, 0.46, 0.50, plain(4.7), top=M('dark', 1.3) if not rod else slab(5.1))
    if not rod: return m
    b = old_bronze(4.3)
    m.part(); m.beam((0, 0.26, 0.42), (0, 0.26, 2.9), 0.11, b)
    m.part(); m.box(-0.34, 0.20, 2.10, 0.34, 0.32, 2.20, green_bronze(4.2), top=green_bronze(4.8))              # (a bar for three-toed feet)
    for z in (0.62, 1.5): m.part(); m.turned(0, 0.26, [(0.0, z - 0.06), (0.12, z - 0.05), (0.12, z + 0.05), (0.0, z + 0.06)], green_bronze(4.4), n=8)
    m.part(); m.beam((0, 0.26, 2.9), (0.16, 0.26, 3.14), 0.08, b); m.part(); m.beam((0.16, 0.26, 3.14), (-0.02, 0.26, 3.22), 0.08, b); m.part(); m.beam((-0.02, 0.26, 3.22), (0.12, 0.26, 3.56), 0.07, b)
    return m


def hut():
    """A watchman's hut on the roof: low, square, older than anybody's watch. Its doorway is a hole with the dark in it; what stood in the hole is bricked()."""
    m = Model(); g = granite(3.7)
    m.part(); m.box(-2.9, 0, 0, 2.9, 1.9, 2.15, g, top=slab(4.5))
    m.part(); m.box(-3.05, -0.06, 2.15, 3.05, 1.95, 2.36, plain(4.5), top=slab(5.0))
    for x in (-2.72, 2.72):
        m.part(); m.box(x - 0.30, -0.16, 0, x + 0.30, 0, 1.9, granite(4.1), top=slab(5.0)); needle(m, x, 0.5, 2.36, 0.28, 0.9, granite(4.3, 0.24))
    gates.opening(m, 0, 0, 1.28, 1.66, 'boards', False, sill=0.1, seed=9, stone=plain(4.2), spill=False)
    for k in (-1, 1): m.part(); m.box(k * 0.78 - 0.14, -0.09, 0, k * 0.78 + 0.14, 0.04, 1.72, plain(4.6), top=slab(5.1))
    m.part(); m.box(-0.98, -0.11, 1.70, 0.98, 0.04, 1.94, plain(4.7), top=slab(5.2))
    for x in (-1.8, 1.8): pointed(m, x, -0.02, 0.42, 0.7, 1.6, M('dark', 1.3))
    return m


def bricked():
    """...bricks, set in a hurry, a long time ago."""
    m = Model()
    m.part(); m.box(-0.64, -0.05, 0, 0.64, 0.02, 1.68, M('brick', 3.7, m_rubble(6, 0.9, -1.4)), top=M('brick', 4.4))
    return m


def feet():
    """A slab with two hollows in it the shape of feet, three toes to each, as deep as a thumb: somebody stood here for some hundreds of years."""
    m = Model()
    m.part(); m.box(-0.62, 0, 0, 0.62, 1.0, 0.03, slab(4.6), top=M('stone', 4.9, m_mottle(6, 0.4)))
    for k in (-1, 1):
        m.part(); m.box(k * 0.26 - 0.13, 0.26, 0.031, k * 0.26 + 0.13, 0.62, 0.034, M('stone', 2.6), top=M('stone', 2.7))
        for j in (-1, 0, 1): m.part(); m.box(k * 0.26 + j * 0.10 - 0.035, 0.12, 0.031, k * 0.26 + j * 0.10 + 0.035, 0.26, 0.034, M('stone', 2.6), top=M('stone', 2.9))
    return m


def stair(w=2.0, n=6, rise=1.0):
    """Steps from one roof up to a higher one, seen from the front."""
    m = Model()
    for i in range(n):
        z = rise * (i + 1) / n
        m.part(); m.box(-w / 2, i * 0.34, 0, w / 2, n * 0.34, z, plain(3.4), top=slab(4.9 + 0.05 * i))
    return m
