"""Inside the buildings of the harbour: nine rooms, each its own screen. The harbour office and the harbour
master's room over it; the customs hall and the bonded store, which has not had its door open in forty nights and is
come into by its drain, from the bottom of the sea; the Slack Tide; the shipwrights' shed and the sail loft over it;
and the Harbour Fire: the fuel store at the foot of it, come into the same way, and the fire at the top."""
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import math
import numpy as np
import puzzle
import town
import shore
import kit
import houses
import hkit
import hin
import dkit
from hin import House
from dkit import CW, CH, NW, SW, EW
from forge import Model, M, Mat, RAMPS, m_planks, m_mottle, m_ashlar
from town import Mats, PX, rnd

NAME, OUT = "harbour_in", "harbour"


# ---------------------------------------------------------------------------------------------- things of their own
def harbour_model():
    """The harbour, on a table, in wood: the quay, the mole, the fire on the end of it, and a peg for every berth
    with a ship on it the size of a thumb."""
    w, d, h = 2.0, 1.2, 0.5
    m = hin.table(w, d, h, seed=4)
    m.part(); m.box(0.08, 0.08, h, w - 0.08, d - 0.08, h + 0.03, M('lapis', 3.2, m_mottle(5, 0.4)), top=M('lapis', 3.8, m_mottle(5, 0.4)))
    st = M('sandstone', 4.6)
    m.part(); m.box(0.08, d - 0.34, h, w - 0.3, d - 0.08, h + 0.1, st, top=M('sandstone', 5.0))
    m.part(); m.box(0.08, 0.2, h, 0.22, d - 0.34, h + 0.08, st, top=M('sandstone', 5.0))
    m.part(); m.box(0.22, 0.2, h, 1.3, 0.32, h + 0.08, st, top=M('sandstone', 5.0))
    m.part(); m.cyl(1.36, 0.27, h, h + 0.3, 0.07, M('sandstone', 4.4), n=7, cap=Mat(RAMPS['glow'], 2.4, glow=True))
    hull = M('cedar', 4.2)
    for k, (x, y, l) in enumerate(((0.5, 0.66, 0.34), (0.98, 0.64, 0.4), (1.5, 0.7, 0.26), (0.8, 0.44, 0.3))):
        m.part(); m.prism([(x, y - 0.05), (x + l * 0.8, y - 0.05), (x + l, y), (x + l * 0.8, y + 0.05), (x, y + 0.05), (x - 0.06, y)], h + 0.03, h + 0.09, hull, top=M('wood', 4.9))
        m.part(); m.box(x + l * 0.4, y - 0.008, h + 0.09, x + l * 0.4 + 0.016, y + 0.008, h + 0.26, M('wood', 3.6))
    return m


def drain_hole():
    """The mouth of the store's drain, in the floor: a kerb of dressed stone round a dark shaft, and its grating,
    lifted off and laid down beside it."""
    m = Model()
    dark = M('dark', 0.2)
    m.part(); m.turned(0, 0, [(0.44, 0.0), (0.44, 0.02)], dark, n=14, cap=dark, squash=0.62)
    st = M('stone', 3.8, m_mottle(3, 0.5))
    m.part()
    for k in range(11):
        a = k / 11.0 * 6.283
        m.blob(0.54 * math.cos(a), 0.54 * 0.62 * math.sin(a), 0.05, 0.14, 0.09, 0.06, st, n=6, rings=3, seed=k)
    return m


def drain_grating():
    """The drain's grating, lifted off and stood against whatever was nearest."""
    m = Model()
    iron = M('iron', 3.0)
    m.part()
    for i in range(5):
        x = -0.3 + i * 0.15
        m.beam((x, 0.02, 0.0), (x, 0.26, 0.8), 0.045, iron)
    for j in range(3):
        t = 0.12 + j * 0.34
        m.beam((-0.34, 0.02 + 0.24 * t, 0.8 * t), (0.34, 0.02 + 0.24 * t, 0.8 * t), 0.045, iron)
    return m


def ash_pit():
    """Where four hundred years of the Harbour Fire have been raked: a square pit in the floor, kerbed in fire-brick,
    the head of a shaft that goes down through the mole to the sea."""
    m = Model()
    dark = M('dark', 0.2)
    m.part(); m.box(-0.5, -0.34, 0, 0.5, 0.34, 0.02, dark, top=dark)
    br = M('brick', 3.0, m_mottle(4, 0.6))
    tp = M('brick', 3.8, m_mottle(4, 0.6))
    m.part(); m.box(-0.64, -0.48, 0, 0.64, -0.34, 0.12, br, top=tp)
    m.part(); m.box(-0.64, 0.34, 0, 0.64, 0.48, 0.12, br, top=tp)
    m.part(); m.box(-0.64, -0.34, 0, -0.5, 0.34, 0.12, br, top=tp)
    m.part(); m.box(0.5, -0.34, 0, 0.64, 0.34, 0.12, br, top=tp)
    ash = M('stone', 4.4, m_mottle(3, 0.8))
    clink = M('dark', 2.8, m_mottle(2, 0.8))
    r = rnd(5)
    m.part()
    for k in range(9):
        a = float(r.uniform(0.2, 2.9))
        rr = float(r.uniform(0.7, 1.0))
        m.blob(rr * math.cos(a), 0.2 + rr * 0.6 * math.sin(a), 0.04, float(r.uniform(0.1, 0.2)), 0.1, float(r.uniform(0.04, 0.09)), ash if k % 3 else clink, n=6, rings=3, seed=k)
    return m


