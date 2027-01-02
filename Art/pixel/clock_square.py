"""clock_square.py: the clock of the three peoples (clock_kit.py), put up in the middle of the Lower Town's square, with its twelve stones round it and its slab in front.
into(m) puts it into a map being drawn (lowtown_map.py calls it before it saves). Run by itself it writes down what the town's own data has to be given (Maps/lowtown_clock.json):
for a map that is written down already."""
import os
import sys
import json
import math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clock_kit as ck
import mapkit
from mapkit import MapBuilder

X, Y = 480, 416                       # the middle of its foot, where the four streets meet
RX, RY = 40, 26                       # how far out the twelve stones lie


def into(m):
    def over(o, n, dx=0, **kw):
        """A piece laid over what stands on the same foot: drawn after it by n, and come up to dx dots to the side of its middle."""
        o["y"] += n; o["py"] += n; o["x"] += dx; o["px"] += dx; o.update(kw); return o
    piece = dict(box=None, shadow=False, lights=False)
    m.model("ck_tower", ck.tower(), X, Y, box=(-22, -17, 22, 3), kind="look", data={"id": "ck_tower"}, lights=False)
    m.model("ck_tower_lit", ck.tower(True), -200, -200, **piece)                                  # (its picture, for when it goes)
    over(m.model("ck_bob", lambda f: ck.bob(f), X, Y, kind="clockwork", data={"id": "ck_bob"}, frames=13, still=True, layer=1, **piece), 1)
    over(m.model("ck_hand", lambda f: ck.hand(f), X, Y, kind="clockwork", data={"id": "ck_hand"}, frames=12, still=True, layer=1, **piece), 1)
    m.objects[-1]["s"] = "ck_hand_6"                                                                # (it hangs straight down)
    c = m.sprite_cache["ck_hand"]
    over(m.model("ck_hammer", lambda f: ck.hammer(f), X, Y, kind="clockwork", data={"id": "ck_hammer"}, frames=3, still=True, **piece), 5)
    over(m.model("ck_door", lambda f: ck.small_door(f), X, Y, kind="look", data={"id": "ck_door"}, frames=2, still=True, layer=1, **piece), 1, dx=-16)
    over(m.model("ck_wind_key", lambda f: ck.side_key(f), X, Y, kind="windkey", data={"id": "ck_wind", "text": "3"}, frames=4, still=True, **piece), 6, dx=16)
    # its stones, and the slab at six
    for k in range(1, 13):
        a = 2 * math.pi * k / 12; x, y = X + RX * math.sin(a), Y - 4 - RY * math.cos(a)
        if k == 6: m.model("ck_slab", lambda f: ck.slab(f), int(round(x)), int(round(y)) + 5, kind="clockwork", data={"id": "ck_slab"}, frames=2, still=True, **piece); continue
        m.model("ck_stone", lambda f: ck.hour_stone(0, f), int(round(x)), int(round(y)) + 3, kind="clockwork", data={"id": f"ck_h{k}"}, frames=2, still=True, **piece)
    # and in the dream, where it has never stopped
    over(m.model("ck_tower_lit", ck.tower(True), X, Y, layer=2, **piece), 2)
    n = 16; go = [6 + int(round(6 * math.sin(2 * math.pi * i / n))) for i in range(n)]
    o = over(m.model("ck_bob", lambda f: ck.bob(f), X, Y, layer=2, frames=13, still=True, **piece), 3); o["frames"] = [f"ck_bob_{i}" for i in go]
    over(m.model("ck_hand_lit", ck.hand(ck.AT, True), X, Y, layer=2, **piece), 4)
    over(m.model("ck_door", lambda f: ck.small_door(f), X, Y, layer=2, frames=2, still=True, **piece), 4, dx=-16); m.objects[-1]["s"] = "ck_door_1"
    m.light(X, Y - 75, 1.45, (1.0, 0.80, 0.42), 0.9, flicker=False, h=3.2, layer=2)          # (so small that it throws no shadow: the clock does not stand in its own light)


def same_cut(m):
    """Every picture of the hand, the lit one too, is cut to one size with its foot in one place: one is put up for the other."""
    from PIL import Image
    res = mapkit.RES + "/Objects/"; c, l = m.sprite_cache["ck_hand"], m.sprite_cache["ck_hand_lit"]; t, u = m.sprite_cache["ck_tower"], m.sprite_cache["ck_tower_lit"]
    for (a, b, name) in ((c, l, "ck_hand_lit"), (t, u, "ck_tower_lit")):
        for tail, blank in ((".png", (0, 0, 0, 0)), ("_lin.png", (128, 128, 255, 1))):
            im = Image.open(res + name + tail).convert("RGBA"); out = Image.new("RGBA", (a["w"], a["h"]), blank); out.paste(im, (a["px"] - b["px"], a["py"] - b["py"])); out.save(res + name + tail)
        for o in m.objects:
            if o["s"] == name: o["px"] += a["px"] - b["px"]; o["py"] += a["py"] - b["py"]; o["w"], o["h"] = a["w"], a["h"]


if __name__ == "__main__":
    m = MapBuilder("lowtown_clock", 60, 51, (0, 0, 0, 0))
    into(m); same_cut(m)
    objs = []
    for o in m.objects:
        o = dict(o)
        if "box" in o:
            b = o.pop("box"); o["bx0"], o["by0"], o["bx1"], o["by1"] = b; o["solid"] = True
        objs.append(o)
    json.dump({"objects": objs, "lights": m.lights, "markers": m.markers}, open(f"{mapkit.RES}/Maps/lowtown_clock.json", "w"))
    print("the clock: %d things, %d lights" % (len(objs), len(m.lights)))
