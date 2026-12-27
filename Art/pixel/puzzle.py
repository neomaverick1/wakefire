"""The working parts of the puzzles: the buttons let into the floors and the stones that go on them, one kind to a place.

A button is a slab of bronze (or of lapis, or black stone) in a frame, standing three pixels proud of the floor. It dips under a
man and comes up again when he steps off; under a stone it goes right down, and what is let into it burns. The stone that
belongs on it has the same sign on its top and its front. Four pictures to a button: up, dipped, down, down and burning; two to
a stone: cold, burning.

  watch   the First Watch's: dark granite and bronze, and the flame in its lamp
  sun     the ziggurat's: pale stone, lapis, gold, and the eight points of the sun
  star    the king's: black stone and silver, and a star out of his ceiling
  weigh   a plate for weighing things on: bronze, in the Customs Hall and on the road of the dead"""
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from forge import Model, M, Mat, RAMPS, hexes, m_mottle, m_ashlar

PX = 1 / 16.0

SIGN = {
    'watch': ("....#....",
              "...##....",
              "...###...",
              "..####...",
              "..#####..",
              ".##o###..",
              ".##oo##..",
              "..#oo##..",
              "...###...",
              ".........",
              ".#######."),
    'sun': ("......#......",
            "......#......",
            "..#...#...#..",
            "...#.###.#...",
            "....#ooo#....",
            "####ooooo####",
            "....#ooo#....",
            "...#.###.#...",
            "..#...#...#..",
            "......#......",
            "......#......"),
    'star': (".....#.....",
             ".....#.....",
             "....###....",
             "....#o#....",
             "..##ooo##..",
             "###ooooo###",
             "..##ooo##..",
             "....#o#....",
             "....###....",
             ".....#.....",
             ".....#....."),
    'weigh': ("...#####...",
              ".##.....##.",
              ".#..###..#.",
              "#..#ooo#..#",
              "#..#ooo#..#",
              "#..#ooo#..#",
              ".#..###..#.",
              ".##.....##.",
              "...#####..."),
}
SMALL = {
    'watch': ("...#...",
              "..##...",
              "..###..",
              ".####..",
              ".#oo##.",
              ".#oo##.",
              "..###..",
              ".......",
              ".#####."),
    'sun': ("....#....",
            ".#..#..#.",
            "..#.#.#..",
            "...ooo...",
            "###ooo###",
            "...ooo...",
            "..#.#.#..",
            ".#..#..#.",
            "....#...."),
    'star': ("....#....",
             "....#....",
             "...###...",
             ".##ooo##.",
             "##ooooo##",
             ".##ooo##.",
             "...###...",
             "....#....",
             "....#...."),
}


def sign(rows, cx, cy, up, field=None, wall=False, dim=0.0):
    """Marks that lay a sign into a face: its middle at (cx, cy) in tiles (wall: on an upright face, cy is a height). What is in
    the sign is taken from the second ramp, `up` tones from the face's own; field = marks for the rest of the face."""
    a = np.array([list(r) for r in rows]); h, w = a.shape

    def f(u, v, P, seed):
        ix = np.floor((P[..., 0] - cx) * 16 + w / 2 + 1e-3).astype(int)
        iy = np.floor((cy - (P[..., 2] if wall else P[..., 1])) * 16 + h / 2 + 1e-3).astype(int)
        ok = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h)
        c = np.where(ok, a[iy.clip(0, h - 1), ix.clip(0, w - 1)], '.')
        t = field(u, v, P, seed)[0] if field else np.zeros(np.shape(u))
        t = np.where(c == '#', up, np.where(c == 'o', up + 1.0, t))
        return t + (dim if dim else 0.0), (c == '#') | (c == 'o')
    return f


SILVER = hexes('#20222f', '#3f445c', '#6a7290', '#9aa6c4', '#cbd8ee', '#f2f8ff')
COLD = hexes('#35508c', '#5a86d0', '#93bff2', '#cfe6ff', '#f6fbff')                 # a star that burns
NIGHT = hexes('#07060f', '#0f0e1e', '#1a1a32', '#28294a', '#3b3e64', '#565a86')