def ash_rake():
    """The rake, stood in the ash bucket."""
    m = Model()
    m.part(); m.turned(0, 0.2, [(0.16, 0.0), (0.22, 0.3), (0.23, 0.36)], M('iron', 2.9), n=9, cap=M('stone', 4.2, m_mottle(2, 0.8)))
    m.part(); m.beam((0.02, 0.2, 0.3), (0.2, 0.26, 1.7), 0.045, M('wood', 4.2))
    m.part(); m.box(0.1, 0.22, 1.66, 0.4, 0.3, 1.74, M('iron', 3.2))
    return m


def cresset(lit=False, frame=0):
    """The Harbour Fire itself: an iron basket the size of a cart on a hearth of fire-brick. Laid ready with cedar,
    forty nights ago; or burning."""
    m = Model()
    q = 0.7
    m.part(); m.turned(0, 0.5, [(1.0, 0.0), (1.0, 0.2), (0.86, 0.26)], M('brick', 3.2, m_mottle(5, 0.5)), n=16, cap=M('stone', 3.0, m_mottle(4, 0.7)), squash=q)
    iron = M('iron', 3.3)
    m.part()
    for a in (0.5, 2.6, 4.7):
        m.limb([(math.cos(a) * 0.66, 0.5 + math.sin(a) * 0.66 * q, 0.26), (math.cos(a) * 0.44, 0.5 + math.sin(a) * 0.44 * q, 0.74)], 0.055, iron, n=5)
    m.part(); m.turned(0, 0.5, [(0.34, 0.7), (0.62, 0.98), (0.68, 1.3)], iron, n=12, cap=None, squash=q)
    m.part()
    for k in range(10):
        a = 2 * math.pi * k / 10.0
        m.limb([(math.cos(a) * 0.36, 0.5 + math.sin(a) * 0.36 * q, 0.72), (math.cos(a) * 0.7, 0.5 + math.sin(a) * 0.7 * q, 1.34)], 0.03, iron, n=4, cap=False)
    m.part(); m.turned(0, 0.5, [(0.69, 1.3), (0.72, 1.36)], iron, n=12, cap=None, squash=q)
    if lit:
        bed = Mat(RAMPS['glow'], 2.0, m_mottle(3, 0.6), glow=True)
        m.part(); m.turned(0, 0.5, [(0.6, 1.18), (0.62, 1.22)], bed, n=12, cap=bed, squash=q)
        for k, (dx, dy, s) in enumerate(((-0.26, 0.04, 1.3), (0.24, -0.04, 1.2), (0.0, 0.08, 1.9), (0.02, -0.14, 1.5))):
            town.flame(m, dx, 0.5 + dy, 1.22, s=s, frame=frame + k, seed=k)
        m.light(0, 0.5, 1.9, 9.0, (1.0, 0.72, 0.34), 0.95)
    else:
        # laid: cedar billets, crossed, standing up out of the basket; kindling under
        r = rnd(11)
        for k in range(7):
            a = 2 * math.pi * k / 7.0 + 0.3
            x0, y0 = math.cos(a) * 0.4, 0.5 + math.sin(a) * 0.4 * q
            x1, y1 = -math.cos(a) * 0.16, 0.5 - math.sin(a) * 0.16 * q
            m.part(); m.limb([(x0, y0, 1.02), (x1, y1, 1.62 + 0.1 * (k % 3))], [0.085, 0.07], M('cedar', 3.6 + 0.4 * (k % 2), m_planks(3, 'u', knots=False)), n=6)
        m.part(); m.blob(0, 0.5, 1.12, 0.46, 0.46 * q, 0.1, M('straw', 3.8, m_mottle(2, 0.8)), n=8, rings=3, seed=2, bump=0.3)
    return m


def fuel_basket():
    """The hoist's basket, hauled up full and never emptied."""
    m = Model()
    m.part(); m.turned(0, 0.3, [(0.3, 0.0), (0.4, 0.3), (0.42, 0.5)], M('reed', 3.9, hin.m_reeds(2)), n=10, cap=M('dark', 1.6))
    for k in range(5):
        a = 0.6 + k * 1.2
        m.part(); m.limb([(math.cos(a) * 0.16, 0.3 + math.sin(a) * 0.12, 0.42), (math.cos(a) * 0.3, 0.3 + math.sin(a) * 0.2, 0.86)], [0.07, 0.06], M('cedar', 3.8, m_planks(3, 'u', knots=False)), n=6)
    m.part(); m.beam((0, 0.3, 0.5), (0, 0.3, 2.3), 0.03, M('straw', 4.4))
    return m


