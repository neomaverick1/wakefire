"""Lower Ashkel: where the road from the Temple Gate comes down into the streets. Eight houses,
no two alike, each on its own plot: the house the goat stands on and Ummi the oracle's under the
old wall; the Seven Jars, the weavers' and the counting house on the market street; Hesha's
bakery and Kesh's pottery behind it with their yards; the net loft on the quay. Every door has
its path, every plot its wall, and the roofs are places: up the stair or the ladder, and down
again by whichever edge is nearest.
Since the Horn there is one thing more. The sea off the quay has not slept (it has had a light on
under it), and what does not sleep is in nobody's dream: asleep, the quay is a wall three men high
with the fishing boats hanging off it in the air, and the bottom of the sea goes on west, round
the foot of the town, to the harbour.
Exits: north to the gate, west to the olive terraces, east to the sea cliffs; and for a dreamer,
west along the bed of the sea."""
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from px import Canvas
import town
import kit
import houses
import hkit
import harbour as hb
from forge import M, m_glazed
from mapkit import MapBuilder

TW, TH = 60, 51
W, H = TW * 16, TH * 16
IN = "lowtown_in"

FN, FM, FS = 176, 384, 608          # where the fronts of the three rows stand
QUAY = 688                          # the top of the water
SEA = "sea_awake"                    # the story's flag: from then on the dream has no sea in it
D = 48                              # how far down the picture the bed lies under the water
STAIR = (104, 136)                  # the fish stairs, down the face of the quay
MAIN = (448, 512)                   # the main street, west and east kerb
STREET = (384, 448)                 # the market street, north and south kerb
LANE = (216, 240)                   # the lane behind the market row

# The town's own look: every house in the same lime wash, under a roof of blue-glazed tile.
LOOK = {'plaster': ('limewash', 5.1), 'clean': True, 'roof': lambda: M('lapis', 3.0, m_glazed(8, 8, 0))}

def fish_stairs(m):
    """Three steps cut into the face of the quay, down to the water, and as many again under it, each fainter than the last."""
    import forge
    st, G, N = forge.RAMPS['stone'], m.ground.a, m.ground_n
    x0, x1 = STAIR; top = QUAY - 15
    flat = N[top - 1, x0 + 4].copy()
    for k in range(6):
        for j in range(5):                                   # (a tread of three rows, its front edge worn bright, and a riser of two)
            y = top + 5 * k + j; tone = (5 - (k > 1) - (k > 3) + (j == 2)) if j < 3 else 2 - (k > 2) * (j == 4)
            for x in range(x0, x1):
                c = np.array(st[max(0, min(6, tone - (x < x0 + 2) * (j < 3) - (x == x0)))][:3], float)
                if y >= QUAY: c = c * (0.62, 0.42, 0.24)[k - 3] + G[y, x, :3].astype(float) * (0.38, 0.58, 0.76)[k - 3]
                G[y, x, :3] = c.astype(np.uint8)
                if y < QUAY and N is not None: N[y, x] = flat if j < 3 else (128, 52, 168, flat[3])
    for y in range(top - 1, QUAY):
        for x in (x0 - 1, x1): G[y, x, :3] = st[0][:3]
    G[top - 1, x0 - 1:x1 + 1, :3] = st[0][:3]


# what the board by each door says: (how far from the door it stands, the words)
NAMES = {
    'lt_bakery': (-18, "{g}HESHA. BREAD.{/}^Under it, in chalk: {t}BACK WHEN IT HAS RISEN.{/}| It has had forty nights. It has risen."),
    'lt_beer': (20, "{g}THE SEVEN JARS.{/}^There are six on the board. The seventh was the landlord's own, and he drank it."),
    'lt_weavers': (18, "{g}THE SISTERS. CLOTH.{/}^Two names under it have been painted out and painted in again, in the other order, more than once."),
    'lt_tax': (24, "{g}THE COUNTING HOUSE.{/}^{t}STRIKE THE GONG. HAVE IT READY.{/}"),
    'lt_oracle': (20, "{g}UMMI. SHE KNOWS.{/}^Smaller, underneath: {t}SHE KNEW YOU WOULD READ THIS.{/}"),
    'lt_pottery': (18, "{g}KESH. POTS.{/}^{t}YOU BREAK IT, YOU HAVE BOUGHT IT.{/}| You look at the yard full of pots, and keep your elbows in."),
    'lt_netloft': (18, "{g}NETS MENDED.{/}^{t}FISH NOT INCLUDED.{/}"),
    'lt_goat': (-18, "{g}NOBODY.{/}^Under it somebody has made a mark, with a hoof by the look of it, that could be a signature."),
}

