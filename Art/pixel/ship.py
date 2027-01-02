"""The Prompt of Dilmun from the inside: a grain ship of the coast trade as she lies on the breakwater of Ashkel, bow up on
the stones and stern under water. Built for the forge like everything else.

What a room of her is walled with: a bulkhead of cedar plank under a deck beam (below); on deck, the sail where it came
down across her when the mast went, the front of the after awning, the front of the master's cabin. What stands in her:
the bitts her cable is made fast to, the stump of the mast, hatch coamings and ladders, the steering oars, great jars
standing and lying, sacks of barley, baskets, the cook's fire box, coils of cable, spare anchor stones, the master's table.

Sizes are in tiles (16 pixels). A man is about a tile and a half tall.   python3 ship.py [preview.png]"""
import math
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from forge import Model, M, Mat, RAMPS, hexes, hash2, fbm, vnoise, m_planks, m_mottle, m_stripes, m_ashlar, m_rubble
import town
import harbour as hb

PX = 1 / 16.0
DW, DH = 2.5, 2.1                 # a doorway through a north wall, in tiles (the dungeon kit's)


def rnd(seed):
    return np.random.default_rng(seed)


# barley that has been in the sea and gone hard: the same colours as where it lies on her floor (ground.py, 'straw')
RAMPS['barley'] = hexes('#2a2630', '#484038', '#6a5c44', '#8e7c50', '#b09c62', '#ccbc7c', '#e2d69c')


