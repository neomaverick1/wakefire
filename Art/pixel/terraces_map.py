"""The olive terraces west of town: hillside steps held up by dry-stone walls, olive trees in
rows, stairs that climb through the walls, lamp flames that have left their lamps and come up
to where the oil is made, and at the top the old shrine of the First Watch: an altar whose offering only shows itself in the dream, and behind it
the door in the rock that goes down to the watch's crypt."""
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from px import Canvas
import town
import necro
import kit
import hkit
import dprops
import sky_props
import grove
import wild
from mapkit import MapBuilder

TW, TH = 52, 40
W, H = TW * 16, TH * 16
WALLS = [(520, 60, 104), (400, 100, 140), (280, 680, 720), (160, 360, 400)]   # (y, stair x0, stair x1)
HILL = 700                               # where the gate to the Hill of Sleepers stands in the top cliff
CRYPT = 420                              # and the door of the crypt, behind the shrine's altar
SEAGATE = 656                            # the Sea Gate, in the lowest terrace's wall: the way down to the harbour
# the olives, in their rows (one tree, the same in every row)
TREES = [(x, y) for (y, xs) in ((120, (60, 180, 520, 640, 760)), (250, (40, 200, 330, 460, 600)), (370, (240, 380, 520, 760)),
                                (490, (200, 340, 470, 610, 740)), (620, (160, 300, 440, 580, 720))) for x in xs]
CHEST = '/srv/Wakefire/Assets/Wakefire/Resources/Objects/chest.png'
FLOOR = (650, 344)                       # the middle of the threshing floor on the third terrace


