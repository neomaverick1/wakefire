"""The olive terraces west of town: hillside steps held up by dry-stone walls, olive trees in
rows, stairs that climb through the walls, lamp flames that have left their lamps and come up
to where the oil is made, and at the top the old shrine of the First Watch: an altar whose offering only shows itself in the dream, and behind it
the door in the rock that goes down to the watch's crypt."""
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from px import Canvas
import town
import gates
import necro
import kit
import hkit
import dprops
import sky_props
import grove
import wild
import marks as mk
from mapkit import MapBuilder, RES
from PIL import Image

TW, TH = 52, 40
W, H = TW * 16, TH * 16
WALLS = [(520, 60, 104), (400, 100, 140), (280, 680, 720), (160, 360, 400)]   # (y, stair x0, stair x1)
# the walls follow the hill: where each steps back from its line or out of it (from x, how far down the slope), straight where a stair goes through it
STEPS = {160: ((0, 12), (104, 0), (236, -12), (334, 0), (560, 12), (704, 0)),
         280: ((0, -12), (140, 0), (292, 12), (436, 0), (560, -12), (648, 0)),
         400: ((0, 0), (206, 12), (336, 0), (462, -12), (592, 0), (748, 12)),
         520: ((0, 0), (172, -12), (306, 0), (446, 12), (596, 0), (702, -12))}
HILL = 700                               # where the gate to the Hill of Sleepers stands in the top cliff
CRYPT = 420                              # and the door of the crypt, behind the shrine's altar
SEAGATE = 656                            # the Sea Gate, in the lowest terrace's wall: the way down to the harbour
# the olives, in their rows (one tree, the same in every row), round the first of them, which was here before there were rows
FIRST = (388, 372)
TREES = [(x, y) for (y, xs) in ((120, (60, 180, 520, 640, 760)), (250, (40, 200, 330, 460, 600)), (370, (240, 520, 760)),
                                (490, (200, 340, 470, 610, 740)), (620, (160, 300, 440, 580, 720))) for x in xs]
CHEST = '/srv/Wakefire/Assets/Wakefire/Resources/Objects/chest.png'
FLOOR = (650, 344)                       # the middle of the threshing floor on the third terrace


def runs(y):
    """The wall at y, piece by piece: (from x, to x, its own y), a stair's gap left out."""
    s0, s1 = next((a, b) for (q, a, b) in WALLS if q == y); st = STEPS[y]; out = []
    for k, (x, d) in enumerate(st):
        x1 = st[k + 1][0] if k + 1 < len(st) else W
        for (a, b) in ((x, min(x1, s0)), (max(x, s1), x1)):
            if b > a: out.append((a, b, y + d))
    return out


