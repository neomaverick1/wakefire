"""vell_kit.py: what the small hooded people live with: houses that wear hoods as they do, lanterns that burn cold, keys of every size, bells of every size,
the great glass of the Hour Room, the Seer's pearl, the two who stand at the Sunken Gate in stone, and the promises on the walls of what is sealed.
Where a thing has more than one picture they are played one after another by the game, or shown one at a time by the story (the glass being turned)."""
import math
import numpy as np
from forge import Model, Mat, M, RAMPS, hexes, m_mottle, m_planks, m_brick, hash2

PX = 1 / 16.0
TAU = 2 * math.pi
CYAN = hexes('#0b2b3c', '#125a72', '#1f93ad', '#55d3e2', '#a8f4f6', '#ecffff')
DUSKLIGHT = hexes('#1a0c34', '#3a1c70', '#6a3cb4', '#9c70e6', '#c8acff', '#eee2ff')
PEARL = hexes('#4a5578', '#7382a8', '#a3b2d2', '#cfdaee', '#eef4ff', '#ffffff')
WARM = RAMPS['glow']


def lit(ramp, t): return Mat(ramp, t, None, glow=True)
def gold(t=4.2): return M('gold', t, None, gloss=0.03)
def brz(t=4.2): return M('bronze', t, m_mottle(5, 0.35), gloss=0.03)
def dark(t=1.6): return M('dark', t, None)


def ring(cx, cz, r, n=12, a0=0.0, sq=1.0):
    return [(cx + math.cos(a0 + TAU * k / n) * r, cz + math.sin(a0 + TAU * k / n) * r * sq) for k in range(n)]


def arch(cx, w, z0, h, n=6):
    """The outline of a round-topped opening."""
    r = w / 2
    return [(cx - r, z0), (cx + r, z0)] + [(cx + math.cos(a) * r, z0 + h - r + math.sin(a) * r) for a in np.linspace(0, math.pi, n + 1)]


def lantern(m, x, y, z, ramp=CYAN, s=1.0, frame=0):
    """One lantern, hung at z: a little cage with a light in it that burns cold."""
    m.part(); m.cyl(x, y, z + 0.17 * s, z + 0.24 * s, 0.05 * s, gold(3.6), n=6, r1=0.01)
    m.part(); m.cyl(x, y, z - 0.16 * s, z + 0.16 * s, 0.105 * s, lit(ramp, 3.4 + 0.5 * (frame % 2)), n=7)
    m.part(); m.cyl(x, y, z - 0.20 * s, z - 0.14 * s, 0.13 * s, gold(3.8), n=7)
    m.part(); m.cyl(x, y, z + 0.13 * s, z + 0.18 * s, 0.13 * s, gold(4.4), n=7)
    return m


# ---------------------------------------------------------------- a house that wears a hood
HOODS = (('fig', 'cream', CYAN, 1), ('lapis', 'sandstone', WARM, -1), ('green', 'limewash', DUSKLIGHT, 1), ('red', 'cream', CYAN, -1), ('ochre', 'limewash', DUSKLIGHT, 1))


