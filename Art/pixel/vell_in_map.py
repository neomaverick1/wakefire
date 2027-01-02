"""Inside the old wall, between the upper town and the lower: where the Vell live. Eleven rooms, each its own screen.
They keep the quiet hours, and the forty nights are their working day: nobody down here is asleep. A lane runs the length of the wall, three
screens of it, lit by lamps that burn cold; off it, up the wall's stairs, the Keywright's and the Bell Loft; down through its floor,
the Hour Room (where one weight has two pans to put down, and the glass can be turned back), and behind a locked door beside that a shop with no sign;
and at the lane's east end the Sunken Gate, which two wardens keep: a drop across the lane, and on its far side the stair to the Seer's and
the room that is sealed. What a warden's lamp shows across that drop was always there.
The way in is a sunken doorstep at the foot of the wall in the Lower Town."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import town
import kit
import hkit
import hin
import dkit
import bprops
import mapkit
import houses
import vell_door
import vell_doors
import vell_kit as vk
from PIL import Image
import forge
from hin import House
from dkit import CW, CH, NW, SW, EW
from forge import Model, Mat, m_planks

NAME, OUT = "vell_in", "lowtown"
VIOLET = (0.72, 0.52, 1.0)          # a warden's lantern
DUSKLIGHT = forge.hexes('#1a0c34', '#3a1c70', '#6a3cb4', '#9c70e6', '#c8acff', '#eee2ff')      # ...and what it shows
BOARDS = {"ashkel": "{t}ASHKEL.{/}^Under that, in the same small neat hand: {t}BEHIND THE POT. IT IS NOT OUR POT.{/}",
          "harbour": "{t}THE HARBOUR.{/}^Under that, in the same small neat hand: {t}IT SMELLS OF FISH. WE HAVE WRITTEN TO THE FISH.{/}",
          "cliffs": "{t}THE BEACH.{/}^Under that, in the same small neat hand: {t}THE HAMMERING IS NOT US.{/}| And under that, in another ink: {t}IT IS NEVER US.{/}",
          "necropolis": "{t}THE NECROPOLIS.{/}^Under that, in the same small neat hand: {t}EXCELLENT NEIGHBOURS. ONE OF THEM KNOCKS.{/}~~~~{t}THE NECROPOLIS.{/}^Under that, in the same small neat hand: {t}EXCELLENT NEIGHBOURS.{/}| The rest of it has been rubbed out, very gently."}
NOT_YET = "A small door, and shut.^There is a card on it: {t}YOU HAVE NOT BEEN THERE YET. WE SHOULD NOT LIKE TO SPOIL IT FOR YOU.{/}"
SHADE = ((158, 88), (196, 66), (212, 112), (252, 84), (150, 142), (286, 128), (322, 90), (226, 160), (366, 118), (300, 172), (376, 166), (186, 132), (250, 122), (338, 152), (290, 98))      # where the shadow fog lies over the Sunken Gate (the middle of the foot of each bank)
STEPS = ((-7, -2), (-13, -7), (-18, -13), (-23, -18))                      # the steps in the wall of the Hour Room, from the lowest up: the rows of each, from the wall's foot...
LIES = ((192, 72), (226, 64), (204, 82), (232, 78))                        # ...and where each comes to lie
DROP = (112, 160)                   # the Sunken Gate's drop: from where to where along the lane (the gate room's own pixels)
DUSK = dict(plaster=('stone', 3.7), dado=('fig', 2.9), floor='flag', beams=False)          # the lane's own look: old stone, a band of dusk


def light_bridge(length, deep):
    """What a warden's lamp shows across the drop: the carpet going on, in light. It runs east from the origin (its north-west corner) and lies south of it."""
    lit = lambda tone, marks=None: Mat(DUSKLIGHT, tone, marks, glow=True)
    m = Model()
    m.part(); m.box(0, -deep, 0.0, length, 0, 0.05, lit(2.6, m_planks(7, 'h', knots=False)), top=lit(3.3, m_planks(7, 'h', knots=False)))
    m.part()
    for sy in (-deep, -0.06):
        m.box(0, sy, 0.0, length, sy + 0.06, 0.07, lit(4.4))
    return m