class Look:
    """What a place makes its puzzles of."""
    def __init__(self, kind):
        g, b = RAMPS['gold'], RAMPS['bronze']
        self.kind = kind; self.glow = RAMPS['glow']
        if kind == 'watch':
            self.body = lambda t, k=None: M('stone', t, k); self.frame = lambda t, k=None: M('stone', t - 0.5, k)
            self.field, self.rim, self.trim, self.inlay = RAMPS['bronze'], b, b, g
            self.f0 = 1.5
        elif kind == 'sun':
            self.body = lambda t, k=None: M('alabaster', t, k); self.frame = lambda t, k=None: M('alabaster', t - 0.6, k)
            self.field, self.rim, self.trim, self.inlay = RAMPS['lapis'], g, g, g
            self.f0 = 2.0
        elif kind == 'star':
            self.body = lambda t, k=None: Mat(NIGHT, t - 0.4, k); self.frame = lambda t, k=None: Mat(NIGHT, t - 0.2, k)
            self.field, self.rim, self.trim, self.inlay = NIGHT, SILVER, SILVER, SILVER
            self.f0 = 1.2; self.glow = COLD
        else:
            self.body = lambda t, k=None: M('stone', t, k); self.frame = lambda t, k=None: M('stone', t - 0.3, k)
            self.field, self.rim, self.trim, self.inlay = RAMPS['bronze'], b, b, g
            self.f0 = 2.2


def plate(kind='watch', state=0):
    """The button. state: 0 up, 1 dipped, 2 down, 3 down and burning. Its origin is where the front of the stone that stands on it
    comes; it lies flat on the floor (the game draws it under everything)."""
    L = Look(kind); m = Model()
    z = (0.21, 0.12, 0.03, 0.03)[state]
    lit = state == 3
    X, Y0, Y1 = 0.80, -0.24, 1.00                       # the frame
    a, b0, b1 = 0.66, -0.10, 0.87                       # the slab
    fr = L.frame(4.0, m_mottle(6, 0.35))
    # the frame: four stones round a hole
    m.part(); m.box(-X, Y0, 0, X, b0 - PX, 0.07, fr); m.box(-X, b1 + PX, 0, X, Y1, 0.07, fr)
    m.box(-X, b0 - PX, 0, -a - PX, b1 + PX, 0.07, fr); m.box(a + PX, b0 - PX, 0, X, b1 + PX, 0.07, fr)
    # the dark between, or the light that comes up through it
    gap = Mat(L.glow, 1.6, glow=True) if lit else M('dark', 0.6)
    m.part(); m.quad((-a - PX, b0 - PX, 0.004), (a + PX, b0 - PX, 0.004), (a + PX, b1 + PX, 0.004), (-a - PX, b1 + PX, 0.004), gap)
    # the slab, its rim, and what is let into it
    cx, cy = 0.0, (b0 + b1) / 2
    rim = Mat(L.rim, 3.3 + (0.5 if lit else 0), gloss=0.02)
    m.part(); m.box(-a, b0, 0.0, a, b1, z + 0.02, Mat(L.rim, 2.7), top=rim)
    e = 1.5 * PX
    m.quad((-a + e, b0 + e, z + 0.028), (a - e, b0 + e, z + 0.028), (a - e, b1 - e, z + 0.028), (-a + e, b1 - e, z + 0.028),
           Mat(L.field, L.f0 + (0.6 if lit else 0), sign(SIGN[kind], cx, cy, (2.2 if lit else 1.9)), ramp2=L.glow if lit else L.inlay, burns=lit))
    if lit:
        m.light(0, cy, 0.3, 3.0, (0.62, 0.80, 1.0) if kind == 'star' else (1.0, 0.76, 0.36), 0.8)
    return m


