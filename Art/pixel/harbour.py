"""The harbour of Ashkel, and what the sea was covering. Built for the forge like everything
else: the deep face of a quay with its tide line, the stairs that go on down it, piles and
jetties, the ships (a round-hulled merchantman, the galley, a pilot's boat), each of them twice
over: as she rides, cut off at the water, and as she hangs when the water is not there, whole,
keel and steering oars and all, with her anchor cable going straight down to the anchor.
And what lies on the bottom: stone anchors, jars that went over the side, copper in the shape
of hides, the ribs of something older, a harbour chain, weed, rock.

Origins: a thing that floats has its origin at the water, in the middle of the side nearest us.
The same thing hanging is built on the BED (its origin is the bed straight under that point),
so the forge throws its shadow on the bed, a long way under it, and the map sorts it by where
it would land.   python3 harbour.py [preview.png]"""
import math
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from forge import Model, M, Mat, RAMPS, hash2, fbm, vnoise, m_planks, m_mottle, m_ashlar, m_rubble, m_stripes, m_strata
import town
import shore

PX = 1 / 16.0
MT = town.MT
DEEP = 3.0          # how much water there was over the bed, in tiles
LIP = 0.42          # how far the top of a quay stands out of the water
QTOP = DEEP + LIP   # so: the top of a quay, measured up from the bed


def rnd(seed):
    return np.random.default_rng(seed)


# ------------------------------------------------------------------ marks
def m_sea_wall(zw, bw=18, bh=6, seed2=3):
    """Dressed stone that stands in the sea. Above the water line it is the quay everybody knows; at the
    line a band of weed; under it the stone is dark, crusted white with barnacle just below the line,
    and bearded with weed that hangs straight down now there is nothing to hold it up."""
    ash = m_ashlar(bw, bh, seed2)
    def f(u, v, P, seed):
        t, _ = ash(u, v, P, seed)
        z = P[..., 2]
        wob = (fbm(u / 11.0, u * 0.0, seed + 5, 2) - 0.5) * 0.24
        line = zw + wob
        below = z < line
        deep = np.clip((line - z) / max(zw, 0.1), 0, 1)
        t = np.where(below, t - 1.0 - 0.7 * deep, t)
        barn = below & (hash2(u, v, seed + 7) < 0.22 * (1 - deep) ** 2 + 0.015)
        t = np.where(barn, t + 2.3, t)
        col = np.floor_divide(u, 2)
        streak = hash2(col, 0, seed + 11)
        length = 0.25 + streak * 1.5
        weed = below & (streak > 0.42) & ((line - z) < length) & ((u % 2) == 0)
        weed |= np.abs(z - line) < 0.07
        t = np.where(weed, 1.6 + streak * 1.4 - 1.2 * ((line - z) / np.maximum(length, 0.1)), t)
        return t, weed
    return f


def m_hull(zw, w=3):
    """A ship's side: strakes, with a butt joint here and there; black with tar below the water line,
    and the line itself pale where the scum dried on it. Weed and barnacle below."""
    def f(u, v, P, seed):
        k = np.floor_divide(u, w)
        t = (hash2(k, 0, seed) - 0.5) * 0.7
        t = np.where((u % w) == 0, -1.0, t)
        t = np.where((hash2(np.floor_divide(v, 11), k, seed + 3) > 0.88) & ((v % 11) == 0), t - 0.8, t)
        z = P[..., 2]
        below = z < zw
        t = np.where(below, t - 2.4, t)
        t = np.where(np.abs(z - zw) < 0.045, t + 1.6, t)
        barn = below & (hash2(u, v, seed + 7) < 0.045)
        t = np.where(barn, t + 2.6, t)
        weed = below & (z > zw - 0.5) & (hash2(np.floor_divide(u, 2), np.floor_divide(v, 3), seed + 9) > 0.72)
        return np.where(weed, 1.9, t), weed
    return f


def m_pile(zw):
    """A timber that stands in the sea: bare above, tarred and weeded below."""
    ring = town.m_rings(5)
    def f(u, v, P, seed):
        t, _ = ring(u, v, P, seed)
        z = P[..., 2]
        below = z < zw
        t = np.where(below, t - 1.4, t)
        barn = below & (z > zw - 0.8) & (hash2(u, v, seed + 3) < 0.2)
        t = np.where(barn, t + 2.2, t)
        weed = below & (hash2(np.floor_divide(u, 2), 0, seed + 5) > 0.5) & ((zw - z) < 0.9) & ((u % 2) == 0)
        return np.where(weed, 2.4, t), weed
    return f


def m_lash(step=7):
    """A roll of sailcloth made fast along its yard: a dark turn of rope round it every so often."""
    def f(u, v, P, seed):
        t = np.round((fbm(u / 5.0, v / 9.0, seed, 2) - 0.5) * 2.4) * 0.45
        return np.where((v % step) == 0, t - 1.6, t), None
    return f


STONE = lambda zw: M('stone', 4.0, m_sea_wall(zw), ramp2='weed')
TOP = M('stone', 4.7, m_ashlar(18, 9, 5))
ROPE = M('straw', 3.9)
TAR = M('dark', 3.4, m_planks(3, 'v'))
BRONZE = M('bronze', 4.3, gloss=0.03)
GREEN = M('verdigris', 3.6, m_mottle(5, 0.6))
WEED = M('weed', 2.6, m_stripes(2, 'u'), ramp2='cypress', soft=True)
PILE = lambda zw: M('wood', 3.9, m_pile(zw), ramp2='weed')


# ------------------------------------------------------------------ the quay, all the way down
def quay_face(length, seed=0, rings=True, fenders=True, drains=()):
    """The front of a quay as it is with no sea against it: QTOP tiles of wall, running east from the origin,
    which is the foot of it on the bed. The top LIP of it is what the waking town sees over the water.
    fenders: tarred timbers stood against it for the ships to lie on. drains: x of each drain mouth."""
    r = rnd(seed)
    m = Model()
    st = STONE(DEEP)
    m.part(); m.box(0, 0, 0, length, 0.6, QTOP, st, top=TOP)
    # the footing: a course of bigger stone standing out a hand at the bottom
    m.part(); m.box(0, -0.1, 0, length, 0, 0.34, M('stone', 2.9, m_ashlar(22, 6)), top=M('stone', 3.6))
    if rings:
        x = 1.2
        m.part()
        while x < length - 0.5:
            m.box(x, -0.03, DEEP + 0.14, x + 0.16, 0, DEEP + 0.3, BRONZE)
            x += 3.4
    if fenders:
        x = 2.6 + float(r.uniform(0, 1))
        while x < length - 1.0:
            m.part(); m.limb([(x, -0.12, 0.0), (x, -0.1, QTOP - 0.1)], [0.12, 0.1], PILE(DEEP), n=7)
            x += float(r.uniform(4.2, 6.0))
    for dx in drains:
        _mouth(m, dx)
    return m


def _mouth(m, dx, y=0.0, s=1.0):
    """A drain: an arched mouth a man could go up on his knees."""
    m.part(); m.face([(dx - 0.42 * s, 0.0), (dx + 0.42 * s, 0.0), (dx + 0.42 * s, 0.55 * s), (dx + 0.3 * s, 0.8 * s), (dx, 0.9 * s), (dx - 0.3 * s, 0.8 * s), (dx - 0.42 * s, 0.55 * s)],
                     y - 0.105, M('dark', 0.8))
    m.part()
    for k in range(7):
        a = math.pi * k / 6.0
        m.box(dx + math.cos(a) * 0.5 * s - 0.08, y - 0.14, (0.52 + math.sin(a) * 0.42) * s - 0.07, dx + math.cos(a) * 0.5 * s + 0.08, y - 0.1, (0.52 + math.sin(a) * 0.42) * s + 0.07,
              M('stone', 3.4))


