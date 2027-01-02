"""The tomb of Kurashtar, on the way to Kurashtar: three floors of halls dug into the Hill of
Sleepers. Not a block of rooms: an antechamber, a passage with the servants across it, wings
of different lengths, a walk the lamp bearers keep, a hall two halls long with a cut through
it, a court built to hold a morning that never came in; and over those the king's road, with
his birds on one side of it and his steward on the other.
  python3 tomb_maps.py [tomb_1 tomb_2 tomb_hi]"""
import sys
import marks as mk
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
import puzzle
import town
import necro
import kit
import dprops
import bprops
import tprops
import necro_maps as NM
import hin
import dlook as L
from forge import Model, M, m_mottle
from dkit import Floor, NW

SPIRIT = (0.45, 1.0, 0.85)


def gong_wall(F, rm, x, uid):
    """A gong on a room's north wall, x pixels from its west side."""
    X, Y = rm.p(x, NW)
    F.m.model("gong_wall", dprops.gong_wall, X, Y + 1, box=(-8, -5, 8, 0), frames=3, names=["gong_wall", "gong_wall_a", "gong_wall_b"], still=True,
              kind="gong", data={"id": uid}, lights=False)


def gong_stand(F, rm, x, y, uid):
    """A gong in a frame of its own, standing on the floor."""
    X, Y = rm.p(x, y)
    F.m.model("gong_stand", dprops.gong_stand, X, Y, box=(-11, -4, 11, 0), frames=3, names=["gong_stand", "gong_stand_a", "gong_stand_b"], still=True,
              kind="gong", data={"id": uid}, lights=False)


def cage(F, rm, x, y, uid, when, w=4.5, say=None):
    """An alcove against the north wall with a grille across its mouth."""
    half = int(w * 8)
    F.partition_ns(rm, x - half - 8, 48, y - 4)
    F.partition_ns(rm, x + half, 48, y - 4)
    F.bars(rm, x, y, uid, when, w=w, say=say)


def coffin(F, rm, x, y, open_=False):
    X, Y = rm.p(x, y)
    if open_:
        F.m.model("sarcophagus_open", necro.sarcophagus(2, True), X, Y, box=(-16, -14, 16, 0), kind="look", data={"id": "say", "text": NM.COFFIN_OPEN})
    else:
        F.m.model("sarcophagus", necro.sarcophagus(1), X, Y, box=(-16, -13, 16, 0), kind="look", data={"id": "say", "text": NM.COFFIN})


def heap(F, rm, x, y, k, text="A king's treasure, heaped where the bearers set it down.^You are the night watch. You are the one man in Ashkel who can't."):
    X, Y = rm.p(x, y)
    F.m.model(f"treasure_{k % 4}", necro.treasure(k % 4), X, Y, box=(-12, -8, 12, 0), kind="look", data={"id": "say", "text": text})


def tablets(n=5, seed=0):
    """Clay tablets, stacked: requests, receipts, and requests about the receipts."""
    m = Model()
    rng = np.random.default_rng(seed + 2)
    clay = [M('clay', 4.2, m_mottle(4, 0.5)), M('clay', 3.6, m_mottle(4, 0.5)), M('sandstone', 4.3, m_mottle(4, 0.4))]
    z = 0.0
    for k in range(n):
        m.part()
        m.push(at=(rng.uniform(-0.04, 0.04), rng.uniform(-0.03, 0.03), z), rot=rng.uniform(-9, 9))
        m.box(-0.2, 0.0, 0, 0.2, 0.3, 0.07, clay[k % 3], top=clay[(k + 1) % 3])
        m.pop()
        z += 0.07
    return m


def tablet_shelf(seed=0, w=1.9):
    """Shelves of them against a wall: the origin is the middle of the foot of the shelves."""
    m = Model()
    rng = np.random.default_rng(seed + 9)
    wood = M('cedar', 3.4)
    clay = [M('clay', 4.2, m_mottle(4, 0.5)), M('clay', 3.5, m_mottle(4, 0.5)), M('sandstone', 4.2, m_mottle(4, 0.4))]
    m.part()
    for sx in (-w / 2, w / 2 - 0.06):
        m.box(sx, 0.0, 0, sx + 0.06, 0.3, 1.7, wood)
    for z in (0.08, 0.6, 1.12, 1.64):
        m.box(-w / 2, 0.0, z, w / 2, 0.3, z + 0.05, wood)
    for row, z in enumerate((0.13, 0.65, 1.17)):
        x = -w / 2 + 0.12
        m.part()
        while x < w / 2 - 0.16:
            t = rng.uniform(0.07, 0.11); h = rng.uniform(0.3, 0.42)
            if rng.uniform() > 0.14:
                m.box(x, 0.04, z, x + t, 0.26, z + h, clay[int(rng.integers(0, 3))])
            x += t + 0.02
    return m


def parked(F):
    """Pictures the game asks for by name while it runs (a bearer's lamp, the Sun Roller's sun), parked off the map's edge."""
    m = F.m
    m.model("hand_lamp", lambda fi: tprops.hand_lamp(fi), -100, -100, box=None, frames=3, lights=False, shadow=False)
    m.model("hand_lamp_out", tprops.hand_lamp(0, False), -100, -100, box=None, lights=False, shadow=False)
    m.model("gold_ball", lambda fi: tprops.gold_ball(fi), -100, -100, box=None, frames=4, lights=False, shadow=False)
    for v, key in (('front', 'f'), ('back', 'b'), ('side', 's'), ('flat', 'flat')):
        m.model(f"warden_door_{key}", tprops.warden_door(v), -100, -100, box=None, lights=False, shadow=False)
    kit.brazier_frames(m)


