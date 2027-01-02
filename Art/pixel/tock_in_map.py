"""Inside the sea cliff: where the Tock live and work. Eight rooms, each its own screen.
They build by daylight, and wind each other at sunup. There has not been a sunup for forty nights, so every one of them has run down and stands where it
stopped, in the middle of what it was doing; and the boiler is out. What is wound goes on from the word it had got to, and what is lit goes.
From the beach into the Front Hall; east of it the Foundry Floor, with the great boiler; up its stair the Counting House, with the works' own clock, and west of that the Flues;
east again the Belt Room (a floor that goes, over a drop: which way, a crank says), then the Guardroom (three of the guard, three marks on the floor, so
many turns each); up its stair the Shaft, which nobody crosses but on springs; and over it the Drawing Loft, with the oldest of them in it, from where a
chute goes straight back down to the Foundry Floor.
What goes by steam or by winding is World/Works.cs; the machines themselves are tock_kit.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import dkit
import dlook
import forge
import ground
import hin
import kit
import tock_kit as tk
from dkit import CW, CH, NW, SW, EW
from forge import hash2

NAME, OUT = "tock_in", "cliffs"
FIRE = (1.0, 0.64, 0.32)
DROP = (144, 272)                       # the Belt Room's drop: from where to where (the room's own pixels)
BELT = (128, 80, 288, 112)              # ...and the strip of moving floor that goes over it
START = 104                             # the Guardroom: where the three of them start from, and how far a turn takes them: one plate of the floor
PACE = 32
DROP_F = (128, 48, 352, 176)                                                       # the drop in the Flues, the tops of the chimneys in it, and the seven gratings, from the door to the far side
CHIMNEYS = ((288, 120, 320, 144), (288, 64, 320, 88), (224, 64, 256, 88), (160, 64, 192, 88), (160, 120, 192, 144))
GRATES = ((368, 141), (304, 141), (304, 85), (240, 85), (176, 85), (176, 141), (112, 141))
STEAM = "tk_steam"

ground.RAMPS.setdefault('works', forge.hexes('#17151f', '#292634', '#3d3946', '#545059', '#6e686d', '#8c8580', '#b0a898'))
ground.SURF['works'] = 'i'          # (riveted plate: his feet ring on it)
ground.RAMPS.setdefault('iron', forge.RAMPS['iron'])
ground.RAMPS.setdefault('bronze', forge.RAMPS['bronze'])


class Foundry(hin.House):
    """A house's rooms with a floor of riveted plate."""

    def floor_look(self, T, rm, sd, whole, fx, fy, fw, fh):
        if rm.look.get('floor') != 'plate':
            return super().floor_look(T, rm, sd, whole, fx, fy, fw, fh)
        ox, oy = rm.look.get('off', (0, 0)); S = PACE
        X, Y = T.xx - rm.ox - ox, T.yy - rm.oy - oy
        i, j = np.floor_divide(X, S), np.floor_divide(Y, S); a, b = np.mod(X, S), np.mod(Y, S)
        h = hash2(i, j, sd + 11)
        tone = 3.0 + (h - 0.5) * 0.7
        tread = h > 0.62                                             # (one in three is tread plate: short strokes, this way and that)
        q = np.mod(a + np.where(np.mod(np.floor_divide(b, 4), 2) == 0, 0, 4), 8)
        stroke = tread & (a > 3) & (a < S - 4) & (b > 3) & (b < S - 4) & (np.mod(b, 4) == 1) & (q < 3)
        tone = np.where(stroke, tone + 0.9, tone)
        tone = np.where((a == 0) | (b == 0), tone + 0.8, tone)
        hgt = np.where(stroke, 0.7, 0.4)
        seam = (a == S - 1) | (b == S - 1)
        tone = np.where(seam, 0.9, tone); hgt = np.where(seam, 0.0, hgt)
        for (ra, rb) in ((3, 3), (S - 6, 3), (3, S - 6), (S - 6, S - 6)):      # (a rivet at each corner, two pixels, lit on top)
            head = (a >= ra) & (a < ra + 2) & (b >= rb) & (b < rb + 2)
            tone = np.where(head, np.where(b == rb, 5.4, 3.6), tone); hgt = np.where(head, 1.0, hgt)
            under = (a >= ra) & (a < ra + 2) & (b == rb + 2)
            tone = np.where(under, tone - 1.0, tone)
        T.put(whole, 'works', tone, hgt)
        E = dlook.room_patch(T, rm); fm = dlook.floor_of(E, rm); e = dlook.inside(fm)
        if int(e.max()) >= 22:
            dlook._course(E, fm & (e <= 6), 'bronze', 2.4, 24, sd + 1, ns=dlook._runs(E, fm), jitter=0.3, joint=-1.0)
            E.put(fm & (e == 7), 'works', 0.9, 0.0)
        return True


    def chimneys(self, rm, drop, tops, seed):
        """A drop, and the tops of chimneys standing up out of it (all in the room's own pixels): each is ground, and everything between them is not."""
        import region_art as G
        m = self.m; (x0, y0, x1, y1) = drop; X0, Y0 = rm.p(x0, y0); w, h = x1 - x0, y1 - y0
        G.chasm(self.g, X0, Y0, w, h, seed=seed, stone='stone')
        m.ground_n[Y0:Y0 + h, X0:X0 + w] = (128, 128, 255, 1)
        m.ground_n[Y0 + 3:Y0 + h - 3, X0 + 1:X0 + w - 1] = (128, 128, 255, 3)       # (a three: there is no bottom to it)
        cols, rows = w // dkit.PIT, h // dkit.PIT; hole = np.ones((rows, cols), bool)
        for k, (a0, b0, a1, b1) in enumerate(sorted(tops, key=lambda q: q[3])):     # (the far ones first: the near ones stand in front of them)
            deep = min(76, y1 - 2 - b1); X, Y = rm.p((a0 + a1) // 2, b1 + deep)
            m.set_into_ground(tk.flue((a1 - a0) / 16.0, (b1 - b0) / 16.0, deep / 16.0, seed=k), X, Y)
            hole[(b0 - y0) // dkit.PIT:(b1 - y0) // dkit.PIT, (a0 - x0) // dkit.PIT:(a1 - x0) // dkit.PIT] = False
        for r in range(rows):
            c = 0
            while c < cols:
                if not hole[r, c]: c += 1; continue
                c0 = c
                while c < cols and hole[r, c]: c += 1
                m.solid(X0 + c0 * dkit.PIT, Y0 + r * dkit.PIT, X0 + c * dkit.PIT, Y0 + (r + 1) * dkit.PIT, 0, "pit")


LOOK = dict(plaster=('brick', 3.3), dado=('iron', 2.6), band=('lines', 'bronze', 3.6), floor='plate', foot='stone', beams=False)


def build():
    F = Foundry(NAME, 4, 3, music="tock", seed=47)
    P = F.porch

    # ================================================================ the plan
    hall = F.chamber("tk_hall", 0, 2, "The Front Hall", 64, 400, 48, 176, more=[P(176)], hang=[(23.0, 'niche')], **LOOK)
    flo = F.chamber("tk_floor", 1, 2, "The Foundry Floor", 16, 400, 48, 176, hang=[(15.8, 'niche')], **LOOK)
    belts = F.chamber("tk_belts", 2, 2, "The Belt Room", 16, 400, 48, 176, hang=[(4.5, 'niche'), (17.9, 'niche')], **LOOK)
    guard = F.chamber("tk_guard", 3, 2, "The Guardroom", 16, 400, 48, 176, hang=[(3.0, 'niche'), (22.8, 'niche')], off=(START % PACE - PACE // 2, 16), **LOOK)
    count = F.chamber("tk_count", 1, 0, "The Counting House", 64, 352, 48, 176, hang=[], more=[(16, 112, 64, 144)],      # (and a way west out of it, to the flues)
                      plaster=('cream', 4.2), dado=('verdigris', 2.7), band=('writing', 'bronze', 4.0), floor='tile', foot='stone', beams=False)
    loft = F.chamber("tk_loft", 2, 0, "The Drawing Loft", 64, 400, 48, 176, hang=[(6.0, 'window'), (22.4, 'window')],
                     plaster=('limewash', 3.9), dado=('iron', 2.6), band=('writing', 'lapis', 3.4), floor='plank', foot='stone', beams=True)
    shaft = F.chamber("tk_shaft", 3, 0, "The Shaft", 16, 400, 48, 176, hang=[(3.5, 'niche'), (22.5, 'niche')], opts="dim", **LOOK)
    flues = F.chamber("tk_flues", 0, 0, "The Flues", 16, 400, 48, 176, hang=[], opts="dim", **LOOK)

    # ================================================================ the ways between them
    F.link(0, 2, 's', 'out', to=OUT, spawn="tk_beach", name="tk_hall_in")
    F.link(0, 2, 'e', 'open')
    F.link(1, 2, 'e', 'bars', id="tk_belt_way", when="flag:" + STEAM)                  # (nothing goes east of the boiler till it is lit)
    F.link(2, 2, 'e', 'bars', id="tk_guard_way", when="on:tk_scale", say="The plate goes down under the weight, and somewhere in the wall a great many small things agree with each other.^The gate goes up. It goes up very smoothly. Somebody was proud of that gate.")
    F.link(1, 2, 'n', 'stairs', to=NAME, spawn="tk_count_dn", name="tk_floor_up")
    F.link(3, 2, 'n', 'stairs', to=NAME, spawn="tk_shaft_dn", name="tk_guard_up")
    F.link(2, 0, 'e', 'open')
    F.link(0, 0, 'e', 'open')

    F.lay()
    # ================================================================ on the floors, before the bake
    F.rug(hall, 184, 150, 48, 22, 'dry', 1, edge='bronze')                       # (a mat inside the door, for the sand)
    F.rug(count, 152, 112, 112, 44, 'moss', 2, edge='gold')
    F.rug(loft, 168, 96, 112, 56, 'lapis', 3, edge='gold')
    F.bake()
    m = F.m
    going = lambda flag=STEAM, text="": {"id": "", "who": flag, "text": text}

    # ================================================================ what stands in them
    # ---- the Front Hall: keys on hooks, somebody's head on a bench being mended, and a pair of gears that say whether there is steam
    F.say("tk_hooks", tk.hooks(3.0, 2), hall, 84, 50, None, "A rail of hooks, one for everybody's key, each with a name punched over it.^Two are hung up. The rest are still in the backs they belong to.| Under the rail, in neat square letters: {t}WIND THE ONE BEHIND YOU.{/}")
    F.say("tk_bench_kid", tk.bench(2.2, 1, 'kid'), hall, 84, 174, (0, -12, 35, 0), "A workbench, and on it a small copper dome with no eyes in.^There is a ticket tied to it: {t}RATTLES WHEN HAPPY. DO NOT FIX.{/}")
    F.say("tk_drum", tk.oil_drum(0), hall, 380, 84, (-6, -11, 6, 0), "A drum of oil with a tap on it.^{t}ONE COAT EACH. TWO IF IT HAS BEEN A DAY.{/}")
    F.put("tk_gear_train", lambda f: tk.gear_train(f), hall, 246, 49, box=None, kind="works", data=going(), frames=8, still=True)
    F.who(hall, 132, 138, "tock_pip"); F.who(hall, 262, 92, "tock_bolt")
    F.lights(hall)
    # ---- the Foundry Floor: the boiler, two hammers, the great gear, and two smiths who stopped between one blow and the next
    F.m.model("tk_boiler", lambda f: tk.boiler(f), *flo.p(92, 94), box=(-20, -28, 20, 0), kind="works", data={"id": "tk_boiler", "who": STEAM, "text": "off"}, frames=5, still=True)
    F.put("tk_gear_pair", lambda f: tk.gear_pair(f), flo, 292, 49, box=None, kind="works", data=going(), frames=8, still=True)
    F.put("tk_furnace", lambda f: tk.furnace_face(f), flo, 156, 52, box=(-20, -6, 20, 4), kind="works", data=going(text="off"), frames=5, still=True, lights=False)
    m.light(*flo.p(156, 74), 4.4, FIRE, 0.8, flicker=True, h=0.8, need=STEAM)
    F.put("tk_hammer", lambda f: tk.hammer(f), flo, 262, 100, box=(-8, -9, 8, 0), kind="works", data=going(text="off"), frames=5, still=True, lights=False)
    F.put("tk_hammer", lambda f: tk.hammer(f), flo, 352, 100, box=(-8, -9, 8, 0), kind="works", data=going(text="off"), frames=5, still=True, lights=False)
    F.say("tk_rack", tk.rack(1.8, 1), flo, 366, 172, (0, -6, 29, 0), "Gears, by size, each on its own pin.^Every one of them has been filed by hand. Every one has the same small mark on the inside, where only another Tock would look.")
    F.say("tk_bench", tk.bench(2.2, 2), flo, 24, 174, (0, -12, 35, 0), "A hinge, half made.^It is a very good hinge. It has been a very good half a hinge for forty nights.")
    F.who(flo, 142, 116, "tock_bellows"); F.who(flo, 308, 120, "tock_cinder"); F.who(flo, 236, 158, "tock_skip")
    m.light(*flo.p(92, 110), 4.0, FIRE, 0.5, flicker=True, h=0.6, need=STEAM)
    m.spawn("tk_chute_out", *flo.p(338, 150), "down")
    F.lights(flo)
    # ---- the Counting House: the works' clock, its two cranks, and a counter with everything on it in order
    F.say("tk_clock", tk.great_clock(), count, 208, 50, None, "The works' clock. Everything in the cliff goes by it, and it is not going.^A plate under it says: {t}SET BY HAND. ONCE ONLY. BY SOMEBODY SURE.{/}")
    for k, x in ((0, 118), (1, 298)): F.put(f"tk_drawers_{k}", tk.pigeonholes(k), count, x, 49, box=None, shadow=False)
    for k, long in ((0, True), (1, False)):
        nm = "tk_hand_" + ("long" if long else "short")
        F.put(nm, lambda f, L=long: tk.clock_hand(f, L), count, 208, 51 + k, box=None, kind="hand", data={"id": nm, "text": ("3" if long else "5"), "who": ""}, frames=8, shadow=False, still=True)
    F.put("tk_crank_red", tk.crank('red'), count, 150, 84, box=(-4, -7, 4, 0), kind="crank", data={"id": "tk_crank_long", "who": "tk_hand_long", "text": "hand"})
    F.put("tk_crank_dark", tk.crank('dark'), count, 266, 84, box=(-4, -7, 4, 0), kind="crank", data={"id": "tk_crank_short", "who": "tk_hand_short", "text": "hand"})
    F.say("tk_bench_papers", tk.bench(3.0, 3, 'papers'), count, 88, 128, (0, -12, 48, 0), "Receipts. One for every bolt, washer and kind word since the cliff was opened.^The kind words have a drawer of their own. It is nearly full.")
    F.say("tk_rack", tk.rack(1.8, 1), count, 306, 66, (0, -6, 29, 0), "Change, by size. What is fair is weighed out here.^What is not fair is sent back with a letter.")
    F.hatch(count, 300, 162, "tk_count_hatch", NAME, "tk_floor_up", "tk_count_dn", w=24, d=18)
    F.who(count, 112, 112, "tock_quarter"); F.who(count, 276, 126, "tock_penny")
    F.lights(count)
    # ---- the Flues: where the foundry breathes out. Five chimneys in a drop, a grating on each and one on either side of it, and steam under all seven on the fourth beat: whoever
    #      stands on one comes down on the next, the way he is looking. The way over is left, up, left, left, down, left.
    F.chimneys(flues, DROP_F, CHIMNEYS, seed=9)
    for k, (x, y) in enumerate(GRATES):
        F.put("tk_vent", lambda f: tk.vent(f), flues, x, y, box=None, kind="vent", data={"id": f"tk_vent_{k}", "who": STEAM, "text": str(k)}, frames=4, shadow=False, still=True, lights=False)
        m.prop("tk_jet", tk.jet, *flues.p(x, y), size=(64, 80), anchor=(32, 74), kind="jet", data={"id": f"tk_jet_{k}", "who": STEAM, "text": ""}, frames=7)
        m.objects[-1].pop("frames", None)                                          # (which of its pictures is up is the steam's business, not the clock's)
        m.light(*flues.p(x, y - 8), 2.3, FIRE, 0.42, flicker=True, h=0.3, need=STEAM)
    F.say("tk_notice", tk.notice(), flues, 378, 49, None, "{g}THE FLUES{/}^{t}1. STAND ON ONE.| 2. LOOK WHERE YOU ARE GOING.| 3. YOU ARE GOING.{/}^And under that, smaller: {t}STEAM PERMITTING.{/}", shadow=False)
    F.say("tk_organ", tk.organ(), flues, 240, 49, None, "Nine pipes, the tall ones in the middle.^A plate under them says: {t}THIS IS NOT AN ORGAN.{/}| Somebody has gone to the trouble of tuning it.", shadow=False)
    F.say("tk_brushes", tk.brushes(), flues, 98, 50, None, "For sweeping the flues: a long brush, a longer one, and the longest one, which is two of the others and some string.")
    F.chest(flues, 52, 104, "tk_flues", "vessel")
    F.lights(flues)
    # ---- the Belt Room: a drop from wall to wall, and the belt that goes over it
    F.style = 'crypt'
    F.pit(belts, DROP[0], 48, DROP[1], BELT[1], seed=3, broken=False); F.pit(belts, DROP[0], BELT[3], DROP[1], 176, seed=4, broken=False)
    F.style = 'house'
    X0, Y0 = belts.p(BELT[0], BELT[1]); X1, Y1 = belts.p(BELT[2], BELT[3]); L = (BELT[2] - BELT[0]) / 16.0
    for w in 'we':                                                                # (it begins the wrong way; both ways of it are drawn, and which is shown is the crank's business)
        m.model("tk_belt10_" + w, lambda f, w=w: tk.belt(L, w.upper(), f), X0, Y0, box=None, kind="belt" if w == 'w' else "belt_pics",
                data={"id": "tk_belt", "who": "W " + STEAM, "text": f"{X0},{Y0},{X1},{Y1}"} if w == 'w' else {"id": ""}, frames=4, shadow=False, lights=False, still=True)
    F.put("tk_crank_red", tk.crank('red'), belts, 352, 84, box=(-4, -7, 4, 0), kind="crank", data={"id": "tk_crank_belt", "who": "tk_belt", "text": "way"})
    F.block(belts, 88, 112, "tk_weight"); F.plate(belts, 296, 112, "tk_scale")
    F.put("tk_bucket_wheel", lambda f: tk.bucket_wheel(f), belts, 208, 49, box=None, kind="works", data=going(), frames=8, still=True, shadow=False)
    F.put("tk_pipes_4", tk.pipes(4.0, 1), belts, 304, 49, box=None)
    F.say("tk_rack", tk.rack(1.8, 1), belts, 24, 66, (0, -6, 29, 0), "Spare slats for the belt, and the pins they go on.^Somebody has chalked on the end of the rack: {t}IF IT GOES THE WRONG WAY, IT IS NOT BROKEN. IT IS GOING THE WRONG WAY.{/}")
    F.who(belts, 64, 150, "tock_washer"); F.who(belts, 330, 150, "tock_gasket")
    F.lights(belts)
    # ---- the Guardroom: three of the guard in a row, three marks, and a grille across the foot of the stair
    for k, (y, turns, who) in enumerate(((92, 4, "tock_clank"), (128, 2, "tock_rivet"), (164, 6, "tock_plate"))):
        F.put("tk_mark", lambda f: tk.mark(f), guard, START + turns * PACE, y + 7, box=None, kind="mark", data={"id": f"tk_mark_{k}", "who": who}, frames=2, shadow=False, lights=False, still=True)
        F.who(guard, START, y, who)
    F.bars(guard, 208, 62, "tk_parade", "flag:tk_parade_done", w=3.0, say="Three helms come round together. Three boots come down together.^Behind them the grille goes up, because nobody would dare to leave it down.")
    for k, x in ((0, 116), (1, 300)): F.put(f"tk_crest_{k}", tk.crest(k), guard, x, 49, box=None, shadow=False)
    F.say("tk_rack", tk.rack(1.8, 1), guard, 364, 66, (0, -6, 29, 0), "Halberds are kept on the wall, where everybody can see how clean they are. This one is gears, for the knees.")
    F.lights(guard)
    # ---- the Shaft: from wall to wall and a long way down, with one pillar in the middle of it
    F.style = 'crypt'
    F.pit(shaft, 112, 48, 192, 176, seed=5, broken=False); F.pit(shaft, 240, 48, 320, 176, seed=6, broken=False); F.pit(shaft, 192, 48, 240, 96, seed=7, broken=False); F.pit(shaft, 192, 144, 240, 176, seed=8, broken=False)
    F.style = 'house'
    def spring(x, y, tx, ty, uid):
        TX, TY = shaft.p(tx, ty)
        F.put("tk_spring", lambda f: tk.spring_pad(f), shaft, x, y, box=None, kind="spring", data={"id": uid, "who": "tk_springs", "text": f"{TX},{TY}"}, frames=2, shadow=False, still=True)
    spring(338, 120, 224, 126, "tk_pad_0"); spring(204, 126, 88, 126, "tk_pad_1"); spring(100, 96, 212, 105, "tk_pad_2"); spring(226, 110, 344, 150, "tk_pad_3")
    F.hatch(shaft, 372, 164, "tk_shaft_hatch", NAME, "tk_guard_up", "tk_shaft_dn", w=24, d=18)
    for x in (152, 280): F.put("tk_pulley", lambda f: tk.pulley(f), shaft, x, 49, box=None, kind="works", data=going(), frames=8, still=True, shadow=False)
    F.who(shaft, 360, 96, "tock_zip")
    m.light(*shaft.p(216, 118), 3.0, FIRE, 0.4, flicker=False, h=0.5)
    F.lights(shaft)
    # ---- the Drawing Loft: the oldest drawings there are, the oldest of them, and the quick way down
    F.say("tk_blueprint", tk.blueprint(), loft, 236, 49, None, "A drawing as wide as a cart: a clock, for three to build.^It is signed at the bottom three times, in three very different hands. One is small and neat, one is square, and one was done with a claw.| Across the corner somebody has written: {t}NEVER AGAIN.{/}", shadow=False)
    F.say("tk_board", tk.drawing_board(0), loft, 140, 84, (-12, -8, 12, 0), "The oldest drawing in the world, or so they say here: a wheel.^Under the wheel somebody has added, in a different hand: {t}WHAT IS IT FOR?{/}| And under that, in a third: {t}GIVE IT TIME.{/}")
    F.say("tk_bench_papers", tk.bench(3.0, 3, 'papers'), loft, 88, 172, (0, -12, 48, 0), "Plans. A lift that goes sideways. A door that opens itself and apologises. A lamp for reading other lamps by.^None of them has a line through it. Nothing here is ever crossed out. It is only early.")
    F.say("tk_rack", tk.rack(1.8, 1), loft, 300, 66, (0, -6, 29, 0), "One of everything they have ever made, the first of each.^The first spring still has a thumb print in it.")
    F.hatch(loft, 340, 150, "tk_chute", NAME, "tk_chute_out", "tk_chute_top", w=24, d=18)
    F.who(loft, 208, 116, "tock_governor")
    F.lights(loft)
    F.save()


if __name__ == "__main__":
    build()