def hut(k=0, shut=False, s=1.0):
    """Round, as high as two of them, and over it a hood with the tip fallen to one side and a lantern on the end of it. Its two windows are close together under the
    rim, and have somebody behind them: a house here looks at whoever looks at it. shut: it has blinked."""
    hood, wall, eye, side = HOODS[k % len(HOODS)]; m = Model()
    r, h = 0.76 * s, 1.50 * s
    body = M(wall, 4.4, m_mottle(6, 0.3)); rim = M(hood, 4.5, None); cloth = M(hood, 3.5, m_mottle(7, 0.4))
    m.part(); m.cyl(0, 0, 0, 0.14, r + 0.07, M('stone', 3.8, m_mottle(5, 0.3)), n=14, cap=M('stone', 4.6))
    m.part(); m.turned(0, 0, [(r, 0.12), (r * 1.03, h * 0.5), (r * 0.96, h)], body, n=14, cap=body)
    # the door: one step, a frame of brass, and a keyhole as big as the handle
    f = -r - 0.05; dw, dh = 0.50 * s, 0.78 * s; dx = -0.20 * s * side
    m.part(); m.box(dx - dw * 0.62, f - 0.10, 0, dx + dw * 0.62, f + 0.14, 0.10, M('stone', 4.6))
    m.part(); m.face(arch(dx, dw + 0.16 * s, 0.08, dh + 0.08 * s), f - 0.03, gold(3.7))
    m.part(); m.face(arch(dx, dw, 0.08, dh), f - 0.06, M('wood', 3.4, m_planks(3, 'v')))
    m.part(); m.face(ring(dx, 0.08 + dh * 0.50, 0.095 * s, 9), f - 0.09, gold(4.8))
    m.part(); m.box(dx - PX * 0.5, f - 0.115, 0.08 + dh * 0.36, dx + PX * 0.5, f - 0.10, 0.08 + dh * 0.58, dark(1.0))
    # the two windows, close together, under the rim
    ex = 0.30 * s * side
    for e in (-0.15, 0.15):
        m.part(); m.face(ring(ex + e * s, h * 0.70, 0.125 * s, 10), f - 0.03, dark(1.2))
        if not shut: m.part(); m.face(ring(ex + e * s, h * 0.70, 0.085 * s, 8), f - 0.06, lit(eye, 3.9))
        else: m.part(); m.box(ex + e * s - 0.085 * s, f - 0.07, h * 0.70 - PX * 0.5, ex + e * s + 0.085 * s, f - 0.05, h * 0.70 + PX * 0.4, lit(eye, 2.2))
    # the hood: a wide rim, and the rest of it gone to one side
    m.part(); m.turned(0, 0, [(r * 1.16, h * 0.93), (r * 1.22, h * 0.99), (r * 1.08, h * 1.07)], rim, n=16, cap=rim)
    pts = [(0, 0, h * 1.03), (0.02 * side, 0, h * 1.24), (0.10 * s * side, 0, h * 1.43), (0.30 * s * side, 0, h * 1.60), (0.58 * s * side, -0.04, h * 1.66), (0.80 * s * side, -0.06, h * 1.55)]
    m.part(); m.limb(pts, [r * 1.06, r * 0.88, r * 0.62, r * 0.37, r * 0.21, r * 0.07], cloth, n=12)
    for q in (1, 2):         # (two bands stitched round it)
        x, _, z = pts[q]; m.part(); m.turned(x, 0, [(r * (1.0, 0.95, 0.65)[q], z - 0.05), (r * (1.0, 0.93, 0.62)[q], z + 0.05)], gold(4.0), n=14)
    tx, tz = pts[-1][0], pts[-1][2]
    m.part(); m.beam((tx, -0.06, tz), (tx, -0.06, tz - 0.16), 0.03, dark(2.2))
    lantern(m, tx, -0.06, tz - 0.36, eye, 0.9 * s)
    m.light(tx, -0.5, tz - 0.3, 2.2, tuple(float(v) for v in np.clip(eye[3] / 255.0, 0, 1)), 0.5)
    return m


# ---------------------------------------------------------------- bells
BELL = [(0.50, 0.00), (0.47, 0.06), (0.36, 0.20), (0.31, 0.42), (0.27, 0.62), (0.17, 0.74), (0.05, 0.79)]


def bell(m, x, y, z, s, swing=0.0, mat=None):
    """One bell, its mouth at z."""
    mat = mat or brz(4.1); dx = math.sin(swing) * s
    m.push(at=(x, y, z + 0.82 * s), ry=math.degrees(swing)); m.push(at=(0, 0, -0.82 * s))
    m.part(); m.cyl(0, 0, -0.10 * s, 0.10 * s, 0.085 * s, dark(2.4), n=7)
    q = 0.42
    m.part(); m.turned(0, 0, [(a * s, b * s) for a, b in BELL], mat, n=16, cap=mat, squash=q)
    m.part(); m.turned(0, 0, [(0.515 * s, 0.0), (0.50 * s, 0.06 * s)], gold(5.3), n=16, squash=q)
    m.part(); m.turned(0, 0, [(0.345 * s, 0.34 * s), (0.335 * s, 0.41 * s)], gold(4.9), n=16, squash=q)
    if s > 1: m.part(); m.turned(0, 0, [(0.325 * s, 0.46 * s), (0.318 * s, 0.50 * s)], M('verdigris', 4.2), n=16, squash=q)
    m.pop(); m.pop()