def pitch_pot(frame=0):
    """Pitch, on a low fire, for the seams: it has been just short of the boil for forty nights."""
    m = Model()
    m.part(); m.turned(0, 0.36, [(0.4, 0), (0.44, 0.1), (0.34, 0.14)], M('clay', 3.2, m_mottle(5, 0.5)), n=12, cap=Mat(RAMPS['glow'], 1.5, town.m_coals(), glow=True), squash=0.8)
    for a in (0.4, 2.5, 4.6):
        m.part(); m.limb([(math.cos(a) * 0.36, 0.36 + math.sin(a) * 0.28, 0.0), (math.cos(a) * 0.2, 0.36 + math.sin(a) * 0.16, 0.46)], 0.03, M('iron', 3.0), n=4)
    m.part(); m.turned(0, 0.36, [(0.16, 0.36), (0.3, 0.46), (0.32, 0.66), (0.28, 0.7)], M('iron', 2.8), n=10, cap=M('dark', 0.9 + 0.3 * (frame % 2)))
    m.part(); m.beam((0.1, 0.36, 0.7), (0.5, 0.2, 1.06), 0.04, M('wood', 4.2))
    m.light(0, 0.2, 0.3, 2.6, (1.0, 0.6, 0.3), 0.5)
    return m


def trestle_plank(seed=0):
    """A plank on two trestles, with an adze left in it."""
    m = Model()
    wd = M('wood', 4.0, m_planks(3, 'h'))
    for x in (0.2, 2.1):
        m.part(); m.box(x, 0.05, 0, x + 0.08, 0.55, 0.42, M('cedar', 3.4))
        m.part(); m.box(x - 0.1, 0.02, 0.4, x + 0.18, 0.58, 0.48, M('cedar', 3.8))
    m.part(); m.box(0, 0.14, 0.48, 2.4, 0.46, 0.56, wd, top=M('wood', 4.9, m_planks(2, 'h')))
    m.part(); m.beam((1.3, 0.3, 0.56), (1.56, 0.3, 0.9), 0.04, M('wood', 4.4))
    m.part(); m.box(1.24, 0.24, 0.56, 1.34, 0.36, 0.62, M('bronze', 4.2, gloss=0.03))
    return m


def spars(n=4, seed=0):
    """Spars and oars racked along a wall."""
    m = Model(); r = rnd(seed)
    for k in range(n):
        z = 0.2 + k * 0.26
        m.part(); m.limb([(0, 0.06, z), (3.2 + float(r.uniform(-0.3, 0.2)), 0.06, z + 0.02)], [0.07, 0.045], M('cedar', 3.8 + 0.3 * (k % 2), m_planks(3, 'u', knots=False)), n=6)
    for x in (0.4, 2.6):
        m.part(); m.box(x, 0.0, 0, x + 0.07, 0.14, 0.2 + n * 0.26, M('wood', 3.4))
    return m


def arm_table():
    """A small table with two elbows' worth of polish on it."""
    m = hin.table(1.0, 0.8, 0.52, seed=6)
    m.part(); m.turned(0.5, 0.7, [(0.04, 0.52), (0.06, 0.66)], M('clay', 4.2), n=7, cap=M('dark', 1.4))
    return m


def confiscated_crate():
    """A crate, staved in from the inside."""
    m = Model()
    wd = M('wood', 3.8, m_planks(3, 'h'))
    m.part(); m.box(0, 0, 0, 1.0, 0.8, 0.08, wd)
    m.part(); m.box(0, 0.72, 0, 1.0, 0.8, 0.86, wd, top=M('wood', 4.6))
    m.part(); m.box(0, 0, 0, 0.08, 0.8, 0.86, wd, top=M('wood', 4.6))
    m.part(); m.box(0.92, 0, 0, 1.0, 0.8, 0.86, wd, top=M('wood', 4.6))
    # the front: two boards left, the rest on the floor
    m.part(); m.box(0, 0, 0, 1.0, 0.07, 0.24, wd, top=M('wood', 4.6))
    m.part(); m.box(0, 0, 0.66, 1.0, 0.07, 0.86, wd, top=M('wood', 4.6))
    m.part(); m.beam((0.1, -0.3, 0.03), (0.9, -0.5, 0.03), 0.16, M('wood', 4.2, m_planks(2, 'h')), h=0.04)
    m.part(); m.beam((0.5, -0.2, 0.05), (1.3, -0.1, 0.05), 0.16, M('wood', 4.0, m_planks(2, 'h')), h=0.04)
    m.part(); m.blob(0.5, 0.4, 0.14, 0.34, 0.26, 0.08, M('straw', 4.2, m_mottle(2, 0.8)), n=7, rings=3, seed=4, bump=0.3)
    return m


def bales(seed=0, colour='fig'):
    """Bales of cloth, corded, with the customs seal on each."""
    m = Model(); r = rnd(seed)
    for k, (x, y, z) in enumerate(((0, 0, 0), (0.86, 0.04, 0), (0.42, 0.02, 0.5))):
        m.part(); m.box(x, y, z, x + 0.8, y + 0.6, z + 0.5, M(colour if k != 1 else 'linen', 3.6 + 0.3 * k, m_mottle(6, 0.3), soft=True))
        m.part()
        for cx in (x + 0.22, x + 0.58):
            m.box(cx, y - 0.02, z, cx + 0.04, y + 0.62, z + 0.52, M('straw', 4.4))
        m.part(); m.box(x + 0.34, y - 0.03, z + 0.2, x + 0.46, y, z + 0.32, M('clay', 4.4))
    return m


