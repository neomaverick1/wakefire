"""The buildings along the harbour of Ashkel. The town up the hill is lime wash and blue tile; down
here everything has had four hundred years of salt: stone to the knee because the sea has been in
at every door at one time or another, plaster gone the colour of a gull, shutters painted with what
was left over from the boats, and bronze that went green before anybody now asleep was born.

Each builder returns a houses.Building (see houses.py): the model, and what the map needs to know."""
import math
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from forge import Model, M, Mat, RAMPS, hash2, fbm, m_brick, m_ashlar, m_plaster, m_planks, m_mottle, m_stripes, m_reeds
import town
from town import Mats, PX, rnd, door, window, beam_ends, parapet, jar, stairs, ladder, cloth, merlons
import houses
from houses import Building, shell, big_door, doorway, shade, bracket_sign, lamp, shutters, sacks, rack, trapdoor

SALT = lambda base=4.5: M('cream', base, m_plaster(), ramp2='brick')            # plaster the sea air has had
TARRED = M('dark', 3.6, m_planks(4, 'v'))
FOOT = M('stone', 3.9, m_ashlar(14, 6))
GREENED = M('verdigris', 3.7, m_mottle(4, 0.6))


def _foot(m, x0, x1, d, h=0.62):
    """Stone to the knee, standing a finger proud of the wall."""
    m.part(); m.box(x0 - PX, -PX, 0, x1 + PX, d, h, FOOT, top=M('stone', 4.7))


def _tally(m, x, z, w=0.8, h=0.56):
    """A board by a door with the day's reckoning chalked on it."""
    m.part(); m.box(x - w / 2 - 0.04, -0.05, z - 0.04, x + w / 2 + 0.04, 0, z + h + 0.04, M('wood', 3.4, m_planks(3, 'h')))
    m.part(); m.box(x - w / 2, -0.06, z, x + w / 2, -0.05, z + h, M('dark', 3.4, town.m_cuneiform(4)), )