def build():
    F = House(NAME, 5, 5, music="vell", seed=83)
    P = F.porch

    # ================================================================ the plan
    # ---- the lane, three screens of it, west to east (the middle row)
    lw = F.chamber("vl_lane_w", 0, 2, "The Doorstep", 16, 400, 48, 176, more=[P(176)], opts="dim", band=('zigzag', 'fig', 3.3, 'gold'),
                   hang=[(3.0, 'spirit'), (23.2, 'spirit')], **DUSK)
    lm = F.chamber("vl_lane_m", 1, 2, "The Lane", 16, 400, 48, 176, opts="dim", band=('zigzag', 'fig', 3.3, 'gold'),
                   hang=[], **DUSK)
    le = F.chamber("vl_lane_e", 2, 2, "The Lane's End", 16, 400, 48, 176, opts="dim", band=('zigzag', 'fig', 3.3, 'gold'),
                   hang=[], **DUSK)
    # ---- the Sunken Gate, and what is sealed beyond it
    gate = F.chamber("vl_gate", 3, 2, "The Sunken Gate", 16, 400, 48, 176, opts="dim", band=('lines', 'fig', 3.2),
                     hang=[], **DUSK)
    seal = F.chamber("vl_seal", 4, 2, "The Sealed Room", 16, 288, 48, 176, opts="dim", plaster=('stone', 3.3), dado=None, floor='tile', beams=False, hang=[])
    # ---- up the wall's stairs (the top row)
    keys = F.chamber("vl_keys", 0, 0, "The Keywright's", 96, 320, 48, 176, plaster=('sandstone', 4.2), dado=('green', 2.9), band=('lines', 'gold', 3.6), floor='brick',
                     hang=[])
    loft = F.chamber("vl_loft", 1, 0, "The Bell Loft", 96, 320, 48, 176, plaster=('limewash', 4.6), dado=('ochre', 3.0), floor='plank',
                     hang=[(7.5, 'window'), (10.5, 'niche')])
    seer = F.chamber("vl_seer", 3, 0, "The Seer's", 96, 320, 48, 176, opts="dim", plaster=('lapis', 3.0), dado=None, band=('zigzag', 'lapis', 3.4, 'gold'), floor='tile', beams=False,
                     hang=[(8.0, 'spirit'), (11.0, 'rug'), (15.0, 'rug'), (18.0, 'spirit')])
    # ---- down through the lane's floor (the bottom row)
    hour = F.chamber("vl_hour", 1, 4, "The Hour Room", 80, 400, 48, 176, plaster=('cream', 4.3), dado=('ochre', 3.2), band=('writing', 'sandstone', 4.4), floor='tile',
                     hang=[(6.5, 'tablets'), (9.0, 'niche'), (16.5, 'niche'), (19.0, 'tablets'), (22.0, 'tablets')])
    shop = F.chamber("vl_shop", 2, 4, "A Shop With No Sign", 16, 256, 64, 176, opts="dim", plaster=('mud', 3.6), dado=('fig', 2.8), floor='earth',
                     hang=[(3.0, 'shelf'), (6.0, 'spirit'), (9.5, 'shelf'), (12.5, 'cloth')])
    # ---- and behind the curtain at the lane's end what has been saying all along that it is not a shop: their doors into the other towns
    doors = F.chamber("vl_doors", 2, 1, "Not a Shop", 96, 320, 48, 176, more=[P(176)], opts="dim", band=('lines', 'gold', 3.6), hang=[(9.5, 'spirit'), (16.5, 'spirit')], **DUSK)
    seal.secret = True
    shop.secret = True
    doors.secret = True

    # ================================================================ the ways between them
    F.link(0, 2, 's', 'out', to=OUT, spawn="lt_vell", name="lt_vell_in")
    F.link(0, 2, 'e', 'open')
    F.link(1, 2, 'e', 'open')
    F.link(2, 2, 'e', 'open')
    F.link(4, 2, 'w', 'bars', id="vl_seal_way", when="flag:vell_rung",
           say="One note, and not a loud one.^The grille that two wardens have stood in front of for longer than they will say goes up into the wall without a sound.")
    F.link(0, 2, 'n', 'stairs', to=NAME, spawn="vl_keys_dn", name="vl_lane_w_up")
    F.link(1, 2, 'n', 'stairs', to=NAME, spawn="vl_loft_dn", name="vl_lane_m_up")
    F.link(3, 2, 'n', 'stairs', to=NAME, spawn="vl_seer_dn", name="vl_gate_up")
    F.link(1, 4, 'n', 'stairs', to=NAME, spawn="vl_lane_m_dn", name="vl_hour_up")
    F.link(2, 4, 'w', 'lock', id="vl_shop_lock")
    F.link(2, 1, 's', 'open')                                                               # (behind the curtain: story flag vl_curtain)
    F.link(1, 0, 'n', 'stairs', to="roofs", spawn="rk_head", name="vl_loft_up")             # (up out of the Bell Loft to the roofs, and whoever sits on them)

    F.lay()
    # ================================================================ on the floors, before the bake
    # (the lane is carpeted from end to end, and stops at every threshold: nobody's feet are heard in it)
    for k, (rm, x0, x1) in enumerate(((lw, 16, 400), (lm, 16, 400), (le, 16, 400), (gate, 16, DROP[0]), (gate, DROP[1], 344))):
        F.rug(rm, x0, 112, x1 - x0, 32, 'fig', 11 + k, edge='gold')
    F.rug(lw, 176, 152, 64, 20, 'carpet', 1)                                    # (a mat inside the door: feet are wiped here)
    F.rug(loft, 152, 96, 112, 48, 'carpet', 2)
    F.rug(seer, 136, 88, 144, 64, 'lapis', 3, edge='gold')
    F.mat(keys, 112, 132, 64, 32, 4)
    F.rug(hour, 176, 92, 96, 52, 'carpet', 5)
    F.mat(shop, 40, 120, 64, 36, 6)
    F.rug(doors, 120, 88, 176, 24, 'fig', 21, edge='gold'); F.rug(doors, 192, 112, 32, 96, 'fig', 22, edge='gold')
    # (and in the floor of what is sealed, as big as the room will take: what all of them carry, and only one of them may turn)
    T = F.T; cx, cy = seal.p(150, 104)
    def hole(g): return (T.disc(cx, cy, 34 + g) | ((T.yy >= cy) & (T.yy < cy + 68 + g) & (abs(T.xx + 0.5 - cx) < 12 + g + (T.yy - cy) * 0.20)))
    T.put(hole(5), 'gold', 3.4, 0.25); T.put(hole(3), 'gold', 4.4, 0.25); T.put(hole(0), 'basalt', 2.2, 0.0); T.put(T.disc(cx, cy, 30) & ~T.disc(cx, cy, 28), 'fig', 3.6, 0.0)
    F.bake()
    m = F.m

    # ================================================================ what stands in them
    # ---- the Doorstep: lamps being trimmed, and the board that says how to behave
    F.say("in_tally_hush", hin.rack(1.3, 'tablets', 21, rows=1), lw, 248, 172, (0, -7, 21, 0),
          "A board by the door, in a small neat hand:^{t}WIPE YOUR FEET. LOWER YOUR VOICE. THANK YOU.{/}| And under that, smaller: {t}THANK YOU AGAIN.{/}")
    blink = lambda k, n, at: {"frames": [f"vl_hut_{k}_0"] * at + [f"vl_hut_{k}_1"] + [f"vl_hut_{k}_0"] * (n - at)}
    def house(rm, x, k, n, at, text=None):
        """One of their houses against the lane's wall. It blinks: each in its own time."""
        d = blink(k, n, at)
        if text: d.update({"id": "say", "text": text})
        F.put(f"vl_hut_{k}", lambda f, k=k: vk.hut(k, shut=f == 1), rm, x, 54, box=(-13, -8, 13, 13), frames=2, still=False, kind="look" if text else None, data=d)
    house(lw, 84, 0, 47, 20, "A house, about as high as your helmet. It has two windows, and it is looking at you out of both of them.| One of them was the door, a moment ago.| No. It was always a window.")
    house(lw, 142, 1, 61, 33)
    house(lw, 276, 2, 53, 9, "You put your eye to the keyhole.^On the other side of it there is an eye.| Neither of you says anything about it.")
    house(lw, 334, 3, 71, 50)
    F.put("in_table_lamps", hin.table_with(1.6, 0.9, things='lamps', seed=9), lw, 330, 174, box=(0, -14, 26, 0))
    F.who(lw, 262, 160, "vell_glim"); F.who(lw, 80, 128, "vell_mote")
    F.lights(lw)
    # ---- the Lane: two counters with somebody behind each, and the old one on his round
    F.put("in_counter_48", hin.counter(3.0, 0.6, seed=2, plaster=2), lm, 56, 112, box=(0, -10, 48, 0))
    for k, x in ((0, 80), (1, 336)): F.put(f"vl_awning_{k}", vk.awning(k), lm, x, 82, box=None, shadow=False)
    house(lm, 150, 4, 59, 41); house(lm, 264, 0, 47, 12, "A house. The light in it goes out as you come near, so as not to seem to be in.^Then it comes on again, so as not to seem rude.")
    F.put("in_counter_48", hin.counter(3.0, 0.6, seed=2, plaster=2), lm, 312, 112, box=(0, -10, 48, 0))
    F.hatch(lm, 270, 166, "vl_hour_hatch", NAME, "vl_hour_up", "vl_lane_m_dn", w=24, d=18)
    F.who(lm, 80, 96, "vell_ward"); F.who(lm, 336, 96, "vell_pinch"); F.who(lm, 150, 138, "vell_round"); F.who(lm, 330, 120, "vell_flit")
    F.lights(lm)
    # ---- the Lane's End: where the runners wait to be sent, and play at stones while they wait
    F.put("in_table_game", hin.table_with(1.6, 0.9, things='game', seed=3), le, 90, 172, box=(0, -14, 26, 0))
    F.put("in_stool", hin.stool(1), le, 80, 174, box=(-3, -4, 3, 0)); F.put("in_stool", hin.stool(1), le, 126, 174, box=(-3, -4, 3, 0))
    F.put("vl_orbs", vk.orb_rack, le, 300, 60, box=(-16, -7, 16, 0), frames=3)
    house(le, 56, 2, 53, 30); house(le, 116, 3, 71, 22); house(le, 362, 1, 61, 48)
    F.put("vl_curtain", lambda f: vk.curtain(f), le, 208, 52, box=(-26, -4, 26, 2), frames=3, kind="look",
          data={"frames": ["vl_curtain_1"] * 31 + ["vl_curtain_0"] * 4 + ["vl_curtain_2"] * 22 + ["vl_curtain_0"] * 9, "id": "say", "text": "A curtain. There is somebody behind it.^{t}WE ARE NOT OPEN{/}, says a very small voice.| You had not asked.^{t}WE ARE NOT A SHOP{/}, it says."})
    F.put("vl_curtain_aside", vk.curtain_aside(), le, 208, 52, box=None, data={"id": ""})      # (which of the two is there is the story's business: World/VellHome.cs, Curtain)
    F.who(le, 104, 152, "vell_spark"); F.who(le, 300, 164, "vell_fetch"); F.who(le, 60, 128, "vell_gloam")
    F.lights(le)
    # ---- the Sunken Gate: nothing in it but the two who keep it, and their light
    for x, sd in ((48, 1), (288, -1), (360, 1)):
        F.say(f"vl_statue_{sd}", vk.statue(sd), gate, x, 66, (-10, -8, 10, 6), "One of them, in stone, and as tall as you.^It has been standing here since before there was a city to be between the two halves of.| Nobody has ever carved a face on one. There is a note to the sculptor about it: {t}ASKING IS RUDE.{/}")
    # (the drop: from wall to wall across the lane, where the carpet stops; the part of it under the carpet's line is boxed on its own,
    #  and what is laid over that is not a plank anybody brought: it is there once a warden has lit it, story flag on_vl_bridge)
    F.style = 'crypt'; F.pit(gate, DROP[0], 48, DROP[1], 176, planks=[('y', 112, 144)], seed=7); F.style = 'house'
    X0, Y0 = gate.p(DROP[0], 112); X1, Y1 = gate.p(DROP[1], 144)
    m.model("vl_light_bridge", light_bridge((DROP[1] - DROP[0] + 4) / 16.0, 2.0), X0 - 2, Y0, box=None, kind="plank",
            data={"id": "vl_bridge", "text": f"{X0},{Y0},{X1},{Y1}"}, lights=False, shadow=False)
    F.who(gate, 92, 100, "vell_umber"); F.who(gate, 92, 160, "vell_dusk")
    m.light(*gate.p(100, 128), 4.2, VIOLET, 0.8, flicker=True, h=1.0)
    m.light(*gate.p(136, 128), 2.6, VIOLET, 0.5, flicker=False, h=0.3, need="on_vl_bridge")
    m.light(*gate.p(372, 128), 3.0, VIOLET, 0.4, flicker=False, h=1.0)
    F.lights(gate)
    # (and over the drop and everything past it, shadow fog. It lies there until a warden's lamp is lit, story flag on_vl_bridge: World/VellHome.cs)
    picture = lambda name, a: (Image.fromarray(a).save(f"{mapkit.RES}/Objects/{name}.png"), Image.fromarray(np.broadcast_to(np.array((128, 128, 255, 1), np.uint8), a.shape).copy()).save(f"{mapkit.RES}/Objects/{name}_lin.png"))
    shades = [vk.shade_bank(k) for k in range(3)]
    for k, a in enumerate(shades): picture(f"vl_shade_{k}", a)
    for k, (x, y) in enumerate(SHADE):
        a = shades[k % 3]; X, Y = gate.p(x, y); h, w = a.shape[:2]
        m.objects.append({"s": f"vl_shade_{k % 3}", "x": X, "y": Y, "px": w // 2, "py": h - 15, "w": w, "h": h, "layer": 0, "n": 1, "kind": "shade", "id": "on_vl_bridge", "text": ""})
    # ---- the Sealed Room (what is in it is for whoever the bell is rung for)
    m.light(*seal.p(150, 110), 3.4, VIOLET, 0.45, flicker=False, h=1.0)
    for k, x in enumerate((54, 104, 200, 250)): F.put(f"vl_promises_{k % 2}", vk.promises(k % 2), seal, x, 48, box=None, shadow=False)
    F.chest(seal, 150, 110, "vl_seal_chest", "vell_bentkey")
    F.lights(seal)
    # ---- the Keywright's: a hearth, keys on every peg, a strongbox nobody has the key to (it is in the strongbox)
    F.put("in_hearth", hin.hearth, keys, 208, 112, box=(-7, -10, 7, -2), frames=3)
    F.say("vl_giant_key", vk.giant_key(), keys, 208, 48, None, "A key as long as two men, hung up on chains over the hearth.^It was for practice.", shadow=False)
    for k, x in ((0, 130), (1, 288)): F.put(f"vl_keys_{k}", vk.key_board(k), keys, x, 48, box=None, shadow=False)
    F.put("vl_wheel", vk.key_wheel, keys, 276, 122, box=(-8, -7, 8, 2), frames=4)
    F.put("in_strongbox", hin.strongbox(1), keys, 290, 92, box=(-13, -13, 13, 0))
    F.put("in_table_scales", hin.table(1.6, 0.9, things='scales', seed=7), keys, 120, 100, box=(0, -14, 26, 0))
    F.put("in_tabletchest", hin.tablet_chest(1), keys, 284, 160, box=(0, -9, 14, 0))
    F.hatch(keys, 160, 160, "vl_keys_hatch", NAME, "vl_lane_w_up", "vl_keys_dn", w=24, d=18)
    F.who(keys, 244, 116, "vell_bit"); F.who(keys, 124, 136, "vell_shank")
    F.lights(keys)
    # ---- the Bell Loft: benches under the windows, and the oldest of them
    F.put("vl_bell", lambda f: vk.great_bell(f), loft, 136, 96, box=(-22, -5, 22, 4), frames=3, still=True, kind="look",
          data={"id": "say", "text": "The great bell of the wall. It is as tall as a man, and has been mended by everybody who ever rang it.^You can feel it in your teeth, and nobody has touched it."})
    F.put("vl_bells", vk.bell_row(), loft, 283, 48, box=None, shadow=False)
    F.put("bench_1", hkit.bench(1.5, 1), loft, 284, 74, box=(0, -6, 24, 0))
    F.put("in_lampstand", hin.lamp_stand, loft, 244, 70, box=(-3, -4, 3, 0), frames=2)
    F.hatch(loft, 280, 160, "vl_loft_hatch", NAME, "vl_lane_m_up", "vl_loft_dn", w=24, d=18)
    F.who(loft, 208, 112, "vell_tenor"); F.who(loft, 130, 150, "vell_treble")
    F.lights(loft)
    # ---- the Seer's: a low table, two censers, and the pearl
    F.put("in_table_bones", hin.table(1.3, 0.8, h=0.3, things='bones', seed=9), seer, 198, 124, box=(0, -12, 21, 0))
    F.put("vl_pearl", vk.great_pearl, seer, 208, 78, box=(-10, -8, 10, 6), frames=4)
    for x in (120, 296):
        F.put("in_censer", hin.censer_stand, seer, x, 80, box=(-4, -5, 4, 0), frames=4)
    F.hatch(seer, 130, 160, "vl_seer_hatch", NAME, "vl_gate_up", "vl_seer_dn", w=24, d=18)
    F.who(seer, 208, 100, "vell_pearl"); F.who(seer, 288, 150, "vell_veil")
    F.lights(seer)
    # ---- the Hour Room: what has been promised, by when, in the order it falls due
    F.put("in_rack_tablets", hin.rack(1.6, 'tablets', 6), hour, 96, 62, box=(0, -7, 26, 0))
    F.put("in_table_tablets", hin.table(1.6, 0.9, things='tablets', seed=8), hour, 104, 118, box=(0, -14, 26, 0))
    F.put("in_table_scales", hin.table(1.6, 0.9, things='scales', seed=7), hour, 104, 162, box=(0, -14, 26, 0))
    F.put("vl_glass", lambda f: vk.great_glass(f) if f < 4 else vk.great_glass(0, (f - 3) / 4.0), hour, 256, 88, box=(-17, -4, 17, 4), frames=7, still=True, kind="look",
          data={"frames": [f"vl_glass_{f}" for f in (0, 1, 2, 3)], "id": "say", "text": "The big glass. It holds one minute, and it is always the same one.^He turns it over when he is asked. He would like to be asked more nicely."})
    F.put("in_lampstand", hin.lamp_stand, hour, 300, 66, box=(-3, -4, 3, 0), frames=2)
    # (one weight and two pans, one up and round a block of dressed stone and one down and round it. A weight that has found a pan sits, and does
    #  not come off it again: the second pan is got by having the big glass turned, which puts the weight back where it was and tells the pan nothing)
    F.block(hour, 312, 128, "vl_weight")
    for uid, (x, y) in (("vl_pan_a", (360, 96)), ("vl_pan_b", (344, 160))): F.plate(hour, x, y, uid)
    F.put("stone_block", town.stone_block(), hour, 344, 128, box=(-8, -12, 8, 0))
    F.who(hour, 250, 132, "vell_hour"); F.who(hour, 150, 150, "vell_minute")
    # (the stair, as it is when it has come down: what is not in the wall, and what lies on the floor. Story flag vl_steps_down)
    X, Y = hour.p(208, 48)
    for k, (gap, slab) in enumerate(vk.fallen_stair(m.ground.a, m.ground_n, X, Y, STEPS)):
        picture(f"vl_gap_{k}", gap); picture(f"vl_slab_{k}", slab); h, w = gap.shape[:2]
        m.objects.append({"s": f"vl_gap_{k}", "x": X, "y": Y + STEPS[k][1], "px": w // 2, "py": h, "w": w, "h": h, "layer": 0, "n": 1, "kind": "vlgap", "id": str(k), "text": ""})
        h, w = slab.shape[:2]; x, y = hour.p(*LIES[k])
        m.objects.append({"s": f"vl_slab_{k}", "x": x, "y": y, "px": w // 2, "py": h, "w": w, "h": h, "layer": 0, "n": 1, "kind": "vlslab", "id": str(k), "text": ""})
    F.lights(hour)
    # ---- not a shop: four small doors side by side, a board beside each, and whoever it was that was not open. A door is only for somewhere he has been (the flags seen_<map>)
    for k, (to, (_, _), board) in enumerate(((t, vell_doors.TOWNS[t], BOARDS[t]) for t in ("ashkel", "harbour", "cliffs", "necropolis"))):
        X, Y = doors.p(124 + 56 * k, 48); been = "seen_" + to
        m.model("lt_vell_door", vell_door.door(), X, Y + 1, box=None)
        m.model("lt_vell_leaf", houses.leaf('plain', vell_door.WIDE, vell_door.HIGH, 2, 5), X, Y + 3, box=(-7, -8, 7, 0), kind="look", shadow=False, data={"id": "say", "need": "!" + been, "text": NOT_YET})
        vell_door.notch(m, X - 6, X + 6, Y - 13, Y - 4)
        m.exit(X - 4, Y - 13, X + 4, Y - 8, to, "vell_door"); m.markers[-1]["need"] = been
        m.markers.append({"kind": "doorway", "x": X - 6, "y": Y - 20, "w": 12, "h": 20, "who": "up", "text": "fig"})
        m.spawn("vl_door_" + to, X, Y + 9, "down")
        hkit.name_post(m, X + 17, Y + 12, "vl_board", board)
    F.who(doors, 208, 138, "vell_latch")
    F.lights(doors)
    # ---- the shop with no sign
    F.put("in_counter_48", hin.counter(3.0, 0.6, seed=2, plaster=2), shop, 120, 128, box=(0, -10, 48, 0))
    F.put("vl_awning_1", vk.awning(1), shop, 144, 98, box=None, shadow=False)
    F.put("vl_keys_1", vk.key_board(1), shop, 62, 64, box=None, shadow=False)
    F.put("in_rack_jars", hin.rack(1.6, 'jars', 2), shop, 206, 78, box=(0, -7, 26, 0))
    F.chest(shop, 60, 150, "vl_shop_chest", "vessel")
    F.who(shop, 144, 112, "vell_wick")
    F.lights(shop)
    F.save()


if __name__ == "__main__":
    build()