def stone(kind='watch', lit=False):
    """The stone: as wide as a tile, near enough as tall as a man's chest, bound at the corners, with the sign of the button it
    belongs on let into its top and its front. Origin at the middle of its front foot."""
    L = Look(kind); m = Model()
    w, d, h = 0.56, 0.80, 1.02
    body = L.body(3.9, m_mottle(7, 0.45)); foot = L.body(3.3, m_mottle(7, 0.3)); cap = L.body(4.4, m_mottle(8, 0.3))
    m.part(); m.box(-w - 0.02, 0.0, 0, w + 0.02, d, 0.15, foot)
    m.part(); m.box(-w + 0.04, 0.05, 0.15, w - 0.04, d - 0.05, h - 0.13, body)
    m.part(); m.box(-w - 0.02, 0.0, h - 0.13, w + 0.02, d, h, cap)
    # the panel in its front, with the sign
    rows = SMALL[kind]; pw, ph = len(rows[0]) / 32 + PX, len(rows) / 32 + PX * 0.5
    cz = 0.15 + (h - 0.28) / 2
    ramp2 = L.glow if lit else L.inlay
    m.part(); m.box(-pw, 0.03, cz - ph, pw, 0.05, cz + ph, Mat(L.field, L.f0 - 0.2 + (0.4 if lit else 0), sign(rows, 0.0, cz, 2.2, None, wall=True), ramp2=ramp2, burns=lit))
    # the bindings at its corners, with their nails
    tr = Mat(L.trim, 3.3, gloss=0.02); nail = Mat(L.trim, 5.0)
    for s in (-1, 1):
        x0, x1 = (-w - 0.045, -w + 0.13) if s < 0 else (w - 0.13, w + 0.045)
        m.part(); m.box(x0, -0.03, 0.02, x1, 0.16, 0.24, tr); m.box(x0, -0.03, h - 0.24, x1, 0.16, h + 0.02, tr)
        xn = (x0 + x1) / 2
        m.box(xn - PX / 2, -0.045, 0.10, xn + PX / 2, -0.03, 0.16, nail); m.box(xn - PX / 2, -0.045, h - 0.17, xn + PX / 2, -0.03, h - 0.11, nail)
        m.part(); m.box(x0, d - 0.14, h - 0.08, x1, d + 0.03, h + 0.02, tr)
    # the top: a sunk square with the sign in it, as it is on the button
    t = 0.40
    big = SIGN[kind] if kind != 'watch' else SMALL[kind]
    m.part(); m.quad((-t, 0.10, h + 0.004), (t, 0.10, h + 0.004), (t, d - 0.08, h + 0.004), (-t, d - 0.08, h + 0.004),
                     Mat(L.field, L.f0 + 0.3 + (0.4 if lit else 0), sign(big, 0.0, d / 2 + 0.01, 1.9), ramp2=ramp2, burns=lit))
    if lit:
        m.light(0, 0.0, 0.6, 2.2, (0.62, 0.80, 1.0) if kind == 'star' else (1.0, 0.76, 0.36), 0.5)
    return m


def fixed():
    """One of the stars that are fixed: a drum of black stone no higher than a knee, bedded in the floor, with a band of silver round
    it and on the top of it a small star in dull pewter, which has never been anywhere."""
    m = Model()
    r = 0.47
    st, hi = Mat(NIGHT, 2.6, m_mottle(7, 0.4)), Mat(NIGHT, 3.7, m_mottle(8, 0.3))
    cy = 0.38
    m.part(); m.turned(0, cy, [(r + 0.05, 0.0), (r + 0.05, 0.08), (r - 0.02, 0.11)], hi, n=14, squash=0.86)
    m.part(); m.turned(0, cy, [(r - 0.02, 0.11), (r - 0.05, 0.40)], st, n=14, squash=0.86)
    m.part(); m.turned(0, cy, [(r - 0.01, 0.22), (r - 0.01, 0.30)], Mat(SILVER, 2.6, gloss=0.02), n=14, squash=0.86)
    m.part(); m.turned(0, cy, [(r + 0.01, 0.40), (r + 0.01, 0.48), (r - 0.06, 0.50)], hi, n=14, squash=0.86, cap=hi)
    small = ("..#..", "..#..", "##o##", "..#..", "..#..")
    for j, row in enumerate(small):
        for i, ch in enumerate(row):
            if ch != '.':
                x, y = (i - 2) * PX, cy + (2 - j) * PX
                m.part(); m.box(x - PX / 2, y - PX / 2, 0.50, x + PX / 2, y + PX / 2, 0.512, Mat(SILVER, 3.0 if ch == 'o' else 2.3))
    return m


def m_sheen(lean):
    """Polished silver with a night sky in it: bands of light and dark that lean, and a bright one across the middle."""
    def f(u, v, P, seed):
        q = np.floor((P[..., 0] * lean + P[..., 2]) * 16).astype(int)
        k = q % 11
        return np.select([k < 2, k < 4, k < 5, k < 8], [1.3, 0.4, -0.9, -0.2], -0.6), None
    return f


