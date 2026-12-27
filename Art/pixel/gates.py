"""Ways in and out that look like it. A doorway in this picture is looked down into: a man standing in the street sees
the thickness of the wall, then the floor of the room going away from him up the picture, until the lintel cuts it off.
So what is painted in an opening is a floor, a stair or a passage, lit from inside or not, and what hangs in it is a
door on a hinge: it stands ajar, and swings in when he comes up to it."""
import math
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
import forge
from forge import Model, M, Mat, RAMPS, hexes, hash2, m_planks, m_brick, m_ashlar, m_mottle, fbm
from town import PX

LIT = hexes('#120a10', '#2c1414', '#54261a', '#86401e', '#bc6a2a', '#eaa044', '#ffd27c')
RUG = hexes('#160810', '#38101a', '#6a1a22', '#a02c28', '#cc5434', '#ec8a4a', '#ffc070')
COLD = hexes('#081014', '#10222a', '#1a3c42', '#28605e', '#469088', '#80c8b0', '#c8f4dc')      # what the dead keep burning
FIG = hexes('#0e0814', '#221032', '#3e1c54', '#64307a', '#9450a0', '#c882c4', '#f0c0e4')         # and what is not oil
DIM = hexes('#0a0812', '#14101e', '#1e1a2e', '#2a2540', '#383253', '#4a4468')