def build():
    m = MapBuilder("terraces", TW, TH, (30, 60, 40, 255), music="hills")
    T = m.lay(seed=31)
    # nobody has cut it since the pickers lay down in it: long at the foot of the walls, thick everywhere
    wild.meadow(T, T.all(), 1, thick=0.34)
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
        foot = T.none()
        for (a, b, q) in runs(y):
            T.contact(a, q, b, q + 20, reach=6, strength=1.4); foot |= T.rect(a, q + 20, b - a, 9) | T.rect(a, q - 9, b - a, 8)
        wild.tufts(T, foot & ~paths, 0.6, 40 + y, cw=11, ch=8)
    for i, (x, y) in enumerate(TREES):
        wild.shade_under(T, x + 2, y, 26, 11, 1.0)
    wild.shade_under(T, FIRST[0] + 6, FIRST[1] - 4, 78, 24, 1.0)
    m.bake()
    # the walls and the stairs through them, set into the ground
    for (y, s0, s1) in WALLS:
        rs = runs(y)
        for (a, b, q) in sorted(rs, key=lambda r: r[2]):
            m.set_into_ground(wild.fieldwall((b - a) / 16.0, h=1.15, seed=y + a), a, q + 20, seed=y + a)
            m.solid(a, q, b, q + 18)
        for (p0, p1) in zip(rs, rs[1:]):                      # (a pier of big stones at every step, as deep as the step is)
            if p0[1] == p1[0] and p0[2] != p1[2]:
                lo, hi = max(p0[2], p1[2]), min(p0[2], p1[2])
                m.set_into_ground(mk.fieldpier((lo - hi) / 16.0, seed=y + p1[0]), p1[0], lo + 20, seed=y + p1[0])
                m.solid(p1[0] - 6, hi, p1[0] + 6, lo + 18)
        m.set_into_ground(town.steps((s1 - s0) / 16.0, n=5, rise=1.0, run=1.1), s0, y + 20)
    # olive trees in their rows
    # (one tree, the same in every row)
    for (x, y) in TREES:
        kit.olive(m, x, y, 0)
    # the first of them, and what hangs in it
    kit.say(m, "olive_first", mk.first_olive(), FIRST[0], FIRST[1], (-29, -12, 29, 0),
            "The first olive. It was here before the rows were, and before the walls, and the walls go round it.^There is a hollow in it as big as a man. The bark inside has been polished by four hundred years of backs."
            "| Somebody has cut a line of small marks by the opening, one for every watch he slept through. There are a lot of watches.")
    # (and in the dream it has lamps in it, every one the watch ever lost)
    c = m.sprite_cache["olive_first"]; pic = np.asarray(Image.open(f"{RES}/Objects/olive_first.png").convert("RGBA")).astype(int)
    green = (pic[..., 3] > 60) & (pic[..., 1] > pic[..., 0] + 14)
    m.prop("olive_lamps", mk.olive_lights(green), FIRST[0], FIRST[1] + 1, layer=2, size=(c["w"], c["h"]), anchor=(c["px"], c["py"] + 1), pad=0, frames=4)
    m.objects[-1]["frames"] = [f"olive_lamps_{f}" for f in range(4) for _ in range(3)]
    for (dx, up, k) in ((-50, 64, 0.5), (0, 84, 0.6), (50, 62, 0.5)): m.light(FIRST[0] + dx, FIRST[1] - up, 4.4, (1.0, 0.74, 0.36), k, h=up / 16.0, layer=2)
    kit.say(m, "tr_swing", lambda f: mk.swing(f), FIRST[0] + 52, FIRST[1] - 2, None,
            "A swing. It is going by itself.^It is the wind. There is no wind.| You decide that it is the wind.", frames=8)
    m.objects[-1]["frames"] = [f"tr_swing_{f}" for f in range(8) for _ in range(3)]          # (a third as fast as a flame)
    for (x0, y0) in ((120, 330), (528, 210), (540, 470), (776, 596)):                # myrtle, in blocks of four
        for dx in (0, 16):
            for dy in (0, 12):
                kit.bush(m, x0 + dx, y0 + dy, 1)
    # ---------------------------------------------------------------- a harvest, stopped in the middle
    say = kit.say
    for i, (x, y) in enumerate(((346, 496), (206, 256), (526, 376))):
        say(m, "harvest_ladder", grove.ladder(), x, y, (-5, -3, 5, 0),
            "A ladder, left standing in the tree.^Whoever was up it came down the quick way, asleep.| The tree is holding the ladder for him.")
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
    # where the oil is made: the mill, the press and the jars, along the lowest terrace from the store
    say(m, "oil_mill", grove.oil_mill(), 232, 620, (-16, -28, 16, -2),
        "The mill: a stone on edge that runs round a stone trough on a beam.^The far end of the beam is where the donkey goes. The temple sold the donkey.| "
        "It uses novices now. They eat less.")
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
    hkit.name_post(m, HILL - 20, 66, "tr_hill", "{g}THE HILL OF SLEEPERS.{/}^{t}DO NOT WAKE THE DEAD.{/}| Somebody has. It was not you. It is a comfort, of a kind.")
    # ---------------------------------------------------------------- where the hillside stops
    # north: the hill goes on up as bare rock. West and east: cypress windbreaks, terrace by terrace.
    # South: the lowest terrace's own wall.
    m.set_into_ground(wild.crag(W / 16.0, 1.6, 41), 0, 28, seed=41)
    m.solid(0, 0, CRYPT - 12, 30); m.solid(CRYPT + 12, 0, HILL - 14, 30); m.solid(HILL + 14, 0, W, 30)
    m.solid(HILL - 14, 0, HILL + 14, 12); m.solid(CRYPT - 12, 0, CRYPT + 12, 12)
    # the gate of the Hill of Sleepers, in the rock: shut until someone comes with the temple's key
    m.model("hill_gate", necro.hill_gate(False), HILL, 30, box=(-14, -6, 14, 0), kind="gate", data={"id": "hill_gate"}, shadow=False)
    c = m.sprite_cache["hill_gate"]
    for k, a in enumerate((24, 46, 66)):            # (the same gate on its way open: the game shows them one after another)
        gates.same_frame(m, f"hill_gate_o{k + 1}", necro.hill_gate(False, a), c)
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
    hkit.name_post(m, 94, 575, "tr_store_name", "{g}OIL STORE.{/}^{t}THE GRILLE STAYS UP WHILE THE BOWL IS LIT. KEEP THE BOWL LIT.{/}| Under it, in chalk: {t}IT WENT OUT. THE BOWL IS INSIDE. WHO BUILT THIS.{/}")
    # the jackals, who hunt in pairs
    for i, (x, y) in enumerate(((300, 340), (520, 350), (180, 220), (620, 230), (500, 100), (240, 470), (420, 600))):
        m.enemy("jackal", x, y, f"tr_j{i}")
    # the flames: two that never go far from the store, and three among the trees
    for i, (x, y) in enumerate(((170, 580), (270, 566))):
        m.enemy("wick", x, y, f"tr_w{i}")
    for i, (x, y) in enumerate(((470, 350), (228, 220), (572, 230))):
        m.enemy("wick", x, y, f"tr_w{i + 2}", once=True)
    m.marker("npc", 592, 322, who="goat_terrace")
    # the rain-dancer, asleep on one leg in the middle of the floor, and the dance drum at the edge of it
    m.marker("npc", FLOOR[0], FLOOR[1] + 4, who="rain_dancer")
    m.model("rain_drum", sky_props.drum(), FLOOR[0] + 40, FLOOR[1] - 8, box=(-7, -5, 7, 0), kind="look", data={"id": "rain_drum"})
    m.spawn("east", W - 22, 320, "left")
    m.spawn("hill", HILL, 52, "down")
    m.spawn("crypt", CRYPT, 46, "down")
    m.exit(CRYPT - 10, 14, CRYPT + 10, 26, "crypt", "south")
    m.markers.append({"kind": "doorway", "x": int(CRYPT - 11), "y": int(7), "w": 22, "h": 20, "who": "up", "id": "stair"})
    m.exit(HILL - 12, 14, HILL + 12, 27, "necro_road", "south", need="hill_gate")
    m.markers.append({"kind": "doorway", "x": HILL - 13, "y": 2, "w": 26, "h": 26, "who": "up"})
    m.exit(W - 8, 296, W, 344, "lowtown", "west")
    m.solid(W - 4, 0, W, 296); m.solid(W - 4, 344, W, H); m.solid(0, 0, 4, H); m.solid(0, 0, W, 4); m.solid(0, H - 4, W, H)
    m.save()


if __name__ == "__main__":
    build()
