"""An olive harvest stopped in the middle, and the temple's own furniture for its yard, built for
the forge. The harvest: ladders left standing in the trees, the long poles the fruit is beaten
down with, cloths spread under a tree with what fell on them, baskets (one of them kicked over),
the mill that crushes the fruit (a stone that runs round a stone trough on a beam), the press
that takes the oil out (mats of pulp under a beam with a boulder hung on the end of it), and the
jars it runs into. The yard: a bench of the little statues people leave to do their praying for
them, an incense stand, and the great bronze basin the priests wash at.

Every builder returns a forge Model whose origin is the middle of its front foot; the body runs
north (+y) and up (+z). Sizes are in tiles.   python3 grove.py [preview.png]"""
import math
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from forge import Model, M, hash2, m_planks, m_mottle, m_reeds, m_rubble, m_ashlar, m_brick
import town
import shore

PX = 1 / 16.0
MT = town.MT
POLE = shore.POLE
ROPE = shore.ROPE
WICKER = shore.WICKER


def rnd(seed):
    return np.random.default_rng(seed)


def m_olives(density=0.5):
    """A heap of olives: black, purple and the odd green one, each a pixel or two."""
    def f(u, v, P, seed):
        h = hash2(np.floor_divide(u, 2), np.floor_divide(v, 2), seed)
        t = (h - 0.5) * 2.4
        return t, h > 0.86
    return f


FRUIT = M('fig', 2.4, m_olives(), ramp2='olive')
LINEN = M('linen', 4.5, m_mottle(9, 0.35), soft=True)


# ------------------------------------------------------------------ the harvest
def ladder(h=2.1, lean=0.6, w=0.46):
    """A harvest ladder, two poles and their rungs, leaning north into the tree it was left in."""
    m = Model()
    m.part()
    for sx in (-1, 1):
        m.limb([(sx * w / 2, 0.05, 0), (sx * w / 2 * 0.78, 0.05 + lean, h)], [0.042, 0.034], POLE, n=5)
    m.part()
    z = 0.28
    while z < h - 0.12:
        t = z / h
        xh = w / 2 * (1 - 0.22 * t)
        m.limb([(-xh - 0.03, 0.05 + lean * t, z), (xh + 0.03, 0.05 + lean * t, z)], 0.026, POLE, n=4)
        z += 0.3
    return m


def poles():
    """The long poles the olives are beaten down with, stood together and tied at the top."""
    m = Model()
    m.part()
    top = (0.0, 0.34, 2.3)
    for (x, y) in ((-0.5, 0.1), (0.5, 0.14), (0.05, 0.72), (-0.2, 0.0)):
        m.limb([(x, y, 0), top, (top[0] - x * 0.22, top[1] - (y - 0.34) * 0.22, 2.75)], [0.035, 0.03, 0.022], POLE, n=5)
    m.part(); m.limb([(0, 0.34, 2.2), (0, 0.34, 2.4)], 0.07, ROPE, n=6, cap=False)
    return m


def _basket(m, x, y, z=0.0, s=1.0, full=True, tip=0.0, rot=0.0):
    m.push((x, y, z), rot=rot, ry=tip)
    m.part(); m.turned(0, 0, [(0.17 * s, 0.0), (0.2 * s, 0.02), (0.27 * s, 0.3 * s), (0.28 * s, 0.33 * s)], WICKER, n=10, cap=None)
    m.part(); m.turned(0, 0, [(0.28 * s, 0.31 * s), (0.3 * s, 0.335 * s), (0.28 * s, 0.36 * s)], M('reed', 3.0), n=10, cap=None)
    if full:
        m.part(); m.blob(0, 0, 0.31 * s, 0.25 * s, 0.25 * s, 0.13 * s, FRUIT, n=9, rings=4)
    else:
        m.part(); m.turned(0, 0, [(0.0, 0.06 * s), (0.26 * s, 0.3 * s)], M('dark', 2.2), n=10, cap=None)
    m.pop()


def baskets(seed=0):
    """Harvest baskets: one heaped, one half full, and (every other time) one on its side with its olives gone down the hill."""
    m = Model(); r = rnd(seed)
    _basket(m, -0.34, 0.42, s=1.0)
    _basket(m, 0.26, 0.5, s=0.9, full=seed % 3 != 1)
    if seed % 2 == 0:
        _basket(m, 0.72, 0.18, z=0.24, s=0.85, full=False, tip=78, rot=20)
        m.part()
        for k in range(9):
            a = float(r.uniform(-0.5, 0.9)); d = float(r.uniform(0.3, 0.95))
            m.blob(0.9 + math.cos(a) * d * 0.7, 0.14 - math.sin(a) * d * 0.3 - 0.06 * k * 0.3, 0.035, 0.04, 0.04, 0.035, M('fig', 2.2 + (k % 3) * 0.5), n=5, rings=3)
    return m