def harbour_office():
    """The Harbour Office. Every ship that has ever lain in Ashkel has paid here for the privilege, and the man who took
    the money could see her from the balcony while he counted it. The bell under the eaves is rung once for a ship
    in and twice for a ship out. Stone to the knee, a flagstaff, the board of fees by the door."""
    w, d, h = 7.0, 3.5, 3.1
    mt = Mats(51, 1)
    m = Model()
    x0, x1 = -w / 2, w / 2
    wall = SALT(4.5)
    m.part(); m.box(x0, 0, 0, x1, d, h, wall, top=mt.roof)
    _foot(m, x0, x1, d)
    parapet(m, mt, x0, 0, x1, d, h, h=0.26, mat=M('cream', 5.0, m_mottle(12, 0.3)))
    # a band of blue under the parapet, the one thing the town up the hill paid for
    m.part(); m.box(x0, -0.5 * PX, h - 0.5, x1, d, h - 0.34, M('lapis', 3.2, m_brick(8, 3, -0.6, 0.5)))
    dx = -0.3
    big_door(m, mt, dx, 0, w=1.3, h=1.9, bands=2, frame=M('stone', 4.3, m_ashlar(8, 6)), ajar=True)
    # the balcony over the door: beams out of the wall, planks, a rail, and the door he comes out of
    bz = 2.02
    m.part()
    for bx in (dx - 1.0, dx - 0.34, dx + 0.34, dx + 1.0):
        m.box(bx - PX, -0.82, bz - 0.12, bx + PX, 0, bz, mt.beam)
    m.part(); m.box(dx - 1.15, -0.86, bz, dx + 1.15, 0, bz + 0.07, M('wood', 4.3, m_planks(4, 'h')), top=M('wood', 4.7, m_planks(3, 'v')))
    m.part()
    for bx in (dx - 1.12, dx - 0.56, dx, dx + 0.56, dx + 1.12):
        m.box(bx - 0.6 * PX, -0.85, bz + 0.07, bx + 0.6 * PX, -0.79, bz + 0.5, mt.beam)
    m.box(dx - 1.15, -0.87, bz + 0.5, dx + 1.15, -0.78, bz + 0.56, mt.beam)
    m.part(); m.quad((dx - 0.3, -0.02, bz + 0.07), (dx + 0.3, -0.02, bz + 0.07), (dx + 0.3, -0.02, bz + 0.85), (dx - 0.3, -0.02, bz + 0.85), mt.dark)
    # windows, shuttered with boat paint
    for wx in (-2.6, 1.5, 2.6):
        shutters(m, wx, 0, 1.2, w=0.5, h=0.6, colour='verdigris', shut=(wx != 1.5))
    # the bell on its bracket under the eaves, and the rope down to where a hand can reach it
    bx = 2.05
    m.part(); m.box(bx - PX, -0.5, h - 0.72, bx + PX, 0, h - 0.62, mt.beam)
    m.part(); m.turned(bx, -0.42, [(0.16, h - 1.02), (0.15, h - 0.92), (0.1, h - 0.8), (0.05, h - 0.72)], M('bronze', 4.4, gloss=0.04), n=9)
    m.part(); m.box(bx - 0.3 * PX, -0.43, 1.2, bx + 0.3 * PX, -0.41, h - 1.0, mt.rope)
    # the board of fees
    _tally(m, 1.1, 0.95, 0.78, 0.6)
    m.part(); m.box(0.66, -0.07, 1.58, 1.54, -0.05, 1.7, M('wood', 4.4))
    # the flagstaff on the roof, and the harbour's own pennant, which is the colour of the sea on a good day
    fx, fy = x0 + 0.7, d - 0.7
    m.part(); m.box(fx - PX, fy - PX, h, fx + PX, fy + PX, h + 2.6, mt.beam)
    g = np.zeros((4, 7, 3))
    for i in range(4):
        for q in range(7):
            s, t = q / 6.0, i / 3.0
            g[i, q] = (fx + 0.06 + 1.3 * s, fy - 0.02 - 0.1 * math.sin(s * 5) * s, h + 2.5 - 0.5 * t * (1 - 0.55 * s) - 0.16 * s - 0.05 * math.sin(s * 7))
    m.part(); m.sheet(g, cloth('blue', 'cream', 3), two=True)
    for sx in (-1.0, 1.0):
        lamp(m, mt, dx + sx * 0.98, -0.2, 1.62, strength=0.45, radius=2.2)
    return Building('hb_office', m, w, d, h, doors=[(dx, 'open')], door_w=1.2, extra=[(dx - 1.2, -0.3, dx - 0.76, 0), (dx + 0.76, -0.3, dx + 1.2, 0)])


