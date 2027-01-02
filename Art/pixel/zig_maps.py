"""Inside the ziggurat of Ninhal: three floors of rooms under the summit where the god sleeps.

1F  the first hall and what opens off it: a block and a plate, a wall the dream does not have,
    a locked door, a chasm only moonlight crosses, and a vault that waits for the mirror shield.
    The stair to 2F stands on a terrace. West of the weighing room, behind a doorway somebody
    walled up, is a room that is on no plan; its own stair goes up to the counting room.
2F  the Halls of the Bull: a walk of fire to the key, the Bronze Herdsman and the Mirror Shield he
    keeps, and the bull's head that shuts the stair to anyone without a mirror.
3F  the High Halls: two sun discs for the last hall, three mouths for the Bull Key, the great door.
The summit (zig_3, temple_maps.py) is above them."""
import sys
import marks as mk
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
import town
import dlook as L
import kit
import dprops
from dkit import Floor


def gong(F, rm, x, uid):
    """A gong on a room's north wall, x pixels from the room's west side."""
    X, Y = rm.p(x, 48)
    F.m.model("gong_wall", dprops.gong_wall, X, Y + 1, box=(-8, -5, 8, 0), frames=3, names=["gong_wall", "gong_wall_a", "gong_wall_b"], still=True,
              kind="gong", data={"id": uid}, lights=False)


def beast(F, rm, x, y, kind, face):
    """One of Ninhal's beasts in glazed brick on a north wall, as long as a cart; y is the foot of the wall there, face 1 when it walks east (marks.py)."""
    F.m.model(f"mk_{kind}_{'e' if face > 0 else 'w'}", mk.glazed(kind, face), *rm.p(x, y), box=None, shadow=False)