# ------------------------------------------------------------------ what is seen through it
def m_floor_in(w, h, sill, kind, far, rug=False, seed=0):
    """Tones for a floor going back from a sill: boards, tiles or beaten earth, brightest a stride inside where the lamp
    is, dark at the back and along both walls. u is counted from the middle of the opening, v from the ground."""
    W, H, S = w * 16, h * 16, sill * 16
    def f(u, v, P, seed_):
        x = (P[..., 0] - f.cx) * 16; z = P[..., 2] * 16
        d = (z - S) / max(1.0, H - S)                       # 0 at the sill, 1 under the lintel
        t = 1.15 - np.abs(d - 0.30) * far                   # the pool of the lamp
        t = t - np.clip(1.6 - (W / 2 - np.abs(x)), 0, 1.6) * 0.9       # the walls' own shadow
        t = t - np.clip((z - (H - 5)) / 5, 0, 1) * 1.7                 # and the lintel's
        xi, zi = np.floor(x + 64).astype(np.int64), np.floor(z).astype(np.int64)
        if kind == 'boards':
            k = np.floor_divide(xi, 4)
            t = t + (hash2(k, 0, seed + 3) - 0.5) * 0.7
            t = np.where(xi % 4 == 0, t - 0.9, t)
            t = np.where((zi + (hash2(k, 1, seed) * 11).astype(np.int64)) % 13 == 0, t - 0.6, t)
        elif kind == 'tiles':
            a, b = np.floor_divide(xi, 5), np.floor_divide(zi, 5)
            t = t + ((a + b) % 2) * 0.55 - 0.2
            t = np.where((xi % 5 == 0) | (zi % 5 == 0), t - 0.55, t)
        elif kind == 'flags':
            b = np.floor_divide(zi, 6); a = np.floor_divide(xi + (b % 2) * 4, 8)
            t = t + (hash2(a, b, seed + 5) - 0.5) * 0.8
            t = np.where(((xi + (b % 2) * 4) % 8 == 0) | (zi % 6 == 0), t - 0.8, t)
        else:
            t = t + np.round((fbm(xi / 7.0, zi / 5.0, seed) - 0.5) * 3) * 0.4
        sel = None
        if rug:
            on = (np.abs(x) < W * 0.27) & (z > S + 3)
            edge = on & ((np.abs(x) > W * 0.27 - 1.1) | (z < S + 4))
            t = np.where(on, t + np.where(edge, 0.7, -0.1 + ((zi // 2) % 3 == 0) * 0.4), t)
            sel = on
        return t, sel
    f.cx = 0.0
    return f


def opening(m, x, y, w, h, kind='boards', lit=True, sill=0.26, rug=False, seed=0, stone=None, base=None, light=(1.0, 0.70, 0.38), spill=True):
    """The hole itself, on the face of a wall at y: the dark round its edge, the wall's thickness, the floor inside."""
    m.part(); m.quad((x - w / 2 - PX, y - 0.02, 0), (x + w / 2 + PX, y - 0.02, 0), (x + w / 2 + PX, y - 0.02, h + PX), (x - w / 2 - PX, y - 0.02, h + PX), M('dark', 1.1))
    mark = m_floor_in(w, h, sill, kind, 4.6 if lit else 3.4, rug=rug, seed=seed); mark.cx = x
    up = [(0, 0, 1)] * 4
    ramp = LIT if lit is True else COLD if lit == 'dead' else FIG if lit == 'fig' else DIM
    if lit == 'dead': light = (0.45, 1.0, 0.85)
    if lit == 'fig': light = (0.80, 0.55, 1.0)
    floor = Mat(ramp, (3.5 if lit else 2.4) if base is None else base, mark, ramp2=RUG if rug else None, glow=True)
    m.part(); m.quad((x - w / 2, y - 0.03, sill), (x + w / 2, y - 0.03, sill), (x + w / 2, y - 0.03, h), (x - w / 2, y - 0.03, h), floor)
    st = stone or M('sandstone', 4.4, m_mottle(6, 0.35))
    m.part(); m.quad((x - w / 2, y - 0.03, 0), (x + w / 2, y - 0.03, 0), (x + w / 2, y - 0.03, sill), (x - w / 2, y - 0.03, sill), st, n=up)
    if lit:
        # the light of it on the sill, and out on the step
        m.part(); m.quad((x - w * 0.30, y - 0.035, sill * 0.45), (x + w * 0.30, y - 0.035, sill * 0.45), (x + w * 0.36, y - 0.035, sill), (x - w * 0.36, y - 0.035, sill), Mat(ramp, 4.5, glow=True))
        if spill: m.light(x, y - 0.45, 0.75, 2.7, light, 0.62 if lit is True else 0.48)


RISE, RUN = 0.14, 0.193                 # a step of a room's stair: how high, how deep (six of them, and thirty-two pixels of picture)


def m_treads(cx, w, z0, rise, run, tone):
    """Tones for a flight painted on a wall: a riser in its own shade, the lit nosing of a tread, the tread hollowed in the middle.
    tone(k) is how light the k-th of them is."""
    def f(u, v, P, seed):
        z = (P[..., 2] - z0) * 16 + 1e-4; x = (P[..., 0] - cx) * 16
        s = (rise + run) * 16; k = np.floor(z / s); a = z - k * s
        t = tone(k)
        t = t + np.where(a < rise * 16, -1.05, np.where(a < rise * 16 + 1.0, 0.85, 0.0))
        xi = np.floor(x + 256).astype(np.int64)
        t = np.where((hash2(xi, k.astype(np.int64), seed) > 0.94) & (a >= rise * 16), t - 0.6, t)          # (a chip here and there)
        worn = np.exp(-(x / (w * 3.2)) ** 2) * 0.40
        t = t - np.clip(3.0 - (w * 8 - np.abs(x)), 0, 3.0) * np.clip(0.10 + 0.05 * k, 0, 0.5)
        return t + np.where(a >= rise * 16, worn, 0), None
    return f


def stair_up(m, x, y, w, h, ramp='sandstone', first=5.4, fall=0.74, z0=0.0, rise=RISE, run=RUN):
    """An opening in a wall at y with a flight in it, going up and away until it cannot be seen."""
    m.part(); m.quad((x - w / 2, y, z0), (x + w / 2, y, z0), (x + w / 2, y, h), (x - w / 2, y, h),
                     M(ramp, 0.0, m_treads(x, w, z0, rise, run, lambda k: first - k * fall)), n=[(0, 0, 1)] * 4)
    # the lintel's shadow, coming down over the last of it
    for q, t in ((4.4, 1.0), (2.4, 0.5)):
        m.part(); m.quad((x - w / 2, y - 0.002 * (6 - q), h - q * PX), (x + w / 2, y - 0.002 * (6 - q), h - q * PX), (x + w / 2, y - 0.002 * (6 - q), h), (x - w / 2, y - 0.002 * (6 - q), h), M('dark', t))


def flight(w=2.5, n=6, ramp='sandstone', cheek=('limewash', 4.4), top=4.0, foot=4.7):
    """The flight in front of that opening, between two low walls: origin at the west end of its lowest step."""
    m = Model(); L = n * RUN; H = n * RISE
    for k in range(n):
        t = foot + (top - foot) * k / max(1, n - 1)
        m.part(); m.box(0, k * RUN, 0, w, L, (k + 1) * RISE, M(ramp, t - 0.45, m_mottle(9, 0.25)), top=M(ramp, t, m_mottle(8, 0.3)))
        m.part(); m.box(0.0, k * RUN - 0.012, (k + 1) * RISE - 0.05, w, k * RUN + 0.05, (k + 1) * RISE + 0.004, M(ramp, t + 0.55), top=M(ramp, t + 0.95))
        m.part(); m.box(w * 0.30, k * RUN + 0.05, (k + 1) * RISE, w * 0.70, (k + 1) * RUN, (k + 1) * RISE + 0.003, M(ramp, t + 0.3), top=M(ramp, t + 0.35))
    c = 0.17; up = 0.20
    side, lid = M(cheek[0], cheek[1] - 0.9, m_mottle(10, 0.3)), M(cheek[0], cheek[1] + 0.5, m_mottle(12, 0.25))
    for x0 in (-c, w):
        m.part()
        x1 = x0 + c; a, b, z = (-0.10, 0.0, up), (L, H, up), 0.0
        m.box(x0, -0.10, 0, x1, 0.0, up + 0.02, side, top=lid)
        m.quad((x0, 0.0, up), (x1, 0.0, up), (x1, L, H + up), (x0, L, H + up), lid)
        for xx, d in ((x0, 1), (x1, -1)):
            pts = [(xx, 0.0, 0), (xx, 0.0, up), (xx, L, H + up), (xx, L, 0)]
            m.quad(*(pts if d > 0 else pts[::-1]), side, two=True)
    return m


def m_passage(cx, z0, w, h, kind, first, fall, lamps, seed=0):
    """Tones for a floor that goes away under a lintel until there is no light on it, with or without a lamp here and there along it."""
    def f(u, v, P, seed_):
        x = (P[..., 0] - cx) * 16; z = (P[..., 2] - z0) * 16; H = h * 16
        d = np.clip(z / H, 0, 1)
        t = first - fall * d ** 0.85
        for k in range(lamps):
            zz = H * (0.24 + 0.21 * k); t = t + (1.5 - 0.32 * k) * np.exp(-((z - zz) / 3.4) ** 2) * np.clip(np.abs(x) / (w * 8), 0.25, 1)
        xi, zi = np.floor(x + 256).astype(np.int64), np.floor(z + 64).astype(np.int64)
        if kind == 'tiles':
            a, b = np.floor_divide(xi, 8), np.floor_divide(zi, 6)
            t = t + ((a + b) % 2) * 0.5 - 0.15; t = np.where((xi % 8 == 0) | (zi % 6 == 0), t - 0.6, t)
        elif kind == 'flags':
            b = np.floor_divide(zi, 5); a = np.floor_divide(xi + (b % 2) * 5, 10)
            t = t + (hash2(a, b, seed + 5) - 0.5) * 0.7; t = np.where(((xi + (b % 2) * 5) % 10 == 0) | (zi % 5 == 0), t - 0.7, t)
        else:
            t = t + np.round((fbm(xi / 6.0, zi / 4.0, seed) - 0.5) * 3) * 0.4
        t = t - np.clip(2.6 - (w * 8 - np.abs(x)), 0, 2.6) * 0.45
        return t, None
    return f


def passage(m, x, y, w, h, kind='flags', ramp='stone', first=6.0, fall=5.2, lamps=0, seed=0, shape=None, z0=0.0):
    """An opening that goes in and on: what the moon reaches of its floor, and then the dark. shape: the opening's outline (x, z), if it is not square."""
    mat = M(ramp, 0.0, m_passage(x, z0, w, h, kind, first, fall, lamps, seed))
    if shape is None:
        m.part(); m.quad((x - w / 2, y, z0), (x + w / 2, y, z0), (x + w / 2, y, z0 + h), (x - w / 2, y, z0 + h), mat, n=[(0, 0, 1)] * 4)
    else:
        c = np.mean(np.asarray(shape, float), 0); n = len(shape); m.part()
        for i in range(n):
            a, b = shape[i], shape[(i + 1) % n]
            m.tri([(c[0], y, c[1]), (a[0], y, a[1]), (b[0], y, b[1])], mat, n=[(0, 0, 1)] * 3)
    for q, t in ((5.0, 0.9), (2.6, 0.4)):
        if shape is None:
            yy = y - 0.002 * (6 - q)
            m.part(); m.quad((x - w / 2, yy, z0 + h - q * PX), (x + w / 2, yy, z0 + h - q * PX), (x + w / 2, yy, z0 + h), (x - w / 2, yy, z0 + h), M('dark', t))
    for k in range(lamps):
        zz = z0 + h * (0.27 + 0.21 * k); r = (1.5 - 0.35 * k) * PX
        for sx in (-1, 1):
            xx = x + sx * (w / 2 - (0.20 + 0.03 * k))
            m.part(); m.quad((xx - r / 2, y - 0.03, zz), (xx + r / 2, y - 0.03, zz), (xx + r / 2, y - 0.03, zz + r * 1.4), (xx - r / 2, y - 0.03, zz + r * 1.4), Mat(RAMPS['glow'], 3.0 - 0.8 * k, glow=True))


def way(m, x, y, w, h, kind='plain', look='cedar', tone=4.4, lit=True, hang=True):
    """Remember that there is a way in here, and what hangs in it: hkit.place puts the door in, and tells the game where the opening is."""
    p = m._put([x, y, 0.0])
    if not hasattr(m, 'ways'): m.ways = []
    m.ways.append({"x": float(p[0]), "y": float(p[1]), "z": float(p[2]), "w": w, "h": h, "kind": kind, "look": look, "tone": tone, "lit": lit, "hang": hang})


def shut(m, x, y, w, h, look='cedar', tone=4.3, kind='plain'):
    """A door that is shut and stays shut: it stands back in the wall, with the lintel's shadow on the top of it."""
    m.part(); m.quad((x - w / 2 - PX, y - 0.02, 0), (x + w / 2 + PX, y - 0.02, 0), (x + w / 2 + PX, y - 0.02, h + PX), (x - w / 2 - PX, y - 0.02, h + PX), M('dark', 1.1))
    if kind == 'big':
        swing(m, x - w / 2, y, w / 2 - 0.4 * PX, h, 0, 1, planks=3, look=look, tone=tone, bands=3); swing(m, x + w / 2, y, w / 2 - 0.4 * PX, h, 0, -1, planks=3, look=look, tone=tone, bands=3)
    else:
        swing(m, x - w / 2, y, w, h, 0, 1, planks=5, look=look, tone=tone)
    m.part(); m.quad((x - w / 2, y - 0.056, 0), (x - w / 2 + PX, y - 0.056, 0), (x - w / 2 + PX, y - 0.056, h), (x - w / 2, y - 0.056, h), M(look, tone - 1.6))


# ------------------------------------------------------------------ what hangs in it
def _clip(pts, top):
    """A shape (x, z) cut off at the height of the lintel."""
    out = []
    n = len(pts)
    for i in range(n):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
        if z0 <= top: out.append((x0, z0))
        if (z0 <= top) != (z1 <= top):
            k = (top - z0) / (z1 - z0); out.append((x0 + (x1 - x0) * k, top))
    return out


def swing(m, hinge, y, w, h, angle, side=1, planks=5, look='cedar', tone=4.4, ring=True, bands=2, metal=None):
    """One leaf on its hinge (side 1: hung on the west post and opening east to west; -1: the other), turned in by so many degrees."""
    a = math.radians(angle); ca, sa = math.cos(a), math.sin(a)
    W, Z = w * ca * side, w * sa                                   # how wide it looks, and how far up the picture its free edge has gone
    metal = metal or M('bronze', 4.4 - angle * 0.006)
    at = lambda f, z: (hinge + W * f, Z * f + z)
    fc = lambda pts, yy, mat: len(pts) > 2 and m.face(pts if side > 0 else pts[::-1], yy, mat)
    dull = angle / 90.0
    m.part()
    for i in range(planks):
        f0, f1 = i / planks, (i + 1) / planks
        t = tone - 1.35 * dull + (hash2(np.array(i), np.array(0), 7).item() - 0.5) * 0.6 + (0.5 if i == planks - 1 else 0)
        fc(_clip([at(f0, 0), at(f1, 0), at(f1, h), at(f0, h)], h), y - 0.050, M(look, t))
        if i and abs(W) > planks * 1.6 * PX:
            g = 0.5 * PX / max(abs(W), 0.01)
            fc(_clip([at(f0 - g, 0), at(f0 + g, 0), at(f0 + g, h), at(f0 - g, h)], h), y - 0.052, M(look, t - 1.5))
    for k in range(bands):
        z = h * (0.20 + 0.56 * k / max(1, bands - 1))
        fc(_clip([at(0, z), at(1, z), at(1, z + 1.7 * PX), at(0, z + 1.7 * PX)], h), y - 0.055, metal if look == 'cedar_big' else M(look, tone - 1.35 * dull + 0.75))
    # the edge of it, that catches the light from inside
    e = 1.4 * PX * sa * side
    if abs(e) > 0.4 * PX:
        fc(_clip([(hinge + W, Z), (hinge + W + e, Z), (hinge + W + e, Z + h), (hinge + W, Z + h)], h), y - 0.054, M(look, tone + 1.2))
    if ring and ca > 0.3:
        x, z = at(0.80, h * 0.46)
        if z < h - 0.1: m.part(); m.blob(x, y - 0.08, z, 1.3 * PX * max(ca, 0.5), 0.03, 1.5 * PX, metal, n=6, rings=3)
    return m


ANGLES = (30, 48, 68, 86)


def street_leaf(w=1.0, h=1.75, kind='plain', look='cedar', tone=4.4):
    """The door of a house as a thing of its own, four pictures of it: ajar, and open. 'big' has two leaves."""
    def build(fi):
        m = Model()
        a = ANGLES[fi]
        if kind == 'big':
            swing(m, -w / 2, 0, w / 2, h, a, 1, planks=3, look=look, tone=tone, bands=3)
            swing(m, w / 2, 0, w / 2, h, a, -1, planks=3, look=look, tone=tone, bands=3)
        else:
            swing(m, -w / 2, 0, w, h, a, 1, planks=5, look=look, tone=tone)
        return m
    return build


def curtain_leaf(w=1.0, h=1.5, colours=('fig', 'blue'), z0=0.1):
    """Cloth hung in a doorway: hanging, and three pictures of it going to either side."""
    def build(fi):
        m = Model(); k = (0.0, 0.34, 0.62, 0.80)[fi]                      # how much of the way is clear
        half = w / 2 * (1 - k); n = 5
        for side in (-1, 1):
            m.part()
            for i in range(n):
                f0, f1 = i / n, (i + 1) / n
                fold = 0.5 * math.sin(i * 2.4 + fi) + (0.55 if i % 2 else -0.35) * (0.6 + 0.7 * k)
                x0, x1 = side * (w / 2 - half * f0), side * (w / 2 - half * f1)
                hem = z0 + 0.05 * math.sin(i * 1.7 + side) + 0.10 * k * f1
                pts = [(x0, hem), (x1, hem + 0.02), (x1, h - 0.12 * k * f1 * (1 - f1)), (x0, h)]
                m.face(pts if side < 0 else pts[::-1], -0.055 - 0.004 * (i % 2), M(colours[i % 2], 3.7 + fold * 0.8 - 0.7 * k * f1, soft=True))
        m.part(); m.beam((-w / 2 - 0.1, -0.09, h + 0.02), (w / 2 + 0.1, -0.09, h + 0.02), 1.4 * PX, M('wood', 4.6))
        return m
    return build


def shut_leaf(w=1.0, h=1.75, kind='plain', look='cedar', tone=4.4):
    m = Model(); shut(m, 0, 0, w, h, look, tone, kind); return m


def frame(m, x, y, w, h, post=None, beam=None, step=None, out=0.12):
    """Posts, a lintel with its own shadow under it, and two steps worn in the middle."""
    post = post or M('wood', 4.4, m_planks(3, 'v', knots=False)); beam = beam or M('wood', 4.8, m_planks(3, 'h', knots=False)); step = step or M('stone', 4.3, m_mottle(7, 0.4))
    m.part()
    for sx in (x - w / 2 - 2.6 * PX, x + w / 2 + 0.4 * PX): m.box(sx, y - out, 0, sx + 2.2 * PX, y, h, post)
    m.part(); m.quad((x - w / 2, y - 0.058, h - 1.6 * PX), (x + w / 2, y - 0.058, h - 1.6 * PX), (x + w / 2, y - 0.058, h), (x - w / 2, y - 0.058, h), M('dark', 1.2))
    m.part(); m.box(x - w / 2 - 4 * PX, y - out - 0.04, h, x + w / 2 + 4 * PX, y, h + 3 * PX, beam)
    m.part(); m.box(x - w / 2 - 3 * PX, y - 0.44, 0, x + w / 2 + 3 * PX, y, 1.6 * PX, step)


# ------------------------------------------------------------------ great doors: pictures of them opening
SWUNG = (24, 46, 66, 82)


def swung(img, angle, sides=None, normal=False, dim=0.42):
    """A picture of a pair of doors, shut, turned into the same pair standing open by so many degrees: each leaf goes back on the
    post it hangs on, narrower the further it is round, its free edge going away up the picture until the lintel hides it."""
    a = np.asarray(img).copy(); H, W = a.shape[:2]
    on = a[..., 3] > 8
    if normal:
        on = sides[2]
    ys, xs = np.nonzero(on); x0, x1, y0 = xs.min(), xs.max() + 1, ys.min()
    out = np.zeros_like(a)
    if normal: out[:] = (128, 128, 255, 1)
    mid = (x0 + x1) / 2.0; w = mid - x0
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    n = max(2, int(round(w * ca)))
    for side in (0, 1):
        for i in range(n):
            c = min(w - 1, (i + 0.5) / n * w); up = int(round(c * sa))
            sx = int(x0 + c) if side == 0 else int(x1 - 1 - c); dx = int(x0 + i) if side == 0 else int(x1 - 1 - i)
            for y in range(H):
                yy = y + up
                if yy >= H or not on[yy, sx] or y < y0: continue
                px = a[yy, sx].astype(float)
                if not normal:
                    px[:3] *= 1 - dim * sa * (0.55 + 0.45 * i / n)
                    if i == n - 1: px[:3] = np.minimum(255, px[:3] * 1.5 + 18)          # the edge, in what light there is behind it
                out[y, dx] = px.clip(0, 255).astype(np.uint8)
    return out, (x0, x1, on)


def same_frame(m, name, model, c, seed=0):
    """Another picture of something that is already on the map, in a frame of the same size and with its foot in the same place."""
    from PIL import Image
    import mapkit
    d = forge.draw(model, seed=seed, shadow=False)
    for arr, fill, end in ((d.rgba, (0, 0, 0, 0), ''), (d.normal, (128, 128, 255, 1), '_lin')):
        out = np.zeros((c["h"], c["w"], 4), np.uint8); out[:] = fill
        x0, y0 = c["px"] - d.ax, c["py"] - d.ay; h, w = arr.shape[:2]
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(c["w"], x0 + w), min(c["h"], y0 + h)
        out[ya:yb, xa:xb] = arr[ya - y0:yb - y0, xa - x0:xb - x0]
        Image.fromarray(out).save(f"{mapkit.RES}/Objects/{name}{end}.png")


def open_pictures(base):
    """<base>_o1.png to _o4.png (and their normals) beside <base>.png."""
    from PIL import Image
    im = Image.open(base + '.png').convert('RGBA'); nm = Image.open(base + '_lin.png').convert('RGBA')
    for k, ang in enumerate(SWUNG):
        o, box = swung(im, ang); Image.fromarray(o).save(f'{base}_o{k + 1}.png')
        o, _ = swung(nm, ang, box, normal=True); Image.fromarray(o).save(f'{base}_o{k + 1}_lin.png')


# ------------------------------------------------------------------ a stair down through a floor
WELL = {
    # kerb (lit, shaded), treads, the wall of the shaft
    'house': (((196, 134, 82), (112, 66, 48)), (206, 156, 104), (150, 92, 70)),
    'temple': (((232, 214, 166), (150, 132, 100)), (214, 196, 150), (74, 92, 160)),
    'barrow': (((186, 146, 104), (112, 80, 66)), (176, 136, 98), (120, 84, 66)),
    'stone': (((164, 164, 186), (92, 90, 112)), (156, 154, 176), (108, 106, 128)),
}


def well(cv, w, d, look='stone'):
    """Looked down into from the south: the head of the stair at the near edge, each tread under it a line and a darker one; and past
    them the far wall of the shaft, that has the light of the room on its top courses and none on its lowest. A kerb on three sides."""
    (kl, kd), tread, wall = WELL.get(look, WELL['stone'])
    col = lambda c, k: tuple(int(max(0, min(255, v * k))) for v in c) + (255,)
    dark = (9, 6, 15, 255)
    cv.rect(0, 0, w, d, dark)
    x0, x1 = 2, w - 3
    # the far wall, course by course
    ya, yb = 2, d - 8
    for y in range(ya, yb):
        k = (y - ya) / max(1.0, yb - 1 - ya); lum = 0.92 * (1 - k) ** 1.5 + 0.05
        for x in range(x0, x1 + 1):
            row = (y - ya) // 3; joint = (y - ya) % 3 == 2 or (x + (row % 2) * 3) % 7 == 0
            j = 0.62 if joint else 1.0 + (((x + (row % 2) * 3) // 7 * 37 + row * 53) % 9 - 4) * 0.03
            e = min(x - x0, x1 - x); cv.rect(x, y, 1, 1, col(wall, lum * j * (0.62 + 0.13 * min(3, e))))
    # the flight: the first tread is nearly in the room, the sixth nearly in the dark
    y = d - 1
    for k, h in enumerate((2, 1, 1, 1)):
        lum = (1.10, 0.74, 0.48, 0.28)[k]
        for q in range(h): cv.hline(x0, x1, y - q, col(tread, lum * (1.0 if q == h - 1 else 0.86)))
        y -= h
        cv.hline(x0, x1, y, col(tread, lum * 0.34)); y -= 1
    # the kerb
    cv.rect(0, 0, w, 2, col(kl, 1.0)); cv.hline(0, w - 1, 1, col(kd, 1.0))
    cv.rect(0, 0, 2, d, col(kl, 0.94)); cv.vline(1, 2, d - 1, col(kd, 1.0))
    cv.rect(w - 2, 0, 2, d, col(kl, 0.88)); cv.vline(w - 2, 2, d - 1, col(kd, 0.9))
    for cx in (0, w - 1): cv.vline(cx, d - 1, d - 1, col(kd, 0.8))


# ------------------------------------------------------------------ the way out, in the wall we look over
OUT = {
    # (the sill or first tread; how the light goes from there to the bottom; the ground outside, near and far)
    'street': dict(sill=((214, 196, 170), (178, 160, 142), (140, 124, 118)), out=((116, 126, 164), (34, 36, 60)), steps=1),
    'dead': dict(sill=((170, 176, 184), (134, 140, 152), (98, 102, 120)), out=((92, 120, 130), (24, 34, 46)), steps=1),
    'yard': dict(sill=((236, 224, 188), (200, 184, 150), (152, 136, 118)), out=((128, 134, 172), (30, 30, 54)), steps=3),
    'night': dict(sill=((158, 156, 176), (120, 116, 138), (86, 80, 104)), out=((112, 122, 168), (40, 42, 72)), steps=3),
    # (not out of doors at all: a stair to the floor below, each step of it with less of this room's light than the one before)
    'down': dict(sill=((158, 156, 176), (120, 116, 138), (86, 80, 104)), out=((30, 27, 42), (9, 7, 15)), steps=4),
    'down_pale': dict(sill=((236, 224, 188), (200, 184, 150), (152, 136, 118)), out=((40, 34, 44), (10, 8, 16)), steps=4),
}


def way_out(m, dx, y, deep, look, seed=0):
    """A gap in a south wall, dx its middle and y the last row of it: a sill hollowed by everybody who has gone over it, a step
    or three down, and the ground outside under the moon, going off into the night. The moon comes in at it a little way."""
    a, n = m.ground.a, m.ground_n
    L = OUT[look]; x0, x1 = dx - 20, dx + 20; W = x1 - x0; top = y - deep
    xs = np.arange(W); edge = np.minimum(xs, xs[::-1]); mid = np.exp(-((xs - W / 2 + 0.5) / 9.0) ** 2)
    def row(yy, c, f=1.0, grain=0.05, jamb=0.13):
        g = (hash2(xs + dx, np.full(W, yy), seed) - 0.5) * 2 * grain
        k = np.clip(0.50 + edge * jamb, 0, 1) * (f + g)
        a[yy, x0:x1, :3] = np.clip(np.asarray(c, float)[None] * k[:, None], 0, 255).astype(np.uint8); a[yy, x0:x1, 3] = 255
        if n is not None: n[yy, x0:x1] = (128, 128, 255, 1)
    hi, md, lo = L['sill']; near, far = (np.asarray(c, float) for c in L['out']); k = 0
    # the sill: a lit edge towards the room, its flat top, and the drop on the far side of it
    row(top, tuple(int(c * 0.42) for c in md)); row(top + 1, hi, 1.0)
    for q in range(2, 5): row(top + q, md, 1.0 + 0.0 * q)
    a[top + 2:top + 5, x0:x1, :3] = np.clip(a[top + 2:top + 5, x0:x1, :3] * (1 + 0.16 * mid[None, :, None]), 0, 255).astype(np.uint8)
    row(top + 5, lo, 0.62)
    yy = top + 6; left = y - yy
    # the steps down from it, each in the shade of the one before; then the ground
    for s in range(L['steps']):
        h = max(2, left // (L['steps'] + 1) + (1 if L['steps'] == 1 else 0))
        t = (s + 1) / (L['steps'] + 1.0)
        c = np.asarray(md, float) * (1 - t) + near * t
        for q in range(h):
            if yy >= y: break
            row(yy, c * (1.16 if q == 0 else 0.42 if q == h - 1 else 0.86) * (1 - 0.28 * t)); yy += 1
    y1 = yy
    while yy < y:
        t = (yy - y1) / max(1.0, y - 1 - y1)
        row(yy, near * (1 - t) + far * t, 0.9, 0.09)
        yy += 1
    for jx in range(6, W - 4, 11):                                # the joints of the paving
        if y - y1 > 2: a[y1 + 1:y, x0 + jx + (dx % 3), :3] = (a[y1 + 1:y, x0 + jx + (dx % 3), :3] * 0.6).astype(np.uint8)
    if look in ('street', 'dead'):
        # the two leaves of the door, standing open against the walls of the way in: what we see of them from up here is their top edge
        for side in (0, 1):
            for r in range(-19, 1):
                yy = top + r
                if not 0 <= yy < a.shape[0]: continue
                for q, c in enumerate(((214, 152, 92), (170, 108, 64), (104, 62, 46))):
                    xx = x0 + q if side == 0 else x1 - 1 - q
                    lum = 0.55 if r in (-19, 0) else 1.18 if r in (-14, -5) else 1.0
                    c = (226, 178, 84) if r in (-14, -5) and q < 2 else c
                    a[yy, xx, :3] = tuple(int(min(255, v * lum)) for v in c); a[yy, xx, 3] = 255
            xx = x0 + 3 if side == 0 else x1 - 4
            a[max(0, top - 18):top + 1, xx, :3] = (a[max(0, top - 18):top + 1, xx, :3] * 0.45).astype(np.uint8)
            xx += 1 if side == 0 else -1
            a[max(0, top - 18):top + 1, xx, :3] = (a[max(0, top - 18):top + 1, xx, :3] * 0.72).astype(np.uint8)
    if not look.startswith('down'): m.light(dx, top - 6, 2.3, (0.60, 0.70, 1.0), 0.42, flicker=False, h=0.25)


if __name__ == '__main__':
    # a look at them: python3 gates.py out.png
    from PIL import Image, ImageDraw
    import forge, town
    S = Image.new('RGB', (1160, 400), (58, 60, 78)); x = 6; row = 0
    for (lit, kind, rug, big) in ((True, 'boards', True, False), (True, 'flags', False, False), (False, 'boards', False, False), (True, 'tiles', True, True)):
        for fi in (0, 1, 3):
            m = Model(); mt = town.Mats(3, 1); w = 1.4 if big else 1.0; h = 1.9 if big else 1.75
            m.part(); m.box(-1.3, 0, 0, 1.3, 0.3, 2.5, mt.wall, top=mt.trim)
            opening(m, 0, 0, w, h, kind, lit, rug=rug, seed=fi); frame(m, 0, 0, w, h)
            d = forge.draw(m, seed=1); lf = forge.draw(street_leaf(w, h, 'big' if big else 'plain')(fi), seed=2)
            a = Image.fromarray(d.rgba); b = Image.fromarray(lf.rgba)
            big_ = Image.new('RGBA', (90, 80), (0, 0, 0, 0)); big_.alpha_composite(a, (45 - d.ax, 66 - d.ay)); big_.alpha_composite(b, (45 - lf.ax, 66 - lf.ay)); a = big_.crop((14, 14, 76, 76))
            a = a.resize((a.width * 3, a.height * 3), Image.NEAREST); S.paste(a, (x, 16 + 192 * row), a); x += a.width + 6
            if x > 1000: x = 6; row += 1
    ImageDraw.Draw(S).text((4, 4), 'INTERNAL TEST', fill=(255, 220, 90)); S.save(sys.argv[1])