def great_bell(frame=0):
    """The great bell: as tall as a man, in a frame of beams that has been mended by everybody who ever rang it. 1 and 2 are it going."""
    m = Model(); sw = (0.0, 0.16, -0.16)[frame]; post = M('cedar', 2.9, m_planks(3, 'v')); beam = M('cedar', 3.4, m_planks(3, 'h'))
    for sx in (-1.02, 1.02):
        m.part(); m.box(sx - 0.34, -0.20, 0, sx + 0.34, 0.20, 0.14, M('cedar', 3.4, m_planks(3, 'h')), top=beam)
        m.part(); m.box(sx - 0.10, -0.10, 0.12, sx + 0.10, 0.10, 2.36, post, top=beam)
        m.part(); m.beam((sx * 1.28, -0.02, 0.14), (sx, -0.02, 1.0), 0.10, post)
        m.part(); m.box(sx - 0.13, -0.13, 1.1, sx + 0.13, 0.13, 1.2, gold(3.8))
    m.part(); m.box(-1.26, -0.13, 2.34, 1.26, 0.13, 2.58, beam, top=M('cedar', 4.9, m_planks(3, 'h')))
    m.part(); m.face(ring(0, 2.46, 0.10, 6), -0.15, gold(4.8))
    bell(m, 0, 0, 0.66, 1.72, sw, M('gold', 3.5, m_mottle(6, 0.35), gloss=0.05))
    m.part(); m.beam((0.62, -0.16, 2.34), (0.62 + sw * 0.4, -0.16, 0.66), 0.04, M('straw', 4.4)); m.part(); m.blob(0.62 + sw * 0.4, -0.16, 0.60, 0.07, 0.05, 0.10, M('red', 3.8), n=6, rings=4)
    return m


def bell_row(n=8):
    """One beam on the wall, and every bell a size smaller than the last: a whole tune, hung in order."""
    m = Model(); w = 3.5
    m.part(); m.box(-w / 2 - 0.1, -0.30, 1.92, w / 2 + 0.1, 0, 2.04, M('cedar', 4.2, m_planks(3, 'h')), top=M('cedar', 4.8))
    x = -w / 2 + 0.22
    for k in range(n):
        s = 0.62 - 0.052 * k; x += s * 0.50
        m.part(); m.beam((x, -0.16, 1.95), (x, -0.16, 1.92 - 0.10), 0.03, dark(2.2))
        bell(m, x, -0.16, 1.86 - 0.82 * s, s, 0.0, brz(4.4) if k % 2 == 0 else M('gold', 3.9, None, gloss=0.03))
        x += s * 0.50 + 0.035
    return m


# ---------------------------------------------------------------- keys
def key_solid(m, x, y, z, l, mat, edge, lying=True):
    """One key, its bow to the left, l long, flat against the wall at y."""
    r = l * 0.155
    m.part(); m.face(ring(x - l / 2 + r, z, r, 14), y - 0.02, edge); m.part(); m.face(ring(x - l / 2 + r, z, r * 0.80, 14), y - 0.05, mat)
    for a in (0, TAU / 3, 2 * TAU / 3):       # (three holes in the bow, like a face with its mouth open)
        m.part(); m.face(ring(x - l / 2 + r + math.cos(a + math.pi / 2) * r * 0.42, z + math.sin(a + math.pi / 2) * r * 0.42, r * 0.21, 7), y - 0.08, dark(1.2))
    t = l * 0.036
    m.part(); m.box(x - l / 2 + r * 1.9, y - 0.07, z - t, x + l / 2, y, z + t, mat, top=edge)
    for q, h in ((0.30, 0.10), (0.385, 0.145), (0.46, 0.075)):
        m.part(); m.box(x + l * q - l * 0.026, y - 0.07, z - t - l * h, x + l * q + l * 0.026, y, z - t, mat, top=edge)
    for q in (-0.15, 0.02):
        m.part(); m.box(x + l * q - 0.03, y - 0.10, z - t - 0.03, x + l * q + 0.03, y, z + t + 0.03, edge)


def giant_key():
    """The first key anybody in the wall ever cut, hung over the hearth on two chains. It is as long as the man who cut it was tall, twice over. It opens nothing. It was for practice."""
    m = Model(); l = 3.5; z = 1.52
    for x in (-0.85, 0.75):
        for q in range(6): m.part(); m.box(x - 0.03, -0.06, z + 0.16 + q * 0.13, x + 0.03, -0.03, z + 0.24 + q * 0.13, M('iron', 3.2 + 0.8 * (q % 2)))
    key_solid(m, 0, -0.04, z, l, M('gold', 3.8, m_mottle(6, 0.3), gloss=0.03), gold(5.0))
    return m


def key_board(k=0):
    """A board of pegs from one end to the other, and a key on nearly every one."""
    m = Model(); w = 2.3; rng = np.random.default_rng(40 + k)
    m.part(); m.box(-w / 2, -0.05, 0.78, w / 2, 0, 2.06, M('wood', 3.3, m_planks(4, 'h')), top=M('wood', 4.6))
    m.part(); m.box(-w / 2 - 0.05, -0.08, 2.02, w / 2 + 0.05, 0, 2.12, M('wood', 4.4))
    for row in range(3):
        for c in range(8):
            if rng.random() < 0.12: continue
            x = -w / 2 + 0.20 + c * 0.272; z = 1.92 - row * 0.41; mat = (gold(4.4), brz(4.4), M('iron', 4.0), M('verdigris', 4.0))[rng.integers(0, 4)]; l = rng.uniform(0.20, 0.30)
            m.part(); m.face(ring(x, z, 0.065, 8), -0.09, mat); m.part(); m.face(ring(x, z, 0.028, 5), -0.11, dark(1.4))
            m.part(); m.box(x - PX * 0.45, -0.10, z - 0.06 - l, x + PX * 0.45, -0.07, z - 0.05, mat); m.part(); m.box(x, -0.10, z - 0.06 - l, x + 0.085, -0.07, z - 0.02 - l, mat)
    return m