def zig_1():
    # (not a block of rooms: the first hall with a wing either side, a processional way north to the stair hall, and from
    #  the stair hall a low passage west to the broken floor and a barred door east to the vault)
    F = Floor("zig_1", 4, 3, 'temple', dungeon='zig', label='1F', order=1, music='dungeon', seed=81)
    hall = F.room("hall", 2, 2, name="The First Hall")
    west = F.room("west", 1, 2, name="The Weighing Room")
    east = F.room("east", 3, 2, name="The Wall That Isn't")
    proc = F.room("proc", 2, 1, name="The Processional")
    stair = F.room("stair", 2, 0, name="The Stair Hall")
    low = F.room("low", 1, 0, name="The Low Passage")
    gap = F.room("gap", 0, 0, name="The Broken Floor")
    vault = F.room("vault", 3, 0, name="The Vessel Vault")
    twelfth = F.room("twelfth", 0, 2, name="The Twelfth Room")
    twelfth.secret = True
    F.link(1, 2, 'w', 'crack', id="z1_crack",
           text="A crack runs down the wall here, and a draught comes through it.^The draught smells of roast lamb.| "
                "It is a wall with something to hide, and it is not good at it. A cut will not shift it. Something with your whole weight behind it might.")
    F.link(0, 2, 'n', 'stairs', to="zig_2", spawn="count_hatch", name="twelfth")
    F.link(2, 2, 's', 'out', to="temple_yard", spawn="door", name="south")
    F.link(2, 2, 'w'); F.link(2, 2, 'e')
    F.link(2, 2, 'n', 'lock', id="z1_door")
    F.link(2, 1, 'n')
    F.link(2, 0, 'n', 'stairs', to="zig_2", spawn="south", name="top")
    F.link(2, 0, 'w')
    F.link(1, 0, 'w')
    F.link(2, 0, 'e', 'bars', id="z1_vault", when="disc:z1_disc", say="The disc takes the light and holds it.^To the east, bars lift.")
    F.corners(hall, 32)
    proc.passage = True
    F.shape(proc, [(160, 48, 256, 208), (112, 92, 160, 148), (256, 92, 304, 148)])
    low.passage = True
    F.shape(low, [(16, 96, 400, 160)])
    F.corners(vault, 32)
    F.shape(twelfth, [(96, 48, 320, 160), (96, 104, 400, 152)])
    F.lay()
    # the stair hall: the way up stands on a terrace a tile above the floor
    F.platform(stair, 16, 48, 400, 104, h=16, steps=[(168, 248)], run=16)
    F.carpet(hall, 196, 60, 24, 148, seed=1)
    F.carpet(stair, 196, 136, 24, 72, seed=2)
    F.carpet(twelfth, 180, 80, 56, 60, seed=7)
    F.carpet(proc, 196, 48, 24, 160, seed=4)
    F.dais(vault, 168, 96, 80, 52, seed=92)
    # what is let into the floors, and what the priests, the bulls and four hundred years have left on them
    L.medal(F, hall, 208, 136, 34, 'moon', 5)
    L.way(F, hall, [(16, 128), (172, 128)], 24, 5); L.way(F, hall, [(244, 128), (400, 128)], 24, 6)
    L.way(F, west, [(400, 128), (300, 130), (16, 128)], 24, 5)
    L.way(F, east, [(16, 128), (240, 128)], 24, 5)
    L.way(F, proc, [(208, 208), (208, 48)], 46, 5)
    L.mat(F, stair, 46, 170, 34, 22, 'lapis', 'gold', 4, weave='stripe'); L.way(F, stair, [(16, 128), (150, 130)], 24, 5); L.medal(F, stair, 350, 142, 25, 'star', 7)
    L.way(F, low, [(16, 128), (400, 128)], 30, 5)
    L.way(F, vault, [(16, 128), (160, 128)], 22, 5)
    L.way(F, twelfth, [(400, 128), (240, 128)], 20, 5)
    F.bake()
    # the processional: the way the bulls were brought up, a niche either side for whoever had to stand and watch
    F.torch(proc, 172, 84); F.torch(proc, 244, 84)
    for (x, y) in ((126, 140), (290, 140)):
        kit.pot(F.m, *proc.p(x, y), big=True)
    F.enemy(proc, "moth", 208, 150, "z1_m4")
    F.set(proc, 'hanging', 136, 93, None, 'red', 'bull'); F.set(proc, 'hanging', 280, 93, None, 'red', 'bull')
    # the low passage: four tiles of headroom, and something that likes it that way
    beast(F, low, 120, 97, 'bull', -1); beast(F, low, 208, 97, 'bull', -1); beast(F, low, 296, 97, 'bull', -1)      # (three of them, on their way west, as they have been for a thousand years)
    F.torch(low, 60, 104); F.torch(low, 356, 104)
    F.enemy(low, "moth", 150, 128, "z1_m5"); F.enemy(low, "moth", 270, 128, "z1_m6")
    # the first hall
    for (x, y) in ((120, 112), (296, 112), (120, 184), (296, 184)):
        F.pillar(hall, x, y)
    beast(F, hall, 104, 49, 'lion', 1); beast(F, hall, 312, 49, 'lion', -1)
    F.torch(hall, 44, 84); F.torch(hall, 372, 84)
    F.enemy(hall, "moth", 150, 150, "z1_m0"); F.enemy(hall, "moth", 270, 140, "z1_m1")
    F.set(hall, 'seated', 164, 66, "A ruler of Ashkel in black stone, his hands folded, and everything he built written down the front of his skirt.^It runs on round the back.| It does not mention any of it falling down.")
    F.set(hall, 'seated', 252, 66, "A ruler of Ashkel in black stone, his hands folded.^This one built nothing. He had the statue made anyway.| Where the buildings should be, it lists his meals.")
    F.set(hall, 'lamp_tree', 66, 203); F.set(hall, 'lamp_tree', 350, 203)
    # west: a block, a plate, and bars that lift on the map of the place
    F.partition_ns(west, 116, 48, 108)
    F.bars(west, 66, 108, "z1_bars", "plate:z1_plate;plate:z1_plate2", w=6.25, say="Two weights drop, somewhere in the wall, a night apart. The bronze bars lift.")
    F.chest(west, 66, 86, "z1_map", "map_zig")
    # one stone and two buttons. It is there for the waking, and it is there for a dreamer, and those are not the same stone:
    # asleep, it dreams that nobody ever moved it
    F.block(west, 240, 168, "z1_block", layer=1); F.block(west, 240, 168, "z1_block_d", layer=2)
    F.plate(west, 176, 136, "z1_plate"); F.plate(west, 304, 136, "z1_plate2")
    F.inlay(west, "z1_plate", (162, 128), (56, 128), (56, 112)); F.inlay(west, "z1_plate2", (304, 142), (304, 184), (82, 184), (82, 112))
    F.plaque(west, 240, "{g}'ONE STONE. TWO BUTTONS.'{/}^Under it, in a younger hand: {g}'IMPOSSIBLE.'{/}^And under that, in an older one: {g}'SLEEP ON IT.'{/}"
                        "~~{g}'ONE STONE. TWO BUTTONS.'{/}^The stone stands where it has always stood. It dreams that nobody ever moved it.")
    F.torch(west, 372, 84)
    F.enemy(west, "sentinel", 300, 100, "z1_s1", once=True)
    for (x, y) in ((40, 196), (56, 200), (376, 196)):
        kit.pot(F.m, *west.p(x, y))
    F.set(west, 'duck_weights', 190, 64, "The temple's weights, in polished stone, in the shape of ducks.^One you can lift. One takes two priests. The black one was made for weighing arguments.| Nobody has ever explained the ducks.")
    F.set(west, 'offering', 290, 64, None, 0); F.set(west, 'offering', 308, 63, None, 1)
    # east: a wall only the waking world has, and the key behind it
    F.partition_ns(east, 250, 48, 208, layer=1)
    F.chest(east, 330, 124, "z1_key", "key")
    beast(F, east, 150, 49, 'bull', 1); beast(F, east, 330, 49, 'dragon', -1)
    F.torch(east, 44, 84)
    F.enemy(east, "sentinel", 130, 150, "z1_s2", once=True)
    F.enemy(east, "moth", 180, 100, "z1_m2")
    F.set(east, 'little_bull', 150, 66, "A calf in bronze, no longer than your arm: the founder's sketch for the big one.^He was paid by weight.| You can see where that occurred to him.")
    F.set(east, 'lamp_tree', 376, 203)
    # the stair hall: two sentinels, the stair, and a sun disc waiting for somebody to hand it the moon
    for (x, y) in ((120, 150), (296, 150)):
        F.pillar(stair, x, y)
    F.torch(stair, 150, 84); F.torch(stair, 266, 84)
    F.enemy(stair, "sentinel", 70, 150, "z1_s3", once=True)
    F.enemy(stair, "sentinel", 346, 176, "z1_s4", once=True)
    F.chest(stair, 60, 186, "z1_fork", "fork_zig")
    F.set(stair, 'kettledrum', 96, 74, "The temple drum: a bull's hide over a bronze bowl you could bathe in.^It was beaten every noon, so that the priests would know when to stop having breakfast.")
    F.set(stair, 'seated', 48, 68)
    F.disc(stair, 350, "z1_disc")
    F.inlay(stair, "z1_disc", (350, 58), (386, 58), (386, 128), (398, 128))
    F.pool(stair, 350, 142, r=15)
    F.plaque(stair, 384, "{g}'NINHAL'S LAMP IS THE MOON. HIS FACE IS THE SUN.'{/}^{g}'HAND HIM HIS OWN LIGHT AND HE OPENS HIS HOUSE.'{/}^"
                         "The moon is on the floor, in a pool, through a hole in the roof. The sun is on the wall, and dull. Nothing is handing anything to anything.")
    # the broken floor: a chasm, a road of moonlight, and somebody's savings on the far side
    F.pit(gap, 150, 48, 290, 208, bridges=[[(296, 128), (240, 128), (240, 84), (196, 84), (196, 172), (144, 172)]], seed=57)
    F.chest(gap, 80, 124, "z1_coins", "shekels:30")
    beast(F, gap, 82, 49, 'lion', 1); beast(F, gap, 334, 49, 'dragon', -1)
    F.torch(gap, 372, 84); F.torch(gap, 44, 190)
    F.enemy(gap, "moth", 340, 170, "z1_m3")
    F.set(gap, 'rubble', 112, 74, "A piece of the ceiling.^It came down to see what had happened to the floor.", 0, 'brick')
    # the vault
    F.chest(vault, 208, 128, "z1_vessel", "vessel")
    for (x, y) in ((120, 110), (296, 110)):
        F.pillar(vault, x, y)
    beast(F, vault, 104, 49, 'dragon', 1); beast(F, vault, 312, 49, 'dragon', -1)
    F.torch(vault, 60, 180); F.torch(vault, 356, 180)
    # (the vault only opens to whoever carries the mirror, and whoever carries the mirror can deal with its doorkeeper)
    F.enemy(vault, "medusa", 208, 84, "z1_med", once=True)
    F.set(vault, 'seated', 160, 65); F.set(vault, 'seated', 256, 65)
    # the twelfth room: the plans show eleven. The plans were drawn by the priest who had this one built
    F.plaque(twelfth, 150, "{g}'THIS IS NOT A ROOM.'{/}^The temple's plans show eleven rooms on this floor. The plans were drawn by the priest who had this one built.| "
                           "It is a very comfortable not-a-room.")
    X, Y = twelfth.p(136, 120)
    F.m.model("offering_table_z", town.offering_table(4, food=True), X, Y, box=(-12, -7, 12, 0), kind="look",
              data={"id": "say", "text": "A table laid for one: roast lamb, dates, and a jar that is not lamp oil.^Somebody on the temple staff worked very hard for the right to do nothing in here.| "
                                         "The lamb is four hundred years old. You have smelled worse in the barracks."})
    for (x, y) in ((276, 76), (292, 72), (300, 148), (112, 150)):
        kit.pot(F.m, *twelfth.p(x, y), big=(x % 32 == 20))
    F.chest(twelfth, 268, 124, "z1_twelfth", "shekels:60")
    F.set(twelfth, 'pillows', 148, 78, "Cushions, eleven of them, and one with a dent in it the shape of a priest.^The temple's inventory lists them as lamp wicks.")
    F.torch(twelfth, 112, 84); F.torch(twelfth, 304, 84)
    F.save()