def cloth(w=2.4, d=1.5, seed=0):
    """A harvest cloth spread on the ground under a tree, with what fell on it before everybody lay down."""
    m = Model(); r = rnd(seed)
    rows, cols = 6, 9
    g = np.zeros((rows, cols, 3))
    for i in range(rows):
        for k in range(cols):
            x = -w / 2 + w * k / (cols - 1.0); y = d * i / (rows - 1.0)
            edge = min(i, rows - 1 - i, k, cols - 1 - k)
            x += float(r.uniform(-0.06, 0.06)) if edge == 0 else 0
            y += float(r.uniform(-0.05, 0.05)) if edge == 0 else 0
            g[i, k] = (x, y, 0.02 + 0.035 * float(r.random()) * (1 if edge else 0.4))
    m.part(); m.sheet(g, LINEN, two=True)
    m.part()
    for k in range(34):
        x = float(r.uniform(-w / 2 + 0.15, w / 2 - 0.15)); y = float(r.uniform(0.12, d - 0.12))
        m.blob(x, y, 0.07, 0.04, 0.04, 0.035, M('fig' if k % 5 else 'olive', 2.2 + (k % 3) * 0.6), n=5, rings=3)
    return m


def oil_mill():
    """The mill that crushes the fruit: a round trough cut from one stone, a post in the middle of it, and a
    millstone on edge that runs round the trough on a beam. The other end of the beam is where the donkey goes."""
    m = Model()
    st = M('stone', 4.3, m_mottle(6, 0.5))
    cap = M('stone', 4.8, m_mottle(8, 0.4))
    cy = 0.95
    m.part(); m.cyl(0, cy, 0, 0.5, 0.95, st, n=14, cap=cap)
    m.part(); m.cyl(0, cy, 0.5, 0.505, 0.74, M('dark', 3.4, shore.m_weave(3)), n=14, cap=M('fig', 1.8, m_olives()))   # the trough, with the last load still in it
    m.part(); m.cyl(0, cy, 0.5, 0.86, 0.2, st, n=9, cap=cap)
    m.part(); m.cyl(0, cy, 0.86, 1.25, 0.06, POLE, n=6, cap=POLE)
    # the stone on edge: a wheel with its axle through it, standing in the trough on the east side
    wheel = M('stone', 4.5, m_mottle(5, 0.6))
    m.push((0.48, cy, 0.92), ry=90)
    m.part(); m.turned(0, 0, [(0.0, -0.13), (0.4, -0.13), (0.42, -0.09), (0.42, 0.09), (0.4, 0.13), (0.0, 0.13)], wheel, n=14, cap=None)
    m.pop()
    m.part(); m.limb([(-0.1, cy, 0.95), (0.6, cy, 0.92), (1.9, cy - 0.25, 0.86)], [0.06, 0.055, 0.045], POLE, n=6)
    return m


def press():
    """The press: mats of crushed olive stacked on a stone bed with a lip and a spout, a beam across them with its
    heel in a stone upright, and a boulder slung from the far end to do the pressing while people do something else."""
    m = Model()
    st = M('stone', 4.3, m_mottle(6, 0.5))
    cap = M('stone', 4.8, m_mottle(8, 0.4))
    # the upright the beam's heel sits in
    m.part(); m.box(-1.5, 0.3, 0, -1.15, 0.8, 1.3, st, top=cap)
    m.part(); m.box(-1.52, 0.42, 0.78, -1.13, 0.68, 0.98, M('dark', 1.8))
    # the bed, its lip, and the spout
    m.part(); m.cyl(-0.45, 0.55, 0, 0.3, 0.55, st, n=12, cap=cap)
    m.part(); m.box(-0.5, -0.04, 0.16, -0.4, 0.1, 0.26, st, top=M('dark', 2.6))
    # mats
    matm = M('reed', 3.2, shore.m_weave(2))
    for i in range(5):
        m.part(); m.cyl(-0.45, 0.55, 0.3 + i * 0.09, 0.3 + i * 0.09 + 0.085, 0.42 - 0.012 * (i % 2), matm, n=12, cap=M('fig', 1.9, m_olives()))
    m.part(); m.cyl(-0.45, 0.55, 0.75, 0.83, 0.3, M('wood', 3.6, m_planks(3, 'h')), n=10, cap=M('wood', 4.2, m_planks(3, 'h')))
    # the beam, and the weight
    m.part(); m.limb([(-1.34, 0.55, 0.88), (-0.45, 0.55, 0.9), (1.5, 0.55, 0.98)], [0.1, 0.095, 0.075], POLE, n=7)
    m.part(); m.limb([(1.36, 0.55, 0.98), (1.36, 0.55, 0.5)], 0.03, ROPE, n=5, cap=False)
    m.part(); m.blob(1.36, 0.55, 0.3, 0.28, 0.26, 0.24, M('stone', 4.0, m_mottle(5, 0.6)), seed=4, bump=0.2, n=8, rings=5, facet=True)
    # the jar the oil runs into, sunk to its shoulders
    m.part(); town.jar(m, MT, -0.45, -0.22, -0.22, s=0.9, kind=3)
    return m