def key_wheel(frame=0):
    """A stone that goes round, a treadle under it, and a key held to it: where the sparks come from."""
    m = Model(); wood = M('wood', 4.0, m_planks(3, 'v'))
    for x in (-0.40, 0.40):
        m.part(); m.beam((x, 0.16, 0), (x * 0.72, 0, 0.86), 0.09, wood); m.part(); m.beam((x, -0.20, 0), (x * 0.72, 0, 0.86), 0.09, wood)
    m.part(); m.box(-0.34, -0.26, 0.02, 0.34, -0.06, 0.07, M('wood', 4.6, m_planks(3, 'h')))
    m.push(at=(0, -0.09, 0.86), rx=90)
    m.part(); m.prism([(math.cos(a) * 0.40, math.sin(a) * 0.40) for a in np.linspace(0, TAU, 18, endpoint=False)], 0, 0.18, M('stone', 3.4), top=M('stone', 4.6, m_mottle(4, 0.5)))
    a = frame * TAU / 12
    m.part(); m.prism([(math.cos(a) * 0.28 + math.cos(b) * 0.05, math.sin(a) * 0.28 + math.sin(b) * 0.05) for b in np.linspace(0, TAU, 6, endpoint=False)], 0.18, 0.20, M('stone', 2.6), top=M('stone', 2.6))
    m.part(); m.prism([(math.cos(b) * 0.09, math.sin(b) * 0.09) for b in np.linspace(0, TAU, 8, endpoint=False)], 0.18, 0.24, gold(3.6), top=gold(4.8))
    m.pop()
    for q in range(4):       # sparks off its top, to the right
        t = ((frame + q * 1.3) % 4) / 4.0
        m.part(); m.blob(0.22 + 0.62 * t, -0.30, 1.24 + 0.42 * t - 0.85 * t * t, 0.035, 0.03, 0.035, lit(WARM, 4.6 - 1.6 * t), n=5, rings=3)
    m.light(0.3, -0.4, 1.3, 2.0, (1.0, 0.78, 0.42), 0.5)
    return m


# ---------------------------------------------------------------- the pearl, the glass
def great_pearl(frame=0):
    """A pearl as big as a cart's wheel, in three claws of gold. It does not touch them."""
    m = Model(); up = (0.0, 0.03, 0.06, 0.03)[frame % 4]
    m.part(); m.turned(0, 0, [(0.66, 0), (0.66, 0.16)], M('lapis', 3.2), n=16, cap=M('lapis', 4.2), squash=0.55); m.part(); m.turned(0, 0, [(0.50, 0.14), (0.50, 0.26)], gold(3.6), n=16, cap=gold(4.6), squash=0.55)
    for a in (-2.35, -0.79, 1.57):
        c, s = math.cos(a), math.sin(a); m.part()
        m.limb([(c * 0.34, s * 0.16, 0.24), (c * 0.66, s * 0.26, 0.58), (c * 0.82, s * 0.30, 1.00), (c * 0.72, s * 0.26, 1.40)], [0.085, 0.075, 0.06, 0.02], gold(4.4), n=7)
    z = 1.16 + up
    m.part()          # (round to look at, and all one piece: rounds of it, each a little nearer and a little lighter, and where the light sits on it)
    for r, tone in ((0.66, 2.2), (0.60, 2.9), (0.49, 3.5), (0.35, 4.1), (0.20, 4.7)):
        m.face(ring((0.66 - r) * -0.40, z + (0.66 - r) * 0.40, r, 28), -0.30 - (0.66 - r) * 0.4, lit(PEARL, tone))
    m.light(0, -0.6, z, 3.6, (0.80, 0.90, 1.0), 0.75)
    return m


