"""The sea cliffs east of town: a grassy clifftop, steps down to the beach, a pier where
Abu-Nur the fisherman sleeps in his boat, nets left out on the sand (one or two of which have
gone on fishing without him), and across the water a cove where a net keeps what it has caught. In the dream, moonlight lays a bridge over the sea."""
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from px import Canvas, R
import region_art as G
import town
import kit
import hkit
import shore
import wild
from mapkit import MapBuilder

TW, TH = 56, 36
W, H = TW * 16, TH * 16
C = 8   # mask cell size

# bridge of moonlight: dock end -> east -> north -> east into the cove
BRIDGE = [(640, 456), (720, 456), (720, 292), (800, 292)]


def masks():
    cols, rows = W // C, H // C
    water = np.zeros((rows, cols), bool)
    for r in range(rows):
        for c in range(cols):
            x, y = c * C + 4, r * C + 4
            if y >= 528 or (x >= 560 and y >= 100 and not (x >= 800 and y < 330)):
                water[r, c] = True
    dock = np.zeros_like(water)
    for r in range(rows):
        for c in range(cols):
            x, y = c * C + 4, r * C + 4
            if 496 <= x < 640 and 440 <= y < 472:
                dock[r, c] = True
    bridge = np.zeros_like(water)
    for (a, b) in zip(BRIDGE, BRIDGE[1:]):
        x0, x1 = sorted((a[0], b[0])); y0, y1 = sorted((a[1], b[1]))
        for r in range(rows):
            for c in range(cols):
                x, y = c * C + 4, r * C + 4
                if x0 - 12 <= x <= x1 + 12 and y0 - 12 <= y <= y1 + 12:
                    bridge[r, c] = True
    water &= ~dock
    return water, dock, bridge & water


def boxes(m, mask, layer):
    rows, cols = mask.shape
    for r in range(rows):
        c = 0
        while c < cols:
            if mask[r, c]:
                c0 = c
                while c < cols and mask[r, c]:
                    c += 1
                m.solid(c0 * C, r * C, c * C, (r + 1) * C, layer, "pit")
            else:
                c += 1