def oil_jars(n=4, seed=0):
    """Oil jars as tall as a boy, stood in a row and roped at the neck against the day somebody leans on one."""
    m = Model(); r = rnd(seed)
    xs = [(-(n - 1) / 2.0 + i) * 0.62 for i in range(n)]
    for i, x in enumerate(xs):
        m.part(); town.jar(m, MT, x, 0.36 + 0.04 * (i % 2), 0, s=1.25 + 0.08 * float(r.random()), kind=3 if i % 2 else 1, mat=MT.pot if (i + seed) % 2 else MT.pot2)
    m.part(); m.limb([(xs[0] - 0.2, 0.2, 0.74), (0, 0.16, 0.7), (xs[-1] + 0.2, 0.2, 0.74)], 0.026, ROPE, n=4, cap=False)
    return m


# ------------------------------------------------------------------ the temple's yard
def votives(n=5, seed=0):
    """A bench of baked brick with the little statues people leave in a temple to do their praying for them: a skirt
    like a bell, bare shoulders, hands clasped under the chin, a round head, and every one a different size because
    every one was a different price."""
    m = Model(); r = rnd(seed)
    pitch = 0.44
    w = n * pitch + 0.26
    brick = M('brick', 4.2, m_brick(6, 3))
    m.part(); m.box(-w / 2, 0.06, 0, w / 2, 0.66, 0.3, brick, top=M('sandstone', 4.8, m_mottle(8, 0.3)))
    stone = [M('alabaster', 5.0, m_mottle(5, 0.25)), M('limewash', 4.8, m_mottle(5, 0.25)), M('sandstone', 4.9, m_mottle(5, 0.25))]
    hair = M('dark', 2.8)
    for i in range(n):
        x = -w / 2 + 0.13 + pitch * (i + 0.5) + float(r.uniform(-0.03, 0.03))
        y = 0.34 + float(r.uniform(-0.04, 0.05))
        s_ = (1.3 if i == n // 2 else float(r.uniform(0.78, 1.05)))
        st = stone[int(r.integers(0, 3))]
        z0 = 0.3
        m.part()                                                  # the skirt, and the body above it
        m.turned(x, y, [(0.17 * s_, z0), (0.16 * s_, z0 + 0.04 * s_), (0.115 * s_, z0 + 0.36 * s_), (0.105 * s_, z0 + 0.42 * s_),
                        (0.15 * s_, z0 + 0.56 * s_), (0.14 * s_, z0 + 0.6 * s_), (0.055 * s_, z0 + 0.64 * s_)], st, n=9, cap=st)
        m.part(); m.blob(x, y, z0 + 0.74 * s_, 0.105 * s_, 0.1 * s_, 0.115 * s_, st, n=8, rings=5)       # the head
        if i % 3 != 1:                                            # hair, or a beard down the chest
            m.part(); m.blob(x, y + 0.03 * s_, z0 + 0.8 * s_, 0.11 * s_, 0.1 * s_, 0.075 * s_, hair, n=8, rings=4)
        else:
            m.part(); m.blob(x, y - 0.07 * s_, z0 + 0.62 * s_, 0.06 * s_, 0.04 * s_, 0.08 * s_, hair, n=6, rings=4)
        m.part(); m.blob(x, y - 0.12 * s_, z0 + 0.5 * s_, 0.07 * s_, 0.04 * s_, 0.035 * s_, st, n=6, rings=3)      # the hands, clasped
    return m


def incense():
    """A bronze incense stand as tall as a man's shoulder: three feet, a stem with knops, and a bowl. Cold."""
    m = Model()
    br = M('bronze', 3.7)
    m.part()
    for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
        m.limb([(math.cos(a) * 0.24, 0.26 + math.sin(a) * 0.14, 0), (0, 0.26, 0.2)], [0.03, 0.035], br, n=5)
    m.part(); m.turned(0, 0.26, [(0.04, 0.18), (0.035, 0.5), (0.06, 0.54), (0.035, 0.58), (0.035, 0.9), (0.06, 0.94), (0.035, 0.98), (0.05, 1.12), (0.17, 1.2), (0.19, 1.3), (0.17, 1.32)], br, n=9, cap=M('dark', 2.0))
    return m


def laver():
    """The bronze sea: a basin a man could lie down in, on a drum of stone, where the priests wash before they go in."""
    m = Model()
    st = M('sandstone', 4.3, m_ashlar(10, 5))
    br = M('bronze', 3.5, m_mottle(6, 0.4))
    cy = 0.85
    m.part(); m.cyl(0, cy, 0, 0.42, 0.6, st, n=12, cap=M('sandstone', 4.8))
    m.part(); m.turned(0, cy, [(0.5, 0.42), (0.78, 0.6), (0.86, 0.82), (0.88, 0.86), (0.84, 0.88)], br, n=14, cap=None)
    m.part(); m.cyl(0, cy, 0.8, 0.805, 0.83, M('water', 1.6, m_mottle(6, 0.5)), n=14, cap=M('water', 1.9, m_mottle(9, 0.7)))
    m.part()
    for a in np.linspace(0, 2 * math.pi, 9)[:-1]:                    # rosettes round the rim
        m.blob(math.cos(a) * 0.87, cy + math.sin(a) * 0.87, 0.78, 0.05, 0.05, 0.05, M('gold', 3.6), n=5, rings=3)
    return m


def standard(frame=0):
    """A temple standard on its pole: the god's sign in bronze, a crossbar, and two tassels that move when the wind does."""
    m = Model()
    br = M('bronze', 3.8)
    m.part(); m.limb([(0, 0.1, 0), (0, 0.1, 2.5)], [0.045, 0.035], shore.POLE, n=6)
    m.part(); m.cyl(0, 0.1, 0, 0.14, 0.16, M('sandstone', 4.4), n=8, cap=M('sandstone', 4.9))
    m.part(); m.limb([(-0.34, 0.1, 2.3), (0.34, 0.1, 2.3)], 0.03, br, n=5)
    m.part()                                                         # the disc of the sky, with its rays
    pts = [(math.cos(a) * 0.27, 2.82 + math.sin(a) * 0.27) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]
    m.face(pts, 0.08, M('gold', 3.9), two=True)
    m.part(); m.face([(math.cos(a) * 0.12, 2.82 + math.sin(a) * 0.12) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], 0.07, M('gold', 2.6), two=True)
    for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
        m.part(); m.limb([(math.cos(a) * 0.27, 0.1, 2.82 + math.sin(a) * 0.27), (math.cos(a) * 0.4, 0.1, 2.82 + math.sin(a) * 0.4)], 0.028, br, n=4)
    sway = (0.0, 0.05, 0.0, -0.05)[frame % 4]
    for sx in (-1, 1):
        m.part(); m.limb([(sx * 0.3, 0.1, 2.3), (sx * 0.3 + sway, 0.08, 2.0), (sx * 0.3 + sway * 1.6, 0.08, 1.78)], [0.035, 0.045, 0.02], M('red', 3.6, soft=True), n=5)
    return m


# ------------------------------------------------------------------ a look at all of it
def preview(out):
    import forge
    from PIL import Image, ImageDraw, ImageFont
    things = [('ladder', ladder()), ('poles', poles()), ('baskets', baskets(0)), ('baskets b', baskets(1)), ('cloth', cloth()), ('oil_mill', oil_mill()),
              ('press', press()), ('oil_jars', oil_jars()), ('votives', votives()), ('votives b', votives(5, 3)), ('incense', incense()), ('laver', laver()), ('standard', standard())]
    scale = 3
    cells = []
    for name, model in things:
        d = forge.draw(model, seed=1)
        im = Image.fromarray(d.rgba, 'RGBA')
        cells.append((name, im.resize((im.width * scale, im.height * scale), Image.NEAREST)))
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
        ground = (52, 112, 60) if i < 8 else (190, 180, 160)
        sheet.paste(Image.new('RGB', (cw - 4, ch - 18), ground), (x + 2, y))
        sheet.paste(im, (x + (cw - im.width) // 2, y + ch - 20 - im.height), im)
        dr.text((x + 6, y + ch - 16), name, fill=(200, 200, 210), font=font)
    sheet.save(out); print(out, sheet.size)


if __name__ == '__main__':
    preview(sys.argv[1] if len(sys.argv) > 1 else '/tmp/grove.png')