def great_glass(frame=0, turn=0.0):
    """The glass of the Hour Room: two bulbs as big as barrels between two plates of brass, three posts, and a minute of sand going from one to the other.
    frame: the sand as it runs (four of them); turn: how far over it has been turned (0 to 1: half a turn)."""
    m = Model(); cz = 1.56
    for sx in (-0.86, 0.86):                                    # what it is hung in
        m.part(); m.box(sx - 0.22, -0.22, 0, sx + 0.22, 0.22, 0.12, M('cedar', 3.6, m_planks(3, 'h')), top=M('cedar', 4.6)); m.part(); m.box(sx - 0.07, -0.08, 0.1, sx + 0.07, 0.08, cz + 0.16, M('cedar', 4.2, m_planks(3, 'v')), top=M('cedar', 5.0))
        m.part(); m.face(ring(sx, cz, 0.11, 8), -0.11, gold(4.8))
    m.push(at=(0, 0, cz), ry=180.0 * turn)
    glass = Mat(hexes('#22385c', '#3a5c86', '#6690b4', '#9cc2d8', '#d2ecf4', '#ffffff'), 2.5, None); sand = Mat(hexes('#5a3414', '#8f5a20', '#c68a34', '#e8b858', '#f8dc90', '#fff6cc'), 3.3, m_mottle(3, 0.5))
    prof = [(0.10, 0.0), (0.24, 0.16), (0.46, 0.40), (0.55, 0.66), (0.52, 0.90), (0.44, 1.04)]
    for sg in (-1, 1):
        m.part(); m.turned(0, 0, [(a, b * sg) for a, b in (prof if sg > 0 else prof[::-1])], glass, n=18, squash=0.30)
        m.part(); m.turned(0, 0, [(0.66, sg * 1.10 - 0.07), (0.66, sg * 1.10 + 0.07)], M('cedar', 3.2, m_planks(3, 'h')), n=18, cap=M('cedar', 4.4), squash=0.30); m.part(); m.turned(0, 0, [(0.69, sg * 1.10 - 0.03), (0.69, sg * 1.10 + 0.03)], gold(4.9), n=18, squash=0.30)
    for a in (-2.6, -0.54, 1.57):
        m.part(); m.beam((math.cos(a) * 0.62, math.sin(a) * 0.18, -1.05), (math.cos(a) * 0.62, math.sin(a) * 0.18, 1.05), 0.055, gold(4.4))
    # the sand: what is left above, what has come down, and the thread between (laid on the front of the glass, as a picture of it is)
    y = -0.20
    m.part(); m.face([(-0.10, 0.10), (0.10, 0.10), (0.34, 0.40), (0.38, 0.52), (-0.38, 0.52), (-0.34, 0.40)], y, sand)
    m.part(); m.face([(-0.44, -0.98), (0.44, -0.98), (0.48, -0.84), (0.30, -0.66), (0.0, -0.50), (-0.30, -0.66), (-0.48, -0.84)], y, sand)
    if turn in (0.0, 1.0):
        for q in range(5):
            zz = 0.06 - ((q + (frame % 4) / 4.0) % 5) * 0.12; m.part(); m.box(-PX * 0.5, y - 0.02, zz - 0.045, PX * 0.5, y, zz + 0.035, Mat(sand.ramp, 4.6, None))
    m.part(); m.face([(-0.36, 0.56), (-0.28, 0.56), (-0.33, 0.92), (-0.39, 0.90)], y - 0.02, Mat(glass.ramp, 4.9, None)); m.part(); m.face([(-0.38, -0.34), (-0.32, -0.32), (-0.44, -0.56), (-0.48, -0.56)], y - 0.02, Mat(glass.ramp, 4.6, None))
    m.pop()
    return m


# ---------------------------------------------------------------- stone ones, and what runners run with
def statue(side=1, lit_=True):
    """One of them in stone, as tall as a doorway: hands folded over the foot of a staff, hood forward, and in the hood two lights that are older than the stone."""
    m = Model(); st = M('basalt', 4.3, m_mottle(6, 0.5)); hi = M('basalt', 5.2); dk = dark(1.0)
    m.part(); m.box(-0.60, -0.50, 0, 0.60, 0.40, 0.24, M('stone', 3.6, m_mottle(5, 0.3)), top=M('stone', 4.6))
    m.part(); m.turned(0, 0, [(0.54, 0.22), (0.50, 0.60), (0.40, 1.20), (0.43, 1.56), (0.36, 1.78)], st, n=14, cap=st)
    for x in (-0.30, -0.10, 0.12, 0.30): m.part(); m.beam((x * 1.25, -0.47, 0.26), (x * 0.9, -0.36, 1.10), 0.035, M('basalt', 3.0))          # (folds)
    m.part(); m.limb([(0, 0.02, 1.62), (0, -0.05, 2.02), (0.02 * side, 0.0, 2.36), (0.16 * side, 0.06, 2.66), (0.34 * side, 0.08, 2.74)], [0.47, 0.44, 0.30, 0.14, 0.04], st, n=12)
    m.part(); m.turned(0, -0.06, [(0.50, 1.60), (0.53, 1.68), (0.46, 1.76)], hi, n=14)
    m.part(); m.face([(-0.25, 1.78), (0.25, 1.78), (0.29, 2.00), (0.18, 2.22), (0, 2.30), (-0.18, 2.22), (-0.29, 2.00)], -0.50, dk)
    for e in (-0.115, 0.115): m.part(); m.face(ring(e, 2.00, 0.062, 7), -0.53, lit(DUSKLIGHT, 4.4) if lit_ else M('basalt', 2.4))
    sx = 0.52 * side
    m.part(); m.beam((sx, -0.44, 0.22), (sx, -0.40, 2.10), 0.07, M('basalt', 3.4)); m.part(); m.limb([(sx, -0.40, 2.08), (sx + 0.10 * side, -0.40, 2.26), (sx + 0.28 * side, -0.42, 2.22)], [0.04, 0.04, 0.03], M('basalt', 3.8), n=6)
    lantern(m, sx + 0.28 * side, -0.42, 1.96, DUSKLIGHT, 1.3)
    m.part(); m.blob(sx * 0.86, -0.42, 1.28, 0.11, 0.09, 0.09, hi, n=8, rings=5)
    m.light(sx + 0.28 * side, -0.7, 1.9, 2.6, (0.72, 0.52, 1.0), 0.6)
    return m