# ---------------------------------------------------------------------------------------------- 1F
def tomb_1():
    """1F, the Outer Halls: the antechamber the thieves got as far as, the servants in their one
    doorway, the offering store, the pillared hall and its stair (on a terrace), the treasury behind
    a lock with no waking key, the lamp walk, and the well; and under the well, where the plan shows
    nothing, the cistern: the way in is the well, and the way out is a ladder."""
    F = Floor("tomb_1", 4, 3, 'tomb', dungeon='tomb', label='1F', order=1, music='tomb', seed=301)
    door = F.room("door", 1, 2, name="The Antechamber")
    serv = F.room("servants", 1, 1, name="The Hall of Servants")
    store = F.room("store", 0, 1, name="The Offering Store")
    hall = F.room("hall", 1, 0, name="The Pillared Hall")
    tre = F.room("treasury", 0, 0, name="The Treasury")
    walk = F.room("lampwalk", 2, 0, name="The Lamp Walk")
    well = F.room("well", 3, 0, name="The Well")
    cist = F.room("cistern", 3, 1, name="The Cistern")
    cist.secret = True
    sky = F.room("sky", 2, 1, name="The King's Sky")
    F.link(1, 2, 's', 'out', to="necropolis", spawn="door", name="south")
    F.link(1, 2, 'n')
    F.link(1, 1, 'w')
    F.link(1, 1, 'n')
    F.link(1, 0, 'w')
    F.link(1, 0, 'e')
    F.link(2, 0, 'e')
    F.link(2, 1, 'n')
    F.link(1, 0, 'n', 'stairs', to="tomb_2", spawn="south", name="top", door='lock', id="t1_door")
    # an eight-sided antechamber; a passage with a stub; an L; a pillared hall with its corners built up; a room
    # with two of them; a walk with a bay either side; a hall cut in two by its well
    F.corners(door, 32)
    serv.passage = True
    F.passage(serv, 'ns', 112, stubs='w')
    F.shape(store, [(16, 48, 400, 132), (232, 132, 400, 208)])
    F.corners(hall, 32)
    F.corners(tre, 32, which='ne se')
    walk.passage = True
    F.shape(walk, [(16, 88, 400, 168), (96, 48, 176, 88), (168, 168, 248, 208)])
    F.corners(well, 32); F.corners(sky, 32)
    F.shape(cist, [(112, 48, 304, 184)])
    T = F.lay()
    # the pillared hall: the stair to the inner halls stands on a terrace a tile above the floor
    F.platform(hall, 16, 48, 400, 88, h=16, steps=[(168, 248)], run=16)
    F.carpet(door, 196, 60, 24, 148, seed=1)
    F.carpet(serv, 196, 48, 24, 160, seed=2)
    F.carpet(hall, 196, 120, 24, 88, seed=3)
    # what has happened to the floors since: the thieves' camp, the sand that came in after them, the way the dead have worn
    L.mat(F, door, 72, 158, 104, 36, 'dust', 'straw', seed=4, weave='stripe')
    L.way(F, serv, [(16, 128), (208, 128), (208, 208)], 26)
    L.mat(F, store, 66, 92, 62, 28, 'carpet', 'gold', seed=2, weave='zigzag')
    L.medal(F, store, 318, 104, 25, 'eye', seed=3)
    L.way(F, hall, [(16, 128), (208, 132), (400, 128)], 24, seed=6)
    L.way(F, tre, [(400, 128), (190, 130), (190, 62)], 22, seed=7)
    L.drift(F, tre, 300, 100, 22, 7, 3, 'gold', 2.2); L.drift(F, tre, 224, 196, 24, 7, 4, 'gold', 2.2); L.drift(F, tre, 340, 190, 20, 6, 5, 'gold', 2.2)
    L.way(F, walk, [(16, 128), (400, 128)], 30, seed=4, lift=0.8)
    F.bake()
    m = F.m
    parked(F)

    # ---------------------------------------------------------------- the antechamber
    F.torch(door, 44, 84); F.torch(door, 372, 84)
    F.plaque(door, 110, "{g}'THE HOUSE OF KURASHTAR. HE IS IN. HE IS ALWAYS IN.'{/}^Under it, in charcoal, in a thief's hand: {g}'so are we, now.'{/}")
    F.plaque(door, 306, "{g}'LEAVE NOTHING. TAKE NOTHING. DISTURB NOTHING.'{/}^Under it, the same charcoal: {g}'1 goat (gold). 40 cups. rings, lots.'{/}| {g}'Kuri owes me a cup.'{/}")
    X, Y = door.p(124, 150)
    m.model("loot", necro.treasure(1), X, Y, box=(-12, -8, 12, 0), kind="look",
            data={"id": "say", "text": "Grave goods, sorted and ready to go.^They got this far forty nights ago. They have not got any further."})
    m.marker("npc", *door.p(96, 176), who="robber_a")
    m.marker("npc", *door.p(156, 186), who="robber_b")
    # what Zimu is dreaming about: there is always another one
    F.dreamthing(door, 136, 196, "t1_goat", "goat", "dream_goat", tprops.gold_goat(), box=(-7, -4, 7, 0), source=True)
    coffin(F, door, 316, 100)
    coffin(F, door, 330, 186, open_=True)
    for i, (x, y) in enumerate(((60, 120), (350, 140), (270, 200))):
        kit.urn(m, *door.p(x, y), i)
    F.enemy(door, "scarab", 270, 150, "t1_s0")
    # the first thing of his that anybody sees, and the last thing he tried out of doors
    F.set(door, 'colossus', 260, 67, "The king, four times his size, in black stone, with white shell for the eyes.^The sculptor asked him to sit still and look rested.| He managed one of them.")
    F.set(door, 'chariot', 162, 76, "The king's chariot, parked indoors.^He drove it round the walls of Ashkel every night for nine years, to tire himself out.| It tired the horses.")

    # ---------------------------------------------------------------- the hall of servants
    # two stubs of wall narrow the passage to one doorway, and in the doorway stand three of the king's servants,
    # dead and on duty, shoulder to shoulder. They are there in the waking world and not in the dream; and in the
    # dream, where they are not, hangs the order they were left with
    F.partition(serv, 152, 188, 92, h=0.9)
    F.partition(serv, 228, 264, 92, h=0.9)
    for i, x in enumerate((196, 208, 220)):
        m.marker("npc", *serv.p(x, 88), who=f"servant_{i}")
    X, Y = serv.p(188, 76)
    m.solid(X, Y, X + 40, Y + 14, 1)
    m.marker("servants", X, Y, w=40, h=14)
    F.dreamthing(serv, 208, 86, "t1_order", "order", "dream_order", tprops.order(), box=None)
    F.torch(serv, 162, 190); F.torch(serv, 254, 190)
    F.look("stele_t1", town.stele(1.25, 1), serv, 60, 150, (-5, -5, 5, 0),
           "{g}'THE STAFF OF THE HOUSE STAND WHERE THEY WERE TOLD TO STAND.'{/}^{g}'THEY WERE TOLD ONCE. ONCE IS ENOUGH FOR GOOD STAFF.'{/}")
    for i, (x, y) in enumerate(((166, 60), (250, 60))):
        kit.urn(m, *serv.p(x, y), i + 3)
    F.set(serv, 'hanging', 68, 105, "An eye, woven, hung where the staff would pass it.^It was for the days when the king could not be watching them himself.| There were no such days.", 'fig', 'eye')
    F.set(serv, 'hanging', 126, 105, None, 'red', 'bars')

    # ---------------------------------------------------------------- the offering store
    X, Y = store.p(96, 112)
    m.model("scale", lambda fi: tprops.scale(fi == 1), X, Y, box=(-6, -8, 6, 0), frames=2, names=["scale", "scale_full"], still=True,
            kind="scale", data={"id": "t1_scale"}, lights=False)
    F.bars(store, 316, 170, "t1_storebars", "on:t1_scale", w=10.5,
           say="The pan goes down, and a grille goes up.^The king has been paid. He will want a receipt.")
    F.inlay(store, "t1_scale", (130, 104), (264, 104), (264, 146))
    F.chest(store, 316, 196, "t1_map", "map_tomb")
    F.plaque(store, 250, "{g}'OFFERINGS TO THE KING ARE WEIGHED ON ARRIVAL. THE KING IS NOT.'{/}")
    for (x, y) in ((40, 66), (56, 62), (72, 66), (150, 62), (166, 66), (330, 62), (346, 66), (362, 62)):
        kit.pot(m, *store.p(x, y), big=(x % 32 == 8))
    F.torch(store, 200, 60); F.torch(store, 250, 196)
    F.enemy(store, "scarab", 180, 104, "t1_s1"); F.enemy(store, "scarab", 300, 100, "t1_s2")
    F.set(store, 'remedies', 112, 60, "What the doctors of four kingdoms sent him. Poppy. Lettuce. The yawn of a temple cat, stoppered.^Every jar is empty. He finished the shelf, and then he stayed up and read the labels.")
    F.set(store, 'offering', 288, 66, "A goose, plucked, on a stand, for the king's supper.^Four hundred years on it is still, somehow, a goose.| Nothing in this house knows when to stop.", 2)
    F.set(store, 'offering', 306, 64, None, 0); F.set(store, 'offering', 180, 64, None, 1)

    # ---------------------------------------------------------------- the pillared hall
    for (x, y) in ((120, 112), (296, 112), (120, 184), (296, 184)):
        F.pillar(hall, x, y)
    for x in (72, 136, 280, 344):
        Xn, Yn = hall.p(x, NW)
        m.model("sentinel_niche", necro.sentinel_niche(), Xn, Yn + 4, box=None)
    F.torch(hall, 44, 86); F.torch(hall, 372, 86)
    F.plaque(hall, 106, "{g}'KURASHTAR, KING OF ASHKEL, WHO DID NOT SLEEP.'{/}^Scratched under it, by somebody on his staff: {g}'AND WOULD NOT LET ANYONE ELSE.'{/}")
    F.chest(hall, 340, 68, "t1_fork", "fork_tomb")
    F.enemy(hall, "ushabti", 150, 150, "t1_g1", once=True)
    F.enemy(hall, "ushabti", 270, 140, "t1_g2", once=True)
    F.set(hall, 'fan', 172, 62); F.set(hall, 'fan', 244, 62)
    F.set(hall, 'sheeted', 92, 203, "Furniture, under a sheet, against the dust.^He was expecting to be back for it.", 1)
    F.set(hall, 'sheeted', 322, 203, None, 0)

    # ---------------------------------------------------------------- the treasury
    # the strongroom in its north-west corner: a wall, a grille, and a lock whose key is only anywhere in a dream
    F.partition_ns(tre, 132, 48, 118)
    F.dreamlock(tre, 74, 122, "t1_strong", w=7.25)
    F.chest(tre, 74, 92, "t1_key", "key")
    X, Y = tre.p(190, NW)
    m.model("hook", bprops.hook(), X, Y + 1, box=None, shadow=False)
    F.dreamthing(tre, 190, 0, "t1_dkey", "key", "dream_key", bprops.dream_key(), box=(-7, -4, 7, 0), wall=True)
    F.plaque(tre, 306, "{g}'THE KING'S TREASURY. KEPT BY HIS STEWARD, WHO KEEPS THE KEY ABOUT HIS PERSON.'{/}^{g}'HIS PERSON IS BURIED IN THE NEXT ROOM BUT ONE.'{/}")
    X, Y = tre.p(244, 74)
    m.model("mk_gold", mk.gold_mountain(), X, Y, box=(-40, -20, 40, 0), kind="look",
            data={"id": "say", "text": "Everything he had, in one heap, the way the bearers left it when they were told that that was enough.^There is a gold goat on the top. Somebody had asked for a goat.| You are the night watch. You are the one man in Ashkel who can't."})
    X, Y = tre.p(60, 190)
    m.model("spoon", necro.treasure(1), X, Y, box=(-12, -8, 12, 0), kind="look",
            data={"id": "say", "text": "A thief's takings, in a heap, and somewhere in it a bronze spoon bent double.^Somebody tried the lock with it. The lock won."})
    F.torch(tre, 160, 196); F.torch(tre, 372, 130)
    F.set(tre, 'great_bed', 346, 70, "The king's bed. The first of them: a slab, a carpet, and a block of alabaster for his head.^He gave it one night.| The complaint runs to three tablets.", 0)
    F.set(tre, 'barque', 280, 200, "A boat as long as your arm, with a crew of twelve, all of them asleep over their oars.^It was carved to show the king how it is done.")

    # ---------------------------------------------------------------- the lamp walk
    F.plaque(walk, 136, "{g}'THE LAMPS OF THE KING ARE CARRIED, NEVER SET DOWN.'{/}^{g}'A BEARER WHO SETS HIS LAMP DOWN IS RELIEVED.'{/}| Nobody has ever been relieved.")
    F.enemy(walk, "bearer", 120, 128, "t1_b0", once=True)
    F.enemy(walk, "bearer", 300, 128, "t1_b1", once=True)
    for i, (x, y) in enumerate(((110, 62), (160, 62), (177, 190), (239, 190))):
        kit.urn(m, *walk.p(x, y), i + 1)
    F.set(walk, 'hanging', 246, 89, "The month, in gold thread: new moon, half, full, half, new.^The bearers have walked past it every night since it was hung.| They still could not tell you what day it is.", 'blue', 'moons')
    F.m.model("mk_eye", mk.great_eye(), *walk.p(324, 89), box=None, shadow=False)
    F.set(walk, 'hanging', 66, 89, None, 'fig', 'eye')

    # ---------------------------------------------------------------- the king's sky
    # he could not sleep, so he had the night brought indoors and let into a floor where he could look at it lying down; and as
    # the night had nothing in it that he wanted, he had it corrected. Three of the stars are still where the movers put them down
    BED = {'post': (112, 88), 'pillow': (160, 136), 'foot': (288, 120)}; ALL = "t1_star0+t1_star1+t1_star2=t1_sky"
    F.plate(sky, *BED['post'], "t1_star0"); F.plate(sky, *BED['pillow'], "t1_star1"); F.plate(sky, *BED['foot'], "t1_star2")
    F.inlay(sky, "t1_star0", (112, 94), (112, 168)); F.inlay(sky, "t1_star1", (147, 136), (112, 136)); F.inlay(sky, "t1_star1", (160, 142), (160, 168))
    F.inlay(sky, "t1_star2", (288, 126), (288, 168))
    F.inlay(sky, ALL, (112, 168), (288, 168)); F.inlay(sky, ALL, (112, 168), (112, 192))
    F.inlay(sky, ALL, (288, 168), (288, 192)); F.inlay(sky, ALL, (288, 168), (352, 168), (352, 112))
    # The floor is polished like the night itself: a star that is given a push does not stop where the man stops. It goes on until
    # something catches it: a socket, a wall, one of the stars that are fixed, or another loose one. (tools: a search over a few
    # hundred thousand layouts; from here it is one push for the first star, two for the second, four for the third.)
    F.block(sky, 112, 152, "t1_stone0", glide=True); F.block(sky, 192, 120, "t1_stone1", glide=True); F.block(sky, 48, 136, "t1_stone2", glide=True)
    for (x, y) in ((96, 136), (192, 152), (256, 136)):
        F.look("fixed_star", puzzle.fixed(), sky, x, y, (-8, -12, 8, 0), "A star. This one is fixed. It says so, on the back.")
    F.partition_ns(sky, 312, 48, 104)
    F.bars(sky, 358, 110, "t1_skybars", "on:t1_sky", w=4.75,
           say="The Bed burns in the floor from end to end, and in the corner a grille goes up.^Four hundred years late, somebody has made the king's bed.")
    F.chest(sky, 358, 90, "t1_sky_chest", "shekels:120")
    F.plaque(sky, 152, "{g}'THE NIGHT, AS CORRECTED BY THE KING.'{/}^{g}'NEW IN THE WESTERN SKY: THE CONSTELLATION OF THE BED.'{/}| {g}'STARS FALL UNTIL SOMETHING CATCHES THEM. MIND YOUR FEET.'{/}")
    F.plaque(sky, 264, "A delivery note, in clay.^{g}'3 STARS, LOOSE. WHERE DO YOU WANT THEM?'{/}^Under it: {g}'IN THE BED.'{/}| Under that: {g}'WHICH BED?'{/}^There is no answer. That was the day he died.")
    F.torch(sky, 40, 190); F.torch(sky, 376, 196)
    F.enemy(sky, "scarab", 236, 190, "t1_s7"); F.enemy(sky, "scarab", 336, 146, "t1_s8")

    # ---------------------------------------------------------------- the well
    # (the well has a floor: whoever goes down it comes down in the cistern, and climbs out on the side he went in from)
    F.drop(well, 152, 48, 264, 208, "tomb_1", "cistern", seed=41, glow=SPIRIT, bridges=[[(146, 128), (270, 128)]])
    m.spawn("well_top", *well.p(112, 168), "down")
    X, Y = well.p(138, 176)
    m.model("rope_post", tprops.rope_post(), X, Y, box=None, kind="look",
            data={"id": "say", "text": "A post at the lip of the well, and a rope made fast to it, going down.^The rope is new. The dead do not drink.| Somebody goes down there. Regularly."})
    F.chest(well, 336, 104, "t1_vessel", "vessel")
    F.torch(well, 60, 84); F.torch(well, 356, 196)
    F.look("stele_t1", town.stele(1.25, 1), well, 96, 180, (-5, -5, 5, 0),
           "{g}'THE WELL OF THE HOUSE. THE DEAD DO NOT DRINK.'{/}^{g}'IT IS HERE BECAUSE A HOUSE HAS ONE.'{/}")
    F.enemy(well, "scarab", 320, 160, "t1_s3"); F.enemy(well, "scarab", 100, 110, "t1_s4")
    for i, (x, y) in enumerate(((300, 64), (370, 120))):
        kit.urn(m, *well.p(x, y), i)

    # ---------------------------------------------------------------- the cistern, under the well
    F.landing(cist, 208, 150, "cistern")
    F.ladder(cist, 150, "cistern_foot", "well_top")
    X, Y = cist.p(256, 104)
    m.model("well_low", town.well(), X, Y, box=(-13, -12, 13, 0), kind="look",
            data={"id": "say", "text": "Under the well, a cistern. In the cistern, a well.^Nobody on the staff has had the nerve to look down it."})
    X, Y = cist.p(140, 150)
    m.model("in_stool", hin.stool(0), X + 19, Y + 1, box=(-4, -5, 4, 0))
    m.model("tomb_cup_table", hin.table(1.5, 0.8, things='cups', seed=3), X - 12, Y, box=(0, -12, 24, 0), kind="look",
            data={"id": "say", "text": "A table, a stool, and a cup that is still wet.^Somebody has been coming down here to drink. In a tomb. For four hundred years.| "
                                       "The dead do not drink. The staff, it turns out, were never told they had died."})
    F.chest(cist, 270, 160, "t1_cistern", "shekels:60")
    F.torch(cist, 128, 84); F.torch(cist, 290, 130)
    for i, (x, y) in enumerate(((124, 176), (288, 60))):
        kit.urn(m, *cist.p(x, y), i + 2)
    F.enemy(cist, "scarab", 220, 110, "t1_s5"); F.enemy(cist, "scarab", 170, 168, "t1_s6")
    F.save()