def zig_2():
    """2F, the Halls of the Bull: the walk of fire, the counting room, the store, the Herdsman and
    what he keeps, and the bull's head that shuts the stair to anyone without a mirror."""
    # (the bull walk is twice the length of any other hall; the Herdsman is up a stair of his own; the feed way runs east
    #  to the store, and the bull's gate sits on top of that)
    F = Floor("zig_2", 5, 3, 'temple', dungeon='zig', label='2F', order=2, music='dungeon', seed=91)
    land = F.room("landing", 2, 2, name="The Landing")
    walk = F.room("walk", 0, 2, 2, 1, name="The Bull Walk")
    feed = F.room("feed", 3, 2, name="The Feed Way")
    store = F.room("store", 4, 2, name="The Feed Store")
    count = F.room("count", 1, 1, name="The Counting Room")
    climb = F.room("climb", 2, 1, name="The Herdsman's Stair")
    herd = F.room("herd", 2, 0, name="The Herdsman's Hall")
    gate = F.room("gate", 4, 1, name="The Bull's Gate")
    oil = F.room("oil", 3, 1, name="The Oil Store")
    oil.secret = True
    herd.mark = "mini"
    F.link(2, 2, 's', 'stairs', to="zig_1", spawn="top", name="south")
    F.link(2, 2, 'w'); F.link(2, 2, 'e')
    F.link(3, 2, 'e')
    F.link(2, 2, 'n', 'lock', id="z2_door")
    F.link(2, 1, 'n')
    F.link(1, 2, 'n')
    F.link(4, 2, 'n', 'bars', id="z2_gate", when="flag:dead_z2_herdsman")
    F.link(4, 1, 'n', 'stairs', to="zig_hi", spawn="south", name="top")
    F.link(3, 2, 'n', 'crack', id="z2_crack",
           text="This stretch of wall was put up later than the rest, by somebody in a hurry.^It has cracked down the join. Lamp oil has been weeping through it for longer than the city has had a wall.| "
                "A cut will not shift it. Something with your whole weight behind it might.")
    F.corners(land, 32)
    F.corners(count, 32)
    climb.passage = True
    F.shape(climb, [(160, 48, 256, 208)])
    feed.passage = True
    F.shape(feed, [(16, 88, 400, 168), (150, 168, 266, 208), (168, 48, 248, 88)])
    F.shape(oil, [(104, 48, 312, 208)])
    F.lay()
    # the Herdsman's stair is one: a flight the whole width of it, up to his door
    F.platform(climb, 160, 48, 256, 112, h=16, steps=[(160, 256)], run=16)
    F.carpet(land, 196, 60, 24, 148, seed=1)
    F.carpet(herd, 196, 150, 24, 58, seed=2)
    F.dais(herd, 164, 52, 88, 50, seed=92)
    F.carpet(gate, 196, 152, 24, 56, seed=3)
    F.carpet(climb, 196, 146, 24, 62, seed=5)
    # the bulls' floor: the ruts they were walked in, the straw they were bedded on, and a lane of black stone in front of every mouth
    L.medal(F, land, 208, 136, 34, 'star', 5); L.way(F, land, [(16, 128), (172, 128)], 26, 5); L.way(F, land, [(244, 128), (400, 128)], 26, 6)
    L.way(F, walk, [(16, 150), (816, 150)], 34, 5)
    for y in (142, 160):
        L.rut(F, walk, [(30, y), (806, y)], 4, y)
    for k, x in enumerate((752, 688, 560, 496, 336, 272, 144, 80)):
        L.burn(F, walk, x, 57, 132, 26, 20 + k)
    L.way(F, count, [(208, 208), (208, 118)], 24, 6)
    L.way(F, feed, [(16, 128), (400, 128)], 30, 5)
    L.damp(F, feed, 208, 66, 20, 9, 9, True, 'gold')      # (the oil that weeps through the crack: it is what gives the crack away)
    L.way(F, store, [(16, 128), (208, 128), (208, 48)], 26, 5)
    L.medal(F, herd, 208, 144, 30, 'star', 5); L.burn(F, herd, 88, 57, 138, 28, 6); L.burn(F, herd, 328, 57, 138, 28, 7)
    L.rut(F, herd, [(40, 176), (376, 176)], 4, 8)
    L.burn(F, gate, 208, 151, 206, 40, 5)
    F.bake()
    m = F.m
    # the Herdsman's stair: his own way up, and his own opinion of visitors cut over the door at the top
    F.torch(climb, 172, 100); F.torch(climb, 244, 100)
    F.look("stele_herd", town.stele(1.3, 2), climb, 240, 190, (-5, -5, 5, 0),
           "{g}'ABOVE: THE HERDSMAN. HE DOES NOT RECEIVE.'{/}^{g}'HE HAS NOT RECEIVED SINCE THE BULLS WERE CAST. HE HAS BEEN TOLD THIS IS NOT THE SAME AS RECEIVING NOBODY.'{/}")
    # the feed way: jars down one side of it, in a bay of their own, and what lives on what is in them
    for (x, y) in ((166, 196), (184, 200), (202, 196), (220, 200), (238, 196), (252, 200)):
        kit.pot(m, *feed.p(x, y), big=(x % 36 == 22))
    F.torch(feed, 60, 96); F.torch(feed, 356, 96)
    F.set(feed, 'manger', 114, 103, "A manger, full.^The bulls are bronze. It has been filled every night for four hundred years, and every morning a priest has written down that none was eaten.| It is in the accounts under thrift.", 0)
    F.set(feed, 'hay', 292, 103, None, 0)
    F.enemy(feed, "moth", 120, 128, "z2_m4"); F.enemy(feed, "moth", 300, 128, "z2_m5")
    # the landing
    for (x, y) in ((120, 112), (296, 112), (120, 184), (296, 184)):
        F.pillar(land, x, y)
    F.torch(land, 44, 84); F.torch(land, 372, 84)
    F.plaque(land, 110, "{g}'THE BULLS OF NINHAL ARE WALKED AT DUSK, FED AT MIDNIGHT, AND NEVER, EVER PATTED.'{/}^Underneath, in a different hand: {g}'see the Herdsman about your fingers.'{/}")
    F.plaque(land, 306, "{g}'WEST, THE BULL WALK. WALK THE BULLS IN ORDER: THEY BREATHE IN ORDER.'{/}^{g}'A HERDSMAN COUNTS. A HERDSMAN WHO DOES NOT COUNT IS A SMELL.'{/}")
    F.enemy(land, "moth", 150, 150, "z2_m0"); F.enemy(land, "moth", 270, 140, "z2_m1")
    F.set(land, 'shovel', 78, 203, "A shovel, a bucket, and a notice.^{g}'THE BULLS ARE BRONZE. THE SHOVEL IS TRADITION.'{/}")
    F.set(land, 'hay', 336, 203, None, 0)
    # the bull walk: four mouths in the north wall, breathing in turn, and the key at the far end
    for k, x in enumerate((752, 688, 560, 496, 336, 272, 144, 80)):
        F.bullhead(walk, x, 56, f"z2_h{k + 1}", straight=True, phase=0.6 * k)
    F.chest(walk, 40, 136, "z2_key", "key")
    F.torch(walk, 372, 196); F.torch(walk, 36, 196); F.torch(walk, 460, 196); F.torch(walk, 788, 196)
    # the counting room, off the walk: what the temple was owed, and two things to stop you taking it
    F.chest(count, 208, 96, "z2_coins", "shekels:50")
    for (x, y) in ((120, 110), (296, 110)):
        F.pillar(count, x, y)
    beast(F, count, 324, 49, 'lion', -1)
    F.torch(count, 60, 180); F.torch(count, 356, 180)
    F.enemy(count, "sentinel", 120, 160, "z2_s1", once=True)
    F.enemy(count, "sentinel", 296, 160, "z2_s2", once=True)
    F.set(count, 'count_table', 156, 70, "What the city owes the temple, in clay tokens, sorted.^The small heap is sheep. The smaller one is goats.| The big one is promises.")
    F.set(count, 'offering', 262, 63, None, 0); F.set(count, 'seated', 74, 68)
    # (...and a third: a stair under the floor, which only shows itself when nobody is left to see who uses it)
    # (well off the line from the door to the chest: whoever comes in with the stick held must not go straight down it)
    F.hatch(count, 256, 152, "z2_hatch", "zig_1", "twelfth", "count_hatch", when="clear:count",
            say="The second sentinel comes apart.^A little to one side of the middle, a slab that has been pretending to be floor stops pretending.| "
                "A stair goes down. It is on no plan. Somebody counted very carefully who knew about it.")
    # the feed store: jars, moths, a sentinel, and a wall only the waking world keeps
    F.partition_ns(store, 280, 48, 208, layer=1)
    F.chest(store, 340, 128, "z2_vessel", "vessel")
    for (x, y) in ((40, 66), (56, 62), (72, 66), (40, 196), (56, 200), (120, 64), (136, 62), (152, 66), (248, 196)):
        kit.pot(m, *store.p(x, y), big=(x % 32 == 8))
    F.torch(store, 44, 130)
    F.set(store, 'hay', 96, 66, None, 0); F.set(store, 'hay', 370, 68, None, 0)
    F.set(store, 'manger', 146, 205, None, 1)
    F.plaque(store, 250, "{g}'THE STAIR TO THE HIGH HALLS. THE HERDSMAN KEEPS THE GATE. THE BULL KEEPS THE STAIR.'{/}^"
                         "{g}'THE BULL ASKS ONE QUESTION, AND THE QUESTION IS FIRE. ANSWER IN KIND.'{/}^Somebody has added: {g}'do NOT answer in kind unless you have been issued the shield.'{/}")
    F.enemy(store, "sentinel", 180, 150, "z2_s3", once=True)
    F.enemy(store, "moth", 120, 100, "z2_m2"); F.enemy(store, "moth", 330, 180, "z2_m3")
    # the Herdsman's hall: the keeper of the bulls, two of his herd in the wall, and the shield in its cage
    F.partition_ns(herd, 164, 48, 104)
    F.partition_ns(herd, 244, 48, 104)
    F.bars(herd, 208, 108, "z2_cage", "flag:dead_z2_herdsman", w=4.5)
    F.bigchest(herd, 208, 92, "z2_shield", "shield")
    F.bullhead(herd, 88, 56, "z2_hh1", herd=True); F.bullhead(herd, 328, 56, "z2_hh2", herd=True)
    for (x, y) in ((104, 150), (312, 150)):
        F.pillar(herd, x, y)
    F.torch(herd, 44, 196); F.torch(herd, 372, 196)
    F.enemy(herd, "herdsman", 208, 150, "z2_herdsman", once=True)
    # the bull's gate: the head that will not let anyone up the stair who cannot hand it its own fire
    F.partition(gate, 16, 188, 150, h=1.375)
    F.partition(gate, 228, 400, 150, h=1.375)
    F.bullhead(gate, 208, 150, "z2_bull")
    F.torch(gate, 60, 196); F.torch(gate, 356, 196)
    F.torch(gate, 150, 84); F.torch(gate, 266, 84)
    # (north of the head, where only somebody with the shield gets to: a thurifer on his round)
    F.enemy(gate, "thurifer", 118, 96, "z2_th1", once=True)
    # the oil store: walled up when the Herdsman was found to be drinking it. The chute from the high halls still works
    F.landing(oil, 208, 150, "chute")
    X, Y = oil.p(208, 132)
    m.model("sacks_oil", town.sacks(3), X, Y, box=None, kind="look", shadow=False,
            data={"id": "say", "text": "Sacks of chaff, under the mouth of the chute.^It was not kindness. The jars are worth more than whoever fell on them."})
    F.plaque(oil, 150, "{g}'LAMP OIL. KEEP FROM FLAME.'{/}^{g}'KEEP FROM THE HERDSMAN, WHO DRINKS IT.'{/}| The second line is in a different hand, and is underlined.")
    for (x, y) in ((120, 84), (136, 80), (152, 84), (264, 80), (280, 84), (296, 80), (120, 196), (296, 196), (136, 200)):
        kit.pot(m, *oil.p(x, y), big=(x % 32 == 24))
    F.chest(oil, 276, 132, "z2_oil", "shekels:80")
    F.torch(oil, 120, 150)
    F.save()