def orb_rack(frame=0):
    """Six cups in two rows, and in each of them a spark that is not out on an errand."""
    m = Model(); w = 1.9; wood = M('wood', 3.9, m_planks(3, 'h'))
    for x in (-w / 2, w / 2 - 0.09): m.part(); m.box(x, 0, 0, x + 0.09, 0.42, 1.66, M('wood', 3.5, m_planks(3, 'v')), top=M('wood', 4.8))
    for k, z in enumerate((0.52, 1.18)):
        m.part(); m.box(-w / 2, 0, z - 0.07, w / 2, 0.42, z, wood, top=M('wood', 4.8))
        for q in range(3):
            x = -0.56 + q * 0.56; m.part(); m.cyl(x, 0.18, z, z + 0.09, 0.15, gold(3.8), n=9, cap=gold(4.6), r1=0.19)
            if (k, q) == (1, 1): continue                          # (one of them is out)
            o = 0.02 * ((frame + k + q) % 3); m.part(); m.blob(x, 0.16, z + 0.25 + o, 0.17, 0.15, 0.17, lit(CYAN, 3.1 + 0.4 * ((frame + q) % 2)), n=11, rings=7); m.part(); m.blob(x - 0.05, 0.02, z + 0.31 + o, 0.05, 0.03, 0.05, lit(CYAN, 5.0), n=6, rings=4)
    m.light(0, -0.3, 1.1, 3.2, (0.45, 0.95, 1.0), 0.7)
    return m


# ---------------------------------------------------------------- what the lane's sellers stand under, and what hangs in front of a shop that is not there
def awning(k=0):
    """A striped cloth on two poles over a counter, with what is sold under it hanging from its edge: keys at one, wicks and bells at the other."""
    m = Model(); w = 3.7; a, b = (('fig', 'cream'), ('lapis', 'gold'))[k % 2]; n = 8; z1, z0 = 2.52, 2.12
    for x in (-w / 2 + 0.06, w / 2 - 0.06): m.part(); m.box(x - 0.045, -0.74, 0, x + 0.045, -0.65, z0, M('wood', 3.6, m_planks(3, 'v')))
    for q in range(n):
        x0, x1 = -w / 2 + w * q / n, -w / 2 + w * (q + 1) / n; c = M(a if q % 2 == 0 else b, 4.0 if q % 2 == 0 else 4.6)
        m.part(); m.quad((x0, -0.78, z0), (x1, -0.78, z0), (x1, 0, z1), (x0, 0, z1), c, two=True)
        m.part(); m.face([(x0, z0), (x0, z0 - 0.10), ((x0 + x1) / 2, z0 - 0.24), (x1, z0 - 0.10), (x1, z0)][::-1], -0.79, M(a if q % 2 == 0 else b, 3.4 if q % 2 == 0 else 4.0), two=True)
    for q in range(5):
        x = -1.35 + q * 0.675; m.part(); m.beam((x, -0.70, z0), (x, -0.70, z0 - 0.34), 0.025, dark(2.2)); z = z0 - 0.42
        if k % 2 == 0:
            mat = (gold(4.4), brz(4.4), M('iron', 4.2))[q % 3]; m.part(); m.face(ring(x, z, 0.085, 8), -0.72, mat); m.part(); m.box(x - 0.03, -0.73, z - 0.32, x + 0.03, -0.70, z - 0.06, mat); m.part(); m.box(x, -0.73, z - 0.32, x + 0.12, -0.70, z - 0.26, mat)
        elif q % 2: bell(m, x, -0.70, z - 0.16, 0.26)
        else: lantern(m, x, -0.70, z - 0.10, CYAN if q else DUSKLIGHT, 0.95)
    return m


