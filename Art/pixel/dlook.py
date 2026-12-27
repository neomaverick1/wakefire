"""How the dungeons look underfoot and round the edges.

The rock a room is cut out of: a course of dressed stone along every edge of the floor, and behind it the living
rock (or, in the ziggurat, the mud brick it is built of), going back into the dark. The floor: a kerb that follows the
room's own shape, bands let into it, a field inside them that belongs to that one dungeon. And what four hundred years
have done to all of it: the way worn between two doors, sand blown in, damp, soot, cracks, plaster come off the walls.

dkit.Floor calls rock() and floor() for every room while a floor is laid. A map calls the rest itself, for the rooms that
want it, between lay() and bake(); every place is given in pixels from the room's corner, as everywhere in the kit."""
import math
import numpy as np
from scipy import ndimage
from forge import hash2, fbm

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0

# what each kind of dungeon is made of: the course round the floor (ramp, tone, length of a stone), the line on its
# inner lip (ramp, tone), and what is behind it (what it is, ramp, how light it is where it starts, how far it can be seen)
ROCK = {
    'temple': {'cope': ('wall', 3.3, 22), 'lip': ('gold', 3.4), 'back': ('brick', 'brick', 2.5, 30)},
    'tomb': {'cope': ('flag', 3.1, 24), 'lip': ('gold', 3.1), 'back': ('rock', 'basalt', 3.9, 30)},
    'crypt': {'cope': ('flag', 2.7, 20), 'lip': ('flag', 4.2), 'back': ('rock', 'basalt', 3.7, 28)},
    'barrow': {'cope': ('tile', 3.2, 16), 'lip': ('pale', 2.9), 'back': ('earth', 'earth', 2.2, 26)},
}
COPE = 11                                     # how wide that course is


class Patch:
    """A window on a Terrain, a room's worth of it, to paint in without going over the whole map each time."""
    def __init__(self, T, x0, y0, x1, y1):
        self.T = T
        x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(T.W, int(x1)), min(T.H, int(y1))
        self.x0, self.y0 = x0, y0
        self.s = (slice(y0, y1), slice(x0, x1))
        self.Y, self.X = np.mgrid[y0:y1, x0:x1]
        self.H, self.W = self.Y.shape
        self.dither = BAYER[self.Y % 4, self.X % 4]

    def rect(self, x0, y0, x1, y1):
        """Map pixels in, a mask of this window out."""
        return (self.X >= x0) & (self.X < x1) & (self.Y >= y0) & (self.Y < y1)

    def put(self, mask, ramp, tone, hgt=None):
        T = self.T
        rid, tn, hg, sh = T.rid[self.s], T.tone[self.s], T.hgt[self.s], T.shade[self.s]
        rid[mask] = T.ramp(ramp)
        tn[mask] = tone[mask] if isinstance(tone, np.ndarray) else tone
        if hgt is not None:
            hg[mask] = hgt[mask] if isinstance(hgt, np.ndarray) else hgt
        sh[mask] = 0

    def add(self, mask, dt):
        self.T.tone[self.s][mask] += dt[mask] if isinstance(dt, np.ndarray) else dt

    def lift(self, mask, dh):
        self.T.hgt[self.s][mask] += dh[mask] if isinstance(dh, np.ndarray) else dh

    def noise(self, sx, sy, seed, oct_=2):
        return fbm(self.X / sx, self.Y / sy, self.T.seed + seed, oct_)

    def rnd(self, i, j, seed):
        return hash2(i, j, self.T.seed + seed)


def room_patch(T, rm):
    return Patch(T, rm.ox, rm.oy, rm.ox + rm.w, rm.oy + rm.h)


def floor_of(P, rm, EW=16, NW=48, SW=16):
    """The room's floor as a mask of its patch."""
    if rm.floor:
        fm = np.zeros((P.H, P.W), bool)
        for (x0, y0, x1, y1) in rm.floor:
            fm |= P.rect(rm.ox + x0, rm.oy + y0, rm.ox + x1, rm.oy + y1)
        return fm
    return P.rect(rm.ox + EW, rm.oy + NW, rm.ox + rm.w - EW, rm.oy + rm.h - SW)


def _runs(P, mask):
    """For every pixel of a band that goes round something: does the band run up the picture there (else across it)?"""
    d = ndimage.gaussian_filter(mask.astype(float), 3.0)
    gy, gx = np.gradient(d)
    return np.abs(gx) > np.abs(gy)


def inside(mask):
    """How many pixels in from its edge each pixel of a shape is, counted square, so a line at one depth turns its
    corners the way a mason does."""
    return ndimage.distance_transform_cdt(np.pad(mask, 1), 'chessboard')[1:-1, 1:-1]