def shaft_mouth(s=1.15):
    """The foot of the Harbour Fire's ash shaft, where it comes out of the mole: the origin is the middle of its sill."""
    m = Model()
    _mouth(m, 0.0, 0.0, s)
    # four hundred years of it have run down the wall under the sill
    m.part(); m.face([(-0.3 * s, 0.0), (0.3 * s, 0.0), (0.22 * s, 0.06)], -0.11, M('stone', 4.6))
    return m


def ash_heap(seed=0, s=1.0):
    """Ash and clinker, as the sea left it: pale, caked, with the black glass of old fires in it."""
    r = rnd(seed)
    m = Model()
    ash = M('stone', 4.5, m_mottle(4, 0.6, specks=0.05, speck_t=-1.6))
    m.part(); m.blob(0, 0.3 * s, 0.0, 0.8 * s, 0.5 * s, 0.34 * s, ash, seed=seed, bump=0.2, n=10, rings=5)
    m.part()
    for k in range(5):
        a = float(r.uniform(0, 6.28)); rr = float(r.uniform(0.2, 0.7)) * s
        m.blob(rr * math.cos(a), 0.3 * s + rr * 0.6 * math.sin(a), 0.16 * s, 0.1 * s, 0.09 * s, 0.07 * s, M('dark', 2.2 + 0.6 * (k % 2), gloss=0.04), seed=k, bump=0.3, n=6, rings=3, facet=True)
    return m


def bastion(rx, ry, h=QTOP, seed=0):
    """The round head of a mole, as a wall: a drum of dressed stone rx by ry tiles across and h high, its origin the middle
    of its foot. (h = LIP: only what stands out of the water, for the waking world's picture.)"""
    m = Model()
    m.part(); m.turned(0, 0, [(rx + 0.06, 0.0), (rx + 0.06, 0.3), (rx, 0.34), (rx, h)], STONE(DEEP if h > LIP + 0.1 else -9.0), n=28, cap=TOP, squash=ry / rx)
    return m


def quay_stairs(w=2.0, run=3.0, n=11, seed=0):
    """The watermen's stairs: a flight standing out from the quay, from the bed up to the top of it. The origin is
    its south-west foot; it climbs north. Under the water line the treads are dark and slippery; above it, worn pale."""
    m = Model()
    for i in range(n):
        z1 = QTOP * (i + 1) / n
        wet = z1 < DEEP + 0.05
        tread = M('stone', 3.3 if wet else 4.8, m_mottle(6, 0.5, specks=0.05 if wet else 0, speck_t=1.8), ramp2='weed')
        riser = M('stone', 2.6 if wet else 3.7, m_sea_wall(DEEP, 9, 5), ramp2='weed')
        m.part(); m.box(0, run * i / n, 0, w, run, z1, riser, top=tread)
    # a kerb down each side, a stone thick
    for x0 in (-0.16, w):
        m.part(); m.box(x0, 0, 0, x0 + 0.16, run, 0.3, M('stone', 3.0));
    return m


def pile(h=QTOP, seed=0, cap=True):
    """One timber of a jetty, from the bed to the deck."""
    m = Model()
    m.part(); m.limb([(0, 0.1, 0), (0.02, 0.1, h)], [0.13, 0.11], PILE(DEEP), n=7)
    if cap:
        m.part(); m.limb([(0.02, 0.1, h - 0.3), (0.02, 0.1, h - 0.2)], 0.125, ROPE, n=7, cap=False)
    return m


def jetty_piles(w=2.0, seed=0, brace=True):
    """The row of piles under the outer end of a jetty w wide, as seen with no water round them: the origin is the bed
    under the jetty's south-west corner. The deck edge they carry is drawn with them, so the row has a top."""
    m = Model()
    n = max(2, int(round(w / 1.0)) + 1)
    for k in range(n):
        x = 0.14 + (w - 0.28) * k / (n - 1)
        m.part(); m.limb([(x, 0.12, 0), (x, 0.12, QTOP - 0.16)], [0.13, 0.11], PILE(DEEP), n=7)
    if brace:
        m.part(); m.beam((0.14, 0.14, 0.9), (w - 0.14, 0.14, DEEP - 0.5), 0.1, M('wood', 3.2))
        m.part(); m.beam((w - 0.14, 0.16, 0.9), (0.14, 0.16, DEEP - 0.5), 0.1, M('wood', 3.0))
    m.part(); m.box(-0.06, 0, QTOP - 0.2, w + 0.06, 0.3, QTOP, M('wood', 4.2, m_planks(4, 'h')), top=M('wood', 4.6, m_planks(6, 'v')))
    return m


def mole_face(length, seed=0, rough=True):
    """The sea side of the breakwater with the sea gone: not dressed like the quay but piled, great undressed
    blocks tumbled into a slope, weed to the line and bare above."""
    r = rnd(seed)
    m = Model()
    x = 0.0
    while x < length:
        w = float(r.uniform(1.0, 2.2))
        for k in range(4):
            z0 = QTOP * k / 4.0
            out = (3 - k) * 0.42 + float(r.uniform(-0.1, 0.14))
            m.part(); m.box(x + float(r.uniform(-0.1, 0.1)), -out, z0, min(length, x + w), 0.5, z0 + QTOP / 4.0 + 0.02,
                            M('stone', 3.5 + 0.25 * k, m_sea_wall(DEEP, 26, 9, seed2=k + 5), ramp2='weed'), top=M('stone', 4.2 + 0.2 * k, m_mottle(8, 0.5)))
        x += w
    return m


# ------------------------------------------------------------------ ships
def _hull(m, L, B, sheer, draft, zw, dry, n=27, ring=15, mat=None, full=2.4, sharp=0.55, keel_up=3.0):
    """The planking of a hull, stem to stern: sections from the far gunwale down under the keel and up to the near one.
    Returns (grid, cy): grid[i, k] the point of section i at ring place k."""
    cy = B / 2.0
    mat = mat or M('cedar', 4.1, m_hull(zw), ramp2='weed')
    secs = []
    for i in range(n):
        s = -1 + 2 * i / (n - 1.0)
        hb = (B / 2.0) * max(0.0, 1 - abs(s) ** full) ** sharp + 0.03
        zg = sheer(s)
        zk = -draft * (1 - abs(s) ** keel_up)
        pts = []
        for k in range(ring):
            a = math.pi * (ring - 1 - k) / (ring - 1.0)              # far gunwale first
            down = math.sin(a) ** 0.72
            z = zg - (zg - zk) * down
            y = cy - math.cos(a) * hb * (1 - 0.10 * down)            # a little tumblehome under the wale
            if not dry:
                z = max(z, 0.0)
            pts.append((s * L / 2.0, y, zw + z))
        secs.append(pts)
    g = np.array(secs)
    m.part(); m.sheet(g, mat, two=True)
    return g, cy


def _deck(m, g, cy, drop=0.3, mat=None, inset=0.93):
    """A deck let in a little below the gunwales."""
    n = g.shape[0]
    mat = mat or M('wood', 4.5, m_planks(3, 'v'))
    rows = []
    for i in range(n):
        far, near = g[i, 0], g[i, -1]
        hb = (far[1] - near[1]) / 2.0 * inset
        z = min(far[2], near[2]) - drop
        rows.append([(far[0], cy + hb * t, z) for t in (1.0, 0.5, 0.0, -0.5, -1.0)])
    m.part(); m.sheet(np.array(rows), mat, two=True)
    return np.array(rows)