def curtain(frame=0, w=3.0):
    """A curtain from wall to wall of an alcove, patched, and drawn. Somebody is behind it. 0: nobody is; 1: two eyes; 2: the same two, lower."""
    m = Model(); h = 2.05
    m.part(); m.beam((-w / 2 - 0.12, -0.10, h), (w / 2 + 0.12, -0.10, h), 0.07, gold(4.2))
    for x in (-w / 2 - 0.14, w / 2 + 0.14): m.part(); m.blob(x, -0.10, h, 0.08, 0.07, 0.08, gold(4.9), n=8, rings=5)
    n = 15
    for q in range(n):
        x0, x1 = -w / 2 + w * q / n, -w / 2 + w * (q + 1) / n; t = 2.5 + 1.1 * (0.5 + 0.5 * math.sin(q * 2.1)); drop = 0.05 + 0.03 * math.sin(q * 1.7)
        m.part(); m.face([(x0, drop), (x1, drop), (x1, h - 0.02), (x0, h - 0.02)], -0.08 - 0.03 * (q % 2), M('fig', t, m_mottle(8, 0.25)))
    for (x, z, c) in ((-0.95, 0.62, 'ochre'), (0.98, 1.20, 'lapis'), (0.42, 0.40, 'red')):
        m.part(); m.face([(x - 0.17, z - 0.15), (x + 0.15, z - 0.17), (x + 0.18, z + 0.14), (x - 0.14, z + 0.17)], -0.14, M(c, 3.9))
    if frame:
        z = (0, 1.16, 0.74)[frame]; m.part(); m.face([(-0.10, z - 0.26), (0.34, z - 0.26), (0.40, z), (0.30, z + 0.24), (-0.06, z + 0.24), (-0.16, z)], -0.15, dark(0.8))
        for x in (0.02, 0.22): m.part(); m.face(ring(x, z, 0.062, 7), -0.17, lit(CYAN, 4.2))
    return m


def promises(k=0):
    """A wall of promises: slips of paper pinned three deep, each with a seal, in hands nobody has now."""
    m = Model(); rng = np.random.default_rng(90 + k); w = 2.6
    for i in range(34):
        x, z = rng.uniform(-w / 2, w / 2), rng.uniform(0.66, 2.16); a = rng.uniform(-0.22, 0.22); s = rng.uniform(0.15, 0.23); hh = s * rng.uniform(1.0, 1.5); c, sn = math.cos(a), math.sin(a); y = -0.02 - 0.004 * i
        p = [(x + (u * c - v * sn), z + (u * sn + v * c)) for u, v in ((-s, -hh), (s, -hh), (s, hh), (-s, hh))]
        m.part(); m.face(p, y, M(('cream', 'linen', 'bone', 'straw')[rng.integers(0, 4)], rng.uniform(3.7, 5.0)))
        m.part(); m.face([(x + (u * c - v * sn), z + (u * sn + v * c)) for u, v in ((-s * 0.6, hh * 0.22), (s * 0.6, hh * 0.22), (s * 0.6, hh * 0.42), (-s * 0.6, hh * 0.42))], y - 0.002, M('dark', 3.0))
        if rng.random() < 0.7: m.part(); m.face(ring(x + s * 0.4 * c, z - hh * 0.5, 0.055, 6), y - 0.003, M(('red', 'fig', 'gold')[rng.integers(0, 3)], 4.0))
    return m


# ---------------------------------------------------------------- what is not always there: shadow fog, and a stair that has come down
from forge import fbm