# (builder, centre x, front y)
PLACES = [
    (houses.goat_house, 352, FN), (houses.oracle_house, 852, FN),
    (houses.beer_house, 128, FM), (houses.weavers, 336, FM), (houses.tax_office, 588, FM),
    (houses.bakery, 160, FS), (houses.pottery, 672, FS), (houses.net_loft, 856, 644),
]
SAY = {
    'lt_weavers': {0: "Bolted. The sisters who weave here have not spoken to each other in nine years, or to the street in ten.^"
                      "There is a ladder at the east end. The cats use it."},
    'lt_goat': {0: "Barred from inside, with two planks and a spite.^Nobody has lived here since before the sleep. Somebody keeps the roof very tidy, and there is a ladder up to it.",
                ('open', 0): "The bar comes off. The door of the goat's house stands open.^The goat does not use it. The goat has never needed a door."},
    'lt_tax': {0: "The door of the counting house. There is more bronze on it than on a shield.^"
                  "It opens to the gong, for people who have come to pay. Nobody has rung it in forty nights. Nobody rang it much before.",
               ('open', 0): "The gong sings, and somewhere inside a bolt remembers its duty.^The counting house is open for business. It is the only thing in Ashkel that is."},
}


def build():
    m = MapBuilder("lowtown", TW, TH, (60, 44, 40, 255), music="town")
    T = m.lay(seed=11)
    town.STYLE = LOOK
    B = [(f(), x, y) for (f, x, y) in PLACES]
    town.STYLE = None
    # ================================================================ the ground
    # the town stands in grass, kept; where work is done the ground is beaten earth with a line of stones round it
    hkit.green(T, T.all(), seed=5)
    import yard
    for k, q in enumerate((T.rect(264, 544, 180, 118), T.rect(524, 536, 236, 126), T.rect(676, 250, 260, 128), T.rect(264, 56, 168, 150))): yard.yard(T, q, seed=3 + k)
    # the streets
    main = T.rect(MAIN[0], 0, MAIN[1] - MAIN[0], STREET[0])
    street = T.rect(0, STREET[0], W, STREET[1] - STREET[0])
    lane = T.rect(16, LANE[0], 928, LANE[1] - LANE[0])
    south = T.rect(464, STREET[1], 32, 666 - STREET[1])
    # a paved path from every door to the street it belongs to
    paths = (T.rect(331, FN, 16, LANE[0] - FN) | T.rect(844, FN, 16, LANE[0] - FN) |                       # the goat's house, the oracle's
             T.rect(112, 176, 16, 40) |                                                                        # into the orchard
             T.rect(173, FS, 16, 40) | T.rect(173, 632, 291, 16) |                                             # the bakery: door, then east to the lane
             T.rect(715, FS, 16, 24) | T.rect(496, 616, 235, 16) |                                             # the pottery: door, then west to the lane
             T.rect(829, 644, 16, 24) | T.rect(648, 240, 24, 144) | T.rect(220, 240, 40, 144))                  # the net loft; the two alleys
    hkit.streets(T, [(main | street | lane | south, 12, 11, 17), (T.rect(512, 120, 16, 32) | T.rect(616, 212, 32, 4), 18, 10, 16), (paths, 19, 8, 12)])
    # a drain down the middle of the main street, a darker course of stone
    T.slabs(T.rect(476, 0, 8, STREET[0]), seed=13, rows=(8, 9), wmin=7, wmax=8, ramp='cobble', base=3.2, jitter=0.6, whole=False)
    # where the two streets cross: a square of bigger stones, lapis let into it
    cross = T.rect(MAIN[0] - 16, STREET[0], MAIN[1] - MAIN[0] + 32, STREET[1] - STREET[0])
    T.tiles(cross, seed=14, size=16, ramp='flag', base=4.0, inlay='lapis', every=2)
    T.border(cross, ramp='pale', tone=4.4, width=2, hgt=1.2)
    # the well court: tiles, a border, the well in the middle of it
    court = T.rect(528, 56, 208, 156)
    T.tiles(court, seed=17, size=16, ramp='tile', base=3.9, checker='flag')
    T.border(court, ramp='pale', tone=4.4, width=2, hgt=1.2)
    # ---- gardens
    for (x, y, w, h, sd) in ((272, 472, 64, 32, 1), (352, 472, 64, 32, 2), (28, 480, 40, 48, 3), (28, 540, 40, 40, 4),      # the bakery's
                             (40, 64, 72, 28, 5), (152, 64, 72, 28, 6), (40, 180, 56, 24, 7), (168, 180, 56, 24, 8),        # the orchard's
                             (768, 184, 56, 24, 9), (880, 184, 56, 24, 10),                                                 # the oracle's
                             (264, 56, 40, 100, 11), (416, 60, 20, 60, 12)):                                                # the goat's (eaten)
        hkit.bed(T, x, y, w, h, seed=sd, crop='dry' if sd >= 11 else 'grass')
    # flowers, where somebody planted them: either side of every gate, and at the corners of the grass
    for (x, y, k) in ((96, 218, 'w'), (136, 218, 'w'), (316, 218, 'y'), (356, 218, 'y'), (828, 218, 'r'), (868, 218, 'r'),
                      (28, 60, 'r'), (232, 60, 'r'), (764, 60, 'w'), (936, 60, 'w'), (780, 140, 'y'), (924, 150, 'y'),
                      (34, 468, 'w'), (424, 468, 'w'), (540, 468, 'r'), (748, 468, 'r'), (120, 580, 'y'), (220, 590, 'w'),
                      (784, 470, 'w'), (928, 470, 'r'), (790, 540, 'y'), (900, 536, 'w'), (8, 470, 'y'), (8, 600, 'w'), (944, 470, 'y'), (944, 600, 'r'),
                      (60, 100, 'y'), (200, 100, 'y'), (132, 150, 'w')):
        hkit.flowers(T, x, y, k)
    # the quay: the town stops at a kerb of big stones, and past it the sea
    T.slabs(T.rect(0, QUAY - 22, W, 22), seed=18, rows=(11,), wmin=14, wmax=22, base=3.7, moss=0.04, whole=False)
    T.border(T.rect(0, QUAY - 22, W, 22), ramp='pale', tone=4.2, width=2, hgt=1.2)
    for (b, x, y) in B:
        hkit.contact(T, b, x, y)
    T.water(T.rect(0, QUAY, W, H - QUAY), seed=19, deep=30.0)
    m.bake()
    m.set_into_ground(town.quay(W / 16.0), 0, QUAY, seed=20)
    fish_stairs(m)
    m.solid(0, QUAY - 8, W, H, kind="sea")          # a wall of water to everybody, until the sea stops sleeping

    # ================================================================ under the sea (the dream's own ground, once the sea is awake)
    Bd = m.lay_bed(seed=57)
    Bd.seabed(Bd.all(), seed=5, weed=0)
    import forge
    mud = Bd.yy < QUAY + D + 9 + 10 * forge.fbm(Bd.xx / 60.0, Bd.xx * 0.0, 77, 2)      # (one long low shape along the foot of the wall)
    Bd.put(mud, 'bedmud', 3.0, 0.2); free = ~Bd.grow(mud, 3)
    for (cx, cy, rx, ry, sd) in ((420, 790, 40, 18, 1), (820, 770, 34, 20, 2)):
        stone = Bd.ragged(Bd.disc(cx, cy, rx, ry), 4, 9, seed=sd); free &= ~Bd.grow(stone, 3)
        Bd.rock(stone, seed=10 + sd, base=2.9, ramp='basalt')
    Bd.weed(free, seed=8, much=0.9)
    Bd.contact(0, QUAY + D - 4, STAIR[0], QUAY + D, reach=22, strength=1.6)
    Bd.contact(STAIR[1], QUAY + D - 4, W, QUAY + D, reach=22, strength=1.6)
    m.bake_bed(Bd.rect(0, QUAY, W, H - QUAY))
    m.set_into_bed(hb.quay_face(STAIR[0] / 16.0, seed=11, drains=(3.4,)), 0, QUAY + D, seed=11, min_row=QUAY)
    m.set_into_bed(hb.quay_face((W - STAIR[1]) / 16.0, seed=12, drains=(21.5, 38.0)), STAIR[1], QUAY + D, seed=12, min_row=QUAY)
    m.set_into_bed(hb.quay_stairs((STAIR[1] - STAIR[0]) / 16.0), STAIR[0], QUAY + D + 48, seed=13, min_row=QUAY)
    # asleep: the edge of the quay is an edge to step off, and under it is wall; the stairs are the way back up
    for (x0, x1) in ((4, STAIR[0]), (STAIR[1], W - 4)):
        m.solid(x0, QUAY - 12, x1, QUAY - 4, 2, f"ledge_s:{D}", need=SEA)      # (deep enough to be leaned on from behind a mooring post)
        m.solid(x0, QUAY - 4, x1, QUAY + D, 2, None, need=SEA)
    for x in (STAIR[0] - 2, STAIR[1]):
        m.solid(x, QUAY - 4, x + 2, QUAY + D + 40, 2, None, need=SEA)
    # what the bottom has on it, off a fishing quay: an anchor or two, jars, weed, the stone the boys dive for
    bedprop = lambda key, model, x, y, box=None, **kw: m.model(key, model, x, y, box=box, layer=2, data=dict(kw.pop('data', {}), need=SEA), **kw)
    for i, (x, y, rp) in enumerate(((240, 772, 1.4),)):
        bedprop(f"lt_bed_anchor_{i}", hb.stone_anchor(i, rope=rp), x, y, box=(-6, -8, 6, 0))
    for i, (x, y, r_, hgt) in enumerate(((470, 770, 0.7, 0.8), (880, 790, 0.8, 0.9), (310, 806, 0.6, 0.7))):
        bedprop(f"lt_bed_rock_{i}", hb.sea_rock(i, r_, hgt), x, y, box='foot')
    for i, (x, y) in enumerate(((494, 776), (858, 796))):
        bedprop(f"bed_weed_{i % 3}", hb.weed_heap(i % 3, 0.5 + 0.1 * (i % 3)), x, y)
    # the light that comes along the bottom from the west and south, where the harbour is
    m.light(40, 806, 15.0, (1.0, 0.78, 0.36), 0.6, flicker=False, h=0.4, layer=2, need=SEA)
    m.light(520, 840, 14.0, (1.0, 0.74, 0.32), 0.4, flicker=False, h=0.4, layer=2, need=SEA)

    # ================================================================ the houses
    for (b, x, y) in B:
        hkit.place(m, b, x, y, inside=IN, say=SAY.get(b.key))
        off, words = NAMES[b.key]
        hkit.name_post(m, x + int(round(b.doors[0][0] * 16)) + off, y + 7, b.key + "_name", words)
    # the old inner wall closes the north side, either side of the road up to the gate
    m.model("lt_wall_w", town.city_wall(27.0, h=2.2, d=1.0, buttress=6.0), 0, 40, box=(0, -36, 432, 0))
    m.model("lt_wall_e", town.city_wall(27.0, h=2.2, d=1.0, buttress=6.0, seed=2), 528, 40, box=(0, -36, 432, 0))
    m.solid(0, 0, 444, 40); m.solid(516, 0, W, 40)
    hkit.gong(m, 552, FM + 10, "lt_tax_gong")

    # ================================================================ the plots
    # under the wall: the orchard, the goat's house, the well court, the oracle's
    hkit.plot(m, 16, 48, 248, 212, gates=[('s', 108, 132)], sides='se', seed=1, plaster=1, lamp=[('s', 0)], hedge='e')
    hkit.plot(m, 256, 48, 440, 212, gates=[('s', 327, 351)], sides='swe', seed=5, plaster=1, lamp=[('s', 0)], hedge='we')
    hkit.plot(m, 752, 48, 952, 212, gates=[('s', 840, 864)], sides='sw', seed=9, plaster=1, lamp=[('s', 0)], hedge='w')
    for (x, y) in ((528, 216), (736, 216)):                       # the court is open to the lane: piers and nothing between
        hkit.gate_pier(m, x, y, 3, 1, lamp=True)
    for (x, y) in ((528, 64), (736, 64)):
        hkit.gate_pier(m, x, y, 4, 1)
    hkit.wall_ns(m, 520, 48, 116, 13, 1); hkit.wall_ns(m, 520, 156, 212, 14, 1)
    hkit.wall_ns(m, 738, 48, 212, 15, 1)
    # the market row: a wall shuts the west end; the caravan yard has its own
    hkit.wall_ew(m, 10, 36, FM, 17, 1)
    hkit.plot(m, 672, 248, 944, 384, gates=[('w', 296, 328)], sides='nw', seed=21, plaster=1, lamp=[('w', 0)])
    # behind the market street: the bakery's and the pottery's, each with a gate on the lane to the quay
    hkit.plot(m, 24, 450, 446, 668, gates=[('e', 624, 656)], sides='nse', seed=25, plaster=1, lamp=[('e', 0)], hedge='s')
    hkit.plot(m, 520, 450, 768, 668, gates=[('w', 608, 640)], sides='nsw', seed=31, plaster=1, lamp=[('w', 0)], hedge='s')
    hkit.hedge_sn(m, 761, 456, 662, 2)

    # ================================================================ what stands in them
    # ---- the orchard: olives in rows, clipped myrtle, a bench
    for i, (x, y) in enumerate(((60, 136), (132, 136), (204, 136), (96, 180), (168, 180))):
        hkit.fruit(m, x, y, i)
    hkit.hedge_ew(m, 24, 104, 204, 1, flowers='red'); hkit.hedge_ew(m, 136, 240, 204, 2, flowers='red')
    hkit.hedge_sn(m, 24, 56, 196, 3)
    # ---- the goat's house: a trough, a fence it has eaten a hole in
    m.model("trough_0", hkit.trough(0), 392, 204, box=(0, -8, 22, 0))
    hkit.fence_ew(m, 264, 304, 164, 1)
    kit.pot(m, 420, 190, True); kit.pot(m, 300, 190, False)
    # ---- the well court
    m.model("well", town.well(), 632, 144, box=(-14, -26, 14, 0), kind="well")
    for k, (x, y) in enumerate(((548, 84), (716, 84), (548, 200), (716, 200))):
        m.model(f"tub_palm_{k % 2}", hkit.tub_tree(k % 2, 'palm'), x, y, box=(-5, -8, 5, 0))
    m.model("bench_1", hkit.bench(1.5, 1), 580, 76, box=(0, -6, 24, 0))
    m.model("bench_1", hkit.bench(1.5, 1), 660, 76, box=(0, -6, 24, 0))
    # ---- the oracle's: figs in flower along the wall, a tub either side of her door
    hkit.hedge_ew(m, 760, 836, 204, 5, flowers='fig'); hkit.hedge_ew(m, 868, 944, 204, 6, flowers='fig')
    for k, x in enumerate((810, 894)):
        m.model(f"tub_olive_{k}", hkit.tub_tree(k, 'olive'), x, FN + 10, box=(-5, -8, 5, 0))
    hkit.tree(m, 776, 128, 1); hkit.tree(m, 930, 128, 2)
    # ---- the market: three stalls in a row before the caravan yard, and what the caravan left in it
    for (x, sd) in ((716, 4), (796, 5), (876, 6)):
        m.stall(f"stall_{sd}", sd, x, FM + 14, town)
    m.model("cart", town.cart(3), 730, 300, box=(-16, -16, 30, 0))
    m.model("crates", town.crates(0), 822, 276)
    m.model("trough_0", hkit.trough(0), 900, 290, box=(0, -8, 22, 0))
    kit.palm(m, 924, 356, 2)
    # ---- the Seven Jars and the weavers: what the houses have not already got in front of them
    m.model("washing_0", hkit.washing(0, 2.2), 222, 300, box=(0, -3, 3, 0))
    m.model("tub_palm_0", hkit.tub_tree(0, 'palm'), 232, FM + 8, box=(-5, -8, 5, 0))            # a palm in a tub at the mouth of the alley
    kit.pot(m, 252, 262, False)
    kit.sign(m, 520, FM + 12, "sign_lt", "sign_lowtown")
    # the cellar door of the Seven Jars, in the alley: two leaves let into the ground, one of them up
    import hin
    o = m.model("cellar_door", hin.cellar_door(True), 240, 334, box=None, shadow=False, lights=False)
    o["y"] -= 18; o["py"] -= 18
    m.solid(229, 314, 232, 334); m.solid(248, 314, 251, 334); m.solid(229, 312, 251, 316)
    m.exit(233, 318, 247, 328, IN, "lt_beer_cellar_in")
    m.markers.append({"kind": "doorway", "x": 230, "y": 317, "w": 20, "h": 16, "who": "into"})
    m.spawn("lt_beer_cellar", 240, 344, "down")
    # ---- the bakery: the oven and its yard, herbs, the hen house, the washing
    m.model("oven", town.oven, 296, 600, box=(-14, -22, 14, 0), frames=3)
    m.model("lt_sacks", town.sacks(40), 344, 612, kind=None)
    m.model("coop_0", hkit.coop(0), 30, 612, box=(0, -11, 16, 0))
    hkit.fence_sn(m, 72, 560, 628, 2)
    m.model("washing_1", hkit.washing(1, 2.6, ('cream', 'linen', 'cream', 'red')), 336, 540, box=(0, -3, 3, 0))
    for k, x in enumerate((264, 280)):
        kit.pot(m, x, 660, k == 0)
    kit.palm(m, 420, 560, 3)
    m.model("bench_0", hkit.bench(1.5, 0), 392, 630, box=(0, -6, 24, 0))
    hkit.hedge_ew(m, 264, 424, 520, 7, flowers='cream')
    hkit.tree(m, 52, 524, 1)
    # ---- the pottery: kiln, wheel, and the jars set out to be counted, which is how he sleeps
    m.model("kiln", town.kiln, 556, 604, box=(-10, -18, 10, 0), frames=2)
    m.model("wheel", town.potters_wheel(), 560, 652, box=(-6, -8, 6, 0))
    for j, y in enumerate((646, 660)):
        for i, x in enumerate(range(616, 756, 16)):
            kit.pot(m, x, y, (i + j) % 3 == 0)
    kit.pot(m, 540, 480, True); kit.pot(m, 556, 484, False); kit.pot(m, 574, 480, True)
    kit.palm(m, 548, 548, 4)
    hkit.hedge_ew(m, 600, 752, 476, 8, flowers='ochre')
    # ---- the net loft and the quay
    for x in (238, 418, 540, 668, 736):
        m.model("post", town.post(0.8), x, QUAY - 6, box=(-2, -3, 2, 0))
    kit.say(m, "lt_mooring", town.post(0.8), 302, QUAY - 6, (-3, -4, 3, 0),
            "The fishing boats, all in, tied up tight.^Forty nights, and nobody has asked the fish how they feel about it.")
    # the fishing boats: riding, for everybody until the sea stops sleeping and for the waking world after;
    # hanging where the water held them, for the dream after
    for key, sd, x in (("lt_boat", 1, 270), ("lt_boat_b", 2, 702)):
        wet, dry = hb.fishing_boat(sd), hb.fishing_boat(sd, dry=True)
        m.model(key, wet, x, QUAY + 26, box=None, shadow=False, data={"need": "!" + SEA})
        m.model(key, wet, x, QUAY + 26, box=None, shadow=False, layer=1, data={"need": SEA})
        m.model(key + "_dry", dry, x, QUAY + 26 + D, box=None, layer=2, data={"need": SEA, "kind": "hang"})
    kit.say(m, "lt_nets", hin.net_heap(1), 452, QUAY - 26, (-10, -8, 10, 0),
            "Nets, folded for a morning that hasn't come yet.^The road ends here. So does the land.", need="!" + SEA)
    kit.say(m, "lt_nets", hin.net_heap(1), 452, QUAY - 26, (-10, -8, 10, 0),
            "Nets, folded for a morning that hasn't come yet.^The road ends here. So does the land.~~"
            "The road ends here.^The land, it turns out, does not. It goes down three times your own height and then on and out, and there is a light coming along it from the west.", need=SEA)
    # the fish stairs: two steps of them show over the water
    kit.say(m, "lt_stairs_post", town.post(0.8), STAIR[0] - 8, QUAY - 6, (-3, -4, 3, 0),
            "The fish stairs: where the catch comes up, when there is one.^You can see three steps. The fourth is the sea's.~~"
            "The fish stairs, all of them. There are a great many more than three.")
    m.model("washing_2", hkit.washing(2, 2.6, ('straw', 'straw', 'linen')), 800, 534, box=(0, -3, 3, 0))
    for j, y in enumerate((496, 512)):                                              # a small green at the east end: bushes in a block, a tree either side
        for i, x in enumerate((828, 844, 860, 876)):
            kit.bush(m, x, y, 1)
    hkit.tree(m, 796, 520, 0); hkit.tree(m, 912, 520, 2)
    kit.chest(m, 936, 640, "lt_alley", "shekels:20")
    # ---- light: a torch at every corner where two ways meet, and down the main street in pairs
    for (x, y) in ((440, FM - 2), (520, FM - 2), (440, STREET[1] + 6), (520, STREET[1] + 6), (455, 100), (505, 100), (440, LANE[0] - 2), (520, LANE[1] + 6),
                   (168, STREET[1] + 6), (812, STREET[1] + 6), (40, LANE[1] + 6), (920, LANE[1] + 6)):
        kit.torch(m, x, y)
    for (x, y, sd) in ((434, 62, 0), (526, 62, 1)):
        kit.cypress(m, x, y, sd)
    # the town's trees, in rows: along the west and east edges, behind the Seven Jars, behind the counting house
    for k, y in enumerate((480, 540, 600, 660)):
        hkit.tree(m, 10, y, k); hkit.tree(m, 950, y, k + 1)
    for x in (60, 108, 156, 204):
        hkit.tree(m, x, 276)
    for x in (544, 592, 640):
        hkit.tree(m, x, 278)

    # ================================================================ where the town stops
    kit.wall_ns(m, 0, 40, STREET[0], seed=11, plaster=1)
    kit.wall_ns(m, W - 10, 40, STREET[0], seed=12, plaster=1)

    # people
    m.marker("npc", 316, 628, who="hesha")
    m.marker("npc", 592, 652, who="kesh")
    m.marker("npc", 884, 196, who="ummi")
    m.marker("npc", 330, 112, who="goat_roof")
    m.marker("npc", 624, 412, who="taxman")
    m.marker("npc", 352, 622, who="flourboy")
    m.marker("npc", 272, 396, who="lover")
    m.marker("npc", 600, 188, who="dog")
    m.marker("npc", 172, 316, who="roof_drinker")                   # on the roof of the Seven Jars, where the benches are
    # smoke: the bakery's chimney, the kiln, and whatever Ummi burns
    m.marker("smoke", 202, 488)
    m.marker("smoke", 556, 576)
    m.marker("smoke", 852, 62, who="fig")
    # the dream has its own residents here
    for (x, y, uid) in ((120, 640, "lt_m1"), (700, 640, "lt_m2"), (480, 560, "lt_m3")):
        m.enemy("moth", x, y, uid)
    # ...and so, since the night the Wakefire was taken up, has the waking town: shadows whose owners are asleep
    # indoors, and a yawn that has been going round for forty nights
    for i, (x, y) in enumerate(((300, 426), (764, 420), (480, 606))):
        m.enemy("stayup", x, y, f"lt_s{i}", once=True)
    for (x, y, uid) in ((480, 300, "lt_y0"), (700, 228, "lt_y1")):
        m.enemy("yawn", x, y, uid, once=True)
    # ways out
    m.spawn("north", 480, 26, "down")
    m.spawn("west", 22, 424, "right")
    m.spawn("east", W - 22, 424, "left")
    m.spawn("quay_w", STAIR[1] + 20, QUAY - 14, "down")
    m.spawn("bed_west", 26, 776, "right", dry="quay_w")
    m.exit(0, 744, 8, 808, "harbour", "bed_east", need=SEA)
    m.spawn("start", 480, 26, "down")
    m.exit(448, 0, 512, 8, "ashkel", "south")
    m.exit(0, 400, 8, 448, "terraces", "east")
    m.exit(W - 8, 400, W, 448, "cliffs", "west")
    m.solid(0, 0, 4, 400); m.solid(0, 448, 4, 744); m.solid(0, 808, 4, H); m.solid(W - 4, 0, W, 400); m.solid(W - 4, 448, W, H)
    m.solid(0, 744, 4, 808, need="!" + SEA)
    m.solid(0, 0, 448, 4); m.solid(512, 0, W, 4); m.solid(0, H - 4, W, H)
    import vell_door
    vell_door.into(m)                    # the Vell's door, in the foot of the old wall, in the orchard
    import clock_square
    clock_square.into(m); clock_square.same_cut(m)          # the clock, where the four streets meet
    m.save()


if __name__ == "__main__":
    build()