def customs_house():
    """The Customs. Two thirds of it is a shed with no front, on piers, where a cargo is set down to be looked at; the
    other third is stone with one door, where what has been looked at too closely is kept. Nothing has ever come
    back out of the stone third. It is the fullest building in Ashkel."""
    w, d, h = 9.0, 3.5, 2.7
    mt = Mats(53, 3)
    m = Model()
    x0, x1 = -w / 2, w / 2
    split = 1.4                                  # where the shed stops and the strong room begins
    stone = M('stone', 4.0, m_ashlar(16, 8))
    # the strong room
    m.part(); m.box(split, 0, 0, x1, d, h, stone, top=mt.roof)
    m.part(); m.box(split - PX, -1.5 * PX, h - 0.2, x1 + PX, d, h, M('stone', 4.6), top=mt.roof)
    sx = (split + x1) / 2
    big_door(m, mt, sx, 0, w=1.1, h=1.8, bands=4, frame=M('stone', 4.4, m_ashlar(8, 6)), ajar=True)
    for wx in (sx - 1.05, sx + 1.05):
        m.part(); m.quad((wx - 0.13, -0.03, 1.7), (wx + 0.13, -0.03, 1.7), (wx + 0.13, -0.03, 2.1), (wx - 0.13, -0.03, 2.1), mt.dark)
        m.part(); m.box(wx - PX / 2, -0.05, 1.7, wx + PX / 2, -0.03, 2.1, GREENED)
    # the shed: back and end walls, piers along the front, a roof of beams and reed, the dark of it
    m.part(); m.box(x0, d - 0.3, 0, split, d, h, SALT(4.3), top=mt.roof)
    m.part(); m.box(x0, 0, 0, x0 + 0.3, d, h, SALT(4.3), top=mt.roof)
    m.part(); m.quad((x0 + 0.3, d - 0.32, 0), (split, d - 0.32, 0), (split, d - 0.32, h - 0.3), (x0 + 0.3, d - 0.32, h - 0.3), M('dark', 2.2))
    m.part(); m.box(x0 + 0.3, 0.2, 0, split, d - 0.3, 0.04, M('stone', 3.3, m_ashlar(12, 8)), top=M('stone', 3.6, m_ashlar(12, 8)))
    m.part(); m.box(x0 - 0.1, -0.2, h - 0.26, split + 0.04, d, h, M('reed', 4.0, m_reeds(3)), top=mt.roof)
    m.part(); m.box(x0 - 0.12, -0.24, h - 0.34, split + 0.04, -0.14, h - 0.2, mt.beam)
    for k in range(4):
        px = x0 + 0.16 + (split - x0 - 0.5) * k / 3.0
        m.part(); m.box(px - 0.15, -0.06, 0, px + 0.15, 0.24, h - 0.34, FOOT, top=M('stone', 4.6))
    # shelves along the back, full: every jar has a tag
    for z in (0.55, 1.15, 1.7):
        m.part(); m.box(x0 + 0.4, d - 0.62, z, split - 0.1, d - 0.34, z + 0.05, M('wood', 3.6))
        for k in range(11):
            jx = x0 + 0.62 + k * 0.42
            if jx > split - 0.3: break
            jar(m, mt, jx, d - 0.48, z + 0.05, s=0.42 + 0.08 * ((k * 5 + int(z * 10)) % 3), kind=(1, 0, 1, 3)[(k + int(z * 7)) % 4], mat=(mt.pot, mt.pot2, M('clay', 3.8))[k % 3], n=7)
    # what was being looked at when everybody stopped: bales, a jar on its side, the tally board
    sacks(m, mt, x0 + 1.0, 1.1, 0.04, n=3, seed=5)
    jar(m, mt, x0 + 3.2, 1.0, 0.04, s=0.9, kind=3)
    _tally(m, split - 0.5, 1.0, 0.7, 0.55)
    bracket_sign(m, mt, split + 0.35, 0, 2.5, 'scales', out=0.66)
    lamp(m, mt, sx - 0.82, -0.2, 1.5, strength=0.4, radius=2.0)
    dx = (x0 + split) / 2 + 0.2
    return Building('hb_customs', m, w, d, h, doors=[(dx, 'open'), (sx, 'bar')], door_w=2.0,
                    leaves={1: ('big', 1.1, 1.8, 4)})