def weigh_beam():
    """The king's beam: a balance taller than a man, for whatever will not go on a table."""
    m = Model()
    br = M('bronze', 4.0, gloss=0.03)
    m.part(); m.box(-0.3, 0.1, 0, 0.3, 0.5, 0.14, M('stone', 3.8, m_ashlar(8, 4)), top=M('stone', 4.4))
    m.part(); m.box(-0.05, 0.26, 0.14, 0.05, 0.34, 1.9, M('cedar', 3.8, m_planks(2, 'v')))
    m.part(); m.box(-1.0, 0.28, 1.84, 1.0, 0.32, 1.92, br)
    for sx, dz in ((-0.94, -0.1), (0.94, 0.12)):
        for ox in (-0.2, 0.2):
            m.part(); m.beam((sx, 0.3, 1.84), (sx + ox, 0.3, 0.74 + dz), PX, M('straw', 4.4))
        m.part(); m.turned(sx, 0.3, [(0.04, 0.62 + dz), (0.3, 0.7 + dz), (0.32, 0.74 + dz)], br, n=10, cap=M('bronze', 3.2))
    m.part(); m.blob(-0.94, 0.3, 0.74, 0.2, 0.16, 0.14, M('linen', 4.4, soft=True), n=7, rings=4, seed=2)
    for k in range(3):
        m.part(); m.cyl(0.84 + 0.1 * k, 0.3, 0.86, 0.96 + 0.05 * k, 0.05, M('stone', 3.4), n=6)
    return m


def sail_strip(T, rm, x, y, w, h, seed):
    """A sail, spread on the floor of the loft: cloths a hand wide sewn edge to edge, a bolt-rope round it, and the
    sun of Ashkel going on in red, a quarter done."""
    area = T.rect(rm.ox + x, rm.oy + y, w, h)
    T.planks(area, seed=seed, w=9, along='x', base=4.7, ramp='pale')
    T.border(area, ramp='straw', tone=3.2, width=1, hgt=0.6)
    cx, cy = rm.ox + x + w // 2, rm.oy + y + h // 2
    disc = T.disc(cx, cy, 20, 17) & area
    done = disc & (T.xx < cx - 4)                         # (she works from the west)
    T.put(done, 'carpet', np.full(T.hgt.shape, 3.6), 0.0)
    ring = disc & ~T.disc(cx, cy, 18, 15) & ~done
    T.put(ring, 'soil', np.full(T.hgt.shape, 3.0), 0.0)   # (the rest of it, chalked)


