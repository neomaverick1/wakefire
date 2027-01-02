"""tock_door.py: the Tock's front door, in the low cliff behind the beach, east of the steps: a round leaf with teeth, as tall as the cliff, that goes up into the rock
once its key has had three turns; what is cut into its rim; and the key on its post.
into(m) puts it into a map being drawn (cliffs_map.py calls it before it saves). Run by itself it draws the door alone and writes down what the cliffs' own data has to
be given (Maps/cliffs_tock.json): for a map that is written down already."""
import os
import sys
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gates
import tock_kit as tk
from forge import Model, M, m_mottle
import mapkit
from mapkit import MapBuilder
from vell_door import notch

X, Y = 318, 414             # the middle of its foot, on the cliff's own foot line
WIDE, HIGH = 1.25, 1.5
SHUT = "|There is a hole for a key beside it, and no key.^Behind the door a great many things are ticking. While you listen, one of them stops."          # (the first night)
DEEP = 9
INSIDE = "tock_in"
BOARD = ("Cut into the rim of the door, in square letters: {t}FOUNDRY. OPEN SUNUP TO SUNDOWN.{/}^And round the other side: {t}WIND THE DOOR. THREE TURNS. DO NOT STOP IN THE MIDDLE.{/}| "
         "And under that, smaller: {t}WE WILL KNOW.{/}")


def frame():
    """The hole behind the door, in a rim of bronze let into the rock."""
    m = Model(); rim = M('bronze', 3.4, m_mottle(6, 0.35)); lip = M('bronze', 4.6, None, gloss=0.03)
    gates.opening(m, 0, 0, WIDE, HIGH, 'boards', True, sill=0.1, seed=4, stone=M('stone', 3.9, m_mottle(6, 0.35)))
    w = WIDE / 2
    for x0, x1 in ((-w - 0.20, -w), (w, w + 0.20)):
        m.part(); m.box(x0, -0.08, 0, x1, 0.06, HIGH + 0.06, rim, top=lip)
    m.part(); m.box(-w - 0.28, -0.10, HIGH, w + 0.28, 0.06, HIGH + 0.24, rim, top=lip)
    tk.rivets(m, [(-w - 0.10, 0.3), (-w - 0.10, 0.8), (-w - 0.10, 1.3), (w + 0.10, 0.3), (w + 0.10, 0.8), (w + 0.10, 1.3), (-0.45, HIGH + 0.12), (0, HIGH + 0.12), (0.45, HIGH + 0.12)], -0.12, M('gold', 4.4, None), 0.045)
    return m


def into(m):
    dw = int(round(WIDE * 8)); hh = int(round(HIGH * 16))
    m.model("tk_front_frame", frame(), X, Y + 1, box=None)
    m.model("tk_front", tk.round_door(), X, Y + 3, box=(-dw - 3, -8, dw + 3, 0), kind="bars", data={"id": "tk_front", "need": "@later", "text": "on:tk_door", "who": "door|" + BOARD,
            "say": "The key runs itself the rest of the way, and the whole round door goes up into the cliff with a noise like a drawer full of spoons.^From inside there is no noise at all."})
    m.model("tk_windkey", lambda f: tk.wind_key(f), X + 28, Y + 14, box=(-6, -8, 6, 0), kind="windkey", data={"id": "tk_door", "need": "@later", "text": "3"}, frames=4, still=True)
    # (on the night it happened nobody has run down yet, and the key is inside: World/Map.cs, "@first" and "@later")
    m.model("tk_front", tk.round_door(), X, Y + 3, box=(-dw - 3, -8, dw + 3, 0), kind="look", data={"id": "say", "need": "@first", "text": BOARD + SHUT})
    notch(m, X - dw, X + dw, Y - DEEP, Y)
    m.exit(X - dw + 3, Y - DEEP, X + dw - 3, Y - 4, INSIDE, "tk_hall_in"); m.markers[-1]["need"] = "@later"
    m.markers.append({"kind": "doorway", "x": X - dw, "y": Y - hh, "w": dw * 2, "h": hh, "who": "up", "text": "lit"})
    m.spawn("tk_beach", X, Y + 12, "down")
    m.marker("npc", X - 52, Y + 42, who="tock_bobbin", need="@later")             # (on the sand, at the foot of the steps: the first of them anybody meets)
    above(m)


def above(m):
    """What stands out of the meadow over their heads: two chimneys, cold until the great furnace is lit, and a pipe that looks at people."""
    x, y = 440, 322
    for need, text in (("!tk_steam", "A brass chimney, as tall as two of you, growing out of the meadow. It has come up round a root, and then round another.^It wears a hat, for the rain. It is stone cold. There is a spider in it, asleep."),
                       ("tk_steam", "The chimney is warm, and the meadow hums. You can feel it in your teeth.^A long way down somebody is singing to a furnace. The furnace knows the chorus.")):
        m.model("tk_stack_0", tk.stack(0), x, y, box=(-6, -6, 6, 0), kind="look", data={"id": "say", "need": need, "text": text})
    m.model("tk_stack_1", tk.stack(1), x + 30, y - 16, box=(-5, -5, 5, 0))
    m.marker("smoke", x, y - 54, need="tk_steam"); m.marker("smoke", x + 23, y - 48, need="tk_steam")
    look = ["tk_eye_0"] * 26 + ["tk_eye_1"] + ["tk_eye_0"] * 9 + ["tk_eye_2"] * 12 + ["tk_eye_0"] * 5 + ["tk_eye_1"] + ["tk_eye_0"] + ["tk_eye_1"] + ["tk_eye_0"] * 14 + ["tk_eye_3"] * 11
    m.model("tk_eye", lambda f: tk.periscope(f), x - 26, y - 10, box=(-5, -5, 5, 0), kind="look", frames=4, still=True,
            data={"frames": look, "id": "say", "text": "A brass pipe with a window in the end of it.^The window is looking at you. It blinks. It goes down about a hand, and pretends to be a pipe."})


if __name__ == "__main__":
    m = MapBuilder("cliffs_tock", 16, 8, (0, 0, 0, 0))
    into(m)
    objs = []
    for o in m.objects:
        o = dict(o)
        if "box" in o:
            b = o.pop("box"); o["bx0"], o["by0"], o["bx1"], o["by1"] = b; o["solid"] = True
        objs.append(o)
    dw = int(round(WIDE * 8))
    json.dump({"objects": objs, "lights": m.lights, "markers": m.markers, "notch": [X - dw, X + dw, Y - DEEP, Y]}, open(f"{mapkit.RES}/Maps/cliffs_tock.json", "w"))
    print("the door: %d things, %d lights, %d markers" % (len(objs), len(m.lights), len(m.markers)))
