"""The Crypt of the First Watch, under the old shrine on the olive terraces: where the night
watch of Ashkel buried its own, and kept two things for the night the city would not wake.

  den    run     lamps   larder   .
  arms   walk    stair    beds  (beds)

The stair comes down from the shrine. West, along the watch's own walk, is the armoury, and the
blade behind a stone that has to be pushed. East is the dormitory, which is long, because the
watch was, and under every bed in it is the same thing: the key is at the far end, behind olive
roots only a blade cuts. North, through the locked door, the hall of lamps, a stone and a plate,
and enough light that nothing comes out; west of that the crawl, which is the way it goes about
under the floor, and at the end of that the room where it keeps what it takes, the bed all the
rest of it is under, and the Wakefire in its cage. The way back out of the den was bricked up long ago. The dream never heard about the
bricks.

The stair hall is on two levels: the locked door stands on a terrace, up a flight of steps. And
behind the dormitory is the watch's old larder, on no plan since something else found it: one way
in is the way that goes, through a hole at the foot of the dormitory wall; the other is
the larder's own stair, which comes up under the stone in the hall of lamps."""
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import kit
import dlook as L
import wild
import dprops
from forge import Model, M
from dkit import Floor, NW
from mapkit import RES

BED = (-8, -26, 8, 0)


def bed(F, rm, x, y, k, text, sleeper=True):
    F.look(f"crypt_bed_{k if sleeper else 'empty'}", dprops.stone_bed(sleeper, k), rm, x, y, BED, text)


def hole(F, rm, x, y, uid, extra=""):
    """A hole come up through the flags, no wider than an arm needs, and the arm."""
    X, Y = rm.p(x, y)
    o = F.m.model("reach_hole", dprops.reach_hole(), X, Y, box=None, shadow=False, lights=False)
    o["y"] -= 14; o["py"] -= 14                                     # (it lies on the floor: whoever stands by it is drawn over it)
    F.m.marker("enemy", X, Y, who="reach", id=uid, text="once out:s" + extra)


def rack(F, rm, x, text):
    X, Y = rm.p(x, NW)
    F.m.model("spear_rack", dprops.spear_rack(), X, Y + 2, box=(-13, -4, 13, 0), kind="look", data={"id": "say", "text": text}, shadow=False)


