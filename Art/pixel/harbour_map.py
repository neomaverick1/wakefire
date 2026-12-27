"""The harbour of Ashkel, under the olive terraces: a broad quay of worn stone with the Harbour
Office, the Customs, the Slack Tide and the shipwrights' shed along the back of it, a slip with a
ship on it wanting one plank, a merchantman and the war galley Tireless alongside, a second
merchantman out at her anchor, and round the whole of it the mole, with the ropewalk down its
long arm and at the end of it the Harbour Fire, which is out.

That is the harbour awake. Asleep there is no sea in it: the sea has had a light on under it
since the Horn and has not slept since, and what does not sleep is in nobody's dream. The quay
is a wall three times the height of a man, the ships hang where the water held them with their
cables going straight down, and the bottom of the harbour can be walked from one end to the other.

Ways in: the Sea Gate in the terrace wall (barred on this side); along the bed from the Lower Town."""
import math
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from scipy import ndimage
import town
import kit
import hkit
import houses
import gates
import shore
import harbour as hb
import ship as sp
import harbour_houses as hh
from forge import M, m_ashlar, m_mottle
from mapkit import MapBuilder

TW, TH = 52, 50
W, H = TW * 16, TH * 16
IN = "harbour_in"
SEA = "sea_awake"                # the story flag: from then on the dream has no sea in it

WALL = 44                        # the foot of the terrace wall
ROW = 172                        # where the fronts of the buildings stand
QUAY = 304                       # the water line along the main quay
EAST = 704                       # where the land stops and the cove begins
ARM = (32, 80)                   # the mole's long arm (the ropewalk): west and east edge
MOLE = (608, 656)                # the mole's south arm: north and south edge
HEAD = (624, 628)                # the middle of the round head the Harbour Fire stands on
HRX, HRY = 56, 40                # ...and how far it reaches east and west, north and south
GATE = 656                       # the Sea Gate, in the terrace wall
D = 48                           # how much lower on the picture the bed lies than the water
DQ = 55                          # ...and than the top of a quay
SLIP = (136, 232)                # the shipwrights' slip: west and east edge
STAIR = (652, 684)               # the watermen's stairs at the east end of the quay
JETTY = (392, 424, 400)          # the jetty: west and east edge, and how far out it runs
SHELF = 776                      # where the bottom drops away, past the mouth
FIRE = "on_harbour_fire"         # the story flag: the Harbour Fire is burning
DRAIN = SLIP[1] + 208            # the drain that comes down from the bonded store: where its mouth is in the quay's face (clear of the ships)
TOWER = (HEAD[0], HEAD[1] + 12)  # the foot of the Harbour Fire's door
ASH = (HEAD[0], HEAD[1] + HRY + DQ)   # where the fire's ash shaft comes out, at the foot of the mole's head, on the bed
WRECK = (450, 786)               # the Prompt, outside the breakwater: a point on the bed under her (her bow is up against the mole, north-east of it)
SCOUR = (726, 668, 796, 728)     # the hole the ebb has dug under the mole's head: west, the lip of it, east, its far side
SCOUR_D = 24                     # ...and how deep it is, on the picture

NAMES = {
    'hb_office': (26, "{g}THE HARBOUR OFFICE.{/}^{t}MOORING: ONE SHEKEL A NIGHT.{/}| Under it, in chalk, in a careful hand: {t}FORTY NIGHTS. FORTY SHEKELS. THE HARBOUR MASTER CAN COUNT.{/}"),
    'hb_customs': (-40, "{g}CUSTOMS.{/}^{t}ALL CARGO TO BE DECLARED. ALL DECLARATIONS TO BE BELIEVED.{/}"),
    'hb_tavern': (-30, "{g}THE SLACK TIDE.{/}^{t}NO CREDIT SINCE THE FLOOD.{/}| The line painted round the house is how high the flood came. It is over your head."),
    'hb_shed': (-44, "{g}UR-KESH AND SONS. SHIPS.{/}^Somebody has crossed out {t}AND SONS{/} and written {t}AND DAUGHTER{/}, and she has crossed out {t}UR-KESH{/}."),
}
SHUT = {'hb_customs': {1: "The king's door of the bonded store: cedar under bronze, and barred on the inside.^Nobody has been through it in forty nights. Nothing in bond has complained.",
                       ('open', 1): None}}
PLACES = [(hh.ship_shed, 68, ROW), (hh.harbour_office, 300, ROW), (hh.customs_house, 442, ROW), (hh.slack_tide, 566, ROW)]


def masks():
    """Where the land is, where the sea is, and what of the sea has a deck over it."""
    yy, xx = np.mgrid[0:H, 0:W]
    land = (yy < QUAY) & (xx < EAST)
    land |= (xx >= ARM[0]) & (xx < ARM[1]) & (yy >= QUAY) & (yy < MOLE[1])
    land |= (xx >= ARM[0]) & (xx < HEAD[0]) & (yy >= MOLE[0]) & (yy < MOLE[1])
    land |= ((xx - HEAD[0]) / float(HRX)) ** 2 + ((yy - HEAD[1]) / float(HRY)) ** 2 <= 1.0
    land |= yy < WALL                                   # (the terrace wall runs the whole width, over the cove too)
    deck = (xx >= JETTY[0]) & (xx < JETTY[1]) & (yy >= QUAY - 8) & (yy < JETTY[2])
    return land, ~land, deck