def shade_bank(k):
    """A bank of shadow fog (pixels, 104 by 68): folds of dark over dark, violet along the top of each where a lamp would find it, and ragged at the edge."""
    w, h = 104, 68; yy, xx = np.mgrid[0:h, 0:w].astype(float); r = np.random.default_rng(830 + k); v = np.zeros((h, w)); lit_ = np.zeros((h, w))
    thin = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[yy.astype(int) % 4, xx.astype(int) % 4] / 16.0 + 1 / 32.0
    for i in range(11):
        a = i / 10.0; cx = 22 + 60 * a; cy = h * 0.55 + 7 * math.sin(a * 7 + k * 2.1) - 8 * math.sin(a * math.pi) * r.uniform(0.4, 1.1); rr = 10 + 7 * math.sin(a * math.pi) + r.uniform(0, 4)
        d = np.hypot(xx - cx, (yy - cy) * 1.2) / rr; new = 1.25 - d; on = new > v
        v = np.maximum(v, new); lit_ = np.where(on, np.clip((cy - yy) / rr * 1.15 + 0.25, 0, 1), lit_)
    v += (fbm(xx / 8.0, yy / 4.5, 190 + k, 3) - 0.5) * 0.6 * np.clip(v * 3, 0, 1)
    lev = np.clip(np.floor(v * 3.1 + (thin - 0.5) * 0.9), 0, 3).astype(int); a = np.array([0, 128, 214, 250])[lev]
    a[:2] = 0; a[-2:] = 0; a[:, :2] = 0; a[:, -2:] = 0
    tone = np.clip(np.floor(lit_ * 2.6 + (fbm(xx / 12.0, yy / 6.0, 160 + k, 2) - 0.5) * 1.3 + (thin - 0.5) * 0.7 + 0.45), 0, 3).astype(int)
    out = np.zeros((h, w, 4), np.uint8); out[..., :3] = np.array([(15, 10, 30), (29, 20, 56), (49, 34, 90), (80, 58, 134)], np.uint8)[tone]; out[..., 3] = a
    return out


def fallen_stair(ground, normals, X, Y, rows):
    """A stair in a wall, as it is when it is not there. rows: (top, end) of each step in the wall's picture, from the lowest up, measured from the wall's foot at (X, Y).
    Gives for every step: what covers it (the dark behind, and a broken end left in the wall on either side), and the step itself, out of the same stone, lying askew."""
    r = np.random.default_rng(7); W = 40; x0 = X - W // 2; flat = (128, 128, 255, 1); got = []
    for k, (top, end) in enumerate(rows):
        H = end - top; was = ground[Y + top:Y + end, x0:x0 + W].copy(); gap = np.zeros((H, W, 4), np.uint8); a, b = int(r.integers(4, 8)), int(r.integers(4, 8))
        for q in range(H):
            a, b = int(np.clip(a + r.integers(-1, 2), 2, 9)), int(np.clip(b + r.integers(-1, 2), 2, 9))
            gap[q, a:W - b] = (12, 7, 17, 255); gap[q, a] = gap[q, W - b - 1] = (46, 33, 40, 255)
        lean = (0.16, -0.20, -0.11, 0.24)[k]; L = W - 12; rise = int(abs(lean) * L) + 1; slab = np.zeros((H + rise + 4, L + 2, 4), np.uint8)
        for c in range(L):
            dy = 1 + int(round(lean * c if lean > 0 else -lean * (L - 1 - c)))
            if abs(c - L * 0.45) < 1 and k % 2: dy += 1                                  # (cracked across, two of them)
            slab[dy:dy + H, c + 1] = was[:, 6 + c]; slab[dy + H:dy + H + 2, c + 1] = (70, 52, 58, 255)
        on = slab[..., 3] > 0; edge = np.zeros_like(on)
        for (dy, dx) in ((1, 0), (-1, 0), (0, 1), (0, -1)): edge |= np.roll(np.roll(on, dy, 0), dx, 1)
        slab[edge & ~on] = (20, 12, 26, 255); got.append((gap, slab))
    return got


def curtain_aside(w=3.0):
    """The same curtain with nobody behind it any more: gathered to either side of what it was in front of."""
    m = Model(); h = 2.05
    m.part(); m.beam((-w / 2 - 0.12, -0.10, h), (w / 2 + 0.12, -0.10, h), 0.07, gold(4.2))
    for x in (-w / 2 - 0.14, w / 2 + 0.14): m.part(); m.blob(x, -0.10, h, 0.08, 0.07, 0.08, gold(4.9), n=8, rings=5)
    for sd in (-1, 1):
        for q in range(5):
            x0, x1 = sd * (w / 2 - 0.34 * q / 5.0), sd * (w / 2 - 0.34 * (q + 1) / 5.0); a, b = min(x0, x1), max(x0, x1); t = 2.4 + 1.3 * (0.5 + 0.5 * math.sin(q * 2.4)); drop = 0.05 + 0.03 * (q % 2)
            m.part(); m.face([(a, drop), (b, drop), (b - sd * 0.02, 1.05), (b, h - 0.02), (a, h - 0.02), (a - sd * 0.02, 1.05)], -0.09 - 0.03 * (q % 2), M('fig', t, m_mottle(8, 0.25)))
        m.part(); m.face([(sd * (w / 2 + 0.01) - 0.02, 0.98), (sd * (w / 2 - 0.36) + 0.02, 0.98), (sd * (w / 2 - 0.36) + 0.02, 1.10), (sd * (w / 2 + 0.01) - 0.02, 1.10)][::sd], -0.15, gold(4.4))
    return m