def build():
    m = MapBuilder("cliffs", TW, TH, (30, 60, 40, 255), music="sea")
    water, dock, bridge = masks()
    T = m.lay(seed=21)
    big = lambda mask: np.kron(mask, np.ones((C, C), bool))
    sea = big(water)
    # the clifftop
    # wind-cut grass, thin toward the edge, and the ways across it that feet have made
    wild.meadow(T, T.all(), 1, dryness=0.63, bare=0.77, thick=0.5, flowers='wyr', stones=0.16)
    wild.track(T, T.stroke([(0, 320), (120, 318), (200, 350), (258, 372), (262, 400)], 20) | T.stroke([(120, 318), (300, 250), (440, 150), (470, 120)], 14)
               | T.stroke([(300, 250), (282, 170), (266, 92)], 8) | T.stroke([(270, 366), (350, 356), (424, 364)], 8), 3, eat=4.0)
    # the beekeeper's two beds of thyme, by the hives
    hkit.bed(T, 300, 44, 60, 22, seed=3); hkit.bed(T, 300, 74, 60, 22, seed=4)
    # the rocky rim where the clifftop ends above the sea: the grass gives out in pieces, and what is left is stone
    rim = T.ragged(T.rect(500, 96, 64, 322), 13, 17, seed=4) | T.rect(520, 96, 40, 318)
    T.rock(rim, seed=5)
    lip = T.grow(rim, 7) & ~rim & (T.xx < 540)
    T.put(lip & (T.edge_dist(~rim) <= 1.0), 'earth', 1.6, 0.0)
    wild.tufts(T, T.ragged(T.rect(486, 96, 40, 318), 8, 13, seed=6), 0.55, 61, cw=11, ch=8)
    # the beach, the cove across the water
    T.sand(T.rect(0, 380, 560, 150) | T.rect(800, 96, 96, 236), seed=6)
    T.water(T.ragged(sea, 3, 11, seed=9), seed=7, deep=46.0)
    for i, (x, y) in enumerate(((80, 120), (200, 96), (320, 150), (120, 284), (380, 330), (60, 220), (250, 190), (150, 60))):
        wild.shade_under(T, x + 2, y, 22, 10, 1.0); wild.leaves(T, x + 4, y + 3, 28, 13, i, 'moss', 0.08, 4.0)
    wild.tufts(T, T.rect(0, 26, 520, 9), 0.55, 71, cw=11, ch=8); wild.tufts(T, T.rect(0, 366, 500, 14), 0.5, 72, cw=11, ch=8)
    # flowers on the clifftop, where somebody planted them; and on the sand, what the sea leaves, in threes
    for (x, y) in ((30, 290), (30, 350), (150, 290), (232, 340), (330, 226), (420, 130), (60, 60), (480, 300), (200, 200),
                   (222, 50), (236, 84), (214, 104), (372, 52), (378, 86), (250, 120), (400, 342), (470, 340), (404, 372), (160, 180), (100, 180), (350, 290), (40, 150)):
        hkit.flowers(T, x, y, 'wyr'[(x + y) % 3])
    for (x, y) in ((60, 500), (150, 440), (300, 506), (420, 450), (500, 506), (830, 240), (850, 300)):
        hkit.flowers(T, x, y, 'w', leaf='sand')
    # the pier
    pier = T.rect(496, 440, 144, 32)
    T.planks(pier, seed=8, w=6, along='x')
    T.contact(0, 380, 240, 414, reach=6, strength=1.3); T.contact(282, 380, 520, 414, reach=6, strength=1.3)
    m.bake()
    # the rock faces: the tall cliff over the sea, the drop from the clifftop to the beach
    m.set_into_ground(wild.crag((W - 520) / 16.0, 5.6, 26, foot=False), 520, 100, seed=26)
    m.set_into_ground(wild.crag(15.0, 1.85, 27), 0, 414, seed=27)
    m.set_into_ground(wild.crag(238 / 16.0, 1.85, 28), 282, 414, seed=28)
    m.set_into_ground(town.steps(38 / 16.0, n=5, rise=1.0, run=1.1), 242, 414)
    m.set_into_ground(shore.rollers(3, 1.4), 530, 524)          # the logs the boats go down the beach on
    # (a hole at the foot of the low cliff: the way the tide gets under the town, and so can a man on his knees)
    m.solid(0, 380, 112, 414); m.solid(128, 380, 240, 414); m.solid(112, 380, 128, 404); m.solid(282, 380, 520, 414)
    m.model("cave_mouth", hkit.cave_mouth(3), 120, 415, box=None, shadow=False, lights=False)
    m.exit(114, 404, 126, 411, "lowtown_in", "beer_cave_in")
    m.spawn("beer_cave", 120, 428, "down")
    m.solid(520, 0, W, 96)
    m.solid(520, 96, 560, 414)     # the clifftop ends at the sea
    boxes(m, water & ~bridge, 0)
    boxes(m, bridge, 1)            # in the waking world the sea; in the dream, the bridge
    for (x, y) in ((498, 474), (638, 474), (498, 442), (638, 442), (568, 474)):
        m.model("post", town.post(0.8), x, y, box=None)
    # boats
    m.model("boat", town.boat(1), 600, 478, box=None)
    m.model("boat_b", town.boat(2), 440, 540, box=None)
    # the moonlight bridge (dream only), laid flat so everyone walks on it
    x0 = min(p[0] for p in BRIDGE) - 10; y0 = min(p[1] for p in BRIDGE) - 10
    x1 = max(p[0] for p in BRIDGE) + 10; y1 = max(p[1] for p in BRIDGE) + 10
    def bridge_draw(cv, ax, ay, fi):
        pts = [(p[0] - x0, p[1] - y0) for p in BRIDGE]
        G.moon_bridge(cv, pts, 18, fi)
    m.prop("moon_bridge_cliffs", bridge_draw, x0, y0, layer=2, size=(x1 - x0, y1 - y0), anchor=(0, 0), pad=0)
    m.light(720, 380, 5.0, (0.6, 0.7, 1.0), 0.5, flicker=False, h=0.3)
    # pier torches
    for x in (512, 628):
        kit.torch(m, x, 446, light=4.0)
    # clifftop dressing
    # the town's own tree, in a row along the way out to the point, and three more back from the road
    for (x, y) in ((80, 120), (200, 96), (320, 150), (120, 284), (380, 330), (60, 220)):
        hkit.tree(m, x, y)
    for (x0, y0) in ((296, 200), (456, 250)):                                     # myrtle, in blocks of four
        for dx in (0, 16):
            for dy in (0, 12):
                kit.bush(m, x0 + dx, y0 + dy, 1)
    hkit.fence_ew(m, 10, 236, 379, seed=1); hkit.fence_ew(m, 286, 506, 379, seed=2)
    for (x, y) in ((250, 190), (150, 60)):
        hkit.tree(m, x, y)
    for (x0, y0) in ((60, 300), (392, 172)):
        for dx in (0, 16):
            for dy in (0, 12):
                kit.bush(m, x0 + dx, y0 + dy, 1)
    hkit.name_post(m, 226, 362, "cl_name", "{g}THE SEA CLIFFS.{/}^{t}NO BATHING. NO FISHING AFTER DARK. TAKE YOUR NETS IN.{/}| Somebody did not take a net in. It has been dark for forty nights.")
    for (x, y, sd) in ((60, 470, 1), (540, 430, 2), (180, 520, 0), (840, 190, 3), (820, 320, 1), (430, 56, 4)):
        kit.rock(m, x, y, sd)
    # ---------------------------------------------------------------- where the clifftop and the beaches stop
    # north: the land climbs on as bare rock. West: a cypress windbreak either side of the road to town.
    # The beach ends in a fall of boulders at each end, and so does the cove.
    m.set_into_ground(wild.crag(520 / 16.0, 1.5, 31, foot=False), 0, 26, seed=31)
    m.solid(0, 0, 520, 28)
    kit.cypress_row(m, 8, 46, 284, seed=5)
    kit.cypress_row(m, 8, 356, 372, seed=6, step=14)
    kit.boulders(m, ((10, 436), (16, 462), (8, 488), (16, 514)), seed=1)
    kit.boulders(m, ((884, 126), (889, 166), (883, 206), (889, 246), (884, 286), (888, 322)), seed=2)

    # ---------------------------------------------------------------- a fishing beach, as it was left
    # Along the foot of the cliff, out of the way of the tide and of anything that throws itself: the hut,
    # and what a boat needs. The open sand below stays open.
    say = kit.say
    say(m, "reed_hut", shore.reed_hut(), 384, 462, (-24, -38, 24, 0),
        "Abu-Nur's hut. Arches of bundled reed, mats laced over them, and a stone on a rope each side to keep the roof on in a blow.^"
        "The door mat is rolled up. He was only going out to bring the nets in.~~In the dream the hut is full to the roof with fish.^It is the best night's catch of his life. He is asleep in the boat and missing it.")
    say(m, "net_rack_0", shore.net_rack(0), 168, 450, (-26, -5, 26, 0),
        "Nets, hung up to dry forty nights ago.^They are dry.| These are only nets. You checked. Twice.")
    say(m, "net_rack_1", shore.net_rack(1, 2.4, 1.35), 60, 518, (-21, -5, 21, 0),
        "A net on a rack, with its floats along the top and its stones along the bottom.^It is the right way up. Out here that is worth saying.")
    say(m, "skiff_up", shore.skiff_up(), 306, 454, (-26, -14, 26, 0),
        "A skiff, keel up on two logs, tarred as far as the middle.^The brush is still in the pot, and the pot has set.| He was going to finish it in the morning.")
    say(m, "shore_traps", shore.traps(), 346, 474, (-8, -7, 10, 0),
        "Fish traps. The way in is wide and the way out is narrow.^The fish think it is a tavern.")
    say(m, "shore_oars", shore.oars(), 430, 438, (-14, -6, 14, 0),
        "Two oars and a boathook.^The hook is for things that have gone over the side: hats, nets, brothers-in-law.")
    say(m, "fish_line", shore.fish_line(), 472, 446, (-21, -5, 21, 0),
        "The catch, split and hung by the tail to dry.^It has had forty nights. It is now more of a roof tile.| The goat has been to look at it, and gone away again.")
    say(m, "shore_anchors", shore.anchors(), 506, 490, (-9, -8, 16, 0),
        "Anchor stones. A slab, a hole, a rope.^It is the simplest machine in Ashkel: you throw it in, and it does not want to move.| The tax collector works on the same principle.")
    say(m, "shore_coil", shore.coil(), 548, 464, None,
        "Rope, coiled down flat, the way a man coils it who expects to need it in a hurry.^He has not needed it in forty nights.")
    m.model("shore_coil", shore.coil(), 408, 474, box=None)
    for (x, y, k) in ((252, 514, 0), (130, 524, 1), (838, 304, 1)):
        say(m, f"driftwood_{k}", shore.driftwood(k), x, y, None, "A branch the sea had for a year and gave back.^It gives most things back. It kept Abu-Nur's hat.")
    for (x, y, k) in ((486, 522, 0), (22, 526, 1), (812, 106, 2)):
        m.model(f"reeds_{k}", shore.reeds(k), x, y, box=None)
    # ---------------------------------------------------------------- the clifftop: a beacon, a bench, and bees
    say(m, "beacon", shore.beacon(), 488, 104, (-11, -20, 11, -2),
        "The coast watch's beacon: a drum of stone and an iron basket, laid ready.^It is lit on the written order of the captain of the watch.| "
        "The captain of the watch is asleep on his feet at the Temple Gate, halfway through a word.^You are the watch. You could write the order yourself. You have nothing to write it on.")
    say(m, "sea_bench", shore.bench(), 440, 366, (-14, -8, 14, 0),
        "A bench, where the view is.^Somebody has scratched two names in the seat, a long time ago: {t}ILTA{/} and {t}BELU{/}, and under them a fig.~~"
        "In the dream the seat is warm, in two places.")
    say(m, "hives", shore.hives(), 262, 64, (-19, -13, 19, 0),
        "Beehives: jars on their sides, stopped with clay, with a hole the size of a bee.^The bees are asleep. Forty thousand of them. It is the quietest honey in Ashkel.| "
        "Put your ear to one. That is not humming. That is snoring.")
    say(m, "boundary_stone", wild.boundary(), 176, 246, (-6, -7, 6, 0),
        "A boundary stone, as tall as you are, written on both faces.^On this side: {t}ASHKEL{/}. On the other: {t}ALSO ASHKEL{/}.| There was once a king who liked to be sure.")
    say(m, "gull_post", wild.gull_post(), 234, 470, (-3, -3, 3, 0),
        "A gull, on a post, on one leg, asleep.^Nobody has ever been this close to one and still had his lunch.")
    wild.scatter(m, [('boulder', 474, 210, 1, 1.2), ('fern', 494, 222, 1), ('fern', 456, 204, 2, 1.2), ('boulder', 488, 320, 2), ('dry', 470, 326, 3), ('fern', 30, 200, 4, 1.3), ('bramble', 104, 170, 1),
                     ('fern', 346, 262, 5), ('bramble', 400, 270, 2), ('fern', 236, 262, 2), ('boulder', 30, 160, 3, 0.8), ('dry', 416, 214, 4, 1.2), ('fern', 160, 372, 1), ('fern', 330, 374, 3, 1.2),
                     ('bramble', 30, 366, 3, 0.9), ('dry', 206, 160, 5), ('fern', 388, 100, 4), ('dry', 500, 150, 1)])
    # what the net in the cove has caught and kept
    say(m, "cove_jars", town.amphorae(2), 850, 196, (-9, -6, 9, 0),
        "What the net has caught in forty nights and kept: three wine jars, one sandal, and somebody's lunch.^It let the lunch go.")
    # the stolen oil, in the cove
    kit.chest(m, 860, 140, "cove_oil", "oil")
    # people, and nets: most of them are nets. The ones with money in them are not.
    m.marker("npc", 604, 487, who="abunur")
    # the brine crabs: five on the beach, three in the cove
    for i, (x, y) in enumerate(((100, 470), (200, 500), (330, 470), (440, 500), (60, 430))):
        m.enemy("crab", x, y, f"cl_c{i}")
    for i, (x, y) in enumerate(((830, 200), (870, 250), (820, 300))):
        m.enemy("crab", x, y, f"cl_k{i}")
    for i, (x, y) in enumerate(((204, 494), (428, 498))):
        m.enemy("dragnet", x, y, f"cl_n{i}", once=True)
    m.enemy("dragnet", 838, 232, "cl_n2", once=True)                # ...and the one that keeps the cove
    for i, (x, y) in enumerate(((108, 474), (322, 478), (62, 438), (866, 292))):
        m.marker("npc", x, y, who=f"net_{i}")
    m.marker("npc", 470, 120, who="goat_cliff")
    m.spawn("west", 22, 320, "right")
    m.exit(0, 296, 8, 344, "lowtown", "east")
    m.solid(0, 0, 4, 296); m.solid(0, 344, 4, H); m.solid(0, 0, 520, 4)
    m.save()


if __name__ == "__main__":
    build()