# ------------------------------------------------------------------ marks
def m_cedar(w=5, wet=None, tide=None):
    """Cedar plank running along a wall: boards w pixels deep, a butt joint here and there, treenails in pairs at every
    frame. wet: below this height (tiles) the wood has been under water forty nights: dark, with a pale line where the
    scum dried on it and weed under that. tide: the same, a line that slants (a function of x in tiles)."""
    def f(u, v, P, seed):
        k = np.floor_divide(v, w)
        t = (hash2(k, 0, seed) - 0.5) * 0.9
        t = np.where((v % w) == 0, -1.3, t)
        butt = (hash2(np.floor_divide(u, 23) + k * 7, k, seed + 1) > 0.55) & (((u + k * 9) % 23) == 0)
        t = np.where(butt, -1.1, t)
        nail = ((u % 28) == 13) & ((v % w) == w // 2)
        t = np.where(nail, t - 1.0, t)
        grain = (hash2(np.floor_divide(u, 5), v, seed + 3) > 0.9)
        t = np.where(grain, t - 0.35, t)
        two = None
        line = None
        if wet is not None:
            line = np.full(u.shape, float(wet))
        if tide is not None:
            line = tide(P[..., 0])
        if line is not None:
            z = P[..., 2]
            wob = (fbm(u / 9.0, u * 0.0, seed + 5, 2) - 0.5) * 0.16
            ln = line + wob
            below = z < ln
            t = np.where(below, t - 1.3, t)
            t = np.where(np.abs(z - ln) < 0.05, t + 1.9, t)
            # (in clumps, as on the quay: strands three wide, light on their left, the longest in the middle of a clump)
            lock = np.floor_divide(u, 3)
            clump = hash2(np.floor_divide(u, 15), 1, seed + 12) > 0.42
            streak = hash2(lock, 0, seed + 11) * (1.0 - 0.28 * np.abs(np.floor_divide(u, 3) % 5 - 2))
            weed = below & clump & ((ln - z) < 0.10 + np.round(streak * 9) / 9.0 * 0.85)
            t = np.where(weed, np.where((u % 3) == 0, 3.2, np.where((u % 3) == 1, 2.4, 1.5)), t)
            two = weed
        return t, two
    return f


def m_linen(fold=7):
    """Sailcloth hanging in folds: long soft shades running down it, a seam every cloth's width, a patch."""
    def f(u, v, P, seed):
        t = np.sin(u / float(fold) + fbm(u / 23.0, v / 40.0, seed, 2) * 5.0) * 0.8
        t = np.round(t * 2) / 2
        t = np.where((u % 19) == 0, t - 0.8, t)
        patch = (np.floor_divide(u, 11) % 9 == 4) & (np.floor_divide(v, 9) % 5 == 2)
        t = np.where(patch, t - 0.6, t)
        return t, None
    return f


def m_rope(step=3):
    """Laid rope: the strands going round it."""
    def f(u, v, P, seed):
        return np.where(((u + v) % step) == 0, -1.2, (hash2(np.floor_divide(u + v, step), 0, seed) - 0.5) * 0.5), None
    return f


CEDAR = lambda **kw: M('cedar', 3.8, m_cedar(**kw), ramp2='weed')
BEAM = M('wood', 3.2, town.m_rings(5))
BEAM_TOP = M('wood', 4.3, m_planks(4, 'h'))
POST = M('wood', 4.0, town.m_rings(4))
ROPE = M('straw', 3.7, m_rope(3))
CABLE = M('straw', 3.3, m_rope(4))
LINEN = M('linen', 3.6, m_linen(), soft=True)
BRONZE = hb.BRONZE
DARK = M('dark', 1.1)


# ------------------------------------------------------------------ what a room of her is walled with
def _doorway(m, dx, foot, top, lintel=None, h=DH, w=DW):
    a, b = dx - w / 2, dx + w / 2
    m.part(); m.box(a - 0.22, -0.2, 0, b + 0.22, 0, h + 0.28, foot, top=top)
    m.part(); m.quad((a, -0.21, 0), (b, -0.21, 0), (b, -0.21, h), (a, -0.21, h), DARK)
    m.part(); m.box(a - 0.12, -0.25, h, b + 0.12, -0.2, h + 0.12, lintel or BEAM)


def bulkhead(length, doors=(), h=2.75, d=0.25, wet=None, tide=None, seed=0, hang=()):
    """A bulkhead across the ship, seen from aft: cedar plank on edge, a deck beam along the head of it with a hanging
    knee under each end and one either side of the doorway, a riser along its foot. doors: where its doorways are
    (tiles from its west end). wet / tide: how high the sea has stood against it. hang: (x, what) things hung on it:
    'coil' a coil of rope on a peg, 'lamp' a lamp of clay in a bronze ring (out), 'tally' a tally board."""
    m = Model()
    body = CEDAR(wet=wet, tide=tide)
    top = M('wood', 4.4, m_planks(4, 'h'))

    def near(x, margin):
        return any(abs(x - dx) < DW / 2 + margin for dx in doors)
    m.part(); m.box(0, 0, 0, length, d, h, body, top=top)
    m.part(); m.box(0, -PX, 0, length, d, 0.34, M('wood', 2.9, m_planks(6, 'h')), top=top)             # the riser
    m.part(); m.box(0, -2 * PX, h - 0.42, length, d, h - 0.1, BEAM, top=BEAM_TOP)                       # the beam
    m.part(); m.box(0, -PX, h - 0.1, length, d, h, M('wood', 4.6), top=top)                             # the deck plank over it
    # the frames she is built on, standing proud of the plank, and a knee under the beam at each
    x = 0.9
    k = 0
    while x < length - 0.6:
        if not near(x, 0.55):
            m.part(); m.box(x - 0.11, -0.1, 0, x + 0.11, 0, h - 0.42, M('wood', 3.5, town.m_rings(6)), top=BEAM_TOP)
            m.part(); m.prism([(x - 0.11, -0.1), (x + 0.11, -0.1), (x + 0.11, -0.42), (x - 0.11, -0.3)], h - 0.72, h - 0.42, BEAM)
        x += 1.75; k += 1
    for (hx, what) in hang:
        if near(hx, 0.6):
            continue
        if what == 'coil':
            m.part(); m.box(hx - 0.03, -0.16, 1.58, hx + 0.03, 0, 1.64, POST)
            for r_, z_ in ((0.3, 1.26), (0.24, 1.28), (0.18, 1.3)):
                ring = [(hx + math.cos(a) * r_, -0.08 - 0.02 * (r_ * 10 % 2), z_ + math.sin(a) * r_ * 1.15) for a in np.linspace(0, 2 * math.pi, 13)]
                m.part(); m.limb(ring, 0.045, ROPE, n=4, cap=False)
        elif what == 'lamp':
            m.part(); m.box(hx - 0.02, -0.14, 1.5, hx + 0.02, 0, 1.54, BRONZE)
            m.part(); m.turned(hx, -0.16, [(0.02, 1.3), (0.11, 1.34), (0.12, 1.42), (0.06, 1.48)], M('clay', 3.6), n=7, cap=DARK)
        elif what == 'tally':
            m.part(); m.box(hx - 0.3, -0.05, 1.0, hx + 0.3, 0, 1.7, M('wood', 4.4, m_planks(3, 'h')))

            def marks(u, v, P, seed_):
                on = ((u % 3) == 1) & ((v % 7) > 1) & (hash2(np.floor_divide(u, 3), np.floor_divide(v, 7), seed_) > 0.25)
                return np.where(on, -2.2, 0.0), None
            m.part(); m.quad((hx - 0.26, -0.06, 1.04), (hx + 0.26, -0.06, 1.04), (hx + 0.26, -0.06, 1.66), (hx - 0.26, -0.06, 1.66), M('wood', 4.6, marks))
    for dx in doors:
        _doorway(m, dx, M('wood', 3.1, town.m_rings(5)), top)
    return m


def sail_wall(length, doors=(), h=2.75, seed=0):
    """Across the deck, where it came down when the mast went: the yard, lying from rail to rail on what is left of its
    lifts, and the sail hanging from it to the deck in folds, with one way through, where the cloth has been hauled up
    and made fast to the yard. Rope everywhere."""
    m = Model()
    yard = M('wood', 4.3, town.m_rings(4))
    zy = h - 0.35
    # the cloth: from the yard down to the deck, standing a little out at the foot
    def near(x, margin):
        return any(abs(x - dx) < DW / 2 + margin for dx in doors)
    xs = [0.0]
    for dx in sorted(doors):
        xs += [dx - DW / 2 - 0.1, dx + DW / 2 + 0.1]
    xs.append(length)
    for a, b in zip(xs[0::2], xs[1::2]):
        if b - a < 0.2:
            continue
        m.part(); m.quad((a, -0.16, 0), (b, -0.16, 0), (b, -0.02, zy), (a, -0.02, zy), LINEN)
        # the bolt rope along its foot, and a reef band
        m.part(); m.limb([(a, -0.18, 0.05), (b, -0.18, 0.05)], 0.045, ROPE, n=4)
        m.part(); m.box(a, -0.14, zy * 0.55, b, -0.04, zy * 0.55 + 0.07, M('linen', 2.8))
    for dx in doors:
        a, b = dx - DW / 2, dx + DW / 2
        # the cloth over the way through, hauled up in a bunch and made fast
        m.part(); m.box(a - 0.1, -0.2, DH, b + 0.1, -0.02, zy, LINEN)
        m.part(); m.quad((a, -0.21, 0), (b, -0.21, 0), (b, -0.21, DH), (a, -0.21, DH), DARK)
        for gx in (a + 0.3, dx, b - 0.3):
            m.part(); m.limb([(gx, -0.24, DH - 0.04), (gx, -0.24, DH + 0.34), (gx, -0.1, zy)], 0.035, ROPE, n=4)
    # the yard itself, thick in the slings and fining away to the arms, with the lashings of the sail round it
    m.part(); m.limb([(-0.2, -0.06, zy + 0.02), (length * 0.5, -0.06, zy + 0.1), (length + 0.2, -0.06, zy + 0.0)], [0.1, 0.16, 0.1], yard, n=7)
    x = 0.5
    while x < length:
        m.part(); m.box(x - 0.05, -0.24, zy - 0.12, x + 0.05, 0.1, zy + 0.26, M('straw', 3.0))
        x += 1.1
    # a block and its fall, hanging where it stopped
    bx = length * 0.3
    if not near(bx, 0.5):
        m.part(); m.limb([(bx, -0.2, zy - 0.1), (bx + 0.05, -0.22, 1.5)], 0.025, ROPE, n=4)
        m.part(); m.box(bx - 0.08, -0.3, 1.26, bx + 0.18, -0.18, 1.52, M('wood', 3.4))
    return m


def awning_front(length, doors=(), h=2.75, seed=0):
    """The front of the after awning: a frame of spars lashed together, striped cloth laced to it, rolled up over the
    way in. It is where the watch below slept, and the cook kept the fire."""
    m = Model()
    spar = M('wood', 4.2, town.m_rings(4))
    cloth = M('linen', 3.5, m_stripes(6, 'u'), ramp2='red', soft=True)

    def near(x, margin):
        return any(abs(x - dx) < DW / 2 + margin for dx in doors)
    xs = [0.0]
    for dx in sorted(doors):
        xs += [dx - DW / 2, dx + DW / 2]
    xs.append(length)
    for a, b in zip(xs[0::2], xs[1::2]):
        if b - a < 0.2:
            continue
        m.part(); m.quad((a, -0.08, 0.12), (b, -0.08, 0.12), (b, -0.02, h - 0.25), (a, -0.02, h - 0.25), cloth)
        m.part(); m.limb([(a, -0.1, 0.1), (b, -0.1, 0.1)], 0.05, spar, n=5)
    m.part(); m.limb([(-0.1, -0.08, h - 0.2), (length + 0.1, -0.08, h - 0.2)], 0.075, spar, n=6)
    x = 0.0
    while x <= length + 0.01:
        if not near(x, 0.25):
            m.part(); m.limb([(x, -0.1, 0), (x, -0.08, h - 0.2)], 0.06, spar, n=6)
            m.part(); m.box(x - 0.08, -0.16, h - 0.3, x + 0.08, -0.02, h - 0.12, M('straw', 3.1))
        x += 2.4
    for dx in doors:
        a, b = dx - DW / 2, dx + DW / 2
        for sx in (a, b):
            m.part(); m.limb([(sx, -0.12, 0), (sx, -0.1, h - 0.2)], 0.065, spar, n=6)
        m.part(); m.quad((a, -0.21, 0), (b, -0.21, 0), (b, -0.21, DH), (a, -0.21, DH), DARK)
        m.part(); m.limb([(a, -0.2, DH + 0.12), (b, -0.2, DH + 0.12)], 0.14, cloth, n=7)
        for gx in (a + 0.35, b - 0.35):
            m.part(); m.box(gx - 0.035, -0.36, DH - 0.02, gx + 0.035, -0.04, DH + 0.26, M('straw', 3.0))
    return m


def cabin_front(length, doors=(), h=2.75, seed=0):
    """The master's cabin, across the stern: cedar on edge like a bulkhead, but planed, and oiled, and with a carved
    board over the door: a ship, and the sun going down behind her, on time."""
    m = Model()
    body = M('cedar', 4.3, m_cedar(6), ramp2='weed')
    top = M('wood', 4.6, m_planks(4, 'h'))
    m.part(); m.box(0, 0, 0, length, 0.25, h, body, top=top)
    m.part(); m.box(0, -PX, 0, length, 0.25, 0.3, M('wood', 3.0, m_planks(6, 'h')), top=top)
    m.part(); m.box(0, -2 * PX, h - 0.36, length, 0.25, h - 0.1, M('red', 3.0), top=top)
    m.part(); m.box(0, -PX, h - 0.1, length, 0.25, h, M('wood', 4.8), top=top)
    for dx in doors:
        _doorway(m, dx, M('wood', 3.3, town.m_rings(5)), top, lintel=BRONZE)

        def carved(u, v, P, seed_, x0=dx):
            bx = np.floor((P[..., 0] - x0) * 16).astype(int); bz = np.floor((P[..., 2] - (DH + 0.16)) * 16).astype(int)
            hull = (np.abs(bx) <= 9) & (bz >= 1) & (bz <= 3) & (np.abs(bx) <= 9 - (3 - bz))
            mast = (bx == 0) & (bz >= 3) & (bz <= 7)
            yard = (bz == 7) & (np.abs(bx) <= 5)
            sun = ((bx - 13) ** 2 + (bz - 2) ** 2) <= 6
            on = hull | mast | yard | sun
            return np.where(on, 1.4, 0.0), on
        m.part(); m.quad((dx - 1.2, -0.22, DH + 0.14), (dx + 1.2, -0.22, DH + 0.14), (dx + 1.2, -0.22, DH + 0.62), (dx - 1.2, -0.22, DH + 0.62),
                         M('cedar', 3.4, carved, ramp2='gold'))
    # a window either side, shuttered
    for wx in (length * 0.2, length * 0.8):
        if all(abs(wx - dx) > DW / 2 + 0.8 for dx in doors):
            m.part(); m.box(wx - 0.4, -0.04, 1.1, wx + 0.4, 0, 1.75, M('wood', 3.2, m_planks(3, 'v')))
            m.part(); m.box(wx - 0.46, -0.07, 1.04, wx + 0.46, -0.02, 1.1, BEAM)
    return m


# ------------------------------------------------------------------ what stands on her deck
def bitt(seed=0, turns=1):
    """One of the two posts in her bow that the cable is made fast to: an oak log as thick as a man, set through the deck,
    waisted where thirty years of cable have gone round it, with a pin through its head to stop a turn riding up."""
    m = Model()
    oak = M('wood', 3.6, town.m_rings(4))
    m.part(); m.turned(0, 0.3, [(0.3, 0.0), (0.3, 0.1), (0.24, 0.2), (0.21, 0.5), (0.22, 0.78), (0.27, 0.92), (0.27, 1.12), (0.2, 1.2)], oak, n=10, cap=M('wood', 4.6, town.m_rings(2)))
    m.part(); m.limb([(-0.46, 0.3, 1.0), (0.46, 0.3, 1.0)], 0.055, M('wood', 4.4), n=6)
    for k in range(turns):
        z = 0.3 + 0.13 * k
        ring = [(math.cos(a) * 0.3, 0.3 + math.sin(a) * 0.3, z) for a in np.linspace(0, 2 * math.pi, 15)]
        m.part(); m.limb(ring, 0.065, CABLE, n=5, cap=False)
    return m


def mast_stump(seed=0):
    """What is left of her mast: as high as a man's chest, gone off short in long white splinters, with the wedges still
    driven round it at the deck and a shroud hanging from nothing."""
    r = rnd(seed)
    m = Model()
    pine = M('wood', 4.0, town.m_rings(5))
    white = M('cream', 4.4, m_stripes(2, 'u'))
    m.part(); m.turned(0, 0.42, [(0.42, 0.0), (0.42, 0.14), (0.36, 0.16), (0.35, 1.25)], pine, n=11, cap=white)
    m.part()
    for k in range(9):
        a = k / 9.0 * 2 * math.pi + float(r.uniform(-0.2, 0.2))
        rr = float(r.uniform(0.08, 0.3))
        hgt = float(r.uniform(0.25, 0.75))
        x, y = math.cos(a) * rr, 0.42 + math.sin(a) * rr * 0.9
        m.limb([(x, y, 1.2), (x * 1.15, y + (y - 0.42) * 0.15, 1.2 + hgt)], [0.05, 0.012], white, n=4)
    # the wedges at the partners, and the collar of rope over them
    m.part()
    for k in range(8):
        a = k / 8.0 * 2 * math.pi
        m.push(at=(math.cos(a) * 0.45, 0.42 + math.sin(a) * 0.45, 0), rot=math.degrees(a))
        m.box(-0.05, -0.07, 0, 0.05, 0.07, 0.2, M('wood', 3.0)); m.pop()
    ring = [(math.cos(a) * 0.44, 0.42 + math.sin(a) * 0.44, 0.26) for a in np.linspace(0, 2 * math.pi, 15)]
    m.part(); m.limb(ring, 0.05, ROPE, n=4, cap=False)
    m.part(); m.limb([(0.36, 0.4, 1.05), (0.7, 0.2, 0.5), (0.95, 0.1, 0.04), (1.5, 0.05, 0.04)], 0.03, ROPE, n=4)
    return m


def hatch(w=2.2, d=1.5, ladder=True, cover=False):
    """A hatchway in her deck: a coaming of oak a hand high round the dark, the head of a ladder standing up out of it.
    Its origin is the middle of its near (south) edge. cover: the hatch boards, stacked beside it."""
    m = Model()
    oak = M('wood', 3.4, m_planks(3, 'h'))
    top = M('wood', 4.5)
    c = 0.14
    m.part(); m.quad((-w / 2, 0, 0.01), (w / 2, 0, 0.01), (w / 2, d, 0.01), (-w / 2, d, 0.01), DARK)
    for (x0, y0, x1, y1) in ((-w / 2 - c, -c, w / 2 + c, 0), (-w / 2 - c, d, w / 2 + c, d + c), (-w / 2 - c, 0, -w / 2, d), (w / 2, 0, w / 2 + c, d)):
        m.part(); m.box(x0, y0, 0, x1, y1, 0.22, oak, top=top)
    if ladder:
        m.part()
        for sx in (-0.3, 0.3):
            m.beam((sx, d - 0.1, -0.2), (sx, d + 0.05, 0.62), 1.3 * PX, M('cedar', 3.8))
        for z in (0.12, 0.4):
            m.beam((-0.36, d - 0.03, z), (0.36, d - 0.03, z), PX, M('wood', 4.4))
    if cover:
        for k in range(3):
            m.part(); m.box(w / 2 + 0.34, 0.1 + 0.04 * k, 0.07 * k, w / 2 + 1.5, d - 0.1 - 0.05 * k, 0.07 * k + 0.07, M('wood', 3.6 + 0.3 * k, m_planks(4, 'h')))
    return m


def great_jar(seed=0, lying=False, lid=True, s=1.0):
    """A storage jar as tall as a boy, for barley or oil: fat shouldered, a rope of clay round it at the waist and the
    shoulder, a flat lid tied down with cord. lying: over on its side, its mouth to the east."""
    m = Model()
    clay = M('clay', 3.6, m_mottle(5, 0.5, specks=0.05, speck_t=1.3), gloss=0.01)
    band = M('clay', 2.8)
    prof = [(0.16, 0.0), (0.3, 0.14), (0.44, 0.5), (0.46, 0.8), (0.36, 1.08), (0.24, 1.2), (0.25, 1.3)]
    if lying:
        m.push(at=(0, 0.46 * s, 0.46 * s), ry=90.0, scale=s)
        m.push(at=(0, -0.0, -0.65))
    else:
        m.push(at=(0, 0.46 * s, 0), scale=s)
        m.push()
    m.part(); m.turned(0, 0, prof, clay, n=11, cap=DARK)
    m.part(); m.turned(0, 0, [(0.455, 0.6), (0.485, 0.63), (0.455, 0.66)], band, n=11)
    m.part(); m.turned(0, 0, [(0.37, 1.02), (0.4, 1.05), (0.36, 1.08)], band, n=11)
    if lid:
        m.part(); m.turned(0, 0, [(0.27, 1.3), (0.28, 1.34), (0.05, 1.38)], M('wood', 3.9), n=9, cap=M('wood', 4.4))
        m.part(); m.limb([(-0.27, 0, 1.33), (0.0, 0, 1.4), (0.27, 0, 1.33)], 0.02, ROPE, n=4)
    m.pop(); m.pop()
    return m


def jar_row(n=4, seed=0, gap=None):
    """Great jars standing in their rack, a spar lashed along them at the shoulder. gap: one of them missing (which)."""
    m = Model()
    r = rnd(seed)
    step = 0.98
    x0 = -(n - 1) * step / 2
    for i in range(n):
        if gap is not None and i == gap:
            continue
        j = great_jar(seed + i, s=float(r.uniform(0.94, 1.04)))
        _merge(m, j, (x0 + i * step, 0, 0))
    m.part(); m.limb([(x0 - 0.55, 0.0, 0.95), (x0 + (n - 1) * step + 0.55, 0.0, 0.95)], 0.05, M('wood', 4.2), n=5)
    for i in range(n + 1):
        x = x0 - 0.5 + i * step
        m.part(); m.box(x - 0.04, -0.04, 0, x + 0.04, 0.04, 1.0, M('wood', 3.4))
    return m


def _merge(m, other, at=(0, 0, 0), rot=0.0):
    """Put another model's faces into this one, moved."""
    P, UV, N, mat, pt, two = other.P, other.UV, other.N, other.mat, other.pt, other.two
    base = m._part
    m.push(at=at, rot=rot)
    for i in range(len(P)):
        p = m._put(P[i])
        m.P.append(p); m.UV.append(UV[i]); m.N.append(N[i] @ m._xf[-1][:3, :3].T)
        m.mat.append(m._mid(other.mats[mat[i]])); m.pt.append(base + pt[i]); m.two.append(two[i])
    m.pop()
    m._part = base + other._part + 1
    for (x, y, z, rad, col, st) in other.lights:
        q = np.array([x, y, z]) + np.array(at)
        m.lights.append((q[0], q[1], q[2], rad, col, st))


def sack_stack(seed=0, cols=3, tiers=2):
    """Barley in sacks, stowed athwart and tied off: each tier one short, each sack sat down into the two under it."""
    r = rnd(seed)
    m = Model()
    for t in range(tiers):
        n = cols - t
        for i in range(n):
            x = (i - (n - 1) / 2.0) * 0.74 + float(r.uniform(-0.03, 0.03))
            z = t * 0.27
            tone = 3.0 + float(r.uniform(-0.35, 0.35)) + 0.2 * t
            side = M('roof', tone - 0.5, m_mottle(7, 0.45), soft=True)
            top = M('roof', tone + 0.5, m_mottle(7, 0.4, specks=0.1, speck_t=-0.8), soft=True)
            y0 = 0.06 + 0.05 * t + float(r.uniform(0, 0.04))
            m.part(); m.box(x - 0.34, y0, z, x + 0.34, y0 + 0.8, z + 0.27, side, top=top)
            # its belly, where the grain has sat down in it; the seam; the two ears of its mouth
            m.part(); m.blob(x, y0 + 0.4, z + 0.2, 0.3, 0.36, 0.11, top, seed=seed + 7 * t + i, bump=0.04, n=8, rings=4)
            m.part(); m.box(x - 0.012, y0 + 0.04, z + 0.305, x + 0.012, y0 + 0.76, z + 0.315, M('roof', tone - 1.5))
            for e in (-1, 1):
                m.part(); m.blob(x + e * 0.3, y0 - 0.02, z + 0.2, 0.055, 0.05, 0.07, M('roof', tone - 1.2), n=5, rings=3)
    return m


def stores_side(depth, h=1.5):
    """The side of the master's store: cedar on edge between two stanchions, seen end on, running north from the origin."""
    m = Model()
    m.part(); m.box(0, 0, 0, 0.5, depth, h, M('cedar', 3.3, m_cedar(5)), top=M('wood', 4.4, m_planks(4, 'v')))
    for y in (0.0, depth - 0.3):
        m.part(); m.box(-0.06, y, 0, 0.56, y + 0.3, h + 0.12, POST, top=M('wood', 4.9))
    return m


def bunk(seed=0):
    """The master's bunk: a box of cedar against the ship's side, a fleece, a blanket of Dilmun stripe folded exactly."""
    m = Model()
    m.part(); m.box(-1.1, 0, 0, 1.1, 1.0, 0.5, M('cedar', 3.6, m_planks(5, 'h')), top=M('wood', 4.2, m_planks(4, 'h')))
    m.part(); m.box(-1.02, 0.06, 0.5, 1.02, 0.94, 0.6, M('linen', 3.6, m_mottle(6, 0.5), soft=True), top=M('linen', 4.2, m_mottle(6, 0.4), soft=True))
    m.part(); m.box(0.2, 0.1, 0.6, 1.0, 0.9, 0.68, M('linen', 3.4, m_stripes(4, 'u'), ramp2='red', soft=True), top=M('linen', 3.8, m_stripes(4, 'u'), ramp2='red', soft=True))
    m.part(); m.blob(-0.72, 0.5, 0.66, 0.24, 0.3, 0.1, M('linen', 4.4, soft=True), n=8, rings=4)
    m.part(); m.box(-1.14, -0.04, 0, -1.06, 1.04, 0.86, M('wood', 3.2)); m.box(1.06, -0.04, 0, 1.14, 1.04, 0.86, M('wood', 3.2))
    return m


def masters_table(seed=0):
    """The master's table: tablets of clay in a rack, one under his hand with the day's entry half made, a sounding
    line coiled exactly, a cup, a lamp."""
    m = Model()
    wd = M('cedar', 3.8, m_planks(4, 'h'))
    m.part(); m.box(-0.9, 0.1, 0.62, 0.9, 0.9, 0.7, wd, top=M('wood', 4.5, m_planks(4, 'h')))
    m.part()
    for (x, y) in ((-0.8, 0.18), (0.72, 0.18), (-0.8, 0.76), (0.72, 0.76)):
        m.box(x, y, 0, x + 0.09, y + 0.09, 0.62, M('wood', 3.2))
    clay = M('clay', 4.2, town.m_cuneiform(3))
    m.part(); m.box(-0.2, 0.3, 0.7, 0.22, 0.6, 0.74, clay, top=M('clay', 4.8, town.m_cuneiform(3)))
    for k in range(4):
        m.part(); m.box(-0.78 + k * 0.11, 0.56, 0.7, -0.7 + k * 0.11, 0.84, 0.98, M('clay', 3.6 + 0.2 * (k % 2)))
    m.part(); m.turned(0.6, 0.66, [(0.02, 0.7), (0.1, 0.72), (0.11, 0.8), (0.06, 0.85)], M('clay', 3.4), n=7, cap=DARK)
    ring = [(0.56 + math.cos(a) * 0.16, 0.34 + math.sin(a) * 0.12, 0.73) for a in np.linspace(0, 2 * math.pi, 11)]
    m.part(); m.limb(ring, 0.03, ROPE, n=4, cap=False)
    m.part(); m.turned(-0.52, 0.3, [(0.06, 0.7), (0.07, 0.8), (0.05, 0.84)], BRONZE, n=7, cap=DARK)
    return m


def stool(seed=0):
    m = Model()
    m.part(); m.box(-0.3, 0.1, 0.34, 0.3, 0.6, 0.4, M('wood', 4.2, m_planks(3, 'h')))
    m.part()
    for (x, y) in ((-0.26, 0.14), (0.2, 0.14), (-0.26, 0.5), (0.2, 0.5)):
        m.box(x, y, 0, x + 0.06, y + 0.06, 0.34, M('wood', 3.2))
    return m


def gangplank(length=2.4, hw=0.4):
    """The brow: a plank as broad as a door, cleats nailed across it for the feet, a rope becket at each end. It runs east
    from the origin (its inboard end), flat."""
    m = Model()
    wd = M('wood', 3.5, m_planks(4, 'h'))
    m.part(); m.box(0, -hw, 0.0, length, hw, 0.07, wd, top=M('wood', 4.3, m_planks(4, 'h')))
    x = 0.3
    while x < length - 0.15:
        m.part(); m.box(x, -hw + 0.03, 0.07, x + 0.07, hw - 0.03, 0.11, M('wood', 4.8))
        x += 0.36
    for ex in (0.06, length - 0.06):
        m.part(); m.limb([(ex, -hw, 0.06), (ex, -hw - 0.12, 0.1), (ex, -hw, 0.14)], 0.025, ROPE, n=4)
    return m


def brow_socket(seed=0):
    """Where the brow goes out: two bronze shoes let into the deck at the gangway, bright where the plank rides in them."""
    m = Model()
    brz = M('bronze', 3.9, gloss=0.03)
    m.part()
    for sy in (-0.38, 0.3):
        m.box(0.0, sy, 0, 0.16, sy + 0.1, 0.08, brz, top=M('bronze', 4.7))
        m.box(0.03, sy + 0.02, 0.08, 0.13, sy + 0.08, 0.13, M('bronze', 3.4), top=M('bronze', 4.2))
    return m


def brow_broken(seed=0):
    """The brow, where it went down between her side and the stones forty nights ago: in two pieces."""
    m = Model()
    wd = M('wood', 3.2, m_planks(4, 'h'))
    m.push(at=(-0.5, 0.3, 0.05), rot=24.0, ry=-8.0)
    m.part(); m.box(0, -0.38, 0, 1.3, 0.38, 0.07, wd, top=M('wood', 3.9, m_planks(4, 'h')))
    for x in (0.3, 0.66, 1.02):
        m.part(); m.box(x, -0.34, 0.07, x + 0.07, 0.34, 0.11, M('wood', 4.4))
    m.pop()
    m.push(at=(0.55, 0.62, 0.02), rot=-38.0)
    m.part(); m.box(0, -0.38, 0, 0.95, 0.38, 0.07, wd, top=M('wood', 3.7, m_planks(4, 'h')))
    m.part(); m.box(0.3, -0.34, 0.07, 0.37, 0.34, 0.11, M('wood', 4.2))
    m.pop()
    return m


def flap(w=DW, h=DH):
    """The way through the sail, let down and laced shut: the lacing is on the far side. A face across a doorway; its
    origin is the middle of its foot."""
    m = Model()
    m.part(); m.quad((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0.02, h), (-w / 2, 0.02, h), LINEN)
    m.part()
    for k in range(6):
        z = 0.2 + k * (h - 0.4) / 5.0
        m.limb([(-0.12, -0.03, z), (0.12, -0.03, z + 0.14)], 0.022, ROPE, n=4)
    m.part(); m.box(-0.03, -0.02, 0.05, 0.03, 0.0, h - 0.05, M('linen', 2.6))
    return m


def spare_anchors(seed=0, n=4):
    """Her spare anchors, stowed flat one on another in the eyes of her: a ship of her size carries a dozen."""
    m = Model()
    r = rnd(seed)
    st = M('stone', 3.3, m_mottle(6, 0.5, specks=0.05, speck_t=1.4))
    for k in range(n):
        m.push(at=(float(r.uniform(-0.08, 0.08)), 0.45 + float(r.uniform(-0.05, 0.05)), 0.19 * k), rot=float(r.uniform(-16, 16)))
        m.part(); m.prism([(-0.36, -0.3), (0.36, -0.3), (0.3, 0.1), (0.14, 0.42), (-0.14, 0.42), (-0.3, 0.1)], 0, 0.18, st, top=M('stone', 3.9 + 0.2 * (k % 2), m_mottle(6, 0.4)))
        m.part(); m.turned(0.0, 0.26, [(0.065, 0.18), (0.065, 0.195)], M('dark', 1.2), n=6, cap=M('dark', 1.2))
        m.pop()
    return m


def cable_coil(seed=0, r_=0.7, turns=4):
    """Spare cable, coiled down the way a seaman coils it: flat, right-handed, the end tucked."""
    m = Model()
    for k in range(turns):
        rr = r_ - k * 0.13
        if rr < 0.12:
            break
        ring = [(math.cos(a) * rr, 0.6 + math.sin(a) * rr * 0.8, 0.07 + 0.03 * k) for a in np.linspace(0, 2 * math.pi, 17)]
        m.part(); m.limb(ring, 0.07, CABLE, n=5, cap=False)
    return m


def firebox(seed=0):
    """The cook's fire: a box of clay bedded in sand, a pot on three stones. Cold. The pot is full to the brim, of sea."""
    m = Model()
    m.part(); m.box(-0.6, 0.1, 0, 0.6, 0.9, 0.22, M('wood', 3.4, m_planks(4, 'h')), top=M('clay', 3.2, m_mottle(4, 0.6)))
    m.part(); m.box(-0.5, 0.2, 0.22, 0.5, 0.8, 0.24, M('dark', 1.8, m_mottle(3, 0.9)))
    for a in (0.3, 2.4, 4.5):
        m.part(); m.blob(math.cos(a) * 0.24, 0.5 + math.sin(a) * 0.2, 0.3, 0.1, 0.1, 0.08, M('stone', 3.4), n=6, rings=3)
    m.part(); m.turned(0, 0.5, [(0.12, 0.36), (0.3, 0.46), (0.3, 0.62), (0.24, 0.7), (0.26, 0.74)], M('bronze', 3.2), n=9, cap=M('water', 2.2))
    return m


def steering_oar(seed=0, side=1):
    """One of her two steering oars, in its crutch on the quarter: the loom comes inboard to a tiller as long as a man."""
    m = Model()
    wd = M('wood', 4.0, town.m_rings(4))
    m.part(); m.limb([(0.0, 0.3, 1.5), (0.0, 0.34, 0.5), (side * 0.5, 0.5, -0.5)], [0.07, 0.08, 0.05], wd, n=6)
    m.part(); m.limb([(0.0, 0.3, 1.45), (-side * 1.0, 0.36, 1.2)], [0.05, 0.04], wd, n=5)
    m.part(); m.box(-0.14, 0.2, 0, 0.14, 0.46, 0.62, M('wood', 3.2), top=M('wood', 4.2))
    m.part(); m.limb([(-0.16, 0.33, 0.56), (0.16, 0.33, 0.56)], 0.04, ROPE, n=4)
    return m


def ladder_foot(h=2.5, w=0.7):
    """The ladder up to a hatch, standing on the floor of the hold under a square of night."""
    return __import__('dkit').ladder(h, w)


def lacing(seed=0):
    """The lacing of the sail's way through, on the side it was made fast from: a row of turns round two eyelet ropes,
    hauled taut and finished with a knot a mate would own to."""
    m = Model()
    m.part()
    for k in range(7):
        x = -0.75 + k * 0.25
        m.limb([(x, 0.0, 0.1), (x + 0.12, 0.02, 0.5), (x, 0.0, 0.9)], 0.028, ROPE, n=4)
    m.part(); m.limb([(-0.85, 0.0, 0.1), (0.85, 0.0, 0.1)], 0.035, ROPE, n=4)
    m.part(); m.limb([(-0.85, 0.0, 0.9), (0.85, 0.0, 0.9)], 0.035, ROPE, n=4)
    m.part(); m.blob(0.0, -0.03, 0.5, 0.09, 0.07, 0.09, M('straw', 3.0), n=6, rings=4)
    return m


def port_posts(seed=0):
    """The two stanchions either side of the gangway, a man-rope hanging from each."""
    m = Model()
    for sy in (-0.75, 0.6):
        m.part(); m.box(-0.07, sy, 0, 0.07, sy + 0.14, 0.95, POST, top=M('wood', 4.8))
        m.part(); m.limb([(0.0, sy + 0.07, 0.9), (0.2, sy + 0.07, 0.5), (0.26, sy + 0.07, 0.1)], 0.02, ROPE, n=4)
    return m


def stem_post(seed=0):
    """Her stem: a cedar post as tall as a man and a half, carved at the head into a hand held up, palm out. It is how a
    ship of Dilmun says 'peace'. Under it, the hawse, bound in bronze, and the cable going out through it."""
    m = Model()
    cedar = M('cedar', 3.7, town.m_rings(5))
    m.part(); m.limb([(0.0, 0.2, 0.0), (0.0, 0.14, 1.3), (0.0, 0.02, 2.2)], [0.17, 0.14, 0.11], cedar, n=8)
    m.part(); m.box(-0.16, -0.06, 2.15, 0.16, 0.04, 2.5, M('cedar', 4.2))
    for k in range(4):
        m.part(); m.box(-0.15 + k * 0.08, -0.06, 2.5, -0.09 + k * 0.08, 0.04, 2.72 - 0.04 * abs(k - 1.5), M('cedar', 4.4))
    m.part(); m.turned(0.0, 0.42, [(0.2, 0.0), (0.22, 0.05), (0.2, 0.1)], BRONZE, n=9, cap=DARK)
    m.part(); m.limb([(0.0, 0.42, 0.05), (0.02, 0.9, 0.1), (0.0, 1.6, 0.08)], 0.07, CABLE, n=5)
    return m


def breach_plug(seed=0):
    """What stopped the hole in her quarter when she settled: barley, sand, and the ends of her own planks."""
    m = Model()
    # (one round heap of it, the colour of the other heaps in the hold: the ground's own straw)
    gr = M('barley', 3.5, m_mottle(3, 0.5, specks=0.12, speck_t=-0.8))
    m.part(); m.blob(0, 0.95, 0.0, 2.05, 1.12, 0.52, M('barley', 3.0, m_mottle(4, 0.4, specks=0.1, speck_t=-0.8)), seed=seed, bump=0.05, n=22, rings=10)
    m.part(); m.blob(-0.05, 1.0, 0.0, 1.55, 0.86, 0.95, gr, seed=seed + 1, bump=0.05, n=20, rings=10)
    wd = M('wood', 3.0, m_planks(3, 'h'))
    for k, (x, y, z, rot, ry) in enumerate(((-1.15, 0.35, 0.34, 30, -40), (0.35, 0.05, 0.3, -20, -30), (1.3, 0.9, 0.42, 60, -55))):
        m.push(at=(x, y, z), rot=rot, ry=ry)
        m.part(); m.box(0, -0.12, 0, 1.2, 0.12, 0.06, wd, top=M('wood', 3.8, m_planks(3, 'h')))
        m.pop()
    return m


def breach_outside(up=1.9, plugged=False):
    """The hole in her quarter, from outside her, on the bed: three strakes stove in, the ends of them standing out, and
    barley still in the lip of it. Built with its foot `up` tiles south of where it shows, so that it is sorted in front
    of the hull it is a hole in. plugged: after she settled: her own barley and the sand, up over it."""
    m = Model()
    dark = M('dark', 0.8)
    wd = M('wood', 2.6, m_planks(3, 'h'), ramp2='weed')
    m.push(at=(0, up, 0))
    if not plugged:
        m.part(); m.box(-0.5, 0.0, 0.1, 0.42, 0.02, 0.62, dark)
        m.part(); m.box(-0.66, 0.0, 0.22, -0.5, 0.02, 0.5, dark)
        m.part(); m.box(0.42, 0.0, 0.16, 0.58, 0.02, 0.44, dark)
        for k, (x, z, rot, ln) in enumerate(((-0.62, 0.6, 24, 0.34), (-0.2, 0.66, -12, 0.3), (0.3, 0.64, 16, 0.36), (0.56, 0.3, -30, 0.3), (-0.7, 0.2, 40, 0.28))):
            m.push(at=(x, -0.04, z), ry=float(rot))
            m.part(); m.box(0, -0.03, -0.035, ln, 0.03, 0.035, wd)
            m.pop()
        gr = M('straw', 4.2, m_mottle(3, 0.5, specks=0.2, speck_t=-1.2))
        m.part(); m.blob(0.0, -0.1, 0.06, 0.42, 0.14, 0.12, gr, seed=3, bump=0.2, n=8, rings=4)
    else:
        gr = M('straw', 4.0, m_mottle(3, 0.5, specks=0.2, speck_t=-1.2))
        m.part(); m.blob(0.0, -0.3, 0.0, 1.0, 0.5, 0.74, gr, seed=5, bump=0.18, n=11, rings=6)
        m.part(); m.blob(0.7, -0.34, 0.0, 0.6, 0.4, 0.4, M('straw', 3.5, m_mottle(4, 0.6)), seed=6, bump=0.2, n=9, rings=5)
        m.part(); m.blob(-0.8, -0.36, 0.0, 0.5, 0.36, 0.3, M('straw', 3.4, m_mottle(4, 0.6)), seed=7, bump=0.2, n=8, rings=4)
        for k, (x, z, rot) in enumerate(((-0.5, 0.6, 30), (0.4, 0.5, -24))):
            m.push(at=(x, -0.5, z), ry=float(rot))
            m.part(); m.box(0, -0.03, -0.035, 0.5, 0.03, 0.035, wd)
            m.pop()
    m.pop()
    return m


def brow_on_mole(length=2.2, rot=205.0, up=0.0, hw=0.26, fall=0.35):
    """The brow as it lies from the kerb of the mole down on to her bow: the same plank, seen from the harbour's side, from
    further off (narrower), and going down at its far end (fall: how much lower, in tiles). up: built with its foot that
    many tiles south of where it shows, so that it is sorted in front of the hull it lies on."""
    m = Model()
    m.push(at=(0, up, 0.04), rot=rot)
    m.push(ry=math.degrees(math.atan2(fall, length)))
    _merge(m, gangplank(length, hw), (0, 0, 0), 0.0)
    m.pop(); m.pop()
    return m


def hatch_raft(open_=False):
    """What went clean over the mole when she struck, and has been going round the harbour ever since: one of her hatch
    boards, still afloat, with the mate's own chest lashed to it. (It was on deck to be carried ashore.)"""
    m = Model()
    bd = M('wood', 3.4, m_planks(4, 'h'), ramp2='weed')
    m.part(); m.box(-1.0, 0.0, 0.0, 1.0, 1.3, 0.12, bd, top=M('wood', 4.2, m_planks(4, 'h')))
    for y in (0.14, 1.1):
        m.part(); m.box(-1.06, y, 0.12, 1.06, y + 0.1, 0.2, M('wood', 3.0), top=M('wood', 3.8))
    _merge(m, town.chest(open_), (0.0, 0.42, 0.12), 0.0)
    for x in (-0.36, 0.36):
        m.part(); m.limb([(x, 0.3, 0.14), (x, 0.42, 0.62), (x, 0.9, 0.14)], 0.022, ROPE, n=5)
    m.part(); m.limb([(0.8, 0.5, 0.14), (1.2, 0.6, 0.02), (1.5, 0.4, -0.02)], 0.03, ROPE, n=4)
    return m


# ------------------------------------------------------------------ a sheet to look at
def preview(out, items=None):
    from PIL import Image, ImageDraw
    import forge
    items = items or [("bulkhead", bulkhead(12.0, [6.0], wet=None, hang=[(2.0, 'coil'), (9.6, 'lamp'), (3.6, 'tally')])),
                      ("bulkhead, wet", bulkhead(12.0, [6.0], tide=lambda x: 0.4 + (12 - x) * 0.12)),
                      ("sail", sail_wall(14.0, [7.0])), ("awning", awning_front(14.0, [7.0])), ("cabin", cabin_front(11.0, [5.5])),
                      ("bitt", bitt()), ("mast", mast_stump()), ("hatch", hatch(cover=True)), ("jar", great_jar(1)), ("jar, lying", great_jar(2, lying=True)),
                      ("jars", jar_row(4, 3)), ("sacks", sack_stack(1, 3, 2)), ("sacks", sack_stack(2, 4, 3)), ("bunk", bunk()), ("table", masters_table()),
                      ("stool", stool()), ("brow", gangplank()), ("socket", brow_socket()), ("broken", brow_broken()), ("flap", flap()),
                      ("anchors", spare_anchors(1)), ("coil", cable_coil()), ("firebox", firebox()), ("oar", steering_oar())]
    ds = [(n, forge.draw(md, seed=i)) for i, (n, md) in enumerate(items)]
    pad = 10
    rows, row, wsum = [], [], 0
    for n, d in ds:
        w = d.rgba.shape[1] + pad
        if wsum + w > 900 and row:
            rows.append(row); row, wsum = [], 0
        row.append((n, d)); wsum += w
    if row: rows.append(row)
    H = sum(max(d.rgba.shape[0] for _, d in r) + pad for r in rows) + pad
    im = Image.new('RGBA', (900, H), (38, 44, 66, 255))
    y = pad
    for r in rows:
        x = pad
        hmax = max(d.rgba.shape[0] for _, d in r)
        for n, d in r:
            if d.shade is not None:
                sh = np.zeros((*d.shade.shape, 4), np.uint8); sh[d.shade] = (10, 12, 30, 150)
                im.alpha_composite(Image.fromarray(sh), (max(0, x + d.ax - d.sx), max(0, y + hmax - d.rgba.shape[0] + d.ay - d.sy)))
            im.alpha_composite(Image.fromarray(d.rgba), (x, y + hmax - d.rgba.shape[0]))
            x += d.rgba.shape[1] + pad
        y += hmax + pad
    dr = ImageDraw.Draw(im)
    dr.rectangle((2, 2, 96, 16), fill=(0, 0, 0)); dr.text((5, 3), 'INTERNAL TEST', fill=(255, 210, 90))
    im.save(out)
    print("wrote", out, im.size)


if __name__ == "__main__":
    preview(sys.argv[1] if len(sys.argv) > 1 else "/tmp/ship_kit.png")