def build():
    m = MapBuilder("terraces", TW, TH, (30, 60, 40, 255), music="hills")
    T = m.lay(seed=31)
    # nobody has cut it since the pickers lay down in it: long at the foot of the walls, yellow where the sun used to get it
    wild.meadow(T, T.all(), 1, thick=0.55)
    # a path along each terrace, and up to each stair
    paths = T.none()
    for (y0, y1) in ((540, 600), (420, 500), (300, 380), (180, 260), (40, 140)):
        mid = y0 + (y1 - y0) // 2
        # each terrace's path stops short of the hedges at either end; only the one to town runs out
        paths |= T.stroke([(34, mid + 4), (200, mid - 3), (420, mid + 5), (640, mid - 2), (W if y0 == 300 else W - 34, mid + 3)], 15)
    for (y, s0, s1) in WALLS:
        cx = (s0 + s1) / 2
        paths |= T.stroke([(cx, y - 44), (cx, y + 64)], 22)
    paths |= T.stroke([(HILL, 96), (HILL, 30)], 20)           # up to the gate of the Hill of Sleepers
    paths |= T.stroke([(SEAGATE, 572), (SEAGATE, H - 8)], 22)  # and down to the Sea Gate
    wild.track(T, paths, 3, eat=5.0)
    # the shrine's paving: old, pale, and kept
    hkit.streets(T, [(T.rect(336, 60, 168, 44) | T.rect(CRYPT - 13, 26, 26, 44), 7, 10, 17)], base=4.0, ramp='pale', kerb=('flag', 2.8))
    # flowers, where somebody planted them: at the foot of every stair, and round the shrine
    # the threshing floor, which is also where the temple has its rain danced in
    hkit.streets(T, [(T.disc(FLOOR[0], FLOOR[1], 36), 9, 8, 14)], base=3.8, ramp='pale', kerb=('flag', 2.8))
    for (x, y, k) in ((48, 512, 'w'), (112, 512, 'w'), (88, 392, 'y'), (150, 392, 'y'), (668, 272, 'r'), (730, 272, 'r'), (348, 152, 'w'), (410, 152, 'w'),
                      (320, 112, 'r'), (510, 112, 'r'), (660, 60, 'w'), (736, 60, 'w'), (780, 300, 'y'), (780, 352, 'y'), (220, 600, 'r'), (520, 610, 'y'), (640, 480, 'w')):
        hkit.flowers(T, x, y, k)
    for (y, s0, s1) in WALLS:
        T.contact(0, y, s0, y + 20, reach=6, strength=1.4); T.contact(s1, y, W, y + 20, reach=6, strength=1.4)
        foot = T.rect(0, y + 20, s0, 9) | T.rect(s1, y + 20, W - s1, 9) | T.rect(0, y - 9, s0, 8) | T.rect(s1, y - 9, W - s1, 8)
        wild.tufts(T, foot & ~paths, 0.6, 40 + y, cw=11, ch=8)
    for i, (x, y) in enumerate(TREES):
        wild.shade_under(T, x + 2, y, 26, 11, 1.0); wild.leaves(T, x + 4, y + 3, 32, 15, i, 'moss', 0.08, 4.0); wild.leaves(T, x, y + 2, 22, 10, i + 50, 'dry', 0.05, 2.8)
    m.bake()
    # the walls and the stairs through them, set into the ground
    for (y, s0, s1) in WALLS:
        m.set_into_ground(wild.fieldwall(s0 / 16.0, h=1.15, seed=y), 0, y + 20, seed=y)
        m.set_into_ground(wild.fieldwall((W - s1) / 16.0, h=1.15, seed=y + 1), s1, y + 20, seed=y + 1)
        m.set_into_ground(town.steps((s1 - s0) / 16.0, n=5, rise=1.0, run=1.1), s0, y + 20)
        m.solid(0, y, s0, y + 18); m.solid(s1, y, W, y + 18)
    # the harvest cloths, spread under two of the trees and left there (in the ground: they are walked on)
    m.set_into_ground(grove.cloth(2.4, 1.5, 1), 470, 508, seed=1)
    m.set_into_ground(grove.cloth(2.2, 1.4, 2), 330, 268, seed=2)
    # olive trees in their rows
    # (one tree, the same in every row)
    for (x, y) in TREES:
        kit.olive(m, x, y, 0)
    for (x0, y0) in ((120, 330), (560, 210), (700, 470), (300, 600)):                # myrtle, in blocks of four
        for dx in (0, 16):
            for dy in (0, 12):
                kit.bush(m, x0 + dx, y0 + dy, 1)
    # ---------------------------------------------------------------- a harvest, stopped in the middle
    say = kit.say
    for i, (x, y) in enumerate(((346, 496), (206, 256), (526, 376))):
        say(m, "harvest_ladder", grove.ladder(), x, y, (-5, -3, 5, 0),
            "A ladder, left standing in the tree.^Whoever was up it came down the quick way, asleep.| There is a dent in the grass the shape of a picker.")
    say(m, "baskets_0", grove.baskets(0), 430, 502, (-10, -7, 10, 0),
        "Olives, picked forty nights ago, and a basket that went over.^The board says the temple counts them. You count them. There are a great many. You stop.")
    say(m, "baskets_1", grove.baskets(1), 372, 262, (-10, -7, 8, 0),
        "Two baskets of olives, heaped.^Forty nights in a basket has done them no harm. An olive is not in a hurry.")
    say(m, "baskets_0", grove.baskets(0), 296, 378, (-10, -7, 10, 0),
        "A basket on its side. The olives went on down the hill by themselves.^They got further than the pickers.")
    say(m, "beating_poles", grove.poles(), 566, 488, (-9, -5, 9, 0),
        "The long poles the fruit is beaten down with, stood together and tied.^The trees have had forty nights off. They look better for it.")
    say(m, "press_cart", town.cart(1, True), 668, 502, (-16, -14, 30, 0),
        "A handcart for the press, loaded.^It has two wheels and no opinion about anything. It is the most restful thing on the hill.")
    say(m, "scarecrow", wild.scarecrow(), 118, 244, (-5, -5, 5, 0),
        "A scarecrow, in somebody's second-best tunic.^The crows are asleep along both of its arms.| It has stopped taking it personally.")
    say(m, "field_lunch", wild.lunch(), 176, 386, (-9, -8, 9, 0),
        "Somebody's lunch, on a flat stone: bread, an onion, a jar, and a note: {t}MINE.{/}^It has sat here for forty nights and nobody has touched it.| Whatever else is wrong with this city, it can read.")
    say(m, "named_boulder", wild.boulder(7, 1.9), 270, 136, (-19, -19, 21, -1),
        "A boulder the size of a cow, in the middle of the terrace.^Eleven generations of farmers have ploughed round it.| The twelfth gave it a name. The name is scratched on the back. It is not a nice name.")
    # where the hillside has been let go: what grows along a wall, and what has rolled down against it
    wild.scatter(m, [('fern', 22, 142, 1), ('fern', 236, 147, 2, 1.3), ('bramble', 590, 146, 1), ('fern', 612, 150, 3), ('boulder', 806, 142, 1), ('fern', 146, 200, 4, 1.2), ('bramble', 500, 206, 2),
                     ('fern', 526, 210, 5), ('boulder', 66, 266, 2, 0.8), ('fern', 86, 270, 2, 1.3), ('fern', 736, 266, 1), ('bramble', 30, 324, 3), ('fern', 316, 316, 3), ('fern', 456, 386, 4, 1.2),
                     ('boulder', 590, 390, 3, 0.9), ('bramble', 800, 396, 1), ('fern', 262, 442, 5), ('fern', 146, 508, 1), ('boulder', 26, 440, 2), ('fern', 520, 506, 2, 1.3), ('bramble', 790, 508, 2),
                     ('fern', 250, 562, 3), ('fern', 404, 560, 4, 1.2), ('bramble', 560, 560, 3, 0.9), ('fern', 794, 612, 5)])
    # where the oil is made: the mill, the press and the jars, along the lowest terrace from the store
    say(m, "oil_mill", grove.oil_mill(), 232, 620, (-16, -28, 16, -2),
        "The mill: a stone on edge that runs round a stone trough on a beam.^The far end of the beam is where the donkey goes. The temple sold the donkey.| "
        "There is a ring of sandal prints round it instead, worn a hand deep.")
    say(m, "oil_press", grove.press(), 372, 618, (-25, -14, 27, -2),
        "The press: mats of crushed olive under a beam, and a boulder slung from the end of it to do the pressing while everybody does something else.^"
        "It has been pressing for forty nights. The oil stopped coming on the second.| Nobody has told the boulder.")
    say(m, "oil_jars", grove.oil_jars(4, 0), 506, 614, (-22, -9, 22, 0),
        "Oil jars as tall as a boy, roped together at the neck.^The rope is so that if one goes over, they all do. It is not a good system. It is the temple's.")
    # the old shrine keeps two incense stands, cold
    for x in (392, 486):
        say(m, "incense_stand", grove.incense(), x, 72, (-4, -6, 4, 0),
            "An incense stand, cold.^The First Watch burned cedar here every night for four hundred years, and then one night nobody did.| The ash is still in the bowl. It has kept its shape.")
    # what the boards say
    hkit.name_post(m, 790, 290, "tr_name", "{g}THE OLIVE TERRACES.{/}^{t}PICK NOTHING. THE TEMPLE COUNTS THEM.{/}| Under it, in chalk: {t}THE TEMPLE IS ASLEEP.{/}")
    hkit.name_post(m, HILL - 44, 104, "tr_hill", "{g}THE HILL OF SLEEPERS.{/}^{t}DO NOT WAKE THE DEAD.{/}| Somebody has. It was not you. It is a comfort, of a kind.")
    for (x, y, k) in ((60, 150, 0), (780, 250, 1), (90, 450, 2), (612, 556, 3), (520, 52, 4)):
        kit.rock(m, x, y, k)
    # ---------------------------------------------------------------- where the hillside stops
    # north: the hill goes on up as bare rock. West and east: cypress windbreaks, terrace by terrace.
    # South: the lowest terrace's own wall.
    m.set_into_ground(wild.crag(W / 16.0, 1.6, 41, foot=False), 0, 28, seed=41)
    m.solid(0, 0, CRYPT - 12, 30); m.solid(CRYPT + 12, 0, HILL - 14, 30); m.solid(HILL + 14, 0, W, 30)
    m.solid(HILL - 14, 0, HILL + 14, 12); m.solid(CRYPT - 12, 0, CRYPT + 12, 12)
    # the gate of the Hill of Sleepers, in the rock: shut until someone comes with the temple's key
    m.model("hill_gate", necro.hill_gate(False), HILL, 30, box=(-14, -6, 14, 0), kind="gate", data={"id": "hill_gate"}, shadow=False)
    m.model("hill_gate_open", necro.hill_gate(True), -100, -100, box=None, lights=False, shadow=False)
    kit.spirit_lamp(m, HILL - 30, 44, light=3.0); kit.spirit_lamp(m, HILL + 30, 44, light=3.0)
    # the way down to the Crypt of the First Watch, in the rock behind the altar
    m.model("crypt_door", dprops.crypt_door(), CRYPT, 30, box=None, shadow=False)
    m.light(CRYPT, 8, 2.2, (1.0, 0.70, 0.36), 0.5, h=1.4)
    for i, (ya, yb) in enumerate(((46, 156), (196, 276), (316, 396), (436, 516), (556, 626))):
        kit.cypress_row(m, 8, ya, yb, seed=i)
        if ya == 316: kit.cypress_row(m, W - 8, 362, yb, seed=i + 2)
        else: kit.cypress_row(m, W - 8, ya, yb, seed=i + 2)
    # the lowest terrace's own wall: the town's, lime-washed. In it, the Sea Gate: the way down to the harbour,
    # which the harbour master bars at night from his side. It has been night for forty nights.
    hkit.wall_ew(m, 0, SEAGATE - 20, H - 2, 9, 1); hkit.wall_ew(m, SEAGATE + 20, W, H - 2, 10, 1)
    m.solid(0, H - 13, SEAGATE - 16, H); m.solid(SEAGATE + 16, H - 13, W, H)
    for x in (SEAGATE - 20, SEAGATE + 20):
        hkit.gate_pier(m, x, H - 2, 7, 1, lamp=True)
    m.model("sea_gate_bars", town.bars(32 / 16.0, 1.3), SEAGATE, H - 5, box=(-16, -6, 16, 0), kind="bars", shadow=False,
            data={"id": "sea_gate_t", "text": "on:sea_gate",
                  "who": "door|The Sea Gate, shut. On the other side of it there is a bar as thick as a ship's timber, and on the other side of that, the harbour.^"
                         "The harbour master bars it at night. Nobody has told him how long the night has been."})
    hkit.name_post(m, SEAGATE - 34, H - 16, "tr_seagate", "{g}THE SEA GATE.{/}^{t}SHUT AT NIGHT. BY ORDER, THE HARBOUR MASTER.{/}| Under it, in chalk: {t}WHICH NIGHT.{/}")
    m.spawn("sea_gate", SEAGATE, H - 30, "up")
    m.exit(SEAGATE - 12, H - 9, SEAGATE + 12, H - 3, "harbour", "north", need="on_sea_gate")
    # the shrine at the top: an altar, and in the dream, what was offered on it
    m.model("altar", town.altar(), 420, 70, box=(-9, -12, 9, 0), kind="look", data={"id": "shrine_altar"})
    kit.lamassu(m, 352, 76, west=False)
    kit.chest(m, 452, 76, "shrine_lamp", "lamp", layer=2)
    # the oil store, in the far corner of the lowest terrace: a walled pen with a grille across its way in.
    # The grille answers to the fire bowl, and the fire bowl is on the wrong side of the grille: nobody with
    # hands can light it. Something that goes through bars can. In it, a vessel of flame.
    # (the bowl stands straight in from the grille: a flame that comes up against the wall slides along it to the
    # way in. The vessel is at the far end of the store, with room to stand in front of it.)
    hkit.plot(m, 4, 586, 128, 628, gates=[("n", 46, 68)], sides="ne", seed=5)
    m.model("bars_22", town.bars(22 / 16.0, 1.3), 57, 593, box=(-11, -6, 11, 0), kind="bars",
            data={"id": "tr_store", "text": "lit:tr_bowl",
                  "say": "The grille goes up.^It was waiting for the bowl. The bowl was waiting for a flame with nobody attached to it."})
    kit.brazier(m, 58, 622, False, "tr_bowl")
    kit.brazier_frames(m)
    kit.chest(m, 102, 608, "terrace_vessel", "vessel")
    hkit.name_post(m, 138, 600, "tr_store_name", "{g}OIL STORE.{/}^{t}THE GRILLE STAYS UP WHILE THE BOWL IS LIT. KEEP THE BOWL LIT.{/}| Under it, in chalk: {t}IT WENT OUT. THE BOWL IS INSIDE. WHO BUILT THIS.{/}")
    # the jackals, who hunt in pairs
    for i, (x, y) in enumerate(((300, 340), (520, 350), (180, 220), (620, 230), (500, 100), (240, 470), (420, 600))):
        m.enemy("jackal", x, y, f"tr_j{i}")
    # the flames: two that never go far from the store, and three among the trees
    for i, (x, y) in enumerate(((170, 580), (270, 566))):
        m.enemy("wick", x, y, f"tr_w{i}")
    for i, (x, y) in enumerate(((470, 350), (180, 220), (620, 230))):
        m.enemy("wick", x, y, f"tr_w{i + 2}", once=True)
    m.marker("npc", 592, 322, who="goat_terrace")
    # the rain-dancer, asleep on one leg in the middle of the floor, and the dance drum at the edge of it
    m.marker("npc", FLOOR[0], FLOOR[1] + 4, who="rain_dancer")
    m.model("rain_drum", sky_props.drum(), FLOOR[0] + 40, FLOOR[1] - 8, box=(-7, -5, 7, 0), kind="look", data={"id": "rain_drum"})
    m.spawn("east", W - 22, 320, "left")
    m.spawn("hill", HILL, 52, "down")
    m.spawn("crypt", CRYPT, 46, "down")
    m.exit(CRYPT - 10, 14, CRYPT + 10, 26, "crypt", "south")
    m.exit(HILL - 12, 14, HILL + 12, 27, "necro_road", "south", need="hill_gate")
    m.exit(W - 8, 296, W, 344, "lowtown", "west")
    m.solid(W - 4, 0, W, 296); m.solid(W - 4, 344, W, H); m.solid(0, 0, 4, H); m.solid(0, 0, W, 4); m.solid(0, H - 4, W, H)
    m.save()


if __name__ == "__main__":
    build()