def mirror(lean='ne', kind='sun'):
    """A stone with a mirror standing on it: a bronze-rimmed disc of silver on a post, set cornerwise ('ne' = it runs up to the
    right seen from above, 'nw' = up to the left, 'edge' = half way round). It throws the light round the corner."""
    L = Look(kind); m = Model()
    w, d, h = 0.56, 0.80, 0.44
    m.part(); m.box(-w - 0.02, 0.0, 0, w + 0.02, d, 0.13, L.body(3.3, m_mottle(7, 0.3)))
    m.part(); m.box(-w + 0.04, 0.05, 0.13, w - 0.04, d - 0.05, h - 0.09, L.body(3.8, m_mottle(7, 0.45)))
    m.part(); m.box(-w - 0.02, 0.0, h - 0.09, w + 0.02, d, h, L.body(4.4, m_mottle(8, 0.3)))
    tr = Mat(L.trim, 3.3, gloss=0.02)
    for s in (-1, 1):
        x0, x1 = (-w - 0.045, -w + 0.12) if s < 0 else (w - 0.12, w + 0.045)
        m.part(); m.box(x0, -0.03, 0.02, x1, 0.14, h + 0.02, tr)
        m.part(); m.box(x0, d - 0.12, h - 0.06, x1, d + 0.03, h + 0.02, tr)
    # the line it is set along, cut in the top of the stone and filled with gold
    cy = d / 2
    dx, dy = {'ne': (0.7071, 0.7071), 'nw': (-0.7071, 0.7071), 'edge': (0.0, 1.0)}[lean]
    m.part()
    for k in range(-5, 6):
        q = k * 0.075
        m.box(dx * q * 1.1 - PX / 2, cy + dy * q * 0.62 - PX / 2, h, dx * q * 1.1 + PX / 2, cy + dy * q * 0.62 + PX / 2, h + 0.012, Mat(L.inlay, 3.6))
    m.part(); m.turned(0, cy, [(0.13, h), (0.09, h + 0.05), (0.07, h + 0.12)], tr, n=8)
    # the disc: rim, and the silver a hair in front of it on the side we see
    cz, R, r = h + 0.55, 0.50, 0.415
    n = 20
    nx, ny = (dy, -dx) if dy * 0 - dx * 1 <= 0 and dx >= 0 else (-dy, dx)
    if ny > 0:
        nx, ny = -nx, -ny                                                       # (the face that looks our way)
    def ring(rad, off):
        return [(dx * rad * np.cos(a) + nx * off, cy + dy * rad * np.cos(a) + ny * off, cz + rad * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    m.part()
    front, back = ring(R, 0.045), ring(R, -0.045)
    rim = Mat(L.trim, 3.5, gloss=0.03)
    for i in range(n):
        j = (i + 1) % n
        m.quad(front[i], front[j], back[j], back[i], rim, two=True)
        m.tri((front[i], front[j], (dx * 0 + nx * 0.045, cy + ny * 0.045, cz)), rim, two=True)
    if lean != 'edge':
        m.part()
        face = ring(r, 0.06); c = (nx * 0.06, cy + ny * 0.06, cz)
        sv = Mat(SILVER, 3.4, m_sheen(0.8 if lean == 'ne' else -0.8))
        for i in range(n):
            m.tri((face[i], face[(i + 1) % n], c), sv, two=True)
    m.part(); m.box(-PX, cy - PX, cz + R - 0.01, PX, cy + PX, cz + R + 0.09, Mat(L.inlay, 4.0))
    return m


if __name__ == '__main__':
    import forge
    from PIL import Image, ImageDraw
    S = 7
    W = Image.new('RGB', (1660, 1000), (38, 36, 46)); dr = ImageDraw.Draw(W); y = 24
    for k in ('watch', 'sun', 'star', 'weigh'):
        x = 10
        for what in [plate(k, i) for i in range(4)] + ([stone(k), stone(k, True)] if k in SMALL else []) + ([mirror(q) for q in ('ne', 'nw')] if k == 'sun' else [mirror('edge'), fixed()] if k == 'star' else []):
            d = forge.draw(what); im = Image.fromarray(d.rgba); im = im.resize((im.width * S, im.height * S), Image.NEAREST)
            W.paste(im, (x, y), im); x += im.width + 14
        dr.text((10, y - 14), 'INTERNAL TEST ' + k, fill=(255, 200, 60)); y += 245
    W.save('/tmp/puzzle_kit.png')