def merchantman(seed=0, dry=False, cargo=True, moor=None, anchor=False, mast=True, into=None, awning=True):
    """A round ship of the coast trade, lying east and west, about ten tiles long: cedar sides, a tarred bottom, a red
    wale, high posts at stem and stern, one mast with its yard braced fore and aft and the sail made fast along it,
    two steering oars, an awning aft, and her cargo of jars standing in a rack in the waist.
    dry: as she hangs with the sea gone (built on the bed, DEEP under her water line): the whole hull, the keel, the
    blades of the oars, and (anchor) her cable straight down to a stone anchor on the bottom.
    moor: ('n', x) lines from her to a quay north of her, made fast there at height LIP over the water."""
    r = rnd(seed)
    m = into if into is not None else Model()
    L, B = 10.0, 3.0
    zw = DEEP if dry else 0.0
    sheer = lambda s: 0.78 + 0.86 * abs(s) ** 2.2
    g, cy = _hull(m, L, B, sheer, 1.05, zw, dry)
    dk = _deck(m, g, cy)
    n = g.shape[0]
    mid = n // 2
    deck_z = dk[mid, 2, 2]
    # the wale: a red strake under the gunwale on the side we see, and the rubbing strake below it
    m.part(); m.limb([tuple(g[i, -1] + np.array([0, -0.03, -0.12])) for i in range(1, n - 1)], 0.05, M('red', 3.3), n=5, cap=False)
    m.part(); m.limb([tuple(g[i, -2] + np.array([0, -0.03, 0.0])) for i in range(1, n - 1)], 0.035, M('wood', 3.0), n=5, cap=False)
    # the gunwale rail, both sides
    for k in (0, -1):
        m.part(); m.limb([tuple(g[i, k] + np.array([0, 0, 0.02])) for i in range(n)], 0.045, M('wood', 4.9), n=5, cap=False)
    # stem and stern posts: the stem goes up straight and a little forward; the stern post curls inboard
    bow, stern = g[-1, 0].copy(), g[0, 0].copy()
    bow[1] = cy; stern[1] = cy
    post = M('wood', 4.4, town.m_rings(4))
    m.part(); m.limb([tuple(bow + np.array([-0.05, 0, -0.4])), tuple(bow + np.array([0.1, 0, 0.5])), tuple(bow + np.array([0.16, 0, 1.15]))], [0.13, 0.11, 0.08], post, n=7)
    m.part(); m.limb([tuple(bow + np.array([0.16, 0, 1.12])), tuple(bow + np.array([0.16, 0, 1.3]))], 0.1, BRONZE, n=7)
    m.part(); m.limb([tuple(stern + np.array([0.05, 0, -0.4])), tuple(stern + np.array([-0.12, 0, 0.55])), tuple(stern + np.array([-0.02, 0, 1.2])), tuple(stern + np.array([0.3, 0, 1.45]))],
                     [0.13, 0.11, 0.09, 0.06], post, n=7)
    # the keel, proud of the planks (only seen when she hangs)
    if dry:
        kk = g.shape[1] // 2
        m.part(); m.limb([tuple(g[i, kk] + np.array([0, 0, -0.05])) for i in range(1, n - 1)], 0.07, M('dark', 3.0), n=5, cap=False)
    if mast:
        # the mast, stepped amidships; the yard braced fore and aft with the sail made fast along it
        top = zw + 6.1
        m.part(); m.limb([(0.0, cy, deck_z), (0.0, cy, top)], [0.13, 0.08], post, n=8)
        m.part(); m.limb([(0.0, cy, top - 0.5), (0.0, cy, top - 0.38)], 0.13, ROPE, n=7, cap=False)
        yz = top - 0.75
        m.part(); m.limb([(-3.7, cy - 0.16, yz - 0.1), (-1.5, cy - 0.16, yz + 0.02), (1.5, cy - 0.16, yz + 0.02), (3.7, cy - 0.16, yz - 0.1)], [0.05, 0.075, 0.075, 0.05], post, n=6)
        sail = M('linen', 3.7, m_lash(9), soft=True)
        pts, rad = [], []
        for q in range(15):
            t = -1 + 2 * q / 14.0
            pts.append((t * 3.45, cy - 0.17, yz - 0.17 - 0.02 * math.cos(t * 7) - 0.06 * abs(t)))
            rad.append(0.15 * (1 - 0.6 * abs(t) ** 3) + 0.012 * math.sin(q * 2.1 + seed))
        m.part(); m.limb(pts, rad, sail, n=7)
        # standing rigging: forestay, backstay, two shrouds a side, the lifts to the yardarms
        line = M('trunk', 2.6)
        bowtop = bow + np.array([0.16, 0, 1.1]); sterntop = stern + np.array([0.0, 0, 1.2])
        m.part()
        for a, b in (((0, cy, top - 0.42), tuple(bowtop)), ((0, cy, top - 0.42), tuple(sterntop)),
                     ((0, cy, top - 0.44), (-3.6, cy - 0.16, yz - 0.06)), ((0, cy, top - 0.44), (3.6, cy - 0.16, yz - 0.06))):
            m.limb([a, b], 0.02, line, n=4, cap=False)
        for sx in (-0.75, 0.75):
            i = int(round((sx / (L / 2.0) + 1) / 2.0 * (n - 1)))
            for k in (0, -1):
                m.limb([(0, cy, top - 0.5), tuple(g[i, k] + np.array([0, 0, 0.04]))], 0.02, line, n=4, cap=False)
    # the steering oars, one on each quarter, slung in a rope grommet and leaning aft
    for k, side in ((0, 1), (-1, -1)):
        i = 3
        at = g[i, k] + np.array([0, 0.05 * side, 0.0])
        head = at + np.array([0.75, 0.0, 0.95])
        foot = at + np.array([-0.85, 0.12 * side, -1.5])
        if not dry:
            f = (at[2] - 0.02) / max(1e-6, at[2] - foot[2])          # (cut off where it goes into the water)
            foot = at + (foot - at) * min(1.0, f)
        m.part(); m.limb([tuple(head), tuple(at), tuple(foot)], [0.04, 0.05, 0.05], post, n=5)
        if dry:
            m.part(); m.beam(tuple(foot + np.array([0.3, 0, 0.5])), tuple(foot + np.array([-0.12, 0, -0.2])), 0.07, M('wood', 3.2), h=0.4)
    if awning:
        # the awning aft: four posts and a striped cloth sagging between them
        ax0, ax1 = -4.0, -2.3
        ah = deck_z + 0.25
        posts = [(ax0, cy + 0.85), (ax1, cy + 1.0), (ax0, cy - 0.85), (ax1, cy - 1.0)]
        m.part()
        for (px, py) in posts:
            m.limb([(px, py, ah), (px, py, ah + 0.95)], 0.04, post, n=5)
        cg = np.zeros((5, 6, 3))
        for i in range(5):
            for q in range(6):
                u, v = i / 4.0, q / 5.0
                x = ax0 + (ax1 - ax0) * v
                y = (cy + 0.92) + ((cy - 0.92) - (cy + 0.92)) * u
                cg[i, q] = (x, y, ah + 0.97 - 0.14 * math.sin(math.pi * u) * math.sin(math.pi * v) - 0.03 * math.sin(v * 9))
        m.part(); m.sheet(cg, town.cloth('red', 'cream', 4), two=True)
        m.part(); m.quad((ax0, cy - 0.93, ah + 0.72), (ax1, cy - 1.0, ah + 0.72), (ax1, cy - 1.0, ah + 0.93), (ax0, cy - 0.93, ah + 0.93), M('red', 2.9), two=True)
    if cargo:
        # the waist: jars standing in a rack, necks up; bales forward; a coil; her spare anchor
        jar = M('clay', 4.2, gloss=0.012)
        m.part()
        for q in range(7):
            for row in (0, 1):
                jx = 0.9 + q * 0.34; jy = cy + 0.28 - row * 0.56 + (0.05 if q % 2 else 0)
                m.turned(jx, jy, [(0.03, deck_z), (0.12, deck_z + 0.2), (0.13, deck_z + 0.42), (0.06, deck_z + 0.56), (0.07, deck_z + 0.66)], jar, n=7, cap=M('dark', 1.6))
        m.part(); m.box(0.72, cy - 0.5, deck_z, 3.25, cy - 0.44, deck_z + 0.3, M('wood', 3.6)); m.box(0.72, cy + 0.44, deck_z, 3.25, cy + 0.5, deck_z + 0.3, M('wood', 3.6))
        sack = M('roof', 3.9, m_mottle(4, 0.5), soft=True)
        for q, (bx, by) in enumerate(((-1.25, cy + 0.34), (-1.3, cy - 0.34))):
            m.part(); m.box(bx - 0.36, by - 0.26, deck_z, bx + 0.36, by + 0.26, deck_z + 0.34, sack, top=M('roof', 4.5, m_mottle(4, 0.4), soft=True))
            m.part(); m.box(bx - 0.03, by - 0.27, deck_z, bx + 0.03, by + 0.27, deck_z + 0.35, ROPE)
        m.part(); m.turned(3.9, cy + 0.1, [(0.0, deck_z), (0.26, deck_z + 0.02), (0.26, deck_z + 0.12), (0.12, deck_z + 0.14)], ROPE, n=9, cap=M('straw', 2.6))
    if moor:
        # mooring lines to the quay north of her: from bow and stern, sagging, to a ring at the top of the wall
        for i, mx in ((n - 3, moor[0]), (2, moor[1])):
            a = g[i, 0] + np.array([0, 0, 0.05])
            b = np.array([mx, moor[2], zw + LIP - 0.1])
            mid_ = (a + b) / 2.0 + np.array([0, 0, -0.3])
            m.part(); m.limb([tuple(a), tuple(mid_), tuple(b)], 0.028, ROPE, n=4, cap=False)
    if dry and anchor:
        # her cable, straight down from the bow, and the anchor it ends in: a slab of stone with three holes
        hx = float(g[-3, -1][0]); hy = cy - 0.3
        m.part(); m.limb([(hx, hy, zw + 0.9), (hx + 0.04, hy, zw - 1.2), (hx + 0.1, hy - 0.05, 0.42)], 0.03, ROPE, n=4, cap=False)
        _anchor_stone(m, hx + 0.1, hy - 0.05, seed)
    return m