# ---------------------------------------------------------------------------------------------- 2F
def drawbridge(F, rm, x, y0, y1, uid, half=24):
    """A drawbridge across a drop that lies between y0 and y1, at x: standing on end on the far (north) lip
    until its rope is cut. The pit must have been made with planks=[(x - half, x + half)]."""
    m = F.m
    X, Yn = rm.p(x, y0)
    _, Ys = rm.p(x, y1)
    L = (y1 - y0 + 12) / 16.0
    m.model("drawbridge_down", tprops.drawbridge(L, half / 16.0), X, Yn - 6, box=None, kind="plank",
            data={"id": uid, "who": "bridge", "text": f"{X - half},{Yn},{X + half},{Ys}"}, lights=False, shadow=False)
    m.model("drawbridge_up", tprops.drawbridge(L, half / 16.0, up=True), X, Yn - 2, box=None, kind="bridgeup", data={"id": uid}, lights=False)
    rx = X + half + 12
    m.model("rope_span", tprops.rope((y1 - y0 + 10) / 16.0), rx, (Yn + Ys) // 2, box=None, kind="rope", data={"id": uid}, lights=False, shadow=False)
    m.model("rope_post", tprops.rope_post(), rx, Ys + 8, box=None, kind="look",
            data={"id": "say", "text": "A post, and a rope as thick as your wrist made fast to it.^The rope goes out over the drop to the top of the drawbridge. Cut it and the bridge comes down.| "
                                       "It is a long way out for a blade. Not for something thrown."})


def tomb_2():
    """2F, the Inner Halls: the hall of the lyre, two halls long with a cut through the middle of it; west, the
    bearers' way and the hall where a scarab keeps the sun; over that, the sun court; east, the wardens, the
    queen, and the brink."""
    F = Floor("tomb_2", 5, 3, 'tomb', dungeon='tomb', label='2F', order=2, music='tomb', seed=311)
    lyre = F.room("lyre", 2, 1, 1, 2, name="The Hall of the Lyre")
    wpass = F.room("westpass", 1, 1, name="The Bearers' Way")
    roller = F.room("roller", 0, 1, name="The Hall of the Sun")
    court = F.room("suncourt", 0, 0, name="The Sun Court")
    ward = F.room("wardens", 3, 1, name="The Wardens' Hall")
    queen = F.room("queen", 3, 2, name="The Queen's Room")
    brink = F.room("brink", 4, 0, 1, 2, name="The Brink")
    far = F.room("faraway", 4, 2, name="Further Away")
    far.secret = True
    roller.mark = "mini"
    F.link(2, 2, 's', 'stairs', to="tomb_1", spawn="top", name="south")
    F.link(2, 1, 'n', 'stairs', to="tomb_hi", spawn="south", name="top", door='sun', id="t2_seal", need="door_t2_seal")
    F.link(2, 1, 'w')
    F.link(1, 1, 'w', 'bars', id="t2_rollerdoor", when="clear:roller", opts="shut:roller")
    F.link(0, 1, 'n', 'bars', id="t2_northbars", when="gong:t2_gong1",
           say="The gong sings, and bronze lifts in the north wall.^It is the first new sound in this hall in four hundred years. The dust does not know what to do.")
    F.link(2, 1, 'e', 'bars', id="t2_eastbars", when="gong:t2_gong0",
           say="The gong sings. To the east, bronze lifts.^Whatever is behind it has been listening for that note for a long time.")
    F.link(3, 1, 'e', 'bars', id="t2_brinkbars", when="clear:wardens",
           say="The last warden goes to pieces behind his door.^East of here, a grille lifts. Nobody is left to stand in front of it.")
    F.link(3, 1, 's')
    F.link(4, 2, 'w', 'crack', id="t2_crack",
           text="This stretch of wall is newer than the room, and somebody was paid for it not to look it.^It very nearly doesn't.| "
                "A cut will not shift it. Your whole weight might, or something thrown that does not care about walls.")
    wpass.passage = True
    F.shape(wpass, [(16, 104, 230, 152), (186, 64, 230, 152), (186, 64, 400, 112), (354, 64, 400, 152)])
    F.corners(roller, 32)
    # the sun court: a low hall, and a chimney off its north-east corner with a wall across the mouth of it
    F.shape(court, [(16, 112, 400, 208), (336, 48, 400, 112)])
    F.corners(ward, 32)
    F.shape(queen, [(112, 48, 304, 176), (304, 104, 400, 152)])
    F.shape(far, [(16, 100, 312, 180), (112, 48, 312, 180)])
    T = F.lay()
    # the brink: the last of the four fires stands on a terrace over the drop
    F.platform(brink, 16, 48, 400, 140, h=16, steps=[(176, 240)], run=16)
    F.carpet(lyre, 196, 60, 24, 166, seed=1)
    F.carpet(lyre, 196, 270, 24, 162, seed=2)
    # where to stand in the sun court, let into the floor in gold
    X, Y = court.p(320, 184)
    # the floors: where the bearers walk and where the sun has been rolled, and what is let into them
    L.way(F, lyre, [(16, 128), (208, 128), (400, 128)], 24, 5); L.way(F, lyre, [(208, 270), (208, 440)], 34, 6)
    L.medal(F, lyre, 128, 330, 30, 'star', 3); L.mat(F, lyre, 256, 128, 66, 38, 'carpet', 'gold', 4)
    L.drift(F, lyre, 60, 204, 24, 7, 5, 'gold', 2.2)
    L.way(F, wpass, [(16, 128), (208, 128), (208, 88), (378, 88), (378, 128), (400, 128)], 28, 4, 0.8)
    L.medal(F, roller, 208, 150, 38, 'star', 5)
    L.rut(F, roller, [(84, 128), (332, 128), (344, 138), (344, 174), (332, 186), (84, 186), (72, 174), (72, 138), (84, 128)], 7, 3)
    L.way(F, court, [(208, 200), (300, 184)], 22, 5)
    NM.sun_floor(T, X, Y, 15)
    L.medal(F, ward, 208, 128, 36, 'eye', 5); L.way(F, ward, [(16, 128), (160, 128)], 22, 6); L.way(F, ward, [(256, 128), (400, 128)], 22, 7)
    L.mat(F, queen, 168, 66, 80, 38, 'lapis', 'gold', 4, weave='lattice')
    L.medal(F, brink, 208, 336, 38, 'moon', 5); L.way(F, brink, [(16, 336), (170, 336)], 24, 6)
    L.mat(F, far, 228, 60, 56, 34, 'carpet', 'gold', 4, weave='zigzag')
    F.bake()
    m = F.m
    parked(F)

    # ---------------------------------------------------------------- the hall of the lyre
    # a cut right across it that the dead filled with dark; a road of moonlight over it, for dreamers
    F.pit(lyre, 16, 232, 400, 264, bridges=[[(120, 226), (120, 270)]], seed=313)
    # this side of the cut: the stair he came up, one of the four fires, and somebody's savings
    F.brazier(lyre, 316, 340, "lyre_0")
    F.chest(lyre, 84, 400, "t2_coins", "shekels:40")
    F.look("stele_t2", town.stele(1.25, 1), lyre, 260, 300, (-5, -5, 5, 0),
           "{g}'THE CUT. THE DEAD FILLED IT WITH DARK, SO THAT NOBODY LIVING SHOULD CROSS.'{/}^{g}'NOBODY LIVING HAS.'{/}| Under it, in a thief's charcoal: {g}'not awake, no.'{/}")
    F.enemy(lyre, "ushabti", 150, 360, "t2_g1", once=True)
    F.torch(lyre, 44, 300); F.torch(lyre, 372, 300); F.torch(lyre, 44, 410); F.torch(lyre, 372, 410)
    coffin(F, lyre, 330, 414)
    # the far side: the queen's lyre and the thief who has hold of it, the second fire, the door with the sun on it,
    # and a gong where no arm will reach it
    X, Y = lyre.p(288, 150)
    m.model("lyre", town.lyre(), X, Y, box=(-10, -8, 12, 0), kind="look", data={"id": "lyre"})
    m.marker("npc", *lyre.p(318, 176), who="robber_c")
    F.brazier(lyre, 96, 170, "lyre_1")
    F.pit(lyre, 308, 48, 372, 96, seed=314)
    gong_wall(F, lyre, 340, "t2_gong0")
    F.inlay(lyre, "t2_gong0", (340, 100), (340, 128), (398, 128))
    F.plaque(lyre, 110, "{g}'FOUR FIRES FOR THE FOUR WATCHES OF THE NIGHT. THEN HE WILL SEE YOU.'{/}^"
                        "Under it, smaller: {g}'THE FIRES ARE KEPT IN FOUR HALLS, SO THAT NO ONE SERVANT CAN LIGHT THEM ALL AND GET IT OVER WITH.'{/}")
    F.enemy(lyre, "ushabti", 150, 110, "t2_g2", once=True)
    F.enemy(lyre, "ushabti", 262, 200, "t2_g3", once=True)
    F.torch(lyre, 44, 100); F.torch(lyre, 268, 60)
    X, Y = lyre.p(60, 200)
    m.model("treasure_3", necro.treasure(3), X, Y, box=(-12, -8, 12, 0))
    F.set(lyre, 'fan', 174, 62); F.set(lyre, 'fan', 242, 62)
    F.set(lyre, 'sheeted', 356, 178, "A harp, by the shape, under a dust sheet.^The queen played the lyre to him until it stopped working. Then they tried the harp. Then they tried the drums.| There is a note pinned to the sheet: {g}'NOT THE DRUMS AGAIN.'{/}", 2)
    F.set(lyre, 'kettledrum', 370, 206)
    F.set(lyre, 'king_cradle', 64, 352, "A cradle, gilded, on rockers, two and a half paces long.^It was the royal nurse's idea. It took six men to rock it.| They were asleep within the hour. He got out and walked round them.")

    # ---------------------------------------------------------------- the bearers' way
    F.enemy(wpass, "bearer", 100, 128, "t2_b0", once=True)
    F.enemy(wpass, "bearer", 300, 88, "t2_b1", once=True)
    for i, (x, y) in enumerate(((204, 76), (380, 140))):
        kit.urn(m, *wpass.p(x, y), i + 2)
    F.set(wpass, 'hanging', 72, 105, None, 'red', 'bars'); F.set(wpass, 'hanging', 134, 105, None, 'red', 'bars'); F.set(wpass, 'hanging', 318, 65, None, 'blue', 'moons')
    F.set(wpass, 'hanging', 254, 65, "Another eye.^The bearers swear that this one is new.", 'fig', 'eye')

    # ---------------------------------------------------------------- the hall of the sun
    # the great chest in its alcove, behind a grille that lifts when the hall is the beetle's no longer
    F.partition_ns(roller, 64, 48, 104)
    F.partition_ns(roller, 144, 48, 104)
    F.bars(roller, 108, 108, "t2_cage", "flag:dead_t2_roller", w=4.5)
    F.bigchest(roller, 108, 92, "t2_wheel", "wheel")
    # the way north, and the gong that opens it, over a drop
    F.pit(roller, 300, 48, 364, 96, seed=315)
    gong_wall(F, roller, 332, "t2_gong1")
    F.inlay(roller, "t2_gong1", (296, 78), (208, 78), (208, 56))
    F.plaque(roller, 250, "{g}'THE KING'S SUN. IT IS CARRIED BEFORE HIM IN THE MORNING AND BEHIND HIM AT NIGHT.'{/}^{g}'IT IS NOT TO BE ROLLED.'{/}| "
                          "Something has been rolling something. There is a groove in the floor a hand deep.")
    F.torch(roller, 44, 100); F.torch(roller, 372, 100); F.torch(roller, 60, 196); F.torch(roller, 356, 196)
    m.marker("enemy", *roller.p(220, 150), who="sun_roller", id="t2_roller", text="once")

    # ---------------------------------------------------------------- the sun court
    # the wall across the chimney's mouth leaves a gap by the east wall; the east end of the hall under it is a drop,
    # so nothing thrown straight gets in: only something thrown at the sunrise, off the east wall
    F.partition(court, 336, 368, 120, h=0.5)
    F.pit(court, 352, 112, 400, 208, seed=316)
    gong_stand(F, court, 372, 70, "t2_gong2")
    F.inlay(court, "t2_gong2", (346, 164), (150, 164), (150, 188), (96, 188), (96, 176))
    # the third fire, in a cage against the court's north wall
    F.partition_ns(court, 52, 116, 168)
    F.partition_ns(court, 132, 116, 168)
    F.bars(court, 96, 172, "t2_altarbars", "gong:t2_gong2", w=4.5,
           say="Round the corner, off the wall, and home: the gong sings.^In front of the third fire, a grille lifts.")
    F.brazier(court, 96, 150, "lyre_2")
    F.look("stele_t2", town.stele(1.25, 1), court, 250, 140, (-5, -5, 5, 0),
           "{g}'THE SUN RISES IN THE EAST. IT IS ALWAYS LEAVING.'{/}^{g}'STAND ON THE SUN. THROW AT THE SUNRISE.'{/}| Somebody has added: {g}'it comes back. it is the only one that does.'{/}")
    F.torch(court, 44, 196); F.torch(court, 200, 122)
    F.set(court, 'sundial', 166, 162, "A sundial, in the dark, in the middle of a hill.^The king had it carried in here so that he could see for himself how little time had passed.")
    F.set(court, 'hanging', 318, 113, None, 'red', 'eye')

    # ---------------------------------------------------------------- the wardens' hall
    F.plaque(ward, 110, "{g}'THE WARDENS OF THE INNER DOOR. THEY DO NOT TURN THEIR BACKS.'{/}^{g}'THEY HAVE NEVER HAD TO.'{/}")
    F.enemy(ward, "warden", 150, 128, "t2_w0", once=True)
    F.enemy(ward, "warden", 290, 128, "t2_w1", once=True)
    F.torch(ward, 44, 100); F.torch(ward, 372, 100); F.torch(ward, 60, 196); F.torch(ward, 356, 196)
    F.set(ward, 'hanging', 166, None, None, 'red', 'bars'); F.m.model("mk_eye", mk.great_eye(), *ward.p(248, 49), box=None, shadow=False); F.set(ward, 'hanging', 330, None, None, 'red', 'bars')

    # ---------------------------------------------------------------- the queen's room
    X, Y = queen.p(208, 92)
    m.model("sarcophagus", necro.sarcophagus(1), X, Y, box=(-16, -13, 16, 0), kind="look",
            data={"id": "say", "text": "The queen's coffin. The lid is on, and from inside there is no sound at all.^She is the one person in this tomb who is getting any rest."})
    F.plaque(queen, 150, "{g}'THE QUEEN. SHE ASKED TO BE BURIED FURTHER AWAY.'{/}^{g}'THIS WAS AS FAR AWAY AS THE KING WOULD ALLOW.'{/}| Her lyre is in the next hall. She asked about that, too.")
    F.chest(queen, 270, 150, "t2_vessel", "vessel")
    F.torch(queen, 130, 150)
    F.set(queen, 'offering', 284, 66, "Pomegranates, on a stand, for the queen.^The card says they are from the king. The card has been turned to face the wall.", 1)
    F.set(queen, 'fan', 172, 64); F.set(queen, 'fan', 244, 64)

    # ---------------------------------------------------------------- the brink
    F.pit(brink, 16, 200, 400, 264, seed=317, planks=[(184, 232)])
    drawbridge(F, brink, 208, 200, 264, "t2_bridge")
    F.brazier(brink, 208, 120, "lyre_3")
    F.plaque(brink, 110, "{g}'THE LAST WATCH.'{/}^{g}'THE BRIDGE IS RAISED AT NIGHT.'{/}| It has been night for four hundred years.")
    heap(F, brink, 80, 110, 1)
    heap(F, brink, 336, 130, 2)
    F.torch(brink, 44, 300); F.torch(brink, 372, 300); F.torch(brink, 44, 100); F.torch(brink, 372, 100)
    for i, (x, y) in enumerate(((60, 410), (350, 400), (120, 290))):
        kit.urn(m, *brink.p(x, y), i)
    F.set(brink, 'great_bed', 352, 352, "The king's bed. The seventeenth: down, from nine hundred geese, so deep that the frame gave way.^He was in it for an hour. It took four men to find him.| He said that one of the feathers was looking at him.", 1)
    F.set(brink, 'pillows', 262, 424, "One hundred and four pillows. Goose, duck, wool, reed, alabaster.^He gave each of them a night. The alabaster one got two.| Nobody on the staff has ever been able to account for that.")
    for x, c, k in ((72, 'red', 'bars'), (198, 'blue', 'moons'), (262, 'blue', 'moons'), (326, 'red', 'bars')):
        F.set(brink, 'hanging', x, None, None, c, k)

    # ---------------------------------------------------------------- further away
    # she asked to be buried further away, and this was as far as the king would allow. So she had a room of her own
    # walled off the week she went in, and paid the mason twice: once for the wall, and once to forget where it was
    F.plaque(far, 170, "{g}'THE QUEEN IS NOT IN.'{/}^Under it, smaller, in her own hand: {g}'TO THE KING, ESPECIALLY.'{/}")
    X, Y = far.p(256, 86)
    m.model("couch_far", dprops.stone_bed(False, 1), X, Y, box=(-8, -26, 8, 0), kind="look",
            data={"id": "say", "text": "A couch, a rug, two lamps, and not one thing in the room that was his.^She had this room walled off the week she was buried, and paid the mason twice: once to build the wall, and once to forget where.| "
                                       "It is the only room in the tomb that anybody chose."})
    F.pool(far, 150, 120, r=9)
    X, Y = far.p(140, 84)
    m.model("planter_far", town.planter(3, 1.5), X, Y, box=(-12, -9, 12, 0), kind="look",
            data={"id": "say", "text": "A garden, in troughs and jars, under a hole in the roof the size of a plate.^Everything in it has been dead for four hundred years, except one myrtle that is doing it out of spite."})
    for k, (x, y) in enumerate(((60, 150), (196, 78))):
        X, Y = far.p(x, y); m.model(f"dead_tree_far{k}", town.dead_tree(4 + k, 0.6 + 0.1 * k), X, Y, box=(-3, -3, 3, 0))
    F.chest(far, 280, 150, "t2_far", "shekels:80")
    F.torch(far, 296, 170)
    for i, (x, y) in enumerate(((40, 112), (296, 60))):
        kit.urn(m, *far.p(x, y), i + 1)
    F.save()


# ---------------------------------------------------------------------------------------------- 3F
def vulture(F, rm, x, y, uid):
    """One of the king's vultures, and the perch it keeps."""
    X, Y = rm.p(x, y)
    F.m.model("perch", tprops.perch(), X, Y - 1, box=(-3, -3, 3, 0), kind="look", lights=False,
              data={"id": "say", "text": "A bronze perch, a spear's length high. The bar is wound with hide, for talons.^Whatever sits on it is not small, and has not been fed."})
    F.enemy(rm, "vulture", x, y, uid, once=True)


def tomb_hi():
    """3F, the King's Road: the stair head, the crossing with a bird over it, the king's own door and the
    place where its keyhole was; east, the falconers' way, the mews and the roost; west, the clerks' passage
    and the steward's rest, where the Ghost Key is kept by a man who cannot pick it up."""
    F = Floor("tomb_hi", 4, 3, 'tomb', dungeon='tomb', label='3F', order=3, music='tomb', seed=331)
    head = F.room("stairhead", 1, 2, name="The Stair Head")
    wpass = F.room("westpass", 0, 2, name="The Clerks' Passage")
    stew = F.room("steward", 0, 0, 1, 2, name="The Steward's Rest")
    cross = F.room("crossing", 1, 1, name="The Crossing")
    thr = F.room("threshold", 1, 0, name="The King's Threshold")
    epass = F.room("eastpass", 2, 1, name="The Falconers' Way")
    mews = F.room("mews", 2, 0, 2, 1, name="The King's Mews")
    roost = F.room("roost", 3, 1, name="The Roost")
    dead = F.room("letters", 2, 2, name="The Dead Letter Room")
    dead.secret = True
    # (off the stair head, through a doorway only a dreamer has: the clerk who filed himself)
    F.link(2, 2, 'w', 'dream', id="t3_letters")
    F.link(1, 2, 's', 'stairs', to="tomb_2", spawn="top", name="south")
    F.link(1, 2, 'n')
    F.link(1, 2, 'w')
    F.link(0, 2, 'n', 'lock', id="t3_lock")
    F.link(1, 1, 'n')
    F.link(1, 1, 'e')
    F.link(1, 0, 'n', 'stairs', to="tomb_3", spawn="south", name="top", door='ghost', id="t3_kingdoor", need="door_t3_kingdoor")
    F.link(2, 1, 'n', 'bars', id="t3_mewsdoor", when="clear:mews", opts="shut:mews",
           say="The last of the king's birds comes down for good.^Behind you a grille lifts. In the corner, another: something small and bronze is in a chest behind it.")
    F.link(3, 0, 's')
    F.corners(head, 32)
    wpass.passage = True
    F.shape(wpass, [(152, 48, 264, 168), (152, 88, 400, 168)])
    # the steward's rest, two halls tall: a notch off its north-west corner, and rock where the rest of that end would be
    F.shape(stew, [(16, 112, 400, 432), (16, 48, 80, 112)])
    cross.passage = True
    F.shape(cross, [(152, 48, 264, 208), (152, 88, 400, 168)])
    F.corners(thr, 32)
    epass.passage = True
    F.shape(epass, [(16, 88, 264, 168), (152, 48, 264, 168)])
    F.corners(mews, 32)
    F.corners(roost, 32)
    F.shape(dead, [(16, 100, 320, 180), (88, 48, 320, 208)])
    T = F.lay()
    # the king's threshold: his door stands on a terrace, and what keeps it stands at the foot of the steps
    F.platform(thr, 16, 48, 400, 88, h=12, steps=[(168, 248)], run=12)
    F.carpet(head, 196, 60, 24, 148, seed=1)
    F.carpet(thr, 196, 112, 24, 96, seed=2)
    # where to stand in the steward's rest (he has seen this sign before, one floor down)
    X, Y = stew.p(96, 183)
    # the floors, since: clerks' feet, birds' leavings, and the corners nobody has swept because nobody signed for the broom
    L.way(F, head, [(16, 128), (190, 128)], 24, 5)
    L.way(F, wpass, [(400, 128), (208, 128), (208, 56)], 30, 4, 0.8)
    L.mat(F, stew, 228, 146, 68, 34, 'lapis', 'gold', 4)
    L.medal(F, stew, 208, 346, 36, 'moon', 6); L.way(F, stew, [(208, 432), (208, 390)], 26, 7)
    NM.sun_floor(T, X, Y, 14)
    L.medal(F, cross, 208, 128, 30, 'star', 5); L.way(F, cross, [(246, 128), (400, 128)], 26, 6)
    L.medal(F, thr, 104, 152, 24, 'eye', 5); L.medal(F, thr, 312, 152, 24, 'eye', 6)
    L.drift(F, thr, 70, 194, 22, 7, 5, 'gold', 2.2); L.drift(F, thr, 350, 190, 24, 7, 6, 'gold', 2.2)
    L.way(F, epass, [(16, 128), (208, 128), (208, 56)], 26, 5)
    L.way(F, mews, [(208, 208), (208, 80), (430, 70), (640, 190)], 22, 5)
    F.bake()
    m = F.m
    parked(F)

    # ---------------------------------------------------------------- the stair head
    F.torch(head, 44, 84); F.torch(head, 372, 84)
    F.look("stele_t3", town.stele(1.25, 1), head, 120, 150, (-5, -5, 5, 0),
           "{g}'THE KING'S ROAD. NONE WALK IT TWICE.'{/}^Under it, in a thief's charcoal: {g}'Abba went up. Abba has not come down. We are not going up.'{/}")
    for i, (x, y) in enumerate(((60, 120), (350, 150))):
        kit.urn(m, *head.p(x, y), i)
    F.enemy(head, "scarab", 150, 110, "t3_s0"); F.enemy(head, "scarab", 290, 120, "t3_s1"); F.enemy(head, "scarab", 300, 180, "t3_s2")
    # (the thieves carried a burning glass up from the temple to open the king's door with, and could not get it to stop)
    F.enemy(head, "glass", 322, 82, "t3_glass", once=True)
    X, Y = head.p(382, 150)
    m.model("tablet_dropped", tablets(1, 3), X, Y, box=None, kind="look", shadow=False,
            data={"id": "say", "text": "A clay tablet, face down, where somebody dropped it on his way through the wall.^{g}'RE: THE KEY. THIRD REQUEST.'{/}| "
                                       "There is no doorway in this wall. There is a tablet in front of it. One of those two facts is not trying hard enough.~~"
                                       "Asleep, you can see what the clerk saw: a doorway.^He went through it to file a request, and filed himself."})

    F.set(head, 'sheeted', 88, 203, "Something tall, under a dust sheet. You lift a corner.^It is another dust sheet.", 2)
    F.set(head, 'hanging', 119, None, None, 'red', 'bars'); F.set(head, 'hanging', 253, None, None, 'fig', 'eye'); F.set(head, 'hanging', 311, None, None, 'red', 'bars')

    # ---------------------------------------------------------------- the clerks' passage
    F.look("stele_t3", town.stele(1.25, 1), wpass, 360, 150, (-5, -5, 5, 0),
           "{g}'ALL REQUESTS FOR THE KEY ARE TO BE MADE IN WRITING.'{/}^{g}'ALL WRITING IS TO BE HANDED TO THE STEWARD.'{/}| {g}'THE STEWARD IS NOT TO BE DISTURBED.'{/}")
    F.enemy(wpass, "bearer", 320, 128, "t3_b0", once=True)
    F.enemy(wpass, "bearer", 208, 80, "t3_b1", once=True)
    F.torch(wpass, 164, 156)
    for i, (x, y) in enumerate(((240, 60), (384, 100))):
        kit.urn(m, *wpass.p(x, y), i + 1)
    F.m.model("mk_shelves", mk.tablet_wall(1), *wpass.p(336, 89), box=None, shadow=False)
    F.set(wpass, 'hanging', 176, 49, "A cloth, hung here to brighten the clerks' day.^It has been stamped {g}'RECEIVED'{/}. Twice.", 'blue', 'bars')

    # ---------------------------------------------------------------- the steward's rest
    # south of the drop: the way in, two wardens, and the post the drawbridge's rope is made fast to
    F.pit(stew, 16, 200, 400, 264, seed=333, planks=[(184, 232)])
    drawbridge(F, stew, 208, 200, 264, "t3_bridge")
    F.enemy(stew, "warden", 110, 340, "t3_w1", once=True)
    F.enemy(stew, "warden", 310, 330, "t3_w2", once=True)
    F.look("stele_t3", town.stele(1.25, 1), stew, 330, 410, (-5, -5, 5, 0),
           "{g}'THE STEWARD OF THE HOUSE RECEIVES NOBODY.'{/}^{g}'THIS IS NOT PERSONAL. HE RECEIVED NOBODY WHEN HE WAS ALIVE.'{/}")
    F.torch(stew, 44, 300); F.torch(stew, 372, 300); F.torch(stew, 44, 420); F.torch(stew, 372, 420)
    for i, (x, y) in enumerate(((60, 400), (130, 290))):
        kit.urn(m, *stew.p(x, y), i)
    # north of it: the steward, his coffin, the chest he cannot open behind a grille that a counterweight holds down;
    # and the counterweight, round a corner, over a drop, where only something thrown at the wall will find it
    F.partition(stew, 48, 80, 120, h=0.5)
    F.pit(stew, 16, 112, 64, 200, seed=334)
    X, Y = stew.p(44, 72)
    m.model("counterweight", tprops.counterweight(), X, Y, box=None, kind="rope", data={"id": "t3_weight", "who": "weight"}, lights=False, shadow=False)
    F.partition_ns(stew, 308, 112, 150)
    F.partition_ns(stew, 388, 112, 150)
    F.bars(stew, 352, 154, "t3_ghostcage", "on:t3_weight", w=4.5,
           say="With nothing holding it down, the grille in front of the steward's chest goes up.^He watches it go. He has the look of a man whose filing has been disturbed.")
    F.chest(stew, 352, 138, "t3_ghost", "ghostkey", ghost=True)
    coffin(F, stew, 170, 146)
    m.marker("npc", *stew.p(262, 166), who="steward")
    F.torch(stew, 120, 124); F.torch(stew, 290, 124)
    X, Y = stew.p(210, 118)
    m.model("tablet_shelf_1", tablet_shelf(1), X, Y, box=(-15, -6, 15, 0), kind="look",
            data={"id": "say", "text": "The steward's own shelf: every order the king ever gave him, by date.^They all say the same thing: {g}'NOT YET.'{/}"})
    F.set(stew, 'hanging', 258, 113, None, 'fig', 'eye')
    F.set(stew, 'great_bed', 58, 356, "The king's bed. The forty-first, still in its ropes.^It was delivered the morning after he was buried.| There is a card tied to it: {g}'THIS ONE CANNOT FAIL.'{/}", 2)
    F.set(stew, 'sheep_gate', 352, 366, "A little gate of wood and wire, and sheep that go over it when you turn the handle.^They built it for him when he had run out of real ones.| The count on the side stands at four million. He was checking their work.")

    # ---------------------------------------------------------------- the crossing
    vulture(F, cross, 208, 126, "t3_v0")
    F.look("stele_t3", town.stele(1.25, 1), cross, 340, 152, (-5, -5, 5, 0),
           "{g}'EAST: THE KING'S BIRDS. NORTH: THE KING.'{/}^{g}'WEST: THE STEWARD, BY APPOINTMENT.'{/}| There is no way west from here. That is how you get an appointment.")
    F.torch(cross, 164, 196); F.torch(cross, 252, 196); F.torch(cross, 384, 100)
    F.set(cross, 'hanging', 326, 89, None, 'red', 'eye')

    # ---------------------------------------------------------------- the king's threshold
    F.plaque(thr, 110, "{g}'THE KING IS WITHIN. HE HAS BEEN WITHIN FOR FOUR HUNDRED YEARS.'{/}^{g}'KNOCK, AND IT WILL BE HELD AGAINST YOU.'{/}")
    F.brazier(thr, 150, 112, "t3_f0", lit=True); F.brazier(thr, 266, 112, "t3_f1", lit=True)
    for x in (72, 344):
        Xn, Yn = thr.p(x, NW)
        m.model("sentinel_niche", necro.sentinel_niche(), Xn, Yn + 4, box=None)
    F.enemy(thr, "ushabti", 90, 130, "t3_g1", once=True)
    F.enemy(thr, "ushabti", 326, 130, "t3_g2", once=True)
    # (the king's own doorkeeper: he had her sent up from the temple)
    F.enemy(thr, "medusa", 208, 132, "t3_med", once=True)
    heap(F, thr, 70, 190, 2)
    heap(F, thr, 350, 186, 0)
    F.set(thr, 'colossus', 150, 67); F.set(thr, 'colossus', 266, 67)

    # ---------------------------------------------------------------- the falconers' way
    F.plaque(epass, 180, "{g}'THE KING'S BIRDS ARE FED AT DAWN.'{/}^Under it, in a neat clerk's hand: {g}'THERE HAS NOT BEEN A DAWN. PLEASE ADVISE.'{/}")
    F.enemy(epass, "warden", 208, 104, "t3_w0", once=True)
    F.enemy(epass, "scarab", 70, 120, "t3_s3"); F.enemy(epass, "scarab", 110, 150, "t3_s4")
    F.torch(epass, 28, 100); F.torch(epass, 252, 156)
    kit.urn(m, *epass.p(40, 156), 2)
    F.m.model("mk_falcon", mk.falcon(), *epass.p(88, 89), box=None, shadow=False)
    F.set(epass, 'hoods', 238, 49, "Hoods for the king's birds, by size.^The largest would fit you. You choose not to think about the bird.")

    # ---------------------------------------------------------------- the king's mews
    # four perches, two drops, and the birds; the small key in its cage in the corner
    F.pit(mews, 248, 96, 328, 176, seed=335)
    F.pit(mews, 520, 72, 600, 152, seed=336)
    vulture(F, mews, 130, 104, "t3_v1")
    vulture(F, mews, 410, 168, "t3_v2")
    vulture(F, mews, 470, 92, "t3_v3")
    vulture(F, mews, 690, 160, "t3_v4")
    F.enemy(mews, "scarab", 340, 190, "t3_s5"); F.enemy(mews, "scarab", 650, 100, "t3_s6")
    cage(F, mews, 740, 108, "t3_keycage", "clear:mews")
    F.chest(mews, 740, 92, "t3_key", "key")
    F.plaque(mews, 300, "{g}'THE KING'S MEWS. HE FLEW THEM AT HIS ENEMIES.'{/}^{g}'WHEN HE RAN OUT OF ENEMIES HE FLEW THEM AT HIS MINISTERS, TO KEEP THEIR HAND IN.'{/}")
    F.torch(mews, 44, 100); F.torch(mews, 60, 196); F.torch(mews, 400, 60); F.torch(mews, 780, 196); F.torch(mews, 640, 60)
    for i, (x, y) in enumerate(((180, 62), (560, 196), (430, 62))):
        kit.urn(m, *mews.p(x, y), i)
    for x in (116, 560): F.m.model("mk_falcon", mk.falcon(), *mews.p(x, 49), box=None, shadow=False)
    F.set(mews, 'cage', 222, 66, "A cage as tall as a man. The bars are bent.^From the inside.")
    F.set(mews, 'shovel', 480, 204, "The falconer's shovel, and his bucket.^You look up at the perches. You look at the size of the shovel.| You would rather fight the birds.")

    # ---------------------------------------------------------------- the roost
    # a gong on an island in a drop, and the oldest of the birds watching whoever tries for it
    for (a, b, c, d) in ((120, 88, 296, 112), (120, 160, 296, 184), (120, 112, 184, 160), (232, 112, 296, 160)):
        F.pit(roost, a, b, c, d, seed=337 + a + b)
    gong_stand(F, roost, 208, 146, "t3_gong")
    F.inlay(roost, "t3_gong", (300, 144), (344, 144), (344, 112))
    cage(F, roost, 344, 108, "t3_vesselcage", "gong:t3_gong",
         say="The gong on its island sings.^In the corner, a grille lifts. The old bird does not look round. It has heard gongs.")
    F.chest(roost, 344, 92, "t3_vessel", "vessel")
    vulture(F, roost, 76, 150, "t3_v5")
    F.plaque(roost, 110, "{g}'THE ROOST. OLD BIRDS ARE NOT PUT DOWN. OLD BIRDS ARE PUT HERE.'{/}")
    F.torch(roost, 44, 196); F.torch(roost, 372, 196)

    # ---------------------------------------------------------------- the dead letter room
    # every request for the key, in writing, as the notice says; handed to nobody, because the steward is not to be disturbed
    F.plaque(dead, 150, "{g}'REQUESTS FOR THE KEY: RECEIVED.'{/}^{g}'REQUESTS FOR THE KEY: ANSWERED.'{/}| The second shelf is empty. It has a label, and four hundred years of dust in the shape of nothing.")
    for k, x in enumerate((216, 256, 296)):
        X, Y = dead.p(x, NW)
        m.model(f"tablet_shelf_{k}", tablet_shelf(k), X, Y + 6, box=(-15, -6, 15, 0), kind="look",
                data={"id": "say", "text": "Four hundred years of requests for the key, filed in order of receipt.^The one on top is from the king.| It is marked {g}'PENDING'{/}."})
    X, Y = dead.p(150, 140)
    m.model("in_stool", hin.stool(0), X + 21, Y + 1, box=(-4, -5, 4, 0))
    m.model("tomb_desk", hin.table(1.6, 0.9, things='tablets', seed=8), X - 13, Y, box=(0, -13, 26, 0), kind="look",
            data={"id": "say", "text": "A clerk's desk. The clerk is not at it.^He went to hand a tablet to the steward, four hundred years ago, and the steward was not to be disturbed.| "
                                       "He is presumably still waiting. You did not pass him on the way in. You try not to think about that."})
    for k, (x, y) in enumerate(((120, 190), (200, 160), (290, 190), (60, 160))):
        X, Y = dead.p(x, y); m.model(f"tablets_{k}", tablets(3 + k, k), X, Y, box=(-4, -5, 4, 0))
    F.chest(dead, 270, 130, "t3_letters", "vessel")
    F.torch(dead, 100, 84); F.torch(dead, 40, 170)
    F.save()


if __name__ == "__main__":
    which = sys.argv[1:] or ["tomb_1", "tomb_2", "tomb_hi"]
    for name in which:
        globals()[name]()