def slack_tide():
    """The Slack Tide, where a ship's company goes when it has been paid and comes back from when it has not. A porch of
    driftwood under a sail that was once a ship's, benches under it, the light still in the door; on the roof, where
    they go to get away from the pilot's stories, a mast with a lantern on it that used to be a mast."""
    w, d, h = 8.5, 4.0, 2.5
    mt = Mats(57, 4)
    m = Model()
    x0, x1 = -w / 2, w / 2
    m.part(); m.box(x0, 0, 0, x1, d, h, SALT(4.4), top=mt.roof)
    _foot(m, x0, x1, d, 0.5)
    parapet(m, mt, x0, 0, x1, d, h, gap=(x1 - 0.75, x1 - 0.12))
    beam_ends(m, mt, x0 + 0.3, x1 - 0.9, 0, h - 0.42)
    # a tide line painted round the building at the height the worst flood reached, and the year scratched by it
    m.part(); m.box(x0, -0.5 * PX, 1.34, x1, d, 1.42, M('red', 3.2))
    dx = -0.9
    m.part(); m.box(dx - 0.9, -0.08, 0, dx - 0.74, 0, 2.0, mt.beam)
    m.box(dx + 0.74, -0.08, 0, dx + 0.9, 0, 2.0, mt.beam)
    m.box(dx - 0.96, -0.1, 2.0, dx + 0.96, 0, 2.14, mt.beam)
    m.part(); m.quad((dx - 0.74, -0.02, 0), (dx + 0.74, -0.02, 0), (dx + 0.74, -0.02, 2.0), (dx - 0.74, -0.02, 2.0), mt.dark)
    m.part(); m.quad((dx - 0.72, -0.025, 0), (dx + 0.72, -0.025, 0), (dx + 0.72, -0.025, 1.3), (dx - 0.72, -0.025, 1.3), mt.glow_dim)
    m.light(dx, -0.6, 0.9, 4.4, (1.0, 0.72, 0.4), 0.85)
    m.part(); m.box(dx - 1.0, -0.4, 0, dx + 1.0, 0, 2 * PX, mt.stone)
    for wx in (-3.4, 1.4, 2.6):
        window(m, mt, wx, 0, 1.56, 0.46, 0.4, lit=True, bars=False)
    bracket_sign(m, mt, dx + 1.35, 0, 2.36, 'cup', out=0.6)
    # the porch: four posts of driftwood, a sail for a roof, patched
    px0, px1, out = 0.5, 3.9, 1.7
    grey = M('roof', 4.5, town.m_rings(5))
    m.part()
    for px in (px0, (px0 + px1) / 2, px1):
        m.limb([(px, -out, 0), (px + 0.03, -out, 1.92)], [0.07, 0.055], grey, n=6)
    m.part(); m.limb([(px0 - 0.1, -out, 1.9), (px1 + 0.1, -out, 1.9)], 0.05, grey, n=5)
    g = np.zeros((6, 9, 3))
    for i in range(6):
        t = i / 5.0
        for q in range(9):
            s = q / 8.0
            g[i, q] = (px0 - 0.1 + (px1 - px0 + 0.2) * s, -out * t, 2.14 - 0.24 * t - 0.14 * math.sin(math.pi * s) * math.sin(math.pi * t) - 0.03 * math.sin(s * 11))
    m.part(); m.sheet(g, M('linen', 4.3, m_mottle(7, 0.5, specks=0.01, speck_t=-1.4), soft=True), two=True)
    # benches under it, a table, cups, a big jar with the dipper still in it
    m.part(); m.box(px0 + 0.2, -0.42, 0, px1 - 0.2, -0.14, 0.34, M('cream', 4.2, m_mottle(9, 0.3)), top=M('cream', 4.9))
    m.part(); m.box(px0 + 0.7, -1.3, 0.34, px0 + 2.3, -0.8, 0.4, mt.wood_h, top=M('wood', 4.8))
    m.part()
    for lx in (px0 + 0.9, px0 + 2.1):
        m.box(lx - 0.05, -1.1, 0, lx + 0.05, -1.0, 0.34, mt.beam)
    m.part()
    for cx in (px0 + 0.95, px0 + 1.4, px0 + 1.75, px0 + 2.1):
        m.turned(cx, -1.05, [(0.035, 0.4), (0.06, 0.52)], mt.pot, n=6, cap=mt.dark)
    jar(m, mt, px1 - 0.5, -1.1, 0, s=1.0, kind=3)
    m.part(); m.beam((px1 - 0.5, -1.1, 0.96), (px1 - 0.18, -1.26, 1.4), 0.6 * PX, M('wood', 4.4))
    # the roof: benches along the parapet, and the mast with its lantern
    m.part(); m.box(x0 + 0.5, 0.5, h, x0 + 3.4, 0.74, h + 0.3, mt.wood_h, top=M('wood', 4.8))
    m.part(); m.box(x0 + 0.5, 3.0, h, x0 + 3.4, 3.24, h + 0.3, mt.wood_h, top=M('wood', 4.8))
    jar(m, mt, x0 + 4.1, 1.9, h, s=0.9, kind=3)
    mx, my = 1.6, 2.0
    post = M('wood', 4.3, town.m_rings(4))
    m.part(); m.limb([(mx, my, h), (mx, my, h + 2.9)], [0.1, 0.06], post, n=7)
    m.part(); m.limb([(mx - 0.9, my, h + 2.3), (mx + 0.9, my, h + 2.3)], 0.04, post, n=5)
    m.part(); m.box(mx + 0.62, my - 0.08, h + 1.86, mx + 0.84, my + 0.08, h + 2.16, M('bronze', 3.4), top=M('bronze', 4.4))
    m.part(); m.blob(mx + 0.73, my - 0.09, h + 2.0, 0.06, 0.03, 0.08, mt.glow, n=5, rings=3)
    m.light(mx + 0.73, my - 0.4, h + 2.0, 3.6, (1.0, 0.74, 0.4), 0.6)
    m.part(); m.box(mx + 0.72, my - 0.01, h + 2.16, mx + 0.74, my + 0.01, h + 2.3, mt.rope)
    # the ladder up, at the east end
    ladder(m, mt, x1 - 0.44, 0, h, lean=0.5, w=0.4)
    return Building('hb_tavern', m, w, d, h, doors=[(dx, 'open')], ladders=[x1 - 0.44], walk=(x0, x1), door_w=1.4,
                    blocks=[(x0 + 0.4, 0.4, x0 + 3.5, 0.84), (x0 + 0.4, 2.9, x0 + 3.5, 3.34), (x0 + 3.7, 1.5, x0 + 4.5, 2.3), (mx - 0.2, my - 0.2, mx + 0.2, my + 0.2)],
                    extra=[(px0 + 0.2, -0.45, px1 - 0.2, 0), (px0 + 0.6, -1.36, px0 + 2.4, -0.74), (px1 - 0.86, -1.4, px1 - 0.14, -0.8),
                           (px0 - 0.08, -out - 0.08, px0 + 0.1, -out + 0.06), (px1 - 0.08, -out - 0.08, px1 + 0.1, -out + 0.06)])