def sandals():
    """What has been going missing from under the beds, one at a time, for four hundred years."""
    import numpy as np
    m = Model()
    rng = np.random.default_rng(3)
    hide = [M('wood', 3.4), M('wood', 4.0), M('cedar', 3.6)]
    m.part()
    for k in range(16):
        a = rng.uniform(0, 6.283); r = rng.uniform(0, 0.42); z = 0.03 + 0.03 * (k // 4) + rng.uniform(0, 0.03)
        x, y = r * np.cos(a), r * 0.6 * np.sin(a)
        m.push(at=(x, y, z), rot=rng.uniform(0, 180))
        m.blob(0, 0, 0, 0.17, 0.075, 0.02, hide[k % 3], n=8, rings=3, seed=k)
        m.box(-0.02, -0.07, 0.01, 0.02, 0.07, 0.035, M('cedar', 2.6))
        m.pop()
    return m


def crypt():
    F = Floor("crypt", 5, 2, 'crypt', dungeon='crypt', label='B1', order=1, music='crypt', seed=141)
    stair = F.room("stair", 2, 1, name="The Watch Stair", opts="dim")
    walk = F.room("walk", 1, 1, name="The Watch Walk", opts="dim")
    arms = F.room("arms", 0, 1, name="The Armoury", opts="dim")
    beds = F.room("beds", 3, 1, 2, 1, name="The Long Sleep", opts="dim")
    lamps = F.room("lamps", 2, 0, name="The Hall of Lamps", opts="dim")
    run = F.room("run", 1, 0, name="The Crawl", opts="dim")
    den = F.room("den", 0, 0, name="Lost Property", opts="dim")
    den.mark = "mini"
    larder = F.room("larder", 3, 0, name="The Larder", opts="dim")
    larder.secret = True
    # (its own stair comes up under the stone in the hall of lamps: the watch stood a stone on it, and then lost the list of stones)
    F.link(3, 0, 'n', 'stairs', to="crypt", spawn="lamps_hatch", name="larder_stair")
    F.link(2, 1, 's', 'out', to="terraces", spawn="crypt", name="south")
    F.link(2, 1, 'w'); F.link(2, 1, 'e')
    F.link(1, 1, 'w')
    F.link(2, 1, 'n', 'lock', id="crypt_door")
    F.link(2, 0, 'w', 'bars', id="crypt_den", when="plate:crypt_plate", say="A weight drops somewhere in the wall.^To the west, bronze bars lift.")
    F.link(1, 0, 'w', 'bars', id="crypt_shut", when="flag:prequel_done", opts="shut:den")
    F.link(0, 1, 'n', 'bars', id="crypt_south", when="flag:item_wakefire")
    # the walk: a straight passage with a niche off it where the watch kept what it was not using
    walk.passage = True
    F.shape(walk, [(16, 92, 400, 164), (170, 48, 246, 92)])
    # the crawl: it goes round a pier of the living rock, the way something feeling its way would rather than a mason
    run.passage = True
    F.shape(run, [(16, 104, 150, 152), (104, 56, 150, 152), (104, 56, 312, 100), (266, 56, 312, 152), (266, 104, 400, 152)])
    # the larder: a store the watch walled up when something got into it, which was the wrong order to do it in
    F.shape(larder, [(96, 80, 320, 176), (56, 104, 360, 156), (168, 48, 248, 80)])
    F.burrow(beds, 410, "burrow_beds", "burrow_larder")
    F.lay()
    # the stair hall: the locked door stands on a terrace a tile above the floor, up a flight of steps
    F.platform(stair, 16, 48, 400, 88, h=16, steps=[(176, 240)], run=16)
    # feet, damp, and what the watch did to pass the time
    L.mat(F, stair, 184, 184, 48, 18, 'straw', 'dust', 3, weave='stripe'); L.way(F, stair, [(208, 184), (208, 124)], 30, 4); L.damp(F, stair, 364, 184, 22, 12, 5); L.crack(F, stair, [(40, 124), (100, 160)], 6)
    L.way(F, arms, [(208, 56), (300, 150), (400, 128)], 24, 4); L.damp(F, arms, 90, 150, 26, 10, 5); L.litter(F, arms, 160, 134, 60, 8, 6, 'brick', 0.05); L.crack(F, arms, [(300, 100), (380, 130)], 7)
    L.way(F, beds, [(16, 128), (816, 128)], 30, 4); L.damp(F, beds, 260, 158, 40, 9, 5); L.damp(F, beds, 520, 150, 26, 8, 6); L.drift(F, beds, 402, 72, 34, 12, 7, 'earth', 2.6); L.crack(F, beds, [(620, 110), (700, 150)], 8)
    for x in (60, 116, 172, 244, 300, 356, 476, 532, 588, 660, 716, 772):                 # a mat by every bed, squared off
        L.mat(F, beds, x + 12, 66, 11, 18, 'carpet' if (x // 8) % 3 else 'lapis', 'dust', x, fringe=False, weave='stripe')
    L.drift(F, larder, 150, 150, 30, 9, 4, 'earth', 2.6); L.litter(F, larder, 220, 160, 70, 14, 5, 'pale', 0.06); L.damp(F, larder, 300, 140, 22, 10, 6)
    L.board(F, walk, 184, 78); L.way(F, walk, [(16, 128), (400, 128)], 28, 4); L.damp(F, walk, 90, 146, 30, 8, 5)
    L.drift(F, run, 208, 92, 40, 9, 4, 'earth', 2.6); L.drift(F, run, 356, 140, 28, 8, 5, 'earth', 2.6); L.damp(F, run, 60, 140, 26, 9, 6)
    L.medal(F, lamps, 208, 98, 25, 'moon', 4)
    for k, (x, y) in enumerate(((60, 150), (150, 196), (266, 196), (356, 150))):
        L.soot(F, lamps, x, y + 2, 13, 5 + k)
    L.way(F, lamps, [(208, 208), (208, 130)], 26, 9); L.damp(F, lamps, 52, 190, 22, 9, 10)
    for k, (x, y, r) in enumerate(((60, 110, 26), (352, 204, 28), (300, 70, 30), (120, 196, 26), (380, 120, 16))):
        L.drift(F, den, x, y, r, 8, 4 + k, 'dust', 2.2)
    L.litter(F, den, 208, 150, 60, 24, 9, 'pale', 0.05); L.crack(F, den, [(120, 70), (150, 124)], 10); L.crack(F, den, [(270, 130), (340, 170)], 11)
    F.bake()
    m = F.m

    # ---------------------------------------------------------------- the stair
    for (x, y) in ((120, 112), (296, 112), (120, 184), (296, 184)):
        F.pillar(stair, x, y)
    F.torch(stair, 44, 84); F.torch(stair, 372, 84)
    F.plaque(stair, 110, "{g}'HERE LIES THE FIRST WATCH OF ASHKEL, WHO STAYED AWAKE SO THE CITY COULD SLEEP.'{/}^"
                         "{g}'IF THE CITY SLEEPS AND WILL NOT WAKE: TAKE THE BLADE. TAKE THE FLAME. WE HAVE KEPT BOTH.'{/}^"
                         "Underneath, smaller: {g}'WIPE YOUR FEET.'{/}")
    rack(F, stair, 312, "The First Watch's spears, racked for the night.^The bronze has gone green, and the shafts would not survive being picked up.| "
                        "One is missing. Somebody signed for it, presumably.")
    F.chest(stair, 350, 68, "crypt_map", "map_crypt")
    F.set(stair, 'roster', 74, None, "The duty board of the First Watch, in clay, ruled in rows.^Every name on it is marked present.| Nobody has had the authority to wipe it.")
    F.set(stair, 'bell', 262, 64, "The alarm bell of the First Watch.^Somebody has pulled a sock over the clapper. Just the one.| It was done on somebody's watch. The board does not say whose.")
    for (x, y) in ((40, 198), (56, 202), (376, 120)):
        kit.pot(m, *stair.p(x, y))

    # ---------------------------------------------------------------- the armoury: the blade, behind a stone
    # the watch walled its blade into the corner of the room and left one way in, with a stone in it
    F.partition(arms, 16, 120, 120, h=1.2)
    F.partition(arms, 136, 240, 120, h=1.2)
    F.partition_ns(arms, 240, 48, 120, h=1.2)
    F.block(arms, 128, 116, "crypt_block")
    F.bigchest(arms, 60, 84, "crypt_sword", "sword")
    F.plaque(arms, 300, "{g}'THE WATCH KEEPS ITS BLADE BEHIND STONE.'{/}^{g}'A WATCHMAN WHO CANNOT SHIFT THE STONE IS NOT READY FOR THE BLADE.'{/}^"
                        "Scratched underneath, by someone less patient: {g}'JUST PUSH IT, IDDIN.'{/}")
    rack(F, arms, 366, "Empty hooks, and the outline of a round shield in four hundred years of dust.^A clay label hangs where it hung: {g}'LENT TO THE TEMPLE. BRING IT BACK.'{/}")
    F.torch(arms, 372, 190); F.torch(arms, 268, 84); F.torch(arms, 36, 190)
    F.set(arms, 'pegs', 334, None, "Pegs for the helmets, with a name over each.^One is empty. Over it, in a clerk's hand: {g}'OFF SICK.'{/}| That was four hundred years ago. They are holding it for him.", 2)
    F.set(arms, 'stacked_spears', 84, 203, None, 'red'); F.set(arms, 'stacked_spears', 296, 203, None, 'red')
    for (x, y) in ((200, 200), (216, 204), (384, 200)):
        kit.pot(m, *arms.p(x, y))

    # ---------------------------------------------------------------- the dormitory: the key, the roots, the beds
    # the far end of the long room was walled off as a store; something keeps things there now, and
    # the olive trees up the hill have grown a door across the only way in
    F.partition(beds, 120, 240, 176, h=1.2)
    F.partition(beds, 288, 816, 176, h=1.2)
    F.partition_ns(beds, 112, 150, 208, h=1.2)
    F.roots(beds, 240, 288, 176, "crypt_roots",
            "Olive roots, come down through the roof looking for water and settled for a doorway.^They are as thick as your arm.| "
            "You could cut through them, if you had anything sharper than an opinion.")
    watch = "A watchman of the First Watch, off duty.^Four hundred years, and he has not once been late back."
    gone = "~~In the dream the bed is empty, and warm.^Wherever the First Watch goes at night, they don't take the stairs."
    bed(F, beds, 60, 84, 0, watch + gone)
    bed(F, beds, 116, 84, 1, "He was buried with his helmet on.^Regulations." + gone)
    bed(F, beds, 172, 84, 2, "Somebody left this one a cup of beer.^Somebody has drunk it.| You do not look under the bed. Nobody ever has. That is how it has lasted." + gone)
    bed(F, beds, 244, 84, 3, watch + gone)
    bed(F, beds, 300, 84, 4, "This one is smiling.^It is the smile of a man whose relief turned up on time, once, and he never got over it." + gone)
    bed(F, beds, 356, 84, 0, "The last bed is empty, and made.^They are expecting somebody.| You decide not to work out who.", sleeper=False)
    F.chest(beds, 376, 200, "crypt_key", "key")
    # under five of the beds: an arm. (None where a torch burns: it will not put its hand in the light.) The one under
    # the third bed puts him out in the larder, which is one way of finding the larder.
    for k, (x, extra) in enumerate(((172, " to:burrow_larder"), (300, ""), (476, ""), (588, ""), (716, ""))):
        X, Y = beds.p(x, 87)
        m.marker("enemy", X, Y, who="reach", id=f"crypt_r{k}", text="once out:s" + extra)
    # ...and one that has come up through the floor of the store, by the key
    hole(F, beds, 318, 206, "crypt_r5")
    for k, (x, y) in enumerate(((150, 200), (316, 190), (220, 204))):
        kit.bones(m, *beds.p(x, y), k)
    F.torch(beds, 36, 190); F.torch(beds, 372, 120); F.torch(beds, 788, 120); F.torch(beds, 600, 150)
    # ...and the far half of it: more of the watch, and what is kept at the end of the store
    bed(F, beds, 476, 84, 1, "This one has his boots on.^He meant to be up early." + gone)
    bed(F, beds, 532, 84, 2, "A watchman, and beside him a second, smaller pillow.^There is a dent in it the size of a cat.| There is no cat. You look." + gone)
    bed(F, beds, 588, 84, 3, watch + gone)
    bed(F, beds, 660, 84, 4, "Somebody carved a tally on the foot of this bed. Nights on duty.^It stops, and under it, in a different hand: {g}'RELIEVED.'{/}" + gone)
    bed(F, beds, 716, 84, 0, "He is holding a lamp with no oil in it.^Nobody has had the heart to take it off him. You are not going to be the first." + gone)
    bed(F, beds, 772, 84, 1, "The last sleeper in the row has turned his face to the wall.^Four hundred years of other people's snoring will do that." + gone)
    F.chest(beds, 792, 200, "crypt_hoard", "shekels:30")
    hole(F, beds, 720, 204, "crypt_r6")
    for k, (x, y) in enumerate(((456, 200), (600, 196), (740, 204))):
        kit.bones(m, *beds.p(x, y), k + 1)
    for (x, y) in ((430, 150), (446, 154), (800, 150)):
        kit.pot(m, *beds.p(x, y))
    for (x, y) in ((40, 196), (56, 200)):
        kit.pot(m, *beds.p(x, y))

    F.set(beds, 'pegs', 208, None, "The watch's cloaks, on pegs, in order of rank.^The moths went up through the ranks in the same order.", 0)
    F.set(beds, 'pegs', 624, None, "The watch's lanterns, on pegs, all of them out.^You put your hand on the last one. It is warm.| You take your hand off it.", 1)
    F.set(beds, 'roots_down', 440, None, None, 1); F.set(beds, 'roots_down', 330, None, None, 2, 1.0, 1.1)

    # ---------------------------------------------------------------- the larder, and the only way into it
    F.burrow_floor(larder, 150, 140, "burrow_larder", "burrow_beds")
    F.chest(larder, 286, 112, "crypt_larder", "shekels:40")
    # (the heap is where everything it takes ends up, his shekels with it: the game knows what to say about it)
    m.model("crypt_sandals", sandals(), *larder.p(230, 150), box=(-8, -6, 8, 0), kind="look", data={"id": "under_hoard"})
    for k, (x, y) in enumerate(((120, 100), (300, 160), (200, 96), (90, 140), (330, 128), (250, 168))):
        kit.bones(m, *larder.p(x, y), k)
    for k, (x, y) in enumerate(((110, 162), (306, 92))):
        kit.urn(m, *larder.p(x, y), k + 1)
    for (x, y) in ((70, 112), (346, 150), (130, 88)):
        kit.pot(m, *larder.p(x, y))
    # the heap is the end of its run: an arm lives in it
    X, Y = larder.p(214, 152)
    m.marker("enemy", X, Y, who="reach", id="crypt_r9", text="once out:s")

    # ---------------------------------------------------------------- the watch walk, and the crawl
    F.torch(walk, 60, 100); F.torch(walk, 356, 100)
    rack(F, walk, 208, "The spare spears, in the niche where the watch kept what it was not using.^Also in the niche: a stool, a gaming board scratched on the floor, and four hundred years of somebody else's turn.")
    for (x, y) in ((182, 70), (234, 72)):
        kit.pot(m, *walk.p(x, y))
    kit.bones(m, *walk.p(300, 150), 1)
    F.set(walk, 'hanging', 112, 93, None, 'red', 'bars'); F.set(walk, 'hanging', 304, 93, None, 'red', 'bars')
    F.set(run, 'roots_down', 208, None, None, 0, 1.6, 1.2)
    F.torch(run, 126, 64); F.torch(run, 290, 64)
    hole(F, run, 208, 82, "crypt_r7"); hole(F, run, 356, 130, "crypt_r8")
    for k, (x, y) in enumerate(((120, 140), (240, 90), (300, 70))):
        kit.bones(m, *run.p(x, y), k)

    # ---------------------------------------------------------------- the hall of lamps
    for (x, y) in ((104, 96), (312, 180), (104, 180)):
        F.pillar(lamps, x, y)
    for (x, y) in ((60, 150), (150, 196), (266, 196), (356, 150)):
        F.torch(lamps, x, y, light=3.8)
    # (under the stone, where it has stood for four hundred years: the head of the larder stair)
    F.hatch(lamps, 240, 170, "crypt_hatch", "crypt", "larder_stair", "lamps_hatch", w=20, d=14)
    F.block(lamps, 240, 168, "crypt_block2")
    F.plate(lamps, 176, 136, "crypt_plate")
    F.brazier(lamps, 152, 84, uid="crypt_l0"); F.brazier(lamps, 264, 84, uid="crypt_l1")
    F.plaque(lamps, 208, "{g}'TWO FIRES, FOR THE TWO HALVES OF THE NIGHT.'{/}^{g}'LIGHT BOTH, AND THE WATCH WILL REMEMBER YOU IN ITS WILL.'{/}")
    # what the watch left in its will
    F.partition_ns(lamps, 312, 48, 112)
    F.bars(lamps, 358, 118, "crypt_alcove", "lit:crypt_l0,crypt_l1", w=5.25, say="Both fires burn. In the corner, bars lift.^The watch keeps its word.")
    F.chest(lamps, 358, 92, "crypt_vessel", "vessel")
    F.set(lamps, 'hanging', 66, None, None, 'red', 'bars'); F.set(lamps, 'hanging', 284, None, None, 'red', 'bars')
    # four lamps, and nothing comes out where there is light: the moths that come to them are only there for a dreamer
    # the jackals: five in the long sleep, two in the larder, two in the crawl, two in the hall of lamps
    F.enemy(beds, "jackal", 180, 196, "crypt_j0"); F.enemy(beds, "jackal", 264, 192, "crypt_j1"); F.enemy(beds, "jackal", 330, 198, "crypt_j2")
    F.enemy(beds, "jackal", 520, 196, "crypt_j5"); F.enemy(beds, "jackal", 690, 194, "crypt_j6")
    F.enemy(larder, "jackal", 250, 140, "crypt_j9"); F.enemy(larder, "jackal", 196, 110, "crypt_j10")
    F.enemy(run, "jackal", 208, 80, "crypt_j7"); F.enemy(run, "jackal", 290, 130, "crypt_j8")
    F.enemy(lamps, "jackal", 110, 150, "crypt_j3"); F.enemy(lamps, "jackal", 300, 120, "crypt_j4")
    F.enemy(lamps, "moth", 210, 184, "crypt_m0"); F.enemy(lamps, "moth", 60, 100, "crypt_m1")

    # it is always a little damp down here, and what is damp gets up at night
    m.marker("mist", 0, 0, who="low"); wild.mist_sprites(RES)
    # ---------------------------------------------------------------- lost property: the bed all the rest of it is under
    for (x, y) in ((92, 132), (324, 132), (128, 190), (288, 190)):
        F.pillar(den, x, y)
    F.partition_ns(den, 164, 48, 106)
    F.partition_ns(den, 244, 48, 106)
    F.bars(den, 208, 110, "crypt_cage", "flag:dead_crypt_mother", w=4.5)
    F.bigchest(den, 208, 92, "crypt_fire", "wakefire")
    X, Y = den.p(208, NW)
    m.model("plaque", dprops.plaque(), X, Y + 1, box=None, shadow=False)
    m.light(X, Y + 30, 3.4, (1.0, 0.72, 0.38), 0.55, h=0.7)                  # what is still burning in the chest
    # the way out that was bricked up: there when awake, not there asleep
    F.partition(den, 176, 240, 184, h=1.2, layer=1)
    F.partition_ns(den, 176, 182, 208, layer=1)
    F.partition_ns(den, 232, 182, 208, layer=1)
    F.enemy(den, "underbed", 208, 148, "crypt_mother", once=True)
    # what it has had off the watch, in heaps
    F.look("crypt_sandals", sandals(), den, 64, 104, (-8, -6, 8, 0),
           "More sandals. Lefts.^And a helmet, a gaming piece, a great many spoons, and a tooth with a name scratched on it.| Everything that ever went under a bed in Ashkel, and was not there in the morning.")
    F.look("crypt_sandals", sandals(), den, 352, 200, (-8, -6, 8, 0),
           "A heap of single sandals, and on top of it one sock.^Nobody in Ashkel wears socks. You leave it exactly where it is.")
    for k, (x, y) in enumerate(((60, 80), (350, 96), (70, 196), (340, 196), (200, 160), (270, 120))):
        kit.bones(m, *den.p(x, y), k)
    for k, (x, y) in enumerate(((40, 120), (378, 180), (52, 172))):
        kit.urn(m, *den.p(x, y), k + 2)
    F.torch(den, 372, 84, light=3.6)
    for (x, y) in ((30, 66), (46, 62), (384, 196), (30, 200)):               # the watch's old jars: there is usually a little flame in one
        kit.pot(m, *den.p(x, y))
    F.save()


if __name__ == "__main__":
    crypt()