def build():
    m = MapBuilder("harbour", TW, TH, (20, 30, 50, 255), music="sea")
    land, sea, deck = masks()
    T = m.lay(seed=71)
    B = [(f(), x, y) for (f, x, y) in PLACES]

    # ================================================================ the ground the waking town has
    # the quay: big worn flags, laid in courses along the water, with the tracks of four hundred years of carts in them
    T.slabs(land, seed=3, rows=(12, 14, 11, 13), wmin=16, wmax=28, ramp='flag', base=3.8, jitter=0.9, wear=0.3, whole=False)
    back = T.rect(0, WALL, EAST, ROW - WALL)
    hkit.calm(T, back, 'dust', base=3.6, seed=5, amp=0.25, pebbles=0.002)
    for (b, x, y) in B:
        hkit.contact(T, b, x, y)
    # the way down from the gate, and the lane behind the row
    lane = T.rect(GATE - 24, WALL, 48, ROW - WALL + 8) | T.rect(8, ROW - 0, EAST - 16, 6)
    hkit.streets(T, [(T.rect(GATE - 24, WALL, 48, ROW - WALL + 8), 21, 10, 16)], base=4.1)
    # the kerb: one course of the biggest stone in Ashkel, along every edge a ship can lie against
    kerb = T.rect(ARM[1], QUAY - 22, EAST - ARM[1], 22) | T.rect(EAST - 22, WALL, 22, QUAY - WALL)
    T.slabs(kerb, seed=18, rows=(11,), wmin=14, wmax=22, base=3.7, moss=0.04, whole=False)
    T.border(kerb, ramp='pale', tone=4.2, width=2, hgt=1.2)
    # the mole: undressed stone, fitted, paler along the middle where feet go
    mole = land & ((T.yy >= QUAY) | (T.xx < ARM[1])) & (T.yy >= QUAY)
    T.cobbles(mole, seed=23, cell=9, ramp='cobble', base=3.3, jitter=1.4)
    walk = (T.rect(ARM[0] + 12, QUAY, 24, MOLE[1] - QUAY - 12) | T.rect(ARM[0] + 12, MOLE[0] + 12, HEAD[0] - ARM[0] - 12, 24)) & mole
    T.add(walk, 0.7)
    # the slip: planks greased with tallow, running down into the water (and on down, under it)
    slip = T.rect(SLIP[0], ROW + 24, SLIP[1] - SLIP[0], QUAY - ROW - 24)
    T.planks(slip, seed=31, w=7, along='x', base=3.3)
    T.border(slip, ramp='plank', tone=2.2, width=2, hgt=1.0)
    # the jetty: planks on piles
    T.planks(deck, seed=33, w=6, along='y', base=3.7)
    T.border(deck & (T.yy >= QUAY), ramp='plank', tone=2.4, width=1, hgt=1.0)
    T.water(sea & ~deck, seed=7, deep=34.0)
    m.bake()
    # the quay's own face over the water, and the mole's
    m.set_into_ground(town.quay((EAST - ARM[1]) / 16.0), ARM[1], QUAY, seed=20)
    m.set_into_ground(town.quay((HEAD[0] - HRX + 14 - ARM[0]) / 16.0), ARM[0], MOLE[1], seed=22)
    paste_only(m, hb.bastion(HRX / 16.0, HRY / 16.0, hb.LIP), HEAD[0], HEAD[1] + 7, sea, seed=23)

    # ================================================================ the ground the dream has: the bed
    Bd = m.lay_bed(seed=91)
    yy, xx = Bd.yy, Bd.xx
    bedmask = sea & ~deck
    Bd.seabed(Bd.all(), seed=3)
    # rock, where the pilots say there is rock
    for (cx, cy, rx, ry, sd) in ((250, 520, 46, 26, 1), (560, 470, 34, 22, 2), (740, 560, 50, 30, 3), (776, 150, 30, 20, 4), (130, 700, 60, 26, 5)):
        Bd.rock(Bd.ragged(Bd.disc(cx, cy, rx, ry), 4, 9, seed=sd), seed=10 + sd, base=2.9, ramp='basalt')
    # the scour hole: the ebb comes round the head of the mole and has dug the bottom out, twice a man's height, steep-to all round
    sx0, sy0, sx1, sy1 = SCOUR
    hole = Bd.ragged(Bd.disc((sx0 + sx1) // 2, (sy0 + sy1) // 2, (sx1 - sx0) // 2 + 3, (sy1 - sy0) // 2 + 3), 2, 6, seed=47)
    top = np.where(hole.any(axis=0), hole.argmax(axis=0), 10 ** 6)                  # (the lip of it, column by column)
    wall = hole & (yy < top[None, :] + SCOUR_D)
    floor = hole & ~wall
    Bd.seabed(floor, seed=41, base=2.0, weed=0.5)
    Bd.tone[floor] = np.clip(Bd.tone[floor] - 0.5, 0, 9)
    depth = yy - top[None, :]
    Bd.put(wall, 'bedmud', 2.5 - 0.2 * np.floor_divide(depth, 4) + 0.5 * (hash_mask(np.floor_divide(xx, 6), np.floor_divide(depth, 4), 43) > 0.6), 0.0)
    Bd.tone[wall & ((depth % 4) == 3)] -= 0.9
    from scipy import ndimage as _nd
    lip = _nd.binary_dilation(hole, iterations=2) & ~hole
    Bd.tone[lip & (yy < (sy0 + sy1) // 2)] += 0.9
    Bd.tone[lip & (yy >= (sy0 + sy1) // 2)] -= 1.0
    under = floor & (depth < SCOUR_D + 10)
    Bd.tone[under] = np.clip(Bd.tone[under] - 0.8, 0, 9)
    # past the shelf the bottom is not there: dark, going down
    deep = yy >= SHELF
    Bd.put(deep, 'night', np.clip(1.6 - (yy - SHELF) / 14.0, 0, 2), 0.0)
    # four hundred years of the Harbour Fire, raked down a shaft and out at the foot of the mole: a fan of it, pale, on the sand
    fan = Bd.ragged(Bd.disc(ASH[0], ASH[1] + 14, 40, 22), 3, 7, seed=31) & (yy > ASH[1] - 6)
    Bd.put(fan, 'ash', np.clip(4.7 - 1.3 * (((xx - ASH[0]) / 40.0) ** 2 + ((yy - ASH[1] - 14) / 22.0) ** 2), 3.3, 4.7), 0.25)
    # shade: what stands over the bed keeps the moon off it. South of every wall that faces south; east of the east wall.
    for (x0, x1, y) in ((ARM[1], STAIR[0], QUAY + D), (STAIR[1], EAST, QUAY + D), (EAST, W, WALL + DQ), (ARM[0], HEAD[0] - HRX + 14, MOLE[1] + D)):
        Bd.contact(x0, y - 4, x1, y, reach=22, strength=1.6)
    side = (xx >= EAST) & (xx < EAST + 40) & (yy >= WALL + DQ) & (yy < QUAY + D)
    Bd.shade = np.maximum(Bd.shade, np.where(side, 1.5 * (1 - (xx - EAST) / 40.0), 0))
    side2 = (xx >= ARM[1]) & (xx < ARM[1] + 40) & (yy >= QUAY + D) & (yy < MOLE[0] + D)
    Bd.shade = np.maximum(Bd.shade, np.where(side2, 1.5 * (1 - (xx - ARM[1]) / 40.0), 0))
    under = (xx >= JETTY[0]) & (xx < JETTY[1]) & (yy >= JETTY[2]) & (yy < JETTY[2] + DQ)
    Bd.shade = np.maximum(Bd.shade, np.where(under, 1.3, 0))
    m.bake_bed(bedmask)
    # the walls the sea was hiding
    face = lambda L, sd, **kw: hb.quay_face(L / 16.0, seed=sd, **kw)
    # (only what was under water is the dream's to draw: from the water line down)
    m.set_into_bed(face(SLIP[0] - ARM[1], 1), ARM[1], QUAY + D, seed=1, min_row=QUAY)
    m.set_into_bed(face(STAIR[0] - SLIP[1], 2, drains=((DRAIN - SLIP[1]) / 16.0,)), SLIP[1], QUAY + D, seed=2, min_row=QUAY)
    m.set_into_bed(face(EAST - STAIR[1], 3), STAIR[1], QUAY + D, seed=3, min_row=QUAY)
    m.set_into_bed(face(W - EAST, 4, rings=False, fenders=False), EAST, WALL + D, seed=4, min_row=WALL)
    m.set_into_bed(hb.mole_face((HEAD[0] - HRX + 20 - ARM[0]) / 16.0, seed=5), ARM[0], MOLE[1] + D, seed=5, min_row=MOLE[1])
    m.set_into_bed(hb.bastion(HRX / 16.0, HRY / 16.0), HEAD[0], HEAD[1] + DQ, seed=8, only=sea)
    m.set_into_bed(hb.shaft_mouth(), ASH[0], ASH[1], seed=9, only=sea)
    m.set_into_bed(hb.quay_stairs((STAIR[1] - STAIR[0]) / 16.0), STAIR[0], QUAY + D + 48, seed=6, min_row=QUAY)
    # the slip goes on down: the same planks, weeded, to the bottom
    m.set_into_bed(slipway((SLIP[1] - SLIP[0]) / 16.0), SLIP[0], QUAY + D + 96, seed=7, min_row=QUAY)
    # the east wall and the arm's inner wall, seen edge on: a dark course with the weed line across it
    edge_on(m, EAST, WALL + DQ, QUAY + D)
    edge_on(m, ARM[1], QUAY + D, MOLE[0] + D)

    # ================================================================ where feet cannot go
    # awake: the sea, everywhere there is no land or deck (cut into rows; a pit once the sea has stopped sleeping)
    solid_rows(m, sea & ~deck, 0, "sea")
    m.solid(ARM[1], QUAY - 8, SLIP[0], QUAY, kind="sea"); m.solid(SLIP[1], QUAY - 8, JETTY[0], QUAY, kind="sea")
    m.solid(JETTY[1], QUAY - 8, STAIR[0], QUAY, kind="sea"); m.solid(STAIR[1], QUAY - 8, EAST, QUAY, kind="sea")
    m.solid(SLIP[0], QUAY - 2, SLIP[1], QUAY, kind="sea"); m.solid(STAIR[0], QUAY - 8, STAIR[1], QUAY, kind="sea")
    m.solid(EAST - 8, WALL, EAST, QUAY, kind="sea")
    # asleep: the edge of the quay is an edge to step off (three tiles down); under it, wall
    def drop_s(x0, x1, y, fall=D, gap=None):
        m.solid(x0, y - 12, x1, y - 4, 2, f"ledge_s:{fall}", need=SEA)        # (deep enough to be leaned on from behind a bollard)
        if gap is None:
            m.solid(x0, y - 4, x1, y + fall, 2, None, need=SEA)
        else:
            # (a drain's mouth at the foot of it: a way in, a man wide)
            m.solid(x0, y - 4, gap - 6, y + fall, 2, None, need=SEA); m.solid(gap + 6, y - 4, x1, y + fall, 2, None, need=SEA)
            m.solid(gap - 6, y - 4, gap + 6, y + fall - 11, 2, None, need=SEA)
    drop_s(ARM[1], SLIP[0], QUAY); drop_s(SLIP[1], JETTY[0], QUAY); drop_s(JETTY[1], STAIR[0], QUAY, gap=DRAIN); drop_s(STAIR[1], EAST, QUAY)
    drop_s(ARM[0], HEAD[0] - HRX + 10, MOLE[1])
    # the round head: its wall, to anybody on the bed; and nobody steps off the rim of it
    yy_, xx_ = np.mgrid[0:H, 0:W]
    drum = np.zeros((H, W), bool)
    for dy in range(0, DQ + 1, 4):
        drum |= ((xx_ - HEAD[0]) / float(HRX)) ** 2 + ((yy_ - dy - HEAD[1]) / float(HRY)) ** 2 <= 1.0
    top = ((xx_ - HEAD[0]) / float(HRX - 5)) ** 2 + ((yy_ - HEAD[1]) / float(HRY - 5)) ** 2 <= 1.0
    top |= (xx_ < HEAD[0]) & (yy_ >= MOLE[0]) & (yy_ < MOLE[1] - 8)
    pocket = (xx_ >= ASH[0] - 6) & (xx_ < ASH[0] + 6) & (yy_ >= ASH[1] - 13)          # (the mouth of the ash shaft)
    solid_rows(m, drum & ~top & ~pocket, 2, None, cell=4, need=SEA)
    m.solid(EAST - 12, WALL + 8, EAST - 4, QUAY - 12, 2, f"ledge_e:{D}", need=SEA)
    m.solid(EAST - 4, WALL, EAST + 2, QUAY + D, 2, None, need=SEA)
    m.solid(ARM[1] - 12, QUAY + 4, ARM[1] - 4, MOLE[0] - 4, 2, f"ledge_e:{D}", need=SEA)
    m.solid(ARM[1] - 4, QUAY, ARM[1] + 2, MOLE[0] + D, 2, None, need=SEA)
    m.solid(EAST, 0, W, WALL + DQ - 7, 2, None, need=SEA)                         # the terrace wall, all the way down, over the cove
    # the stairs and the slip: kerbs down each side, so the only way on to them is the foot or the head
    for x in (STAIR[0] - 2, STAIR[1]):
        m.solid(x, QUAY - 4, x + 2, QUAY + D + 40, 2, None, need=SEA)
    for x in (SLIP[0] - 2, SLIP[1]):
        m.solid(x, QUAY - 4, x + 2, QUAY + D + 84, 2, None, need=SEA)
    # the jetty's deck: nobody on the bed walks through the picture of it
    m.solid(JETTY[0] - 2, QUAY, JETTY[0], JETTY[2], 2, None, need=SEA); m.solid(JETTY[1], QUAY, JETTY[1] + 2, JETTY[2], 2, None, need=SEA)
    m.solid(JETTY[0], JETTY[2] - 2, JETTY[1], JETTY[2] + 2, 2, None, need=SEA)
    # the scour hole: one way down (and he will not take it until he knows where he is going to wake); no way up
    m.solid(sx0 + 8, sy0 - 8, sx1 - 8, sy0 + 2, 2, f"ledge_s:{SCOUR_D}:anchor", need=SEA)
    m.solid(sx0 + 8, sy0 + 2, sx1 - 8, sy0 + SCOUR_D + 6, 2, None, need=SEA)
    m.solid(sx0 - 4, sy0 - 8, sx0 + 8, sy1 + 4, 2, None, need=SEA); m.solid(sx1 - 8, sy0 - 8, sx1 + 4, sy1 + 4, 2, None, need=SEA)
    m.solid(sx0 + 8, sy1 - 4, sx1 - 8, sy1 + 4, 2, None, need=SEA)
    # the shelf: the bottom stops
    m.solid(0, SHELF, W, H, 2, "ledge_x:200", need=SEA)

    # ================================================================ the terrace wall, and the Sea Gate in it
    wl = town.city_wall((GATE - 28) / 16.0, h=2.4, d=1.0, buttress=6.0, seed=3, towers=False)
    m.model("hb_wall_w", wl, 0, WALL, box=(0, -40, GATE - 28, 0))
    m.model("hb_wall_e", town.city_wall((W - GATE - 28) / 16.0, h=2.4, d=1.0, buttress=6.0, seed=4, towers=False), GATE + 28, WALL, box=(0, -40, W - GATE - 28, 0))
    m.model("sea_gate_arch", sea_gate(None), GATE, WALL, box=None)
    m.solid(GATE - 30, WALL - 40, GATE - 21, WALL + 4); m.solid(GATE + 21, WALL - 40, GATE + 30, WALL + 4)
    m.model("sea_gate", sea_gate(False), GATE, WALL, box=(-21, -40, 21, 0), kind="bars", data={"id": "sea_gate", "text": "on:sea_gate"}, shadow=False, lights=False)
    m.model("sea_gate_bar", sea_gate_bar(), GATE, WALL + 3, box=(-22, -4, 22, 2), kind="latch", shadow=False,
            data={"id": "sea_gate", "say": "You put your shoulder under the bar and it comes up out of its irons.^The Sea Gate of Ashkel is open. It took a man walking round by the bottom of the sea to do it.| "
                                            "The harbour master will want to know who authorised that."})
    m.exit(GATE - 12, WALL - 10, GATE + 12, WALL - 4, "terraces", "sea_gate", need="on_sea_gate")
    m.markers.append({"kind": "doorway", "x": GATE - 21, "y": WALL - 38, "w": 42, "h": 38, "who": "up", "id": "stair"})
    m.spawn("north", GATE, WALL + 20, "down")

    # ================================================================ the row
    for (b, x, y) in B:
        hkit.place(m, b, x, y, inside=IN, say=SHUT.get(b.key))
        off, words = NAMES[b.key]
        hkit.name_post(m, x + int(round(b.doors[0][0] * 16)) + off, y + 7, b.key + "_name", words)

    # ================================================================ ships
    # the merchantman alongside, west of the jetty; the Tireless east of it; another merchantman out at her anchor;
    # the pilot's boat at the foot of the stairs. Each twice: as she rides (the waking world's), as she hangs (the dream's).
    afloat(m, "ship_grain", hb.merchantman(1, moor=(-3.6, 3.4, 3.4)), hb.merchantman(1, dry=True, moor=(-3.6, 3.4, 3.4)), 308, QUAY + 56)
    afloat(m, "ship_tireless", hb.galley(0, moor=(-5.0, 5.0, 2.7)), hb.galley(0, dry=True, moor=(-5.0, 5.0, 2.7)), 536, QUAY + 46)
    afloat(m, "ship_far", hb.merchantman(4, cargo=False), hb.merchantman(4, dry=True, cargo=False, anchor=True), 420, 520)
    afloat(m, "ship_pilot", hb.pilot_boat(0), hb.pilot_boat(0, dry=True), 748, QUAY + 60)

    # ================================================================ what the bottom has on it (only the dream has these)
    bedprop = lambda key, model, x, y, box=None, **kw: m.model(key, model, x, y, box=box, layer=2, data=dict(kw.pop('data', {}), need=SEA), **kw)
    for i, (x, y, rp) in enumerate(((360, 470, 1.6), (500, 600, 0.0), (610, 440, 2.2), (220, 610, 0.0), (780, 430, 0.9))):
        bedprop(f"hb_bed_anchor_{i}", hb.stone_anchor(i, rope=rp), x, y, box=(-6, -8, 6, 0))
    for i, (x, y) in enumerate(((300, 420), (470, 440), (680, 520), (760, 250))):
        bedprop(f"hb_bed_jars_{i}", hb.jars_lost(i, n=4 + i % 3), x, y, box=(-12, -10, 12, 0))
    bedprop("bed_ingots", hb.ingots(3), 566, 560, box=(-8, -8, 8, 0))
    bedprop("bed_ribs", hb.old_ribs(4, n=8), 250, 560, box=(-30, -14, 30, -4))
    for i, (x, y, r_, hgt) in enumerate(((180, 480, 0.8, 0.9), (520, 500, 0.6, 0.6), (700, 600, 0.9, 1.0), (800, 330, 0.7, 0.8), (640, 720, 0.7, 0.7), (330, 720, 0.8, 0.8))):
        bedprop(f"hb_bed_rock_{i}", hb.sea_rock(i, r_, hgt), x, y, box='foot')
    for i, (x, y) in enumerate(((440, 600), (150, 560), (600, 380), (740, 480), (280, 470), (560, 700), (800, 640))):
        bedprop(f"bed_weed_{i % 3}", hb.weed_heap(i % 3, 0.5 + 0.1 * (i % 3)), x, y)
    # the drain from the bonded store, and the one from the harbour office
    kit.say(m, "bed_wine", hb.jars_lost(7, n=3), DRAIN + 22, QUAY + D + 18, (-9, -6, 9, 0),
            "Wine jars, at the mouth of a drain, with the customs seal still on the necks.^Somebody up there has been pouring the evidence away for years. This is where it comes out.| "
            "The drain is big enough to go up, for a man who does not mind what he is kneeling in.", need=SEA, layer=2)
    # (the customs shed has no front: he goes in between two of its piers, under the beam)
    m.markers.append({"kind": "doorway", "x": 404, "y": ROW - 34, "w": 32, "h": 34, "who": "up"})
    m.exit(DRAIN - 5, QUAY + D - 10, DRAIN + 5, QUAY + D - 4, IN, "hb_drain_in", need=SEA)
    m.markers.append({"kind": "doorway", "x": DRAIN - 7, "y": QUAY + D - 13, "w": 14, "h": 14, "who": "up"})
    m.spawn("hb_drain", DRAIN, QUAY + D + 10, "down", dry="hb_customs_1")
    # the pilot's leads: where he sounds, in his sleep (between the stairs and the galley; out in the basin; round the mole's head)
    for k, (x, y) in enumerate(((548, 446), (300, 540), (694, 650))):
        m.enemy("lead", x, y, uid=f"hb_lead{k}", once=True, need=SEA)       # (once its line is cut it lies where it fell, for good)
    # the harbour master's skiff, where he has got to in his sleep: aground, a long way from any water
    bedprop("bed_skiff", hb.small_boat(5, L=3.6, B=1.4, lantern=False), 320, 636, box=(-22, -8, 22, 0))
    m.marker("npc", 352, 640, who="nabu_self")
    # something a ship lost that nobody has been down to look for
    ch = kit.chest(m, 706, 452, "hb_bed", "shekels:50", layer=2); ch["need"] = SEA
    ch = kit.chest(m, (SCOUR[0] + SCOUR[2]) // 2, SCOUR[3] - 14, "hb_scour", "shekels:150", layer=2); ch["need"] = SEA
    kit.say(m, "hb_scour_stone", hb.sea_rock(11, 0.5, 0.5), SCOUR[0] - 14, SCOUR[1] - 2, (-6, -5, 6, 0),
            "A hole the ebb has dug round the foot of the mole: twice your height, and steep-to on every side.^There is a chest in the bottom of it. Whoever lost it over the side did not go in after it.| "
            "He was awake. He would have had to swim. You would only have to climb out, and there is nothing to climb.", need=SEA, layer=2)
    # the piles of the jetty, and the row at its outer end
    bedprop("jetty_piles", hb.jetty_piles((JETTY[1] - JETTY[0]) / 16.0), JETTY[0], JETTY[2] + DQ, box=None)

    # ================================================================ on the quay
    for x in range(ARM[1] + 40, EAST - 20, 56):
        if SLIP[0] - 12 < x < SLIP[1] + 12 or JETTY[0] - 10 < x < JETTY[1] + 10 or STAIR[0] - 10 < x < STAIR[1] + 10: continue
        m.model("hb_bollard", hb.bollard(), x, QUAY - 9, box=(-3, -4, 3, 0))
    kit.say(m, "sheer_legs", hb.sheer_legs(), 372, QUAY - 22, (-18, -6, 18, 0),
            "The quay's lifting gear, with a jar in the sling, half way between the ship and the shore.^It has been half way for forty nights. Whoever was hauling let go of everything but the rope.")
    for k, (x, y) in enumerate(((250, 250), (276, 262), (470, 240), (500, 256), (610, 250))):
        m.model("lt_amph" if k % 2 == 0 else "lt_amph_w", town.amphorae(41 + k % 2), x, y)
    for k, (x, y) in enumerate(((344, 232), (330, 250), (520, 232))):
        m.model("crates" if k != 1 else "crates_b", town.crates(k % 2), x, y)
    m.model("lt_sacks", town.sacks(40), 440, 262); m.model("lt_sacks_b", town.sacks(41), 232, 232)
    kit.say(m, "hb_coil", shore.coil(), 468, QUAY - 14, (-7, -5, 7, 0), "A coil of mooring line as thick as your wrist.^Somebody coiled it properly before he fell asleep. Sailors do.")
    kit.say(m, "hb_anchors", shore.anchors(), 596, QUAY - 24, (-10, -6, 10, 0), "Stone anchors, waiting for a ship that has lost hers.^Every one has an owner's mark cut in it, and a price chalked over the mark.")
    kit.chest(m, 617, 110, "hb_tavern_roof", "shekels:30")
    # the ship on the slip
    kit.say(m, "on_the_slip", on_slip(), (SLIP[0] + SLIP[1]) // 2, QUAY - 30, (-34, -70, 34, -6),
            "A ship, on the slip, every frame of her up and all but one plank on.^The plank is on the trestles. The mallet is on the plank. Ur-Kesh has had his hand on the mallet for forty nights.")
    # light
    for (x, y) in ((GATE - 34, WALL + 30), (GATE + 34, WALL + 30), (120, ROW + 6), (228, ROW + 6), (360, ROW + 6), (504, ROW + 6), (632, ROW + 6),
                   (ARM[1] + 8, QUAY - 26), (SLIP[1] + 12, QUAY - 26), (JETTY[0] - 10, QUAY - 26), (STAIR[1] + 10, QUAY - 26)):
        kit.torch(m, x, y)

    # ================================================================ who is asleep here, and where they are in the dream
    m.marker("npc", STAIR[0] - 20, QUAY - 22, who="ziru")
    m.marker("npc", 600, 478, who="ziru_self")
    m.marker("npc", 456, QUAY - 26, who="dudu")
    m.marker("npc", 216, 198, who="urkesh")
    m.marker("npc", 398, 254, who="docker_a"); m.marker("npc", 422, 254, who="docker_b")
    m.model("big_jar", hin_jar(), 410, 257, box=(-5, -4, 5, 0))
    m.marker("npc", 378, ROW + 14, who="customs")
    kit.say(m, "customs_jar", hin_jar(0.8), 390, ROW + 15, (-4, -4, 4, 0),
            "The jar he has his arm in.^It has been declared as figs. It is figs. He has been through every fig.")
    m.marker("npc", ARM[0] + 30, 470, who="ropewalker")
    m.marker("npc", 316, QUAY + 58, who="sailor")
    m.marker("npc", 404, 524, who="goat_ship")
    # the fish market, at the east end of the quay: two slabs under an awning, and a jar that snores
    kit.say(m, "fish_slab", fish_slab(0), 600, 226, (-14, -8, 14, 0),
            "The fish market. Nothing on the slab has gone off.^The fish are asleep. Fish sleep with their eyes open.| It is unnerving at this distance.")
    kit.say(m, "fish_slab_b", fish_slab(1), 640, 226, (-14, -8, 14, 0),
            "A slab of something flat with both eyes on one side.^It was caught asleep. It is hard to say how anybody knew.")
    kit.say(m, "snoring_jar", hin_jar(1.1), 676, 236, (-5, -4, 5, 0),
            "A jar on the quay that snores.^You knock. It snores in a foreign language.~~"
            "In the dream the jar is open and there is nobody in it.^Whoever it was has got out, and is walking home along the bottom of the sea.| It is a long way. He has made a start.")
    # the ship Ur-Kesh has finished, in the dream: launched, and floating on nothing off the foot of the slip
    m.model("ship_launched", hb.merchantman(9, dry=True, cargo=False), (SLIP[0] + SLIP[1]) // 2 - 6, QUAY + 150 + D, box=None, layer=2, data={"need": SEA, "kind": "hang"})

    # ================================================================ the mole: the ropewalk, the Harbour Fire
    tx, ty = TOWER
    cold = kit.say(m, "harbour_fire", hb.harbour_fire(False, door=False), tx, ty, (-30, -34, -9, 10),
                   "The Harbour Fire.^It has brought ships in past the mole every night for four hundred years. Forty nights ago, nobody lit it.| "
                   "The door at the foot of it is barred on the inside.", need="!" + FIRE)
    lit = kit.say(m, "harbour_fire_lit", lambda fi: hb.harbour_fire(True, fi, door=False), tx, ty, (-30, -34, -9, 10),
                  "The Harbour Fire, burning.^Forty nights late, and lit by the wrong man. It does not seem to mind.| From up there the whole mouth of the harbour can be seen. Some of it would rather not be.",
                  need=FIRE, frames=4, lights=False)
    for o in (cold, lit):
        # (a man in its doorway is drawn in front of it)
        o["y"] -= 10; o["py"] -= 10
        if "shy" in o: o["shy"] -= 10
    # its light: from the cresset, over the mouth of the harbour; and what comes down off the stone on to the mole at its foot
    m.light(tx, ty - int((hb.FIRE_Y + hb.FIRE_Z) * 16), 16.0, (1.0, 0.72, 0.34), 1.0, h=hb.FIRE_Z, need=FIRE)
    m.light(tx - 6, ty + 6, 9.0, (1.0, 0.70, 0.36), 0.26, h=1.6, need=FIRE)
    m.solid(tx + 9, ty - 44, tx + 30, ty); m.solid(tx - 9, ty - 44, tx + 9, ty - 9)
    m.model("hf_leaf", houses.leaf('plain', 0.78, 1.60, 2), tx, ty - 4, box=(-9, -5, 9, 4), kind="bars", shadow=False, lights=False,
            data={"id": "hf_door", "text": "on:hf_bar",
                  "who": "door|The door of the Harbour Fire. Shut, and barred on the inside.^The keeper bars himself in at dusk. There has been one dusk in forty nights, and he was in there for it."})
    # (and the door that hangs there once it is not barred: ajar, like any door in the town)
    m.model("hf_swing", gates.street_leaf(0.78, 1.60, 'plain', 'cedar', 3.6), tx, ty - 5, box=None, frames=4, kind="streetdoor", shadow=False, lights=False)
    m.exit(tx - 6, ty - 9, tx + 6, ty - 4, IN, "hf_door_in")
    m.markers.append({"kind": "doorway", "x": tx - 6, "y": ty - 32, "w": 13, "h": 27, "who": "up"})
    m.spawn("hf_door", tx, ty + 12, "down")
    # the foot of its ash shaft, on the bed: what four hundred years of fires look like from underneath
    kit.say(m, "bed_ash_0", hb.ash_heap(0, 1.0), ASH[0] - 26, ASH[1] + 14, (-9, -5, 9, 0),
            "Ash, and the black glass of old fires, in a heap as long as a ship.^Four hundred years of the Harbour Fire have been raked down a shaft through the mole and out here, a night at a time.| "
            "The shaft is over your head: a hole in the wall a man could get up, on his hands and knees. Nobody ever thought to put a door on the bottom of the sea.", need=SEA, layer=2)
    bedprop("bed_ash_1", hb.ash_heap(1, 0.8), ASH[0] + 28, ASH[1] + 20, box=(-7, -4, 7, 0))
    bedprop("bed_ash_2", hb.ash_heap(2, 0.6), ASH[0] + 6, ASH[1] + 34, box=None)
    m.exit(ASH[0] - 5, ASH[1] - 12, ASH[0] + 5, ASH[1] - 6, IN, "hf_ash_in", need=SEA)
    m.markers.append({"kind": "doorway", "x": ASH[0] - 8, "y": ASH[1] - 15, "w": 16, "h": 17, "who": "up"})
    m.spawn("hf_ash", ASH[0], ASH[1] + 10, "down", dry="hf_door")
    for i, y in enumerate(range(QUAY + 30, MOLE[0] - 10, 44)):
        m.model("walk_post", rope_post(), ARM[0] + 10, y, box=(-2, -3, 2, 0))
    m.model("parapet_w", hkit.low_wall_ns((MOLE[1] - QUAY - 8) / 16.0, seed=3, plaster=3), ARM[0], MOLE[1] - 4, box=None)
    m.solid(ARM[0] - 2, QUAY, ARM[0] + 6, MOLE[1])

    # ================================================================ the Prompt
    # She came in on the hour, forty nights ago, with no fire to steer by, and found the harbour with her bow. She lies along
    # the outside of the breakwater: awake, the bow and the stump of a mast standing out of the water; asleep, all of her.
    wx, wy = WRECK
    m.model("wreck", hb.wreck(awake=True), wx, wy, box=None, shadow=False, data={"need": "!" + SEA})
    m.model("wreck", hb.wreck(awake=True), wx, wy, box=None, shadow=False, layer=1, data={"need": SEA})
    m.model("wreck_dry", hb.wreck(), wx, wy, box=None, layer=2, data={"need": SEA, "kind": "hang"})
    m.solid(wx - 92, wy - 40, wx - 44, wy - 12, 2, None, need=SEA)                       # (her stern, on the sand)
    kit.say(m, "bed_grain", hb.grain_spill(1), wx - 6, wy - 22, (-14, -7, 16, 0),
            "Barley, where it ran out of her, in a heap as long as a cart. It has gone as hard as the sand.^Nothing has touched it in forty nights. There is nothing awake down here to.| "
            "Over your head, on her stern, under the weed, in letters a hand high: {g}THE PROMPT.{/} {t}OF DILMUN.{/}", need=SEA, layer=2)
    kit.say(m, "wreck_flotsam", hb.flotsam(1), wx + 70, MOLE[1] - 14, (-10, -5, 12, 0),
            "Timber, flung up on to the top of the mole: a length of rail, a hatch board, half an oar.^Below the kerb, in the dark, something very big is leaning on the breakwater.", need="!" + FIRE)
    kit.say(m, "wreck_flotsam", hb.flotsam(1), wx + 70, MOLE[1] - 14, (-10, -5, 12, 0),
            "What came up over the kerb when the Prompt struck.^She is right under you, bow up on the stones, with the Harbour Fire on her at last.| "
            "There is no way down to her from here that a man would live through with his eyes open.", need=FIRE)
    m.marker("wreck", wx + 30, wy - 70)
    # the way into her: the hole in her quarter, over the barley that ran out of it. Only a dreamer can get to it; when she
    # settles, it is under her.
    bx, by = wx + 16, wy - 36
    m.model("wreck_breach", sp.breach_outside(up=2.5), bx, wy + 3, box=None, layer=2, shadow=False, lights=False, data={"need": SEA})
    m.model("wreck_plugged", sp.breach_outside(up=2.2, plugged=True), bx, wy + 4, box=None, layer=2, shadow=False, lights=False, data={"need": "dead_pr_bower"})
    m.exit(bx - 8, by - 4, bx + 8, by + 4, "prompt", "breach", need="@dream")
    m.markers[-1]["need"] = "!dead_pr_bower"
    m.markers.append({"kind": "doorway", "x": bx - 9, "y": by - 15, "w": 18, "h": 13, "who": "up"})
    m.solid(bx - 10, by - 6, bx + 10, by + 6, 2, None, need="dead_pr_bower")
    m.spawn("wreck_breach", bx + 2, by + 22, "down", dry="mole_brow")
    # the way off her, once her brow is out: from her gangway on to the top of the mole
    m.model("hb_brow", sp.brow_on_mole(up=(wy + 4 - (MOLE[1] - 6)) / 16.0), wx + 62, wy + 4, box=None, shadow=False, lights=False, data={"need": "on_pr_brow"})
    # (the way aboard: the kerb where the brow comes up over it, and a step of the mole's top behind that, so that it is walked
    # into from the mole as well as along the kerb; asleep the kerb itself is an edge with a drop under it, and nobody stands
    # on it. He comes off her on to the mole's top clear of the kerb and of the flung timber: a place that is ground in both worlds.)
    m.exit(wx + 38, MOLE[1] - 18, wx + 62, MOLE[1], "prompt", "kerb", need="on_pr_brow")
    m.spawn("mole_brow", wx + 94, MOLE[1] - 18, "right")
    # one of her hatch boards, that went clean over the mole when she struck, and has been going round inside it ever since
    m.marker("enemy", 300, MOLE[0] - 9, who="raft", id="hb_raft", text="beat:120,548")

    # ================================================================ the light under the sea
    # the dream's: gold, low, from past the mouth, raking the whole bed
    m.light(760, 860, 46.0, (1.0, 0.76, 0.34), 0.7, flicker=False, h=0.4, layer=2, need=SEA)
    m.light(700, 780, 20.0, (1.0, 0.80, 0.40), 0.55, flicker=False, h=0.4, layer=2, need=SEA)
    m.light(380, 830, 18.0, (1.0, 0.72, 0.30), 0.4, flicker=False, h=0.4, layer=2, need=SEA)
    # the waking world's: a glow under the water, out past the mole
    m.light(720, 770, 9.0, (1.0, 0.80, 0.40), 0.55, flicker=False, h=0.2, layer=1)

    # ================================================================ ways in and out
    m.spawn("quay", STAIR[0] - 24, QUAY - 30, "down")
    m.spawn("start", GATE, WALL + 20, "down")
    m.spawn("bed_east", W - 22, 150, "left", dry="quay")
    m.exit(W - 8, 110, W, 200, "lowtown", "bed_west", need=SEA)
    m.solid(0, 0, 4, H); m.solid(W - 4, 0, W, 110); m.solid(W - 4, 200, W, H); m.solid(0, H - 4, W, H)
    m.save()


# ---------------------------------------------------------------------------------------------- helpers
def hash_mask(x, y, seed):
    import forge
    return forge.hash2(x, y, seed)


def solid_rows(m, mask, layer, kind, cell=8, need=None):
    """A mask as solid boxes, a run of cells at a time."""
    rows, cols = mask.shape[0] // cell, mask.shape[1] // cell
    g = mask[:rows * cell, :cols * cell].reshape(rows, cell, cols, cell).mean((1, 3)) > 0.5
    for r in range(rows):
        c = 0
        while c < cols:
            if g[r, c]:
                c0 = c
                while c < cols and g[r, c]:
                    c += 1
                m.solid(c0 * cell, r * cell, c * cell, (r + 1) * cell, layer, kind, need=need)
            else:
                c += 1


def paste_only(m, model, x, y, only, seed=0):
    """Draw a model into the waking ground, but only where the mask says (the low wall of a round head, round the outside of it)."""
    import forge
    d = forge.draw(model, seed=seed, shadow=False)
    h, w = d.rgba.shape[:2]
    x0, y0 = int(x) - d.ax, int(y) - d.ay
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(m.W, x0 + w), min(m.H, y0 + h)
    sub = d.rgba[ya - y0:yb - y0, xa - x0:xb - x0]
    on = (sub[..., 3] > 0) & only[ya:yb, xa:xb]
    m.ground.a[ya:yb, xa:xb][on] = sub[on]
    m.ground_n[ya:yb, xa:xb][on] = d.normal[ya - y0:yb - y0, xa - x0:xb - x0][on]


def afloat(m, key, wet, dry, x, y):
    """A ship: as she rides, for the waking world; as she hangs, for the dream. (x, y) is the middle of her near side
    at the water. Hanging, she is built on the bed straight under that, so her shadow falls there and she is sorted from there."""
    m.model(key, wet, x, y, box=None, layer=1, shadow=False)
    m.model(key + "_dry", dry, x, y + D, box=None, layer=2, data={"need": SEA, "kind": "hang"})


def slipway(w):
    """The slip below the water line: the same greased planks on their sleepers, black and weeded, running down to the
    bottom. Its origin is its south-west foot; it climbs north to the top of the quay over six tiles."""
    from forge import Model, m_planks
    mm = Model()
    run, n = 6.0, 24
    for i in range(n):
        z0, z1 = hb.QTOP * i / n, hb.QTOP * (i + 1) / n
        wet = z1 < hb.DEEP
        mat = M('wood', 2.5 if wet else 3.6, m_planks(7, 'h'))
        mm.part(); mm.quad((0, run * i / n, z0), (w, run * i / n, z0), (w, run * (i + 1) / n, z1), (0, run * (i + 1) / n, z1), mat, two=True)
    for x0 in (-0.14, w):
        mm.part(); mm.quad((x0, 0, 0.0), (x0 + 0.14, 0, 0.0), (x0 + 0.14, run, hb.QTOP + 0.1), (x0, run, hb.QTOP + 0.1), M('wood', 3.0), two=True)
    return mm


def edge_on(m, x, y0, y1):
    """A wall that faces east, seen from the south: all there is to see of it is its thickness, and its shadow."""
    a = m.bed_rgba
    for yy in range(max(0, y0), min(m.H, y1)):
        for k in range(6):
            if 0 <= x + k < m.W:
                tone = (38, 36, 52) if k < 2 else (30, 42, 40) if (yy // 3 + k) % 2 else (22, 28, 34)
                a[yy, x + k] = (*tone, 255)


def sea_gate(open_):
    """The Sea Gate, from the harbour side. None: the arch in the terrace wall, and the dark of the way through it.
    False: the two leaves that shut it, cedar under bronze gone green (a thing of their own, so they can go)."""
    from forge import Model
    import houses
    mm = Model()
    st = M('stone', 4.1, m_ashlar(14, 7))
    w, h = 2.6, 2.4
    if open_ is None:
        for sx in (-1, 1):
            mm.part(); mm.box(sx * (w / 2 + 0.3) - 0.3, -0.3, 0, sx * (w / 2 + 0.3) + 0.3, 1.0, h + 0.5, st, top=M('stone', 4.7))
        mm.part(); mm.box(-w / 2 - 0.6, -0.2, h, w / 2 + 0.6, 1.0, h + 0.6, st, top=M('stone', 4.7))
        gates.stair_up(mm, 0, -0.02, w, h, ramp='stone', first=5.2, fall=0.62)              # (the way up to the terraces, until there is no light on it)
        # the harbour's mark over the arch: a bronze ring, as the mooring rings are
        mm.part(); mm.face([(math.cos(a) * 0.26, h + 0.3 + math.sin(a) * 0.2) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], -0.22, hb.GREEN)
        mm.part(); mm.face([(math.cos(a) * 0.15, h + 0.3 + math.sin(a) * 0.11) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], -0.23, st)
        return mm
    leaf = M('cedar', 3.9, houses.m_studs(5), ramp2='verdigris')
    mm.part(); mm.quad((-w / 2, -0.05, 0), (w / 2, -0.05, 0), (w / 2, -0.05, h), (-w / 2, -0.05, h), leaf)
    mm.part(); mm.box(-0.03, -0.06, 0, 0.03, -0.05, h, M('dark', 1.4))
    for z in (0.5, 1.3, 2.0):
        mm.part(); mm.box(-w / 2, -0.07, z, w / 2, -0.05, z + 0.1, hb.GREEN)
    return mm


def sea_gate_bar():
    """The bar across the Sea Gate: a ship's timber in two irons."""
    from forge import Model, m_planks
    mm = Model()
    mm.part(); mm.box(-1.4, -0.14, 0.9, 1.4, -0.02, 1.08, M('wood', 4.2, m_planks(4, 'h')))
    for sx in (-1.1, 1.1):
        mm.part(); mm.box(sx - 0.08, -0.17, 0.84, sx + 0.08, 0.0, 1.14, M('iron', 3.6))
    return mm


def on_slip():
    """The hull on the slip, turned to lie down it: stern to the water, which is to say to us."""
    from forge import Model
    src = hb.on_the_slip(0)
    mm = Model()
    turn = lambda a: np.stack([-a[:, 1], a[:, 0] + 4.6, a[:, 2]], 1)
    for i in range(len(src.P)):
        mm.P.append(turn(src.P[i])); mm.UV.append(src.UV[i])
        mm.N.append(np.stack([-src.N[i][:, 1], src.N[i][:, 0], src.N[i][:, 2]], 1))
        mm.mat.append(mm._mid(src.mats[src.mat[i]])); mm.pt.append(src.pt[i]); mm.two.append(src.two[i])
    mm._part = max(src.pt) if src.pt else 0
    return mm


def hin_jar(s=1.0):
    """A storage jar as tall as a child, the kind that takes two men."""
    from forge import Model
    mm = Model()
    town.jar(mm, town.MT, 0, 0.18, 0, s=0.95 * s, kind=3)
    return mm


def fish_slab(seed=0):
    """A fishmonger's slab: a block of stone, wet, with the catch laid out on it in a row."""
    from forge import Model
    r = np.random.default_rng(seed)
    mm = Model()
    mm.part(); mm.box(-0.8, 0.0, 0, 0.8, 0.6, 0.5, M('stone', 3.8, m_ashlar(12, 6)), top=M('stone', 4.6, m_mottle(6, 0.4)))
    silver = M('iron', 4.2, gloss=0.05)
    for k in range(5 if seed == 0 else 2):
        x = -0.6 + k * 0.3 if seed == 0 else -0.3 + k * 0.6
        ln = 0.2 if seed == 0 else 0.3
        mm.part(); mm.blob(x, 0.3, 0.54, 0.06 if seed == 0 else 0.2, ln, 0.03, silver, seed=k, n=7, rings=3)
        mm.part(); mm.tri([(x, 0.3 - ln, 0.54), (x - 0.06, 0.3 - ln - 0.1, 0.54), (x + 0.06, 0.3 - ln - 0.1, 0.54)], M('iron', 3.6), two=True)
    return mm


def rope_post():
    """One of the posts of the ropewalk: a stake with a rake of pegs on top that the strands lie in."""
    from forge import Model
    mm = Model()
    mm.part(); mm.limb([(0, 0.06, 0), (0, 0.06, 1.0)], 0.06, M('wood', 4.2, town.m_rings(4)), n=6)
    mm.part(); mm.box(-0.3, 0.03, 0.96, 0.3, 0.09, 1.04, M('wood', 4.6))
    mm.part()
    for k in range(5):
        mm.box(-0.26 + k * 0.13 - 0.015, 0.04, 1.04, -0.26 + k * 0.13 + 0.015, 0.08, 1.16, M('wood', 4.0))
    return mm


if __name__ == "__main__":
    build()