def ship_shed():
    """The shipwrights' shed, and over it the sail loft. Tarred boards on a stone foot; doors a mast will go through;
    a beam and a block out of the gable for getting canvas up and down; and down the front of it, drying, a sail
    with forty nights of dew in it."""
    w, d, h = 7.5, 3.5, 3.3
    mt = Mats(59, 0)
    m = Model()
    x0, x1 = -w / 2, w / 2
    m.part(); m.box(x0, 0, 0, x1, d, h, TARRED, top=M('wood', 3.9, m_planks(5, 'h')))
    _foot(m, x0, x1, d, 0.56)
    # the frame: posts and a rail, proud of the boards
    m.part()
    for k in range(6):
        px = x0 + 0.08 + (w - 0.16) * k / 5.0
        m.box(px - 1.2 * PX, -1.5 * PX, 0.56, px + 1.2 * PX, 0, h, mt.beam)
    m.box(x0, -1.5 * PX, h - 0.12, x1, 0, h, mt.beam)
    m.box(x0, -1.5 * PX, 1.9, x1, 0, 2.0, mt.beam)
    # a low pitched roof of boards, ridge east and west
    ridge = h + 0.7
    board = M('wood', 3.7, m_planks(5, 'v'))
    m.part(); m.quad((x0 - 0.15, -0.2, h), (x1 + 0.15, -0.2, h), (x1 + 0.15, d / 2, ridge), (x0 - 0.15, d / 2, ridge), board, two=True)
    m.part(); m.quad((x0 - 0.15, d / 2, ridge), (x1 + 0.15, d / 2, ridge), (x1 + 0.15, d + 0.1, h), (x0 - 0.15, d + 0.1, h), M('wood', 4.3, m_planks(5, 'v')), two=True)
    for gx in (x0, x1):
        m.part(); m.tri([(gx, 0, h), (gx, d, h), (gx, d / 2, ridge)], TARRED, two=True)
    # the doors: two leaves a mast high, one swung right back
    dx = -1.5
    m.part(); m.quad((dx - 1.0, -0.02, 0), (dx + 1.0, -0.02, 0), (dx + 1.0, -0.02, 1.9), (dx - 1.0, -0.02, 1.9), mt.dark)
    m.part(); m.quad((dx - 1.0, -0.04, 0), (dx - 0.04, -0.04, 0), (dx - 0.04, -0.04, 1.9), (dx - 1.0, -0.04, 1.9), M('wood', 3.8, m_planks(4, 'v')))
    m.part(); m.quad((dx + 1.0, -0.04, 0), (dx + 1.7, -0.36, 0), (dx + 1.7, -0.36, 1.9), (dx + 1.0, -0.04, 1.9), M('wood', 4.1, m_planks(4, 'v')), two=True)
    m.part(); m.box(dx - 1.1, -0.1, 1.9, dx + 1.1, 0, 2.02, mt.beam)
    # timber, seen in the dark of the door
    m.part()
    for k in range(4):
        m.box(dx + 0.1 + 0.2 * k, 0.1, 0.06 + 0.14 * (k % 2), dx + 0.26 + 0.2 * k, 0.5, 0.2 + 0.14 * (k % 2), M('wood', 3.2))
    # the loft door over it, the hoist beam and its block
    m.part(); m.quad((dx - 0.4, -0.02, 2.1), (dx + 0.4, -0.02, 2.1), (dx + 0.4, -0.02, 3.0), (dx - 0.4, -0.02, 3.0), mt.dark)
    m.part(); m.box(dx - PX, -0.9, 3.12, dx + PX, 0, 3.24, mt.beam)
    m.part(); m.box(dx - 0.07, -0.86, 2.86, dx + 0.07, -0.74, 3.1, M('wood', 3.6))
    m.part(); m.box(dx - 0.3 * PX, -0.81, 1.0, dx + 0.3 * PX, -0.79, 2.86, mt.rope)
    # the sail hung down the front to dry: off a spar under the eaves, patched, its foot in a heap
    sx0, sx1 = 0.6, 3.3
    m.part(); m.limb([(sx0 - 0.15, -0.16, h - 0.24), (sx1 + 0.15, -0.16, h - 0.24)], 0.045, M('wood', 4.4, town.m_rings(4)), n=5)
    g = np.zeros((8, 9, 3))
    for i in range(8):
        t = i / 7.0
        for q in range(9):
            s = q / 8.0
            g[i, q] = (sx0 + (sx1 - sx0) * s + 0.06 * math.sin(t * 3 + s), -0.18 - 0.1 * t - 0.07 * math.sin(s * 9) * t, h - 0.28 - (h - 0.5) * t + 0.05 * math.sin(s * 6) * t)
    m.part(); m.sheet(g, M('linen', 4.4, m_mottle(8, 0.5, specks=0.012, speck_t=-1.3), soft=True), two=True)
    m.part(); m.blob((sx0 + sx1) / 2, -0.42, 0.12, 1.2, 0.26, 0.14, M('linen', 4.1, soft=True), seed=3, bump=0.25, n=9, rings=3)
    # the tools on the wall at the west end, where a hand finds them without looking
    tx = x0 + 0.8
    m.part(); m.box(tx - 0.5, -0.05, 1.2, tx + 0.5, -0.03, 1.26, mt.beam)
    m.part()
    for k, (ox, ln) in enumerate(((-0.36, 0.7), (-0.12, 0.5), (0.14, 0.62), (0.38, 0.44))):
        m.box(tx + ox - 0.5 * PX, -0.07, 1.26 - ln, tx + ox + 0.5 * PX, -0.05, 1.26, M('wood', 4.5))
        m.box(tx + ox - 0.08, -0.08, 1.26 - ln - 0.08, tx + ox + 0.08, -0.05, 1.26 - ln + 0.04, M('bronze', 3.9) if k % 2 else M('iron', 3.6))
    lamp(m, mt, dx - 1.3, -0.2, 1.6, strength=0.4, radius=2.2)
    return Building('hb_shed', m, w, d, h, doors=[(dx, 'open')], door_w=1.6, tall=[(x0, x1, 0.75)],
                    extra=[(sx0 - 0.3, -0.7, sx1 + 0.3, 0), (dx + 1.0, -0.4, dx + 1.75, 0)])


ALL = [('harbour office', harbour_office), ('customs', customs_house), ('the Slack Tide', slack_tide), ('ship shed', ship_shed)]


def preview(out):
    from PIL import Image
    import forge
    ds = [forge.draw(f().model, seed=i) for i, (_, f) in enumerate(ALL)]
    W = sum(d.rgba.shape[1] + 12 for d in ds) + 12
    H = max(d.rgba.shape[0] for d in ds) + 24
    im = Image.new('RGBA', (W, H), (46, 50, 70, 255))
    x = 12
    for d in ds:
        im.alpha_composite(Image.fromarray(d.rgba), (x, H - 12 - d.rgba.shape[0]))
        x += d.rgba.shape[1] + 12
    im.save(out); print("wrote", out, im.size)


if __name__ == "__main__":
    preview(sys.argv[1] if len(sys.argv) > 1 else "/tmp/harbour_houses.png")
