"""vell_door.py: the Vell's door, in the foot of the old wall of the Lower Town, in the orchard, between the two garden beds.
A door for somebody smaller: a low opening in a frame of stone, one worn step, and the light inside it is not oil.
into(m) puts it into a map being drawn (lowtown_map.py calls it before it saves): the door, its board, the way in, and a notch in the wall's
solid foot so that a man can step up into it.
Run by itself it draws the door alone and writes down what the Lower Town's own data has to be given (Maps/lowtown_vell.json): for a map
that is written down already."""
import os
import sys
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gates
import hkit
import houses
from forge import Model, M, m_mottle
import mapkit
from mapkit import MapBuilder

X, Y = 132, 40              # the middle of its foot, on the wall's own foot line
WIDE, HIGH = 0.8, 1.25      # (tiles) a door for somebody smaller
SHUT = ("A door no higher than your belt, and shut.^On the other side of it somebody is counting, very quietly, and has just got to you.")      # (the first night)
DEEP = 9                    # how far into the foot of the wall a man steps before he is through
INSIDE = "vell_in"
BOARD = ("{t}QUIET HOURS: ALL OF THEM.{/}^Under that, in the same small neat hand: {t}KNOCK SOFTLY. OR DO NOT KNOCK.{/}| "
         "And under that: {t}WE HEARD YOU COMING.{/}")


def door():
    m = Model()
    stone = M('stone', 4.4, m_mottle(5, 0.4))
    gates.opening(m, 0, 0, WIDE, HIGH, 'tiles', 'fig', sill=0.1, seed=8, stone=M('stone', 4.1, m_mottle(6, 0.35)))
    gates.frame(m, 0, 0, WIDE, HIGH, post=stone, beam=M('stone', 4.9, m_mottle(5, 0.4)), step=M('stone', 4.2, m_mottle(7, 0.4)), out=0.1)
    return m


def notch(m, x0, x1, y0, y1):
    """Take (x0..x1, y0..y1) out of the solid of the wall there: out of the plain boxes that cover it, and the wall's own box goes
    (the plain box behind it covers all of it)."""
    out = []
    for b in m.boxes:
        bx0, by0, bx1, by1 = b[:4]
        if bx0 <= x0 and bx1 >= x1 and by0 <= y0 and by1 >= y1 and (len(b) < 5 or b[4] == 0) and (len(b) < 6 or b[5] is None):
            rest = list(b[4:])
            for (a0, c0, a1, c1) in ((bx0, by0, bx1, y0), (bx0, y0, x0, y1), (x1, y0, bx1, y1), (bx0, y1, bx1, by1)):
                if a1 > a0 and c1 > c0: out.append([a0, c0, a1, c1] + rest)
        else:
            out.append(b)
    m.boxes[:] = out
    for o in m.objects:
        if o.get("s", "").startswith("lt_wall") and "box" in o and o["x"] + o["box"][0] <= x0 and o["x"] + o["box"][2] >= x1: del o["box"]


def into(m):
    dw = int(round(WIDE * 8)); hh = int(round(HIGH * 16))
    m.model("lt_vell_door", door(), X, Y + 1, box=None)
    hkit.name_post(m, X + 15, Y + 9, "lt_vell_name", BOARD)
    # (on the night it happened they have shut their door, and nobody stands outside it: "@first" and "@later" are the two sides of that night, World/Map.cs)
    m.model("lt_vell_leaf", houses.leaf('plain', WIDE, HIGH, 2, 5), X, Y + 3, box=(-dw - 1, -8, dw + 1, 0), kind="look", shadow=False, data={"id": "say", "need": "@first", "text": SHUT})
    notch(m, X - dw, X + dw, Y - DEEP, Y)
    m.exit(X - dw + 2, Y - DEEP, X + dw - 2, Y - 4, INSIDE, "lt_vell_in"); m.markers[-1]["need"] = "@later"
    m.markers.append({"kind": "doorway", "x": X - dw, "y": Y - hh, "w": dw * 2, "h": hh, "who": "up", "text": "fig"})
    m.spawn("lt_vell", X, Y + 8, "down")
    m.marker("npc", X - 24, Y + 24, who="vell_nook", need="@later")          # the one who stands outside, in case of knocking


if __name__ == "__main__":
    m = MapBuilder("lowtown_vell", 16, 8, (0, 0, 0, 0))
    into(m)
    objs = []
    for o in m.objects:
        o = dict(o)
        if "box" in o:
            b = o.pop("box"); o["bx0"], o["by0"], o["bx1"], o["by1"] = b; o["solid"] = True
        objs.append(o)
    dw = int(round(WIDE * 8))
    json.dump({"objects": objs, "lights": m.lights, "markers": m.markers, "notch": [X - dw, X + dw, Y - DEEP, Y]},
              open(f"{mapkit.RES}/Maps/lowtown_vell.json", "w"))
    print("the door: %d things, %d lights, %d markers" % (len(objs), len(m.lights), len(m.markers)))