def zig_hi():
    """3F, the High Halls: two sun discs for the door of the last hall, three mouths for the Bull
    Key, and the great door under the summit."""
    # (smaller than the floors under it, as the ziggurat is: a long wing west to the two lights, a short one east to the
    #  mouths and the key over them, and the last stair straight up the middle)
    F = Floor("zig_hi", 4, 3, 'temple', dungeon='zig', label='3F', order=3, music='dungeon', seed=101)
    land = F.room("landing", 2, 2, name="The High Landing")
    lamp = F.room("lamp", 1, 2, name="The Lamp Way")
    west = F.room("west", 0, 2, name="The West Light")
    moon = F.room("moon", 0, 1, name="The Moon Room")
    last = F.room("last", 2, 1, name="The Last Stair")
    door = F.room("door", 2, 0, name="The Great Door")
    mouths = F.room("mouths", 3, 2, name="The Three Mouths")
    keyr = F.room("key", 3, 1, name="The Key Room")
    door.mark = "boss"
    F.link(2, 2, 's', 'stairs', to="zig_2", spawn="top", name="south")
    F.link(2, 2, 'w'); F.link(2, 2, 'e')
    F.link(1, 2, 'w')
    F.link(2, 2, 'n', 'bars', id="zh_bars", when="disc:zh_d1;disc:zh_d2", say="Both discs burn. The bars of the last hall lift.")
    F.link(2, 1, 'n')
    F.link(0, 2, 'n')
    F.link(3, 2, 'n', 'bars', id="zh_keybars", when="flag:zh_h1;flag:zh_h2;flag:zh_h3", say="The third mouth breaks. Above it, bars lift.")
    F.link(2, 0, 'n', 'stairs', to="zig_3", spawn="south", name="top", door='big', id="z2_bigdoor", need="door_z2_bigdoor")
    F.corners(land, 32)
    F.corners(keyr, 32)
    F.corners(door, 32)
    last.passage = True
    F.shape(last, [(144, 48, 272, 208)])
    lamp.passage = True
    F.shape(lamp, [(16, 100, 230, 156), (186, 60, 230, 156), (186, 60, 400, 104), (354, 60, 400, 156)])
    F.lay()
    # the great door stands on a terrace, at the head of a flight as broad as the door
    F.platform(door, 16, 48, 400, 108, h=16, steps=[(160, 256)], run=16)
    F.carpet(land, 196, 60, 24, 148, seed=1)
    F.carpet(door, 196, 140, 24, 68, seed=2)
    F.dais(keyr, 168, 96, 80, 52, seed=102)
    F.carpet(last, 196, 48, 24, 160, seed=6)
    # nearer the god, and nearer the sky: the moon in every floor, oil under the lamps, plaster under the holes
    L.medal(F, land, 208, 136, 34, 'moon', 5); L.way(F, land, [(16, 128), (172, 128)], 24, 5); L.way(F, land, [(244, 128), (400, 128)], 24, 6)
    L.way(F, lamp, [(16, 128), (208, 128), (208, 82), (376, 82), (376, 128), (400, 128)], 28, 5)
    L.medal(F, west, 312, 166, 27, 'star', 5); L.way(F, west, [(400, 128), (320, 130)], 24, 6)
    L.medal(F, moon, 56, 150, 25, 'star', 5); L.way(F, moon, [(208, 208), (208, 130)], 24, 8)
    L.way(F, last, [(208, 208), (208, 48)], 40, 5)
    L.burn(F, mouths, 104, 57, 140, 30, 5); L.burn(F, mouths, 312, 57, 140, 30, 6); L.burn(F, mouths, 208, 109, 196, 34, 7); L.way(F, mouths, [(16, 128), (70, 134)], 24, 8)
    L.way(F, keyr, [(208, 208), (208, 150)], 24, 5)
    L.way(F, door, [(208, 208), (208, 140)], 30, 5)
    F.bake()
    m = F.m
    # the oil chute: how the lamps of the high halls were filled from the store below. It still goes where it went
    F.drop(land, 320, 88, 352, 112, "zig_2", "chute", seed=103)
    F.plaque(land, 336, "{g}'OIL CHUTE. JARS ONLY.'{/}^{g}'NOT ACOLYTES.'{/}| Under it, cut deeper: {g}'NOT ACOLYTES AGAIN.'{/}")
    # the last stair: broad, carpeted, a pillar either side, and nobody on it but what was left to mind it
    for (x, y) in ((160, 110), (256, 110), (160, 176), (256, 176)):
        F.pillar(last, x, y)
    F.torch(last, 156, 84); F.torch(last, 260, 84)
    F.enemy(last, "medusa", 208, 84, "zh_med1", once=True)
    # the lamp way: it steps up and over, the way the wall behind it does
    beast(F, lamp, 128, 101, 'dragon', -1); beast(F, lamp, 246, 61, 'dragon', -1)
    F.torch(lamp, 60, 108); F.torch(lamp, 300, 68)
    F.enemy(lamp, "moth", 120, 128, "zh_m3"); F.enemy(lamp, "moth", 290, 84, "zh_m4")
    # (and the glass they lit the lamps with, at the far end of it, looking down the whole length)
    F.enemy(lamp, "glass", 58, 114, "zh_glass1", once=True)
    # the landing
    for (x, y) in ((120, 112), (296, 112), (120, 184), (296, 184)):
        F.pillar(land, x, y)
    F.torch(land, 44, 84); F.torch(land, 372, 84)
    F.plaque(land, 110, "{g}'TWO FACES OF THE SUN KEEP THE LAST HALL. NEITHER HAS SEEN THE MOON IN YEARS.'{/}^{g}'THREE MOUTHS KEEP THE KEY. ALL THREE HAVE SEEN YOU.'{/}")
    F.enemy(land, "sentinel", 120, 150, "zh_s1", once=True)
    F.set(land, 'star_table', 164, 74, "Where the priests did their sums: the sky in clay, and a bronze tube on three legs to check it against.^You put your eye to the tube. A moth the size of the moon looks back at you.| It is in the tube.")
    F.set(land, 'lamp_tree', 66, 203)
    # the west light: a pool, a disc, and a pit between
    # the moon comes down on one side of a wall and the sun hangs on the other: two mirrors on stones, to be stood where the
    # light has to turn, and one of them is facing the wrong way
    F.disc(west, 120, "zh_d1")
    F.pool(west, 312, 166, r=15)
    # two suns, and a gate two rooms away that waits for both of them: their lines run side by side out of the door, along the
    # passage and up to it (World/Inlay.cs)
    F.inlay(west, "zh_d1", (120, 56), (120, 100), (376, 100), (376, 132), (416, 132)); F.inlay(west, "zh_d2", (208, 50), (208, 90), (386, 90), (386, 124), (416, 124))
    F.inlay(moon, "zh_d2", (180, 88), (208, 88), (208, 222))
    F.inlay(lamp, "zh_d1", (0, 132), (212, 132), (212, 90), (372, 90), (372, 132), (416, 132)); F.inlay(lamp, "zh_d2", (0, 124), (204, 124), (204, 82), (380, 82), (380, 124), (416, 124))
    F.inlay(land, "zh_d1", (0, 132), (80, 132), (80, 92), (190, 92), (190, 56)); F.inlay(land, "zh_d2", (0, 124), (72, 124), (72, 84), (182, 84), (182, 56))
    F.partition_ns(west, 212, 112, 208)
    F.mirror(west, 280, 136, "zh_m1", 'ne'); F.mirror(west, 168, 152, "zh_m2", 'nw')
    F.torch(west, 372, 196); F.torch(west, 36, 196)
    F.enemy(west, "moth", 240, 150, "zh_m0"); F.enemy(west, "moth", 300, 100, "zh_m1")
    F.enemy(west, "sentinel", 280, 160, "zh_s2", once=True)
    F.enemy(west, "thurifer", 330, 104, "zh_th1", once=True)
    F.set(west, 'seated', 372, 66, "A priest of Ninhal in black stone, his face turned up to the hole in the ceiling.^They moved the hole.")
    F.plaque(west, 262, "{g}'LIGHT GOES STRAIGHT. MIRRORS DO NOT.'{/}^{g}'PUSH THEM. TURN THEM. DO NOT LOOK INTO THEM.'{/}| Somebody has looked into them. He has drawn himself underneath, with a much better chin.")
    # the moon room: the pool is across a drop that only a dreamer's road crosses
    F.pit(moon, 96, 48, 176, 208, bridges=[[(182, 128), (90, 128)]], seed=61)
    F.disc(moon, 56, "zh_d2")
    F.pool(moon, 56, 150, r=15)
    F.torch(moon, 372, 84); F.torch(moon, 372, 196)
    F.enemy(moon, "moth", 330, 150, "zh_m2")
    beast(F, moon, 312, 49, 'lion', -1)      # (what the scaffold is for)
    F.set(moon, 'scaffold', 300, 62, "Scaffolding, a bucket of lime, and a ladder one rung short.^The work order is nailed to the pole: {g}'MAKE GOOD THE WALL.'{/}| It is dated before the wall.", 0)
    # the three mouths: all three look at whoever comes in, and all three have to be answered
    F.bullhead(mouths, 104, 56, "zh_h1"); F.bullhead(mouths, 312, 56, "zh_h3")
    F.bullhead(mouths, 208, 108, "zh_h2")
    F.partition(mouths, 136, 188, 108, h=1.375); F.partition(mouths, 228, 280, 108, h=1.375)
    for (x, y) in ((104, 170), (312, 170)):
        F.pillar(mouths, x, y)
    F.torch(mouths, 44, 196); F.torch(mouths, 372, 196)
    # the key room
    F.chest(keyr, 208, 128, "z2_bigkey", "bigkey")
    for (x, y) in ((120, 110), (296, 110)):
        F.pillar(keyr, x, y)
    beast(F, keyr, 104, 49, 'dragon', 1); beast(F, keyr, 312, 49, 'dragon', -1)
    F.torch(keyr, 60, 180); F.torch(keyr, 356, 180)
    F.enemy(keyr, "medusa", 208, 80, "zh_med2", once=True)
    # the great door
    for (x, y) in ((120, 150), (296, 150)):
        F.pillar(door, x, y)
    F.torch(door, 150, 84); F.torch(door, 266, 84)
    F.enemy(door, "sentinel", 70, 160, "zh_s3", once=True)
    F.enemy(door, "sentinel", 346, 160, "zh_s4", once=True)
    F.enemy(door, "thurifer", 208, 96, "zh_th2", once=True)
    F.set(door, 'seated', 104, 66); F.set(door, 'seated', 312, 66)
    F.set(door, 'lamp_tree', 66, 203); F.set(door, 'lamp_tree', 350, 203)
    F.save()


if __name__ == "__main__":
    for w in sys.argv[1:] or ["zig_1", "zig_2", "zig_hi"]:
        globals()[w]()