def build():
    F = House(NAME, 5, 3, music="town", seed=83)
    P = F.porch

    # ================================================================ the plan
    # ---- the harbour office, and the harbour master's room over it
    office = F.chamber("hb_office", 0, 0, "The Harbour Office", 96, 320, 48, 176, more=[P(176)], plaster=('sandstone', 4.2), dado=None, band=('writing', 'sandstone', 4.4), foot='stone',
                       floor='tile', hang=[(9.2, 'niche'), (16.8, 'niche')])
    berths = F.chamber("hb_berths", 1, 0, "Over the Office", 128, 288, 48, 160, plaster=('ochre', 4.4), dado=('blue', 3.0), floor='plank',
                       hang=[(9.3, 'window'), (11.3, 'niche'), (14.7, 'niche'), (16.7, 'window')])
    # ---- customs: the hall, and the bonded store behind its grille
    hall = F.chamber("hb_hall", 2, 0, "The Customs Hall", 80, 400, 48, 176, more=[P(176)], plaster=('limewash', 4.3), dado=('green', 3.0), band=('lines', 'green', 3.4), foot='stone',
                     floor='flag', hang=[(6.0, 'tablets'), (8.4, 'niche'), (10.8, 'shelf'), (15.4, 'shelf'), (17.8, 'niche'), (20.2, 'tablets'), (22.6, 'niche')])
    store = F.chamber("hb_store", 3, 0, "The Bonded Store", 16, 272, 64, 176, more=[P(176)], opts="dim", plaster=('stone', 3.6), dado=None, foot='stone', floor='flag', beams=False,
                      hang=[(4.4, 'niche'), (12.0, 'niche')])
    # ---- the Slack Tide
    tide = F.chamber("hb_tavern", 4, 0, "The Slack Tide", 64, 352, 48, 176, more=[P(176)], plaster=('mud', 4.1), dado=('blue', 2.9), band=('lines', 'blue', 3.3), floor='plank',
                     hang=[(5.2, 'net'), (7.6, 'niche'), (10.0, 'cups'), (16.0, 'cups'), (18.4, 'niche'), (20.6, 'net')])
    # ---- the shipwrights': the shed, and the sail loft over it
    shed = F.chamber("hb_shed", 0, 2, "Ur-Kesh's Shed", 64, 352, 48, 176, more=[P(176)], plaster=('mud', 3.9), dado=None, floor='earth',
                     hang=[(5.0, 'tools'), (7.4, 'niche'), (9.8, 'tools'), (16.2, 'tools'), (18.6, 'niche'), (20.8, 'net')])
    loft = F.chamber("hb_loft", 1, 2, "The Sail Loft", 80, 336, 48, 176, plaster=('limewash', 4.5), dado=('red', 3.0), floor='plank',
                     hang=[(6.0, 'window'), (8.2, 'niche'), (10.6, 'cloth'), (15.4, 'cloth'), (17.8, 'niche'), (20.0, 'window')])
    # ---- the Harbour Fire: the fuel store in the foot of it, and the fire
    base = F.chamber("hf_base", 2, 2, "Under the Harbour Fire", 144, 272, 48, 176, more=[(128, 64, 288, 160), P(176)], opts="dim", plaster=('stone', 3.8), dado=None, foot='stone',
                     floor='flag', beams=False, hang=[(9.6, 'niche'), (16.2, 'tools')])
    top = F.chamber("hf_top", 3, 2, "The Harbour Fire", 152, 264, 48, 176, more=[(128, 72, 288, 152)], plaster=('stone', 4.0), dado=None, foot='stone', floor='flag', beams=False,
                    hang=[(8.8, 'window'), (10.9, 'window'), (15.1, 'window'), (17.2, 'window')])
    # ---- under the Customs Hall: the king's tenth (there is no stair to it until the king's plate has a true weight on it)
    duty = F.chamber("hb_duty", 4, 2, "The King's Tenth", 112, 304, 48, 160, opts="dim", plaster=('stone', 3.7), dado=None, foot='stone', floor='flag', beams=False,
                     hang=[(9.0, 'niche'), (17.0, 'niche')])
    store.secret = True
    duty.secret = True

    # ================================================================ the ways between them
    F.link(0, 0, 's', 'out', to=OUT, spawn="hb_office", name="hb_office_in")
    F.link(0, 0, 'n', 'stairs', to=NAME, spawn="hb_berths_dn", name="hb_office_up")
    F.link(2, 0, 's', 'out', to=OUT, spawn="hb_customs", name="hb_customs_in")
    F.link(3, 0, 'w', 'bars', id="hb_grille", when="on:hb_store_bolt",
           say="The bolt comes back, and the grille between the store and the hall swings.^It is bolted on the store's side, so that what is kept in bond can keep the customs out.| Nobody has ever said that this is the wrong way round.")
    F.link(3, 0, 's', 'out', to=OUT, spawn="hb_customs_1", name="hb_customs_1_in")
    F.link(4, 0, 's', 'out', to=OUT, spawn="hb_tavern", name="hb_tavern_in")
    F.link(0, 2, 's', 'out', to=OUT, spawn="hb_shed", name="hb_shed_in")
    F.link(0, 2, 'n', 'stairs', to=NAME, spawn="hb_loft_dn", name="hb_shed_up")
    F.link(2, 2, 's', 'out', to=OUT, spawn="hf_door", name="hf_door_in")
    F.link(4, 2, 'n', 'stairs', to=NAME, spawn="hb_duty_dn", name="hb_duty_up")

    F.lay()
    # ================================================================ on the floors, before the bake
    F.rug(office, 168, 100, 96, 56, 'lapis', 2, edge='gold')
    F.mat(office, 104, 150, 56, 22, 3)
    F.rug(berths, 168, 92, 72, 44, 'carpet', 4)
    F.mat(hall, 96, 140, 72, 30, 5); F.mat(hall, 300, 140, 72, 30, 6)
    F.mat(tide, 76, 128, 72, 44, 7); F.mat(tide, 268, 128, 72, 44, 8)
    sail_strip(F.T, loft, 112, 84, 192, 76, F.seed + 9)
    F.bake()
    m = F.m

    # ================================================================ what stands in them
    # ---- the harbour office
    F.put("in_rack_tablets", hin.rack(1.6, 'tablets', 6), office, 104, 62, box=(0, -7, 26, 0))
    F.say("in_rack_berths", hin.rack(1.6, 'tablets', 13), office, 288, 62, (0, -7, 26, 0),
          "The berth book. One tablet for every night a ship has lain in Ashkel.^The last forty are the same five ships, forty times, at a shekel a night each.| He has kept it up in his sleep. The hand gets worse and the sums do not.")
    F.put("in_table_stamp", hin.table(1.7, 0.9, things='tablets', seed=14), office, 196, 134, box=(0, -14, 27, 0))
    F.put("in_stool", hin.stool(1), office, 236, 112, box=(-3, -4, 3, 0))
    F.put("in_tabletchest", hin.tablet_chest(1), office, 296, 168, box=(0, -9, 14, 0))
    F.put("bench_1", hkit.bench(1.5, 1), office, 108, 172, box=(0, -6, 24, 0))
    F.put("in_lampstand", hin.lamp_stand, office, 276, 130, box=(-3, -4, 3, 0), frames=2)
    F.plaque(office, 248, "{g}BERTHS.{/}^One: {t}THE TIRELESS.{/} Two: {t}THE GULL OF DILMUN.{/} Three, four, five: grain, grain, and a pilot.| Six: {t}THE PROMPT. DUE TONIGHT.{/}^"
                          "'Tonight' was forty nights ago. In thirty years on this run the Prompt has never once been late.")
    F.who(office, 210, 116, "nabu")
    F.who(office, 210, 152, "master")
    F.lights(office)
    # ---- over the office
    F.say("in_bed_nabu", hin.bed(11, 'blue'), berths, 264, 96, (0, -30, 16, 0),
          "The harbour master's bed. Made, forty nights ago, by a man who was only going down for a minute to stamp one thing.")
    F.say("in_harbour_model", harbour_model(), berths, 136, 124, (0, -18, 32, 0),
          "The harbour, on a table, in wood, with a ship the size of your thumb on every berth.^He moves them himself, every evening, when the last one is in.| "
          "There is a sixth ship, still in his other hand downstairs. She has a peg waiting.")
    F.put("in_water", hin.water_stand(1), berths, 236, 70, box=(-4, -5, 4, 0))
    F.put("in_lampstand", hin.lamp_stand, berths, 180, 70, box=(-3, -4, 3, 0), frames=2)
    F.chest(berths, 150, 150, "hb_berths", "shekels:40")
    F.hatch(berths, 252, 138, "hb_berths_hatch", NAME, "hb_office_up", "hb_berths_dn", w=24, d=18)
    F.lights(berths)
    # ---- the customs hall
    F.put("in_counter_96", hin.counter(6.0, 0.6, seed=4, plaster=4), hall, 96, 112, box=(0, -10, 96, 0))
    F.say("in_weigh_beam", weigh_beam(), hall, 300, 112, (-18, -8, 18, 0),
          "The king's beam, for whatever will not go on a table.^On one pan, a bale. On the other, the weights, and one fig.| The duty is one part in ten. Somebody has done that to the fig.")
    F.put("in_table_scales", hin.table(1.6, 0.9, things='scales', seed=7), hall, 128, 172, box=(0, -14, 26, 0))
    F.say("in_bales", bales(1, 'fig'), hall, 232, 170, (0, -10, 27, 0),
          "Bales, corded, each with a seal on it that says it has been looked into.^The cords have never been off. That is how you can tell a careful man: he seals first.")
    F.put("lt_amph", town.amphorae(41), hall, 360, 96); F.put("crates", town.crates(0), hall, 372, 170)
    F.put("lt_sacks", town.sacks(40), hall, 250, 92)
    F.put("in_basket_onions", hin.basket(2, 'onions'), hall, 196, 100, box=(-4, -5, 4, 0))
    F.plaque(hall, 208, "{g}THE DUTY OF ASHKEL.{/}^{t}OF ALL THAT COMES IN BY SEA: ONE PART IN TEN.{/}| {t}OF WHAT GOES OUT: THE SAME, FOR FAIRNESS.{/}^{t}OF WHAT STAYS: SEE THE HARBOUR MASTER.{/}")
    F.who(hall, 141, 150, "weigher")
    # the king's plate: for what will not go on a pan. Only something left on it weighs (the Sleeper's Anchor will do)
    X, Y = hall.p(300, 128)
    m.model("plate_weigh", lambda fi: puzzle.plate('weigh', fi), X, Y, box=None, frames=4, names=[f"plate_weigh_{i}" for i in range(4)], still=True, kind="plate", data={"id": "hb_beam"}, shadow=False, lights=False)
    X, Y = hall.p(266, 132)
    kit.say(m, "sign_hb_plate", town.sign(), X, Y, (-2, -4, 2, 0),
            "{g}THE KING'S PLATE.{/}^{t}FOR WHAT WILL NOT GO ON A PAN.{/}| {t}IT WEIGHS WHAT IS LEFT ON IT. IT DOES NOT WEIGH CUSTOMS OFFICERS. THIS HAS BEEN TRIED.{/}")
    F.hatch(hall, 350, 136, "hb_duty_hatch", NAME, "hb_duty_up", "hb_duty_dn", when="plate:hb_beam", w=24, d=18,
            say="The anchor comes down on the king's plate, and the king's beam goes over.^It has weighed everything that came into Ashkel by sea for four hundred years. "
                "It weighs this, and finds that somebody is owed.| A slab of the floor goes down into steps. There is a cellar under the Customs Hall that only opens for a true weight.")
    F.who(hall, 246, 166, "merchant")
    F.lights(hall)
    # ---- the bonded store
    F.bar(store, "hb_customs_latch",
          say="Two planks, in iron hooks, across the inside of a door nobody has opened in forty nights.^They lift out. The bonded store of Ashkel is open to the quay.| "
              "Somebody will have to write that down. It will not be you.")
    X, Y = store.p(40, 64)
    m.model("in_bolt", hin.bolt(), X, Y + 2, box=(-6, -3, 6, 2), kind="latch", shadow=False,
            data={"id": "hb_store_bolt", "say": "A bronze bolt, on the store's side of the grille, where no customs man can reach it."})
    X, Y = store.p(72, 152)
    hole = m.model("in_drain", drain_hole(), X, Y, box=None, shadow=False, lights=False)
    hole["y"] -= 12; hole["py"] -= 12                                   # (it lies on the floor: whoever stands by it is drawn over it)
    m.exit(X - 5, Y - 7, X + 5, Y - 1, OUT, "hb_drain", need="@dream")
    F._hole(X - 7, Y - 5, X + 7, Y + 4, "into")
    m.spawn("hb_drain_in", X, Y + 14, "down")
    m.model("in_drain_grating", drain_grating(), X + 24, Y - 6, box=(-5, -4, 5, 0), kind="look",
            data={"id": "say", "text": "The drain you came up, and its grating.^It runs down under the quay and out at the foot of the wall, where there is a whole sea again the moment your eyes are open.| "
                                       "Awake, the door is the way out. That is what the bar was for.~~"
                                       "The drain. With your eyes shut it is only a way down to the bottom of a harbour that is not there."})
    F.chest(store, 228, 96, "hb_store", "vessel")
    F.say("in_goat_crate", confiscated_crate(), store, 60, 96, (0, -12, 16, 0),
          "A crate, chalked: {t}HELD IN BOND. ONE GOAT.{/}^It has been opened from the inside.| The duty on a goat is one part in ten. Nobody at the customs has ever worked out which part, and the goat did not wait to hear.")
    F.say("in_rack_wine", hin.rack(1.6, 'jars', 8), store, 132, 78, (0, -7, 26, 0),
          "Wine, held in bond, every jar under the customs seal.^Every seal has been broken and put back, very carefully, by somebody who owns a customs seal.")
    F.say("in_bales_purple", bales(3, 'lapis'), store, 150, 150, (0, -10, 27, 0),
          "Cloth, held since the old king's time against a duty nobody alive knows the rate of.^The moths know. They have been taking one part in ten.")
    F.put("in_money", hin.money_pile(1), store, 196, 150, box=(-6, -8, 6, 0)); F.put("crates_b", town.crates(1), store, 252, 150)
    F.put("lt_amph_w", town.amphorae(42), store, 190, 84)
    F.lights(store)
    # ---- the Slack Tide
    F.put("in_counter_96", hin.counter(6.0, 0.6, seed=4, plaster=4), tide, 72, 102, box=(0, -10, 96, 0))
    F.put("in_jars_straw", hin.big_jars(4, 3, straws=True), tide, 80, 84, box=None)
    F.put("in_jars_3s", hin.big_jars(3, 5, straws=True), tide, 304, 92, box=(-6, -8, 26, 0))
    F.put("in_arm_table", arm_table(), tide, 200, 142, box=(0, -12, 16, 0))
    F.put("in_table_cups", hin.table(1.6, 0.9, things='cups', seed=3), tide, 84, 160, box=(0, -14, 26, 0))
    F.put("in_stool", hin.stool(1), tide, 76, 158, box=(-3, -4, 3, 0)); F.put("in_stool", hin.stool(1), tide, 118, 158, box=(-3, -4, 3, 0))
    F.put("bench_1", hkit.bench(1.5, 1), tide, 300, 174, box=(0, -6, 24, 0))
    F.put("in_hearth", hin.hearth, tide, 308, 134, box=(-7, -10, 7, -2), frames=3)
    F.say("in_stool_teller", hin.stool(2), tide, 280, 120, (-3, -4, 3, 0),
          "The storyteller's stool, by the fire, where the light is on his face and not on anybody else's.^He likes them to watch him and not each other.")
    F.plaque(tide, 208, "A line of pitch runs round the room at the height of your chin, with a date beside it.^{t}THE FLOOD. NO CREDIT SINCE.{/}| "
                        "Under the line the plaster is one colour. Over it, another. The regulars sit so that their heads are in the old part.")
    F.who(tide, 150, 88, "landlady"); F.who(tide, 190, 138, "wrestler_a"); F.who(tide, 226, 138, "wrestler_b"); F.who(tide, 286, 136, "teller")
    F.lights(tide)
    # ---- the shipwrights' shed
    F.put("in_boat", hin.boat_frame(1), shed, 84, 160, box=(0, -12, 46, 0))
    F.say("in_trestle", trestle_plank(1), shed, 264, 166, (0, -8, 38, 0),
          "A plank on the trestles, with the adze still in it.^Ur-Kesh's apprentices take a plank down to the thickness of a thumb by eye. This one has stopped a hair short, for forty nights.")
    F.put("in_logs", hin.logs(5, 2), shed, 84, 96, box=(0, -22, 28, 0))
    F.say("in_spars", spars(4, 3), shed, 248, 60, (0, -5, 52, 0),
          "Spars and sweeps, racked. Each has a ship's name burned into it and a tally of what she still owes.^The Tireless owes for sixty oars. She would.")
    F.put("in_pitch", pitch_pot, shed, 322, 126, box=(-7, -8, 7, 0), frames=2)
    F.put("hb_coil", shore.coil(), shed, 150, 104, box=(-7, -5, 7, 0))
    F.put("in_basket", hin.basket(4), shed, 316, 168, box=(-4, -5, 4, 0))
    F.who(shed, 300, 132, "shipboy")
    F.lights(shed)
    # ---- the sail loft
    F.put("in_bolts_sail", hin.cloth_bolts(2, 6), loft, 92, 78, box=(-2, -12, 28, 0))
    F.put("in_basket_wool", hin.basket(1, 'wool'), loft, 312, 80, box=(-4, -5, 4, 0))
    F.put("in_table_cut", hin.table(1.5, 0.8, seed=9), loft, 280, 172, box=(0, -12, 24, 0))
    F.chest(loft, 100, 168, "hb_loft", "shekels:25")
    F.hatch(loft, 318, 132, "hb_loft_hatch", NAME, "hb_shed_up", "hb_loft_dn", w=24, d=18)
    F.say("in_basket_thread", hin.basket(5, 'wool'), loft, 208, 168, (-4, -5, 4, 0),
          "A mainsail for the temple's new ship, spread on the floor of the loft to have the sun put on it.^The sun is a quarter done, in red.| "
          "She has stopped at the edge. Nobody in Ashkel has seen the rest of it in forty nights either.")
    F.who(loft, 142, 122, "sailmaker")
    F.lights(loft)
    # ---- under the Harbour Fire
    F.bar(base, "hf_bar",
          say="Two planks across the door, in iron hooks: the keeper bars himself in at dusk, so that nothing can come between him and the fire.^Forty dusks ago he barred it and went up.| "
              "They lift out. The Harbour Fire is open to the mole.")
    X, Y = base.p(156, 148)
    pit = m.model("in_ash_pit", ash_pit(), X, Y, box=None, shadow=False, lights=False)
    pit["y"] -= 14; pit["py"] -= 14
    m.exit(X - 6, Y - 6, X + 6, Y + 2, OUT, "hf_ash", need="@dream")
    F._hole(X - 8, Y - 6, X + 8, Y + 3, "into")
    m.spawn("hf_ash_in", X, Y + 16, "down")
    m.model("in_ash_rake", ash_rake(), X + 26, Y - 8, box=(-4, -4, 4, 0), kind="look",
            data={"id": "say", "text": "The ash pit. Four hundred years of the Harbour Fire have gone down this, a rake at a time, and out into the sea at the bottom of the mole.^"
                                       "You came up it. You are the first thing that ever has.~~"
                                       "The ash pit. With your eyes shut there is no sea at the bottom of it: only a long way down on your hands and knees."})
    F.put("in_logs", hin.logs(5, 2), base, 236, 100, box=(0, -22, 28, 0))
    F.say("in_logs_b", hin.logs(4, 5, l=1.3), base, 244, 160, (0, -18, 22, 0),
          "Cedar, split and stacked: a night's burning is the stack on the left.^The stack on the right is forty nights' worth. Nobody has taken a billet off it.")
    F.put("in_jars_2", hin.big_jars(2, 1), base, 136, 100, box=(-6, -8, 16, 0))
    F.ladder(base, 196, "hf_base_up", "hf_top_dn", h=2.6)
    F.lights(base)
    # ---- the Harbour Fire
    X, Y = top.p(208, 124)
    m.model("cresset", cresset(False), X, Y, box=(-13, -14, 13, 0), kind="brazier", data={"id": "harbour_fire", "text": "9"})
    m.model("cresset_lit", lambda fi: cresset(True, fi), -120, -120, box=None, frames=4, lights=False)
    F.say("in_fuel_basket", fuel_basket(), top, 262, 104, (-6, -6, 6, 0),
          "The hoist's basket, hauled up full at noon of the last day there was a noon.^He laid the fire out of it, and stood down to wait for dusk.")
    F.say("in_keeper_log", hin.table(1.2, 0.7, things='tablets', seed=21), top, 136, 104, (0, -11, 19, 0),
          "The keeper's log. Four hundred years of it, in thirty hands, and every line the same two words: {t}LIT. DUSK.{/}^"
          "The last line is in his: {t}LAID READY.{/}| There was no dusk. He is still waiting for it, with the flint in his hand.")
    F.put("in_stool", hin.stool(1), top, 166, 108, box=(-3, -4, 3, 0))
    F.hatch(top, 172, 158, "hf_hatch", NAME, "hf_base_up", "hf_top_dn", w=24, d=18)
    F.who(top, 242, 138, "keeper")
    F.lights(top)
    # ---- the king's tenth
    F.chest(duty, 208, 140, "hb_duty", "shekels:200")
    F.say("in_money_tenth", hin.money_pile(2), duty, 150, 100, (-6, -8, 6, 0),
          "The king's tenth: one shekel in ten of everything that ever came into Ashkel by sea.^It is not the heap four hundred years ought to have made.| "
          "There is another way out of this cellar. It comes up in the customs men's houses.")
    F.say("in_rack_wine", hin.rack(1.6, 'jars', 8), duty, 232, 78, (0, -7, 26, 0),
          "One jar in ten, of everything: wine, oil, lentils, and one marked {t}MISC.{/}^Nobody has ever opened {t}MISC.{/}| It is the only honest jar in the building.")
    F.say("in_bales", bales(1, 'fig'), duty, 128, 150, (0, -10, 27, 0),
          "One bale in ten.^The other nine went on to their owners with a receipt. The receipt was taxed.")
    F.lights(duty)
    F.save()


if __name__ == "__main__":
    build()