def galley(seed=0, dry=False, moor=None):
    """The Tireless: a war galley, long and low and narrow, with a bronze beak at the water line, a row of shields along
    her rail, her oars run in and stowed, her mast struck and lashed down in its crutches, and aft the stroke-master's
    platform with the drum on it. Thirteen tiles of her."""
    m = Model()
    L, B = 13.0, 2.3
    zw = DEEP if dry else 0.0
    sheer = lambda s: 0.62 + 0.25 * abs(s) ** 2.0 + (0.9 * max(0.0, -s - 0.72) / 0.28 if s < -0.72 else 0.0)
    g, cy = _hull(m, L, B, sheer, 0.7, zw, dry, n=31, mat=M('wood', 3.5, m_hull(zw), ramp2='weed'), full=3.0, sharp=0.6, keel_up=4.0)
    dk = _deck(m, g, cy, drop=0.22)
    n = g.shape[0]
    deck_z = dk[n // 2, 2, 2]
    post = M('wood', 4.3, town.m_rings(4))
    # the beak: bronze, at the water line, a blunt three-finned ram
    bow = g[-1, 0].copy(); bow[1] = cy
    m.part(); m.limb([tuple(bow + np.array([-0.5, 0, -0.62 - (0.0 if dry else 0.0)])), tuple(bow + np.array([0.75, 0, -0.58]))], [0.2, 0.09], BRONZE, n=7)
    m.part(); m.beam(tuple(bow + np.array([-0.1, 0, -0.6])), tuple(bow + np.array([0.6, 0, -0.58])), 0.05, GREEN, h=0.34)
    # the stem above it, raked back and capped
    m.part(); m.limb([tuple(bow + np.array([-0.2, 0, -0.5])), tuple(bow + np.array([-0.05, 0, 0.35])), tuple(bow + np.array([-0.35, 0, 0.9]))], [0.12, 0.1, 0.07], post, n=7)
    # the stern: swept up and over, the way a scorpion carries its tail
    st = g[0, 0].copy(); st[1] = cy
    m.part(); m.limb([tuple(st + np.array([0.1, 0, -0.3])), tuple(st + np.array([-0.3, 0, 0.5])), tuple(st + np.array([-0.2, 0, 1.2])), tuple(st + np.array([0.35, 0, 1.6])), tuple(st + np.array([0.8, 0, 1.45]))],
                     [0.12, 0.1, 0.08, 0.06, 0.04], post, n=7)
    # the rail on stanchions, and a shield hung on it at every thwart, on the side we see
    rail_z = lambda i: g[i, -1][2] + 0.42
    m.part(); m.limb([tuple(np.array([g[i, -1][0], g[i, -1][1] + 0.02, rail_z(i)])) for i in range(3, n - 4)], 0.035, M('wood', 4.8), n=5, cap=False)
    m.part()
    for i in range(3, n - 4, 2):
        m.limb([tuple(g[i, -1] + np.array([0, 0.02, 0])), (g[i, -1][0], g[i, -1][1] + 0.02, rail_z(i))], 0.025, post, n=4, cap=False)
    disc = M('bronze', 4.1, gloss=0.04)
    boss = M('bronze', 5.2, gloss=0.06)
    for q, i in enumerate(range(5, n - 6, 2)):
        x, y, z = g[i, -1][0], g[i, -1][1] - 0.05, g[i, -1][2] + 0.2
        m.part()
        pts = [(x + math.cos(a) * 0.24, z + math.sin(a) * 0.24) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
        m.face(pts, y, disc if q % 3 else M('verdigris', 3.9, m_mottle(4, 0.5)))
        m.part(); m.face([(x + math.cos(a) * 0.07, z + math.sin(a) * 0.07) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], y - 0.02, boss)
    # oar ports along the side, shut with leather, and the oars themselves stowed along the deck in two bundles
    m.part()
    for i in range(5, n - 6):
        x, y, z = g[i, -3][0], g[i, -3][1] - 0.03, g[i, -3][2] + 0.02
        m.face([(x - 0.06, z - 0.05), (x + 0.06, z - 0.05), (x + 0.06, z + 0.05), (x - 0.06, z + 0.05)], y, M('dark', 1.4))
    oar = M('wood', 4.6)
    m.part()
    for q in range(6):
        oy = cy - 0.36 + q * 0.07
        m.limb([(-3.6 + 0.05 * q, oy, deck_z + 0.08 + 0.04 * (q % 3)), (3.4 + 0.05 * q, oy, deck_z + 0.08 + 0.04 * (q % 3))], 0.03, oar, n=4)
    m.part()
    for q in range(6):
        oy = cy - 0.36 + q * 0.07
        m.box(3.3 + 0.05 * q, oy - 0.01, deck_z + 0.04, 4.1 + 0.05 * q, oy + 0.01, deck_z + 0.2 + 0.03 * (q % 2), M('wood', 4.0))
    # the mast, struck, lying fore and aft in two crutches
    m.part()
    for cx in (-1.8, 2.6):
        m.beam((cx, cy + 0.42, deck_z), (cx, cy + 0.42, deck_z + 0.62), 0.07, post)
        m.beam((cx, cy + 0.3, deck_z + 0.6), (cx, cy + 0.54, deck_z + 0.6), 0.07, post)
    m.part(); m.limb([(-3.4, cy + 0.42, deck_z + 0.7), (4.0, cy + 0.42, deck_z + 0.7)], [0.1, 0.07], post, n=7)
    m.part(); m.limb([(-3.0, cy + 0.42, deck_z + 0.86), (3.2, cy + 0.42, deck_z + 0.86)], 0.12, M('linen', 4.1, m_lash(6), soft=True), n=6)
    # the stroke-master's platform aft, the drum on it, the mallet where it was let fall
    px0, px1 = -5.6, -4.2
    m.part(); m.box(px0, cy - 0.6, deck_z, px1, cy + 0.6, deck_z + 0.3, M('wood', 3.8, m_planks(4, 'v')), top=M('wood', 4.6, m_planks(3, 'h')))
    m.part(); m.turned(-4.9, cy + 0.05, [(0.24, deck_z + 0.3), (0.3, deck_z + 0.52), (0.26, deck_z + 0.78)], M('cedar', 3.8), n=10, cap=M('linen', 4.8))
    if moor:
        for i, mx in ((n - 4, moor[0]), (3, moor[1])):
            a = g[i, 0] + np.array([0, 0, 0.05]); b = np.array([mx, moor[2], zw + LIP - 0.1])
            mid_ = (a + b) / 2.0 + np.array([0, 0, -0.25])
            m.part(); m.limb([tuple(a), tuple(mid_), tuple(b)], 0.028, ROPE, n=4, cap=False)
    if dry:
        kk = g.shape[1] // 2
        m.part(); m.limb([tuple(g[i, kk] + np.array([0, 0, -0.04])) for i in range(1, n - 1)], 0.06, M('dark', 3.0), n=5, cap=False)
    return m


def small_boat(seed=0, dry=False, L=5.6, B=1.7, lantern=True, gear='line', tar=False):
    """An open boat. The pilot's is six tiles of it, built to be rowed out to anything in any weather, a lantern on a pole
    in the bow (out) and the lead line coiled in the stern sheets; a fishing boat is four, tarred, with a net in her."""
    m = Model()
    zw = DEEP if dry else 0.0
    k_ = L / 5.6
    sheer = lambda s: (0.42 + 0.34 * abs(s) ** 2.0) * (0.8 + 0.2 * k_)
    g, cy = _hull(m, L, B, sheer, 0.5 * (0.7 + 0.3 * k_), zw, dry, n=19, ring=11, mat=M('dark' if tar else 'wood', 3.6 if tar else 4.0, m_hull(zw), ramp2='weed'))
    n = g.shape[0]
    # open: the inside is the bottom boards, well down
    rows = []
    for i in range(n):
        far, near = g[i, 0], g[i, -1]
        hb_ = (far[1] - near[1]) / 2.0 * 0.8
        rows.append([(far[0], cy + hb_ * t, zw + 0.12) for t in (1.0, 0.0, -1.0)])
    m.part(); m.sheet(np.array(rows[2:-2]), M('wood', 3.0, m_planks(3, 'v')), two=True)
    m.part()
    for tx in (-0.25 * L, -0.07 * L, 0.125 * L):
        i = int(round((tx / (L / 2.0) + 1) / 2.0 * (n - 1)))
        m.box(tx - 0.1, g[i, -1][1] + 0.06, zw + 0.3 + 0.06 * k_, tx + 0.1, g[i, 0][1] - 0.06, zw + 0.35 + 0.06 * k_, M('wood', 4.6))
    for k in (0, -1):
        m.part(); m.limb([tuple(g[i, k] + np.array([0, 0, 0.02])) for i in range(n)], 0.04, M('wood', 4.8), n=5, cap=False)
    bow = g[-1, 0].copy(); bow[1] = cy
    if lantern:
        m.part(); m.limb([(bow[0] - 0.5, cy, zw + 0.3), (bow[0] - 0.45, cy, zw + 1.9)], 0.035, M('wood', 4.4), n=5)
        m.part(); m.box(bow[0] - 0.56, cy - 0.1, zw + 1.72, bow[0] - 0.34, cy + 0.1, zw + 2.0, M('bronze', 3.4), top=M('bronze', 4.4))
    if gear == 'line':
        m.part(); m.turned(-0.36 * L, cy, [(0.0, zw + 0.14), (0.2, zw + 0.16), (0.2, zw + 0.24), (0.08, zw + 0.26)], ROPE, n=8, cap=M('straw', 2.6))
    elif gear == 'net':
        m.part(); m.blob(0.28 * L * (1 if seed % 2 else -1), cy, zw + 0.24, 0.34, 0.26, 0.14, M('straw', 3.6, shore.m_net(3), soft=True), seed=seed, n=8, rings=3)
    if dry:
        kk = g.shape[1] // 2
        m.part(); m.limb([tuple(g[i, kk] + np.array([0, 0, -0.03])) for i in range(1, n - 1)], 0.045, M('dark', 3.0), n=5, cap=False)
    return m


def pilot_boat(seed=0, dry=False):
    return small_boat(seed, dry)


def fishing_boat(seed=0, dry=False):
    return small_boat(seed, dry, L=4.2, B=1.5, lantern=False, gear='net', tar=True)


def on_the_slip(seed=0, launched=False):
    """The shipyard's hull, on its slip: keel, stem, sternpost and every frame up, planked from the keel to the turn of
    the bilge on the side we see and wanting the rest, shored with props, a staging along her. One plank lies ready
    on trestles. This is what the waking world has. (launched: the same ship finished, for the dream to float.)"""
    m = Model()
    L, B = 9.0, 2.8
    if launched:
        return merchantman(seed + 5, dry=True, cargo=False)
    cy = B / 2.0 + 0.2
    rib = M('wood', 4.6, town.m_rings(3))
    plank = M('wood', 4.9, m_planks(3, 'v'))
    lift = 0.5                                           # she stands on blocks
    sheer = lambda s: 1.5 + 0.7 * abs(s) ** 2.2
    n = 19
    secs = []
    for i in range(n):
        s = -1 + 2 * i / (n - 1.0)
        hb = (B / 2.0) * max(0.0, 1 - abs(s) ** 2.4) ** 0.55 + 0.03
        zg = sheer(s) + lift
        pts = []
        for k in range(13):
            a = math.pi * (12 - k) / 12.0
            down = math.sin(a) ** 0.72
            pts.append((s * L / 2.0, cy - math.cos(a) * hb, zg - (zg - lift) * down))
        secs.append(pts)
    g = np.array(secs)
    # frames: every section a rib, far gunwale to near
    m.part()
    for i in range(1, n - 1):
        m.limb([tuple(p) for p in g[i]], 0.045, rib, n=4, cap=False)
    # the keel on its blocks, the posts
    m.part(); m.limb([tuple(g[i, 6] + np.array([0, 0, -0.04])) for i in range(n)], 0.08, M('wood', 3.6), n=5)
    m.part()
    for bx in (-3.4, -1.7, 0.0, 1.7, 3.4):
        m.box(bx - 0.2, cy - 0.34, 0, bx + 0.2, cy + 0.34, lift - 0.1, M('wood', 3.4, m_planks(4, 'h')), top=M('wood', 4.2))
    post = M('wood', 4.4, town.m_rings(4))
    bow, st = g[-1, 6].copy(), g[0, 6].copy()
    m.part(); m.limb([tuple(bow), tuple(bow + np.array([0.3, 0, 1.3])), tuple(bow + np.array([0.4, 0, 2.9]))], [0.12, 0.1, 0.07], post, n=6)
    m.part(); m.limb([tuple(st), tuple(st + np.array([-0.3, 0, 1.3])), tuple(st + np.array([-0.3, 0, 2.7]))], [0.12, 0.1, 0.07], post, n=6)
    # the planking so far: garboard to the turn of the bilge on our side, three strakes on the far side
    m.part(); m.sheet(g[:, 7:11], plank, two=True)
    m.part(); m.sheet(g[:, 4:6], plank, two=True)
    # shores: props leaned against her to hold her up
    m.part()
    for bx in (-3.0, -1.0, 1.0, 3.0):
        i = int(round((bx / (L / 2.0) + 1) / 2.0 * (n - 1)))
        top = g[i, -2]
        m.beam((bx, top[1] - 1.0, 0.0), tuple(top), 0.08, M('wood', 3.8))
    # the staging: two trestles and a plank along her near side, a ladder up to it
    m.part()
    for bx in (-2.6, 2.6):
        m.beam((bx, -0.55, 0), (bx, -0.55, 1.25), 0.07, MT.beam); m.beam((bx, -0.15, 0), (bx, -0.15, 1.25), 0.07, MT.beam)
        m.beam((bx, -0.6, 1.25), (bx, -0.1, 1.25), 0.07, MT.beam)
    m.part(); m.box(-2.9, -0.5, 1.28, 2.9, -0.2, 1.34, M('wood', 4.7, m_planks(4, 'h')))
    # the last plank, steamed and ready, across two trestles in front of her
    m.part(); m.box(-1.6, -1.25, 0.5, 2.4, -1.05, 0.56, plank)
    m.part()
    for bx in (-1.2, 2.0):
        m.beam((bx - 0.2, -1.15, 0), (bx, -1.15, 0.5), 0.05, MT.beam); m.beam((bx + 0.2, -1.15, 0), (bx, -1.15, 0.5), 0.05, MT.beam)
    return m


# ------------------------------------------------------------------ what lies on the bottom
def _anchor_stone(m, x, y, seed=0, rot=None):
    """The stone itself, lying flat: narrow at the head, where the one hole for the cable is; broad and heavy at the foot."""
    r = rnd(seed)
    st = M('stone', 3.3, m_mottle(6, 0.5, specks=0.05, speck_t=1.4))
    m.push(at=(x, y, 0), rot=float(r.uniform(-40, 40)) if rot is None else rot)
    m.part(); m.prism([(-0.36, -0.3), (0.36, -0.3), (0.3, 0.1), (0.14, 0.42), (-0.14, 0.42), (-0.3, 0.1)], 0, 0.2, st, top=M('stone', 3.9, m_mottle(6, 0.4)))
    m.part(); m.turned(0.0, 0.26, [(0.065, 0.2), (0.065, 0.215)], M('dark', 1.2), n=6, cap=M('dark', 1.2))
    m.pop()


def stone_anchor(seed=0, rope=0.0):
    """A stone anchor where it was let go: a slab narrow at the head with one hole through it for the cable.
    rope: how much cable still stands up from it (tiles), cut or rotted through above."""
    m = Model()
    _anchor_stone(m, 0.0, 0.3, seed, rot=(seed * 37) % 60 - 30)
    if rope > 0:
        m.part(); m.limb([(0.0, 0.52, 0.2), (0.05, 0.54, rope * 0.6), (0.0, 0.52, rope)], 0.03, ROPE, n=4)
    return m


def jars_lost(seed=0, n=4):
    """Jars that went over the side, at one time and another: lying on their sides, sunk a little into the bottom, one of
    them standing on its head with only the foot of it showing, one broken."""
    r = rnd(seed)
    m = Model()
    jar = M('clay', 3.3, m_mottle(4, 0.5, specks=0.08, speck_t=1.5), gloss=0.01)
    prof = [(0.03, -0.44), (0.12, -0.28), (0.19, 0.0), (0.17, 0.22), (0.08, 0.36), (0.07, 0.46), (0.1, 0.5)]
    for k in range(n):
        x = -0.8 + 1.6 * k / max(1, n - 1) + float(r.uniform(-0.12, 0.12)); y = float(r.uniform(0.1, 0.8))
        if k == n - 1:
            m.part(); m.turned(x, y, [(0.17, 0.0), (0.12, 0.2), (0.03, 0.36)], jar, n=8, cap=M('clay', 2.6))      # upside down, half sunk
            continue
        m.push(at=(x, y, 0.15), rot=float(r.uniform(-70, 70)), ry=90.0)
        m.part(); m.turned(0, 0, prof if k != 1 else prof[:4], jar, n=8, cap=M('dark', 1.2))
        m.pop()
    return m


def ingots(seed=0, n=6):
    """Copper, cast in the shape of a hide stretched to dry, so that a man can carry one on his shoulder by its four
    corners. A stack of them, gone green, where a boat let them go."""
    r = rnd(seed)
    m = Model()
    cu = M('bronze', 3.6, m_mottle(4, 0.6))
    gr = M('verdigris', 3.8, m_mottle(4, 0.7, specks=0.06, speck_t=1.2))
    def hide(x, y, z, rot, mat):
        m.push(at=(x, y, z), rot=rot)
        pts = [(-0.42, -0.26), (-0.2, -0.17), (0.2, -0.17), (0.42, -0.26), (0.33, 0.0), (0.42, 0.26), (0.2, 0.17), (-0.2, 0.17), (-0.42, 0.26), (-0.33, 0.0)]
        m.part(); m.prism(pts, 0, 0.07, mat, top=mat)
        m.pop()
    for k in range(n):
        if k < 3:
            hide(float(r.uniform(-0.06, 0.06)), 0.3 + float(r.uniform(-0.04, 0.04)), 0.07 * k, float(r.uniform(-7, 7)), gr if k != 1 else cu)
        else:
            hide(float(r.uniform(-1.0, 1.0)), float(r.uniform(0.0, 0.9)), 0.0, float(r.uniform(0, 180)), gr)
    return m


def old_ribs(seed=0, n=7, w=2.2):
    """What is left of something that went down here before anybody now asleep was born: the keel in the sand and a row
    of ribs standing out of it, black, eaten thin, leaning all one way."""
    r = rnd(seed)
    m = Model()
    wood = M('dark', 3.3, town.m_rings(3))
    L = (n - 1) * 0.55
    m.part(); m.limb([(-L / 2 - 0.4, 0.5, 0.05), (L / 2 + 0.5, 0.5, 0.06)], 0.08, wood, n=5)
    for i in range(n):
        x = -L / 2 + i * 0.55
        hgt = (0.5 + 0.9 * math.sin(math.pi * (i + 0.5) / n)) * float(r.uniform(0.7, 1.0))
        half = w / 2 * (0.5 + 0.5 * math.sin(math.pi * (i + 0.5) / n))
        lean = 0.16
        for side in (1, -1):
            if r.random() < 0.18: continue
            pts = [(x, 0.5, 0.05), (x + lean * 0.4, 0.5 + side * half * 0.7, 0.12), (x + lean, 0.5 + side * half, hgt * 0.6), (x + lean * 1.4, 0.5 + side * half * 0.92, hgt)]
            m.part(); m.limb(pts, [0.06, 0.055, 0.045, 0.03], wood, n=5)
    return m


def sea_rock(seed=0, r_=0.7, h=0.7):
    """A rock off the bottom: dark, split, white with barnacle on the weather side, weed over the top of it lying limp."""
    r = rnd(seed)
    m = Model()
    rock = M('basalt', 3.8, m_mottle(5, 0.6, specks=0.12, speck_t=2.2))
    m.part(); m.blob(0, r_ * 0.6, h * 0.42, r_, r_ * 0.62, h * 0.6, rock, seed=seed, bump=0.3, n=9, rings=5, facet=True)
    m.part(); m.blob(r_ * 0.55, r_ * 0.45, h * 0.2, r_ * 0.5, r_ * 0.4, h * 0.3, rock, seed=seed + 3, bump=0.3, n=7, rings=4, facet=True)
    m.part(); m.blob(-0.05, r_ * 0.6, h * 0.92, r_ * 0.6, r_ * 0.36, h * 0.14, M('weed', 2.2, m_stripes(2, 'u'), ramp2='cypress', soft=True), seed=seed + 5, n=8, rings=3)
    return m


def weed_heap(seed=0, r_=0.6):
    """Weed in a heap where the last of the water left it."""
    m = Model()
    m.part(); m.blob(0, r_ * 0.6, 0.06, r_, r_ * 0.6, 0.14, M('weed', 2.0, m_stripes(2, 'u'), ramp2='cypress', soft=True), seed=seed, bump=0.25, n=9, rings=3)
    m.part(); m.blob(r_ * 0.3, r_ * 0.5, 0.14, r_ * 0.5, r_ * 0.36, 0.1, M('cypress', 2.0, soft=True), seed=seed + 1, bump=0.3, n=7, rings=3)
    return m


def chain(length=6.0, sag=0.0, z=0.12, seed=0):
    """A length of the harbour chain, running east: bronze links as long as a forearm."""
    m = Model()
    n = int(length / 0.34)
    for k in range(n):
        x = k * 0.34
        t = (k + 0.5) / n
        zz = z - sag * math.sin(math.pi * t)
        mat = BRONZE if k % 5 else GREEN
        m.part()
        if k % 2 == 0:
            m.box(x, 0.02, zz - 0.045, x + 0.4, 0.16, zz + 0.045, mat)
        else:
            m.box(x, 0.06, zz - 0.09, x + 0.4, 0.12, zz + 0.09, mat)
    return m


def bollard(seed=0):
    """A mooring stone on the quay: squat, waisted where four hundred years of rope have gone round it."""
    m = Model()
    m.part(); m.turned(0, 0.16, [(0.2, 0.0), (0.19, 0.12), (0.13, 0.26), (0.15, 0.4), (0.2, 0.5), (0.12, 0.58)], M('stone', 4.2, m_mottle(5, 0.4)), n=9, cap=M('stone', 4.9))
    return m


def sheer_legs(seed=0):
    """The quay's lifting gear: two spars lashed at the head and spread at the foot, a block and fall hanging from the
    lashing, a third spar as a back stay. A sling with one jar in it hangs where it was when the hauling stopped."""
    m = Model()
    spar = M('wood', 4.3, town.m_rings(5))
    head = (0.0, 0.2, 4.2)
    m.part(); m.limb([(-1.0, 0.0, 0), head], [0.1, 0.07], spar, n=6)
    m.part(); m.limb([(1.0, 0.0, 0), head], [0.1, 0.07], spar, n=6)
    m.part(); m.limb([(0.0, 2.2, 0), head], [0.09, 0.06], spar, n=6)
    m.part(); m.limb([(0.0, 0.2, 4.05), (0.0, 0.2, 4.25)], 0.12, ROPE, n=6)
    # the fall, the block, the sling with a jar in it
    m.part(); m.limb([(0.0, -0.05, 4.1), (0.0, -0.3, 2.2)], 0.022, ROPE, n=4, cap=False)
    m.part(); m.box(-0.07, -0.36, 2.0, 0.07, -0.24, 2.22, M('wood', 3.6))
    m.part(); m.limb([(0.0, -0.3, 2.0), (0.0, -0.3, 1.5)], 0.02, ROPE, n=4, cap=False)
    m.part(); m.turned(0.0, -0.3, [(0.04, 0.86), (0.16, 1.02), (0.18, 1.26), (0.09, 1.42), (0.1, 1.5)], M('clay', 4.3, gloss=0.012), n=8, cap=M('dark', 1.6))
    m.part()
    for a in (0.0, 2.1, 4.2):
        m.limb([(0.0, -0.3, 1.5), (math.cos(a) * 0.17, -0.3 + math.sin(a) * 0.17, 1.1), (math.cos(a) * 0.1, -0.3 + math.sin(a) * 0.1, 0.9)], 0.015, ROPE, n=3, cap=False)
    # the hauling end, made fast to a cleat on one leg
    m.part(); m.limb([(0.0, -0.05, 4.1), (-0.75, 0.0, 1.0), (-0.8, 0.0, 0.8)], 0.02, ROPE, n=4, cap=False)
    return m


FIRE_Z = 5.8                     # how high over the mole the Harbour Fire burns (tiles), and how far north of the tower's door (FIRE_Y)
FIRE_Y = 1.4


def harbour_fire(lit=False, frame=0, door=True):
    """The Harbour Fire, on the end of the mole: a round tower of dressed stone, half as high again as any house in the
    harbour, and on top of it an iron cresset as big as a cart. It has guided ships in for four hundred years. It is out.
    (No higher than this: a man standing at its door has to be able to see the fire.)"""
    m = Model()
    H = 3.8                                              # the top of the shaft
    st = M('stone', 4.1, m_ashlar(14, 7))
    m.part(); m.turned(0, 1.4, [(1.5, 0.0), (1.45, 0.5), (1.25, 0.7), (1.1, H), (1.3, H + 0.2), (1.3, H + 0.55)], st, n=18, cap=M('stone', 4.7, m_mottle(8, 0.4)))
    # the base: a square platform two courses high
    m.part(); m.box(-1.9, -0.4, 0, 1.9, 3.2, 0.36, M('stone', 3.8, m_ashlar(18, 6)), top=M('stone', 4.6, m_ashlar(18, 9, 5)))
    # the door, at the foot, facing us
    # (as high as a man with a crest on his helmet: he walks in at it)
    m.part(); m.face([(-0.46, 0.36), (0.46, 0.36), (0.46, 1.98), (0.28, 2.24), (-0.28, 2.24), (-0.46, 1.98)], -0.06, M('dark', 0.9))
    if door:
        m.part(); m.face([(-0.39, 0.36), (0.39, 0.36), (0.39, 1.96), (-0.39, 1.96)], -0.08, M('cedar', 3.4, m_planks(4, 'v')))
    else:
        import gates                                     # (what is seen past the door when it is not shut)
        m.push(at=(0, -0.05, 0.36)); gates.opening(m, 0, 0, 0.78, 1.62, 'flags', lit=lit, sill=0.16, spill=False); m.pop()
    # slit windows up the stair
    slits = ((0.6, 2.1), (-0.5, 2.9))
    m.part()
    for k, (wx, wz) in enumerate(slits):
        m.face([(wx - 0.06, wz), (wx + 0.06, wz), (wx + 0.06, wz + 0.4), (wx - 0.06, wz + 0.4)], -0.02 - 0.02 * k + 0.3 * abs(wx) * 0.3, M('dark', 0.8))
    # merlons round the top
    top = H + 0.55
    m.part()
    for k in range(10):
        a = 2 * math.pi * k / 10.0
        cx, cyy = math.cos(a) * 1.22, 1.4 + math.sin(a) * 1.22
        m.box(cx - 0.18, cyy - 0.14, top, cx + 0.18, cyy + 0.14, top + 0.35, M('stone', 4.2), top=M('stone', 4.9))
    # the cresset: an iron basket on three legs
    iron = M('iron', 3.2)
    m.part()
    for a in (0.5, 2.6, 4.7):
        m.limb([(math.cos(a) * 0.7, 1.4 + math.sin(a) * 0.7, top), (math.cos(a) * 0.5, 1.4 + math.sin(a) * 0.5, top + 0.95)], 0.05, iron, n=5)
    m.part(); m.turned(0, 1.4, [(0.42, top + 0.85), (0.7, top + 1.15), (0.74, top + 1.45)], iron, n=12, cap=None)
    m.part()
    for k in range(8):
        a = 2 * math.pi * k / 8.0
        m.limb([(math.cos(a) * 0.44, 1.4 + math.sin(a) * 0.44, top + 0.87), (math.cos(a) * 0.76, 1.4 + math.sin(a) * 0.76, top + 1.5)], 0.03, iron, n=4, cap=False)
    if lit:
        bed = Mat(RAMPS['glow'], 2.0, m_mottle(3, 0.6), glow=True)
        m.part(); m.turned(0, 1.4, [(0.66, top + 1.34), (0.68, top + 1.38)], bed, n=12, cap=bed)
        for k, (dx, dy, s_) in enumerate(((-0.3, 0.05, 1.5), (0.28, -0.05, 1.4), (0.0, 0.1, 2.3), (0.02, -0.16, 1.8))):
            town.flame(m, dx, 1.4 + dy, top + 1.36, s=s_, frame=frame + k, seed=k)
        # (the slits up the stair have the fire behind them now)
        m.part()
        for k, (wx, wz) in enumerate(slits):
            m.face([(wx - 0.05, wz + 0.02), (wx + 0.05, wz + 0.02), (wx + 0.05, wz + 0.38), (wx - 0.05, wz + 0.38)], -0.03 - 0.02 * k + 0.3 * abs(wx) * 0.3, Mat(RAMPS['glow'], 1.6, glow=True))
        m.light(0, 1.4, FIRE_Z, radius=9.0, color=(1.0, 0.72, 0.34), strength=0.9)
    else:
        # cold: the billets he laid, standing up out of the basket
        for k in range(6):
            a = 2 * math.pi * k / 6.0 + 0.4
            m.part(); m.limb([(math.cos(a) * 0.4, 1.4 + math.sin(a) * 0.4, top + 1.2), (-math.cos(a) * 0.14, 1.4 - math.sin(a) * 0.14, top + 1.78 + 0.08 * (k % 3))], [0.085, 0.07],
                             M('cedar', 3.4 + 0.4 * (k % 2), m_planks(3, 'u', knots=False)), n=6)
    return m


def wreck(seed=6, awake=False, rot=20.0):
    """The Prompt, on the breakwater, as she has lain for forty nights: she struck it a glancing blow in the dark and drove
    up along it. Her stern is down on the sand, her forefoot up on the stones at the old water line, and she has gone
    right over on her bilge away from us, so that what we see of her is her side and her bottom: tar, weed, the keel.
    The mast went by the board the night she struck: the stump stands, the rest lies over the far side with the yard along
    her rail. Built on the bed. awake: only what stands out of the water."""
    m = Model()
    cy = 1.5
    m.push(at=(0, cy + 0.5, 1.5), rot=rot, ry=-15.0, rx=-24.0)          # (about the middle of her keel)
    m.push(at=(0, -cy, -(DEEP - 1.05)))
    merchantman(seed, dry=True, cargo=False, mast=False, awning=False, into=m)
    dz = DEEP + 0.52
    post = M('wood', 4.2, town.m_rings(4))
    m.part(); m.limb([(0.0, cy, dz - 0.2), (0.05, cy + 0.1, dz + 1.3)], [0.13, 0.11], post, n=8)
    m.part(); m.limb([(0.3, cy + 0.6, dz + 0.6), (1.4, cy + 2.6, dz + 0.3), (2.6, cy + 4.6, dz - 0.9)], [0.12, 0.1, 0.08], post, n=7)
    m.part(); m.limb([(-2.8, cy + 1.3, dz + 0.4), (2.2, cy + 1.42, dz + 0.5)], [0.07, 0.06], post, n=6)
    m.part(); m.limb([(-2.6, cy + 1.32, dz + 0.32), (-0.4, cy + 1.36, dz + 0.36), (1.9, cy + 1.42, dz + 0.4)], [0.1, 0.16, 0.1], M('linen', 3.4, m_lash(8), soft=True), n=6)
    m.pop(); m.pop()
    if awake:
        m.clip_z = DEEP
    return m


def grain_spill(seed=0):
    """Her cargo, where it ran out of her: a long pale heap of barley on the sand, gone hard."""
    r = rnd(seed)
    m = Model()
    gr = M('straw', 4.3, m_mottle(3, 0.5, specks=0.2, speck_t=-1.2))
    m.part(); m.blob(0, 0.3, 0.0, 1.1, 0.5, 0.3, gr, seed=seed, bump=0.16, n=10, rings=5)
    m.part(); m.blob(0.9, 0.2, 0.0, 0.6, 0.36, 0.16, gr, seed=seed + 1, bump=0.16, n=8, rings=4)
    m.part()
    for k in range(3):
        m.box(-0.7 + k * 0.5, 0.5 + 0.06 * k, 0.16, -0.36 + k * 0.5, 0.62 + 0.06 * k, 0.2, M('wood', 3.6))
    return m


def flotsam(seed=0):
    """What came up over the kerb when she struck: a length of rail, a hatch board, half an oar."""
    m = Model()
    wd = M('wood', 3.8, m_planks(3, 'h'))
    m.part(); m.beam((-0.7, 0.1, 0.05), (0.6, 0.34, 0.05), 0.14, wd, h=0.08)
    m.part(); m.beam((-0.3, 0.5, 0.1), (0.8, 0.16, 0.14), 0.07, M('wood', 4.4), h=0.07)
    m.part(); m.box(-0.2, 0.3, 0.0, 0.5, 0.74, 0.06, M('wood', 3.2, m_planks(2, 'v')), top=M('wood', 4.0, m_planks(2, 'v')))
    m.part(); m.limb([(0.2, 0.0, 0.05), (1.0, 0.5, 0.08)], [0.035, 0.03], M('wood', 4.6), n=5)
    m.part(); m.box(0.92, 0.4, 0.03, 1.2, 0.62, 0.07, M('wood', 4.2))
    return m


# ------------------------------------------------------------------ a sheet to look at
def preview(out):
    from PIL import Image
    import forge
    items = [("quay face", quay_face(8.0, 1, drains=(5.0,))), ("stairs", quay_stairs()), ("piles", jetty_piles(2.0)), ("mole", mole_face(6.0, 2)),
             ("merchantman, afloat", merchantman(1, moor=(-3.5, 3.5, 3.6))), ("merchantman, hanging", merchantman(1, dry=True, anchor=True)),
             ("galley, afloat", galley(0)), ("galley, hanging", galley(0, dry=True)),
             ("pilot boat", pilot_boat(0)), ("pilot boat, hanging", pilot_boat(0, dry=True)), ("on the slip", on_the_slip(0)),
             ("anchor", stone_anchor(1, rope=1.6)), ("jars", jars_lost(2)), ("ingots", ingots(3)), ("ribs", old_ribs(4)), ("rock", sea_rock(5)),
             ("weed", weed_heap(6)), ("chain", chain(5.0)), ("bollard", bollard()), ("sheer legs", sheer_legs()), ("the Harbour Fire", harbour_fire())]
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
    im.save(out)
    print("wrote", out, im.size)


if __name__ == "__main__":
    preview(sys.argv[1] if len(sys.argv) > 1 else "/tmp/harbour_kit.png")