# ------------------------------------------------------------------ the rock
def rock(T, rm, tops, gaps, style, seed):
    """Everything in a room that is neither floor nor doorway (tops, a mask of the whole map)."""
    P = room_patch(T, rm)
    k = ROCK[style]
    tp = tops[P.s]
    if not tp.any():
        return
    fm = floor_of(P, rm)
    # the course goes round the floor, not round the doorways cut through it, and it turns its corners cut
    near = np.where(fm, 0.0, ndimage.distance_transform_cdt(~fm, 'taxicab').astype(float))
    cheb = np.where(fm, 0.0, ndimage.distance_transform_cdt(~fm, 'chessboard').astype(float))
    d = np.maximum(cheb, near * 0.72)
    ns = _runs(P, fm)
    ramp, base, L = k['cope']
    cope = tp & (d <= COPE)
    run = np.where(ns, P.Y, P.X)
    stone = np.floor_divide(run + 7 * ns, L)
    tone = base + (P.rnd(stone, ns.astype(int) * 3 + 1, seed) - 0.5) * 0.9 + np.round((P.noise(9.0, 9.0, seed + 3) - 0.5) * 2.0) * 0.35
    P.put(cope, ramp, tone, 2.6)
    joint = cope & (np.mod(run + 7 * ns, L) == L - 1)
    P.put(joint, ramp, base - 1.7, 1.2)
    chip = cope & (P.rnd(stone, 9, seed + 5) > 0.8) & (np.mod(run + 7 * ns, L) < 3) & (d >= COPE - 2)
    P.put(chip, 'basalt', 1.0, 0.4)
    # its outer edge in shade, its inner lip a line of something better
    P.put(cope & (d > COPE - 1), ramp, base - 1.5, 1.4)
    lr, lt = k['lip']
    P.put(tp & (d <= 2) & (d > 1), lr, lt, 3.0)
    P.put(tp & (d <= 1), ramp, base - 1.3, 2.0)
    # and behind it what the room is cut out of, until it cannot be seen
    kind, bramp, b0, reach = k['back']
    back = tp & (d > COPE)
    far = (d - COPE) / float(reach)
    big = P.noise(17.0, 11.0, seed + 11); mid = P.noise(6.0, 5.0, seed + 12)
    fall = b0 * (1.0 - far) + (big - 0.5) * 2.6 * np.clip(1.15 - far, 0, 1) - 0.35
    if kind == 'brick':
        row = P.Y // 5; col = (P.X + (row % 2) * 6) // 12
        j = (P.Y % 5 == 4) | ((P.X + (row % 2) * 6) % 12 == 11)
        fall = fall + (P.rnd(col, row, seed + 13) - 0.5) * 1.5 - 1.3 * j
        gone = P.rnd(col, row, seed + 14) < np.clip(far * 1.3 - 0.1, 0, 1)
        fall = np.where(gone, fall - 1.6, fall)
    elif kind == 'rock':
        crack = np.abs(P.noise(13.0, 10.0, seed + 15) - 0.5) < 0.022
        fall = fall + np.round((mid - 0.5) * 3.0) * 0.5 - 1.5 * crack
    else:                                      # earth, with stones in it and roots through it
        fall = fall + (mid - 0.5) * 1.6
        peb = P.rnd(P.X // 3, P.Y // 3, seed + 16) > 0.93
        fall = fall + 1.1 * peb
        root = (np.abs(P.noise(7.0, 38.0, seed + 17) - 0.5) < 0.02) & (far < 0.8)
        fall = np.where(root, fall + 0.9, fall)
    lev = np.floor(np.clip(fall, 0, 6) + P.dither * 0.95)
    dark = back & ((lev < 1) | (far >= 1.0))
    P.put(back, bramp, lev, np.clip(1.0 - far, 0, 1) * 1.6)
    P.put(dark, 'basalt', 0.0, 0.0)
    P.put(back & (d <= COPE + 1.5), 'basalt', 0.0, 0.0)          # the shadow behind the course


# ------------------------------------------------------------------ the floors
def _course(P, band, ramp, base, L, seed, jitter=0.8, ns=None, hgt=1.2, joint=-1.8):
    """A run of long stones round the edge of a floor."""
    run = np.where(ns, P.Y, P.X)
    stone = np.floor_divide(run + 5 * ns, L)
    tone = base + (P.rnd(stone, ns.astype(int) + 4, seed) - 0.5) * jitter + np.round((P.noise(10.0, 10.0, seed + 2) - 0.5) * 2.0) * 0.3
    P.put(band, ramp, tone, hgt)
    P.put(band & (np.mod(run + 5 * ns, L) == L - 1), ramp, base + joint, 0.3)


def floor(T, rm, style, seed, plain=False):
    """Pave a room: the kerb, the bands and the field of its kind of dungeon, as much of them as it has room for."""
    P = room_patch(T, rm)
    fm = floor_of(P, rm)
    e = inside(fm)
    half = int(e.max())
    ns = _runs(P, fm)
    wide, some = half >= 52 and not plain, half >= 26
    X, Y = P.X, P.Y
    FIELD[style](P, np.ones_like(fm), seed, wide)                 # (under everything, so a doorway is never bare)
    if style == 'temple':
        if wide:
            _course(P, fm & (e <= 9), 'pale', 3.0, 24, seed + 1, ns=ns)
            P.put(fm & (e == 10), 'gold', 2.9, 1.6)
            band = fm & (e >= 11) & (e <= 17)
            run = np.where(ns, Y, X)
            P.put(band, 'lapis', 2.7 + (P.rnd(run // 7, ns.astype(int), seed + 5) - 0.5) * 0.7 - 0.9 * (np.mod(run, 7) == 6), 1.2)
            # a rosette every so often along it: four gold petals round a white eye
            u = np.mod(run, 28) - 14; v = e - 14
            P.put(band & (np.abs(u) + np.abs(v) <= 2) & (np.abs(u) + np.abs(v) > 0), 'gold', 3.5, 1.8)
            P.put(band & (u == 0) & (v == 0), 'pale', 5.0, 2.0)
            P.put(fm & (e == 18), 'gold', 2.9, 1.6)
            P.put(fm & (e == 19), 'tile', 1.2, 0.0)
        elif some:
            _course(P, fm & (e <= 6), 'pale', 2.9, 20, seed + 1, ns=ns)
            P.put(fm & (e == 7), 'gold', 2.8, 1.5)
            P.put(fm & (e == 8), 'lapis', 2.6, 1.2); P.put(fm & (e == 9), 'lapis', 3.4, 1.2)
            P.put(fm & (e == 10), 'tile', 1.2, 0.0)
    elif style == 'tomb':
        if wide:
            _course(P, fm & (e <= 9), 'basalt', 4.9, 26, seed + 1, ns=ns)
            P.put(fm & (e == 10), 'gold', 2.7, 1.6)
            band = fm & (e >= 11) & (e <= 17)
            run = np.where(ns, Y, X)
            tooth = np.abs(np.mod(run, 12) - 6) < (e - 10) * 0.86
            P.put(band, 'carpet', 2.0, 1.0); P.put(band & tooth, 'lapis', 2.3, 1.1)
            P.put(fm & (e == 18), 'gold', 2.7, 1.6)
            P.put(fm & (e == 19), 'basalt', 1.0, 0.0)
        elif some:
            _course(P, fm & (e <= 6), 'basalt', 4.8, 22, seed + 1, ns=ns)
            P.put(fm & (e == 7), 'gold', 2.6, 1.5)
            P.put(fm & (e == 8), 'basalt', 1.0, 0.0)
    elif style == 'crypt':
        n = 9 if wide else 6 if some else 0
        if n:
            _course(P, fm & (e <= n), 'flag', 3.6, 28, seed + 1, ns=ns, jitter=1.1)
            # a gutter inside it, for the damp to run in
            P.put(fm & (e > n) & (e <= n + 2), 'basalt', 0.7, -0.2)
            P.put(fm & (e == n + 3), 'flag', 4.3, 1.4)
            wet = fm & (e > n) & (e <= n + 2) & (P.noise(16.0, 16.0, seed + 6) > 0.56)
            P.put(wet, 'water', 1.6 + 1.4 * (P.rnd(X // 2, Y, seed + 7) > 0.85), 0.0)
    elif style == 'barrow':
        n = 8 if some else 5
        run = np.where(ns, Y, X)
        P.put(fm & (e <= n), 'tile', 3.1 + (P.rnd(run // 4, ns.astype(int), seed + 3) - 0.5) * 1.1, 1.2)
        P.put(fm & (e <= n) & (np.mod(run, 4) == 3), 'tile', 1.5, 0.2)
        P.put(fm & (e == n + 1), 'tile', 1.2, 0.0)
    # the foot of the walls: a hand of dust that no broom has ever got out
    grime = fm & (e <= 5) & (P.noise(12.0, 12.0, seed + 21) > 0.52)
    P.add(grime, -0.6)


def field_temple(P, m, seed, wide):
    """Eight-sided tiles of fired clay, a small blue one set where four of them meet."""
    X, Y, s = P.X, P.Y, 24
    a, b = np.mod(X, s), np.mod(Y, s)
    ix, iy = X // s, Y // s
    near = np.minimum(a, s - 1 - a) + np.minimum(b, s - 1 - b)         # how far from the nearest crossing of the grid
    cx, cy = (X + s // 2) // s, (Y + s // 2) // s                        # which crossing that is
    dot = near <= 5
    tone = 3.45 + (P.rnd(ix, iy, seed) - 0.5) * 1.0 + np.round((P.noise(40.0, 40.0, seed + 2) - 0.5) * 2.4) * 0.4
    P.put(m, 'tile', tone, 1.0)
    edge = ((a == s - 1) | (b == s - 1)) & ~dot
    P.put(m & edge, 'tile', 1.5, 0.0)
    P.put(m & (near == 6), 'tile', 1.5, 0.0)
    P.put(m & dot, 'lapis', 2.6 + (P.rnd(cx, cy, seed + 4) - 0.5) * 1.3, 1.1)
    gold = dot & (near <= 1) & (np.mod(cx + cy, 3) == 0)
    P.put(m & gold, 'gold', 3.2, 1.4)
    # a tile gone here and there, and the bed it was laid in
    gone = (P.rnd(ix, iy, seed + 8) > 0.988) & ~dot & ~edge & (near > 6)
    P.put(m & gone, 'earth', 2.2 + np.round((P.noise(4.0, 3.0, seed + 9) - 0.5) * 4) * 0.4, 0.1)
    P.put(m & gone & ((a <= 1) | (b <= 1)), 'earth', 1.0, 0.0)
    hv = P.rnd(ix, iy, seed + 10)
    lean = (P.rnd(ix, iy, seed + 12) - 0.5) * 2.6; at = 5 + P.rnd(ix, iy, seed + 13) * 13
    line = np.abs(a - at - (b - 12) * lean + (P.noise(4.0, 4.0, seed + 11) - 0.5) * 7) < 0.55 * (1 + np.abs(lean) * 0.5)
    P.add(m & (hv > 0.93) & ~dot & ~edge & line, -1.6)


def field_tomb(P, m, seed, wide):
    """Black stone, polished once, in big slabs; and let into it, small and far apart, gold stars. He could not sleep, so he
    had the night put where he could look at it lying down."""
    X, Y = P.X, P.Y
    h, w = 20, 32
    row = Y // h; xx = X + (row % 2) * (w // 2); col = xx // w
    a, b = np.mod(xx, w), np.mod(Y, h)
    tone = 3.05 + (P.rnd(col, row, seed) - 0.5) * 1.1 + np.round((P.noise(46.0, 30.0, seed + 2) - 0.5) * 2.6) * 0.42
    P.put(m, 'basalt', tone, 1.0)
    # the shine that is left on it: a soft streak across the middle of a slab
    shine = (np.abs(b - 6 - (a - w / 2) * 0.12) < 1.4) & (np.abs(a - w / 2) < 9) & (P.rnd(col, row, seed + 5) > 0.55)
    P.add(m & shine, 0.8)
    P.put(m & ((a == w - 1) | (b == h - 1)), 'basalt', 1.1, 0.0)
    # cracks: right across a slab, wandering
    hv = P.rnd(col, row, seed + 7)
    cx = 5 + P.rnd(col, row, seed + 8) * (w - 12) + (P.noise(5.0, 3.0, seed + 9) - 0.5) * 9
    P.put(m & (hv < 0.13) & (np.abs(a - cx) < 0.6), 'basalt', 0.9, 0.0)
    chip = (hv > 0.9) & (a < 4) & (b < 4) & (a + b < 5)
    P.put(m & chip, 'basalt', 1.4, 0.2)
    if wide:
        sx, sy = X // 18, Y // 18
        r1, r2, r3 = P.rnd(sx, sy, seed + 11), P.rnd(sx, sy, seed + 12), P.rnd(sx, sy, seed + 13)
        dx = np.abs(np.mod(X, 18) - (4 + np.floor(r2 * 10))); dy = np.abs(np.mod(Y, 18) - (4 + np.floor(r3 * 10)))
        on = r1 < 0.34
        reach = np.where(r1 < 0.05, 2, np.where(r1 < 0.15, 1, 0))
        star = on & (((dx == 0) & (dy <= reach)) | ((dy == 0) & (dx <= reach)))
        P.put(m & star, 'gold', np.where(dx + dy == 0, 3.6, 2.4), 1.3)


def field_crypt(P, m, seed, wide):
    """Flags, no two alike, laid by watchmen: sunk here, tilted there, a few of them swapped for ones that nearly fit."""
    X, Y = P.X, P.Y
    rows = (13, 16, 12, 15)
    edges = np.cumsum((0,) + rows * 60)
    ri = np.clip(np.searchsorted(edges, Y - P.y0 + 5, side='right') - 1, 0, len(edges) - 2)
    top = edges[ri]; h = np.asarray(rows)[ri % 4]
    b = (Y - P.y0 + 5) - top
    w = 18 + (P.rnd(ri, 3, seed) * 10).astype(int)
    xx = X + (P.rnd(ri, 5, seed) * 30).astype(int); col = xx // w; a = np.mod(xx, w)
    tone = 3.05 + (P.rnd(col, ri, seed + 1) - 0.5) * 1.7 + np.round((P.noise(34.0, 34.0, seed + 2) - 0.5) * 2.8) * 0.45
    tilt = (P.rnd(col, ri, seed + 3) - 0.5) * 1.5
    P.put(m, 'flag', tone + tilt * (a / w - 0.5), 1.0 + (P.rnd(col, ri, seed + 4) - 0.5) * 0.7)
    j = (a == w - 1) | (b == h - 1)
    P.put(m & j, 'flag', 1.1, 0.0)
    moss = j & (P.noise(15.0, 15.0, seed + 6) > 0.57)
    P.put(m & moss, 'moss', 2.4, 0.3)
    creep = (np.minimum(a, w - 1 - a) + np.minimum(b, h - 1 - b) < 4) & (P.noise(11.0, 11.0, seed + 7) > 0.63) & (P.rnd(X, Y, seed + 8) > 0.35)
    P.put(m & creep, 'moss', 2.9 + (P.rnd(X, Y, seed + 9) > 0.7), 0.6)
    hv = P.rnd(col, ri, seed + 10)
    cx = 4 + P.rnd(col, ri, seed + 11) * (w - 9) + (P.noise(4.0, 3.0, seed + 12) - 0.5) * 8
    P.put(m & (hv < 0.2) & (np.abs(a - cx) < 0.6), 'flag', 1.0, 0.0)
    # one gone altogether, and the earth under it
    gone = (hv > 0.965) & ~j
    P.put(m & gone, 'earth', 2.0 + (P.rnd(X, Y, seed + 13) - 0.5) * 1.4, 0.0)


def field_barrow(P, m, seed, wide):
    """Brick laid in a herringbone by two crews of masons, one to each general, who did not speak; and the earth the hill is
    made of coming up through it wherever nobody has walked."""
    X, Y = P.X, P.Y
    s = 4
    k = np.mod(X // s + Y // s, 4); lying = k < 2
    col = np.where(lying, (X // s - Y // s) // 2 * 7 + Y // s, (X // s - Y // s) // 2 * 13 + X // s)
    j = np.where(lying, (Y % s == s - 1) | ((X // s + Y // s) % 2 == 1) & (X % s == s - 1), (X % s == s - 1) | ((X // s + Y // s) % 2 == 1) & (Y % s == s - 1))
    tone = 3.4 + (P.rnd(col, lying.astype(int), seed) - 0.5) * 1.2 + np.round((P.noise(42.0, 42.0, seed + 2) - 0.5) * 2.8) * 0.45
    P.put(m, 'tile', tone, 1.0)
    P.put(m & j, 'tile', 1.4, 0.0)
    up = P.noise(20.0, 17.0, seed + 5) + (P.noise(5.0, 4.0, seed + 6) - 0.5) * 0.16
    lost = (P.rnd(col, lying.astype(int), seed + 7) > 0.35) & (up > 0.725)          # it takes them brick by brick
    P.put(m & ((up > 0.775) | lost), 'soil', 2.3 + (P.noise(3.0, 3.0, seed + 8) - 0.5) * 1.6, 0.4)
    P.add(m & (up > 0.68) & ~lost & (up <= 0.775), -0.6)


FIELD = {'temple': field_temple, 'tomb': field_tomb, 'crypt': field_crypt, 'barrow': field_barrow}


def top(T, rm, mask, style, seed):
    """What a raised floor is paved with: the field of the floor below it, a shade lighter (it is nearer the lamps), inside
    an edge of its own."""
    P = room_patch(T, rm)
    m = mask[P.s]
    if not m.any():
        return
    e = inside(m)
    FIELD[style](P, m, seed, False)
    P.add(m, {'temple': 0.7, 'tomb': 1.0, 'crypt': 0.7, 'barrow': 0.7}[style])
    ns = _runs(P, m)
    ramp, t, line, lt = {'temple': ('pale', 3.7, 'gold', 3.3), 'tomb': ('flag', 3.6, 'gold', 3.0), 'crypt': ('flag', 4.3, 'flag', 2.0),
                         'barrow': ('pale', 3.2, 'tile', 1.6)}[style]
    if int(e.max()) >= 9:
        _course(P, m & (e <= 5), ramp, t, 20, seed + 1, ns=ns)
        P.put(m & (e == 6), line, lt, 1.6)
        P.put(m & (e == 7), 'basalt', 0.9, 0.0)


# ------------------------------------------------------------------ what has happened to it since
def way(F, rm, pts, width=26, seed=3, lift=0.5):
    """The way worn across a floor by everybody who ever crossed it: pts, from the room's corner."""
    P = room_patch(F.T, rm)
    fm = floor_of(P, rm)
    d = np.full((P.H, P.W), 1e9)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        ax, ay, bx, by = ax + rm.ox, ay + rm.oy, bx + rm.ox, by + rm.oy
        vx, vy = bx - ax, by - ay
        t = np.clip(((P.X - ax) * vx + (P.Y - ay) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(P.X - ax - t * vx, P.Y - ay - t * vy))
    k = np.clip(1.25 - d / (width / 2.0) + (P.noise(11.0, 9.0, seed) - 0.5) * 0.9, 0, 1)
    on = fm & (k > 0.15) & (P.T.hgt[P.s] < 2.4)
    tn = P.T.tone[P.s]
    # the stones polished, the joints between them filled with what comes off a sandal
    low = on & (P.T.hgt[P.s] < 0.25)
    tn[low] += (k[low] * 1.1)
    tn[on & ~low] += np.round(k[on & ~low] * lift * 2) / 2


def drift(F, rm, x, y, rx, ry, seed=1, ramp='sand', tone=2.7):
    """Sand (or dust, or earth) that has blown in and stayed: a low heap with a wandering edge, its middle at (x, y)."""
    P = Patch(F.T, rm.ox + x - rx - 8, rm.oy + y - ry - 8, rm.ox + x + rx + 8, rm.oy + y + ry + 8)
    fm = floor_of(P, rm)
    r = np.hypot((P.X - rm.ox - x) / float(rx), (P.Y - rm.oy - y) / float(ry)) + (P.noise(15.0, 9.0, seed) - 0.5) * 1.15 + (P.noise(4.0, 3.0, seed + 7) - 0.5) * 0.3
    on = fm & (r < 1.0)
    rip = np.sin((P.Y + 6 * P.noise(16.0, 16.0, seed + 1)) * 1.1 + P.X * 0.12) > 0.55
    P.put(on, ramp, tone + (1 - r) * 1.3 + 0.5 * rip, (1 - r) * 2.4)
    edge = fm & (r >= 1.0) & (r < 1.12)
    P.add(edge, -0.7)
    fleck = fm & (r >= 1.0) & (r < 1.5) & (P.rnd(P.X, P.Y, seed + 3) < 0.10)
    P.put(fleck, ramp, tone + 0.6, 0.6)


def damp(F, rm, x, y, rx, ry, seed=1, water=True, ramp='water'):
    """Where the wet has come up: dark stone, and a skin of water in the low of it that takes the light."""
    P = Patch(F.T, rm.ox + x - rx - 10, rm.oy + y - ry - 10, rm.ox + x + rx + 10, rm.oy + y + ry + 10)
    fm = floor_of(P, rm)
    r = np.hypot((P.X - rm.ox - x) / float(rx), (P.Y - rm.oy - y) / float(ry)) + (P.noise(12.0, 9.0, seed) - 0.5) * 0.8
    P.add(fm & (r < 1.25), -0.7)
    if water:
        w = fm & (r < 0.78)
        glint = (P.noise(13.0, 3.0, seed + 2) > 0.62) & (P.noise(4.0, 9.0, seed + 5) > 0.42)
        P.put(w, ramp, 0.7 + 0.5 * (r < 0.45) + 1.7 * glint, -1.0 if ramp == 'water' else 0.4)
        rim = fm & (r >= 0.78) & (r < 0.85)
        P.put(rim & np.roll(w, -1, 0), 'basalt', 0.6, 0.2)
        P.put(rim & np.roll(w, 1, 0) & (P.rnd(P.X // 3, 1, seed + 6) > 0.35), ramp, 2.6, 0.0)


def stripe(F, rm, pts, ramp, w=3, seed=1, keep=0.62):
    """A painted line down a floor, most of it still there: pts, from the room's corner."""
    P = room_patch(F.T, rm)
    fm = floor_of(P, rm)
    on = np.zeros((P.H, P.W), bool)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        x0, x1 = sorted((ax, bx)); y0, y1 = sorted((ay, by))
        on |= P.rect(rm.ox + x0 - w // 2, rm.oy + y0 - w // 2, rm.ox + x1 + (w + 1) // 2, rm.oy + y1 + (w + 1) // 2)
    here = fm & on & (P.noise(9.0, 9.0, seed) + (P.rnd(P.X, P.Y, seed + 1) - 0.5) * 0.35 < keep)
    old = P.T.tone[P.s]
    P.put(here, ramp, np.clip(old * 0.75 + 0.3, 0.8, 3.6))


def board(F, rm, x, y, seed=1):
    """A gaming board scratched into a floor by men with a long night ahead of them: twenty squares, two of them with a flower."""
    P = Patch(F.T, rm.ox + x - 2, rm.oy + y - 2, rm.ox + x + 52, rm.oy + y + 22)
    a, b = P.X - rm.ox - x, P.Y - rm.oy - y
    c, r = a // 6, b // 6
    sq = (a >= 0) & (a <= 48) & (b >= 0) & (b <= 18) & ~((c >= 4) & (c < 6) & ((r == 0) | (r == 2)) & (np.mod(b, 6) != 0) & (np.mod(a, 6) != 0))
    line = sq & ((np.mod(a, 6) == 0) | (np.mod(b, 6) == 0))
    P.add(sq & ~line, 0.5)
    P.put(line, 'pale', 3.4, 0.6)
    for (cx, cy) in ((0, 0), (0, 2), (3, 1), (6, 0), (6, 2)):
        dx, dy = a - cx * 6 - 3, b - cy * 6 - 3
        P.put((np.abs(dx) + np.abs(dy) == 1) | ((np.abs(dx) == np.abs(dy)) & (np.abs(dx) == 2) & False), 'pale', 4.2, 0.8)
    for (px, py, k) in ((14, 9, 'carpet'), (32, 9, 'lapis'), (51, 4, 'carpet'), (52, 12, 'lapis')):
        P.put((np.abs(a - px) <= 1) & (np.abs(b - py) <= 1), k, 3.6, 2.2)


def soot(F, rm, x, y, r=12, seed=1):
    """The black a fire leaves on the floor round its foot."""
    P = Patch(F.T, rm.ox + x - r - 6, rm.oy + y - r - 6, rm.ox + x + r + 6, rm.oy + y + r + 6)
    fm = floor_of(P, rm)
    k = 1 - np.hypot((P.X - rm.ox - x) / float(r), (P.Y - rm.oy - y) / (r * 0.6)) + (P.noise(5.0, 4.0, seed) - 0.5) * 0.8
    P.add(fm & (k > 0), -np.round(np.clip(k, 0, 1) * 4) / 2)


def burn(F, rm, x, y0, y1, w=34, seed=1):
    """What a mouth that breathes fire has done to the floor in front of it: black at the lips, brown further out, in tongues."""
    P = Patch(F.T, rm.ox + x - w, rm.oy + y0 - 2, rm.ox + x + w, rm.oy + y1 + 8)
    fm = floor_of(P, rm)
    v = (P.Y - rm.oy - y0) / float(y1 - y0)
    half = w * (0.42 + 0.42 * v)
    u = np.abs(P.X - rm.ox - x) / half
    k = (1 - u) * 1.6 + (P.noise(4.5, 15.0, seed) - 0.5) * 1.5 - np.clip(v, 0, 1) * 1.25
    lev = np.round(np.clip(k, 0, 1) * 4) / 4.0
    P.add(fm & (lev > 0), -lev * 1.9)
    ash = fm & (lev >= 0.5) & (P.rnd(P.X, P.Y, seed + 2) > 0.93)
    P.put(ash, 'ash', 3.0, 1.2)


def litter(F, rm, x, y, rx, ry, seed=1, ramp='pale', n=0.05):
    """What has come off a wall and lies at the foot of it: chips, crumbs, a corner of something painted."""
    P = Patch(F.T, rm.ox + x - rx, rm.oy + y - ry, rm.ox + x + rx, rm.oy + y + ry)
    fm = floor_of(P, rm)
    r = np.hypot((P.X - rm.ox - x) / float(rx), (P.Y - rm.oy - y) / float(ry))
    c = fm & (P.rnd(P.X // 2, P.Y // 2, seed) < n * 2.2 * np.clip(1.2 - r, 0, 1)) & (r < 1)
    P.put(c, ramp, 2.6 + P.rnd(P.X // 2, P.Y // 2, seed + 1) * 1.9, 1.7)
    big = fm & (P.rnd(P.X // 4, P.Y // 3, seed + 2) < n * 0.9 * np.clip(1.1 - r, 0, 1)) & (r < 0.9) & (np.mod(P.X, 4) < 3)
    P.put(big, ramp, 2.4 + P.rnd(P.X // 4, P.Y // 3, seed + 3) * 1.8 + 0.8 * (np.mod(P.Y, 3) == 0), 2.2)


def crack(F, rm, pts, seed=1):
    """A crack that goes where it likes, over whatever is there."""
    P = room_patch(F.T, rm)
    fm = floor_of(P, rm)
    d = np.full((P.H, P.W), 1e9)
    wob = (P.noise(6.0, 6.0, seed) - 0.5) * 9
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        ax, ay, bx, by = ax + rm.ox, ay + rm.oy, bx + rm.ox, by + rm.oy
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy + 1e-9
        t = np.clip(((P.X - ax) * vx + (P.Y - ay) * vy) / L2, 0, 1)
        nx, ny = -vy / math.sqrt(L2), vx / math.sqrt(L2)
        d = np.minimum(d, np.abs((P.X - ax - t * vx) * nx + (P.Y - ay - t * vy) * ny + wob) + np.where((t <= 0) | (t >= 1), 99, 0))
    on = fm & (d < 0.75)
    P.T.tone[P.s][on] = np.maximum(P.T.tone[P.s][on] - 2.3, 0.2); P.T.hgt[P.s][on] = np.maximum(P.T.hgt[P.s][on] - 1.2, -0.2)      # (the same stone, gone dark)
    lip = np.roll(on, (1, 1), (0, 1)) & fm & ~on
    P.add(lip, 0.7)


def rut(F, rm, pts, w=6, seed=1):
    """A groove a hand deep, worn by something heavy that went the same way every night: pts, from the room's corner."""
    P = room_patch(F.T, rm)
    fm = floor_of(P, rm)
    d = np.full((P.H, P.W), 1e9)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        ax, ay, bx, by = ax + rm.ox, ay + rm.oy, bx + rm.ox, by + rm.oy
        vx, vy = bx - ax, by - ay
        t = np.clip(((P.X - ax) * vx + (P.Y - ay) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(P.X - ax - t * vx, P.Y - ay - t * vy))
    d = d + (P.noise(9.0, 9.0, seed) - 0.5) * 1.6
    on = fm & (d < w / 2.0)
    P.add(on, -1.3); P.lift(on, -0.8)
    lip = fm & ~on & np.roll(on, (1, 1), (0, 1))
    P.add(lip, 0.9)
    P.put(on & ~np.roll(on, (1, 1), (0, 1)), 'basalt', 0.5, -0.2)
    chips = fm & (d >= w / 2.0) & (d < w / 2.0 + 5) & (P.rnd(P.X, P.Y, seed + 2) < 0.05)
    P.put(chips, 'flag', 3.2, 1.5)


def mat(F, rm, x, y, w, h, ramp='carpet', edge='gold', seed=1, fringe=True, weave='lattice'):
    """Something woven, laid on the floor, its corner at (x, y): a border, a weave, a fringe at the short ends."""
    P = Patch(F.T, rm.ox + x - 4, rm.oy + y - 4, rm.ox + x + w + 4, rm.oy + y + h + 6)
    on = P.rect(rm.ox + x, rm.oy + y, rm.ox + x + w, rm.oy + y + h)
    a, b = P.X - rm.ox - x, P.Y - rm.oy - y
    e = np.minimum(np.minimum(a, w - 1 - a), np.minimum(b, h - 1 - b))
    t = 2.9 + (P.rnd(P.X // 2, P.Y // 2, seed) - 0.5) * 0.6
    if weave == 'lattice':
        t = t + 0.9 * ((np.mod(a + b, 10) == 0) | (np.mod(a - b, 10) == 0))
    elif weave == 'stripe':
        t = t + 0.9 * (np.mod(b, 8) < 2)
    elif weave == 'zigzag':
        t = t + 1.0 * (np.mod(b + np.abs(np.mod(a, 12) - 6), 8) < 2)
    P.put(on, ramp, t, 1.5)
    P.put(on & (e == 0), ramp, 1.4, 1.2)
    P.put(on & (e >= 2) & (e <= 3), edge, 3.0 + 0.5 * (np.mod(a + b, 4) < 2), 1.7)
    if fringe:
        fr = (P.rect(rm.ox + x - 3, rm.oy + y, rm.ox + x, rm.oy + y + h) | P.rect(rm.ox + x + w, rm.oy + y, rm.ox + x + w + 3, rm.oy + y + h)) if w >= h else \
             (P.rect(rm.ox + x, rm.oy + y - 3, rm.ox + x + w, rm.oy + y) | P.rect(rm.ox + x, rm.oy + y + h, rm.ox + x + w, rm.oy + y + h + 3))
        P.put(fr & (np.mod(np.where(w >= h, b, a), 2) == 0), edge, 2.6, 1.3)
    under = np.roll(on, (2, 1), (0, 1)) & ~on
    P.add(under, -1.0)


# ------------------------------------------------------------------ what is let into the middle of a floor
def medal(F, rm, x, y, r, kind, seed=1):
    """A great round thing in coloured stone, its middle at (x, y), r pixels across the half of it. kind: 'moon' (Ninhal's own: a
    ring of the moon's faces round a full one), 'star' (the eight-pointed star), 'eye' (it does not shut)."""
    P = Patch(F.T, rm.ox + x - r - 3, rm.oy + y - r - 3, rm.ox + x + r + 4, rm.oy + y + r + 4)
    dx = P.X - rm.ox - x; dy = (P.Y - rm.oy - y) * 1.12
    d = np.hypot(dx, dy); ang = np.arctan2(dy, dx)
    ring = lambda a, b: (d >= r * a) & (d < r * b)
    disc = d < r
    if kind == 'moon':
        P.put(disc, 'night', 2.3 + (P.rnd(P.X // 5, P.Y // 5, seed) - 0.5) * 0.8, 1.0)
        P.put(ring(0.93, 1.0), 'gold', 3.0, 1.6); P.put(ring(0.60, 0.65), 'gold', 2.7, 1.5)
        P.put(ring(0.86, 0.93), 'pale', 3.4 - 1.2 * (np.mod(np.floor((ang + math.pi) * r * 0.9 / 6.0), 2)), 1.2)
        # eight moons round it, from new to full and back
        for k in range(8):
            a = -math.pi / 2 + k * math.pi / 4
            mx, my, mr = math.cos(a) * r * 0.755, math.sin(a) * r * 0.755, r * 0.09
            q = np.hypot(dx - mx, dy - my)
            P.put(q < mr, 'marble', 1.6, 1.3)
            ph = (k / 4.0) - 1.0                                     # -1 new .. 0 full .. +1 new
            lit = (q < mr) & (((dx - mx) > (-2 * ph - 1) * mr) if ph <= 0 else ((dx - mx) < (1 - 2 * ph) * mr))
            if k == 0:
                lit = lit & False
            P.put(lit, 'marble', 4.6, 1.7)
        P.put(d < r * 0.42, 'marble', 4.3 - (d / (r * 0.42)) * 0.9, 1.8)
        for (cx, cy, cr) in ((-0.12, -0.10, 0.09), (0.14, 0.08, 0.11), (-0.06, 0.18, 0.06), (0.10, -0.20, 0.05)):
            P.put(np.hypot(dx - cx * r, dy - cy * r) < cr * r, 'marble', 2.9, 1.5)
        n = 24
        da = np.abs(((ang / (2 * math.pi) * n + 0.5) % 1.0) - 0.5)
        P.put(ring(0.46, 0.57) & (da < 0.17), 'gold', 3.3, 1.5)
    elif kind == 'star':
        P.put(disc, 'lapis', 1.7 + (P.rnd(P.X // 4, P.Y // 4, seed) - 0.5) * 0.7, 1.0)
        P.put(ring(0.92, 1.0), 'gold', 2.9, 1.6)
        P.put(ring(0.85, 0.92), 'carpet', 2.6 - 0.9 * np.mod(np.floor((ang + math.pi) * r * 0.9 / 5.0), 2), 1.2)
        for off, ramp, t, a0 in ((math.pi / 8, 'pale', 3.4, 0.62), (0.0, 'gold', 3.3, 0.82)):
            n = 8
            q = np.abs(((ang + off) / (2 * math.pi) * n + 0.5) % 1.0 - 0.5) / n * 2 * math.pi
            edge = r * a0 * (1 - np.clip(q / (math.pi / n), 0, 1) ** 0.8 * 0.66)
            P.put(d < edge, ramp, t + 0.7 * ((np.mod((ang + off) / (2 * math.pi) * n, 1.0) < 0.5)) - 0.4, 1.6)
        P.put(d < r * 0.16, 'carpet', 3.2, 1.9); P.put(d < r * 0.07, 'gold', 4.4, 2.1)
    elif kind == 'eye':
        P.put(disc, 'basalt', 2.2, 1.0)
        P.put(ring(0.93, 1.0), 'gold', 2.8, 1.6)
        lid = np.abs(dy) < r * 0.44 * (1 - (dx / (r * 0.88)) ** 2)
        P.put(lid & (np.abs(dx) < r * 0.88), 'marble', 4.4, 1.4)
        rim = np.abs(np.abs(dy) - r * 0.44 * (1 - (dx / (r * 0.88)) ** 2)) < 1.6
        P.put(rim & (np.abs(dx) < r * 0.9), 'lapis', 2.0, 1.7)
        P.put(d < r * 0.36, 'lapis', 3.2 - (d / (r * 0.36)) * 1.0, 1.7)
        P.put(d < r * 0.17, 'basalt', 0.4, 1.8)
        P.put(np.hypot(dx + r * 0.10, dy + r * 0.12) < max(1.6, r * 0.05), 'marble', 6.0, 2.0)
    # worn: whoever crosses the room crosses it
    P.add(disc & (P.noise(9.0, 8.0, seed + 5) > 0.64), -0.7)
