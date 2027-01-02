"""vell_doors.py: the Vell's other doors. One in each of four towns, no higher than a man's belt, and all of them lead into the same room of theirs, which is not a shop (vell_in_map.py). They are there from
the first night, and shut; the key that opens every small door there is opens them (story flag vell_master).
into(name, folder) puts a town's door into its map, once that is written down: the map's own script calls it after it has saved. vell_doors.py <Resources folder> does all four."""
import json
import os
import sys

# the middle of each door's foot, on the foot line of the wall it is in: in Ashkel behind the big pot beside the watch house, in the harbour between the office and the ship on the slip, on the beach by
# the steps, in the necropolis in the cliff that nobody has any business under
TOWNS = {"ashkel": (194, 58), "harbour": (216, 44), "cliffs": (222, 414), "necropolis": (700, 104)}
SHUT = "A door no higher than your belt, in a place where nobody would look for one.^It is shut. The keyhole is very small, and somebody has been dusting it."
HALF, DEEP, HIGH = 6, 9, 20


def notch(d, x0, x1, y0, y1):
    """Takes a doorway out of the solid foot of the wall there, whether that is a box of the map's or the wall's own."""
    def cut(b):
        rest = {k: v for k, v in b.items() if k not in ("x0", "y0", "x1", "y1")}
        for (a0, c0, a1, c1) in ((b["x0"], b["y0"], b["x1"], y0), (b["x0"], y0, x0, y1), (x1, y0, b["x1"], y1), (b["x0"], y1, b["x1"], b["y1"])):
            if a1 > a0 and c1 > c0: yield dict(rest, x0=a0, y0=c0, x1=a1, y1=c1)
    def over(b): return b["x0"] <= x0 and b["x1"] >= x1 and b["y0"] <= y0 and b["y1"] >= y1
    for o in d["objects"]:
        if not o.get("solid") or o["w"] < 200: continue
        b = {"x0": o["x"] + o["bx0"], "y0": o["y"] + o["by0"], "x1": o["x"] + o["bx1"], "y1": o["y"] + o["by1"], "layer": 0, "kind": None}
        if over(b):
            for k in ("solid", "bx0", "by0", "bx1", "by1"): o.pop(k)
            d["boxes"].append(b)
    n = len(d["boxes"]); d["boxes"] = [q for b in d["boxes"] for q in (cut(b) if b["layer"] == 0 and b.get("kind") is None and not b.get("need") and over(b) else (b,))]
    assert len(d["boxes"]) > n, "no wall to take a doorway out of"


def into(name, folder):
    p = f"{folder}/Maps/{name}.json"; d = json.load(open(p, encoding="utf-8")); X, Y = TOWNS[name]; here = "vl_door_" + name
    if any(m.get("kind") == "exit" and m.get("text") == here for m in d["markers"]): return False
    like = {o["s"]: o for o in json.load(open(f"{folder}/Maps/lowtown.json", encoding="utf-8"))["objects"]}
    door = dict(like["lt_vell_door"], x=X, y=Y + 1); leaf = dict(like["lt_vell_leaf"], x=X, y=Y + 3, need="!vell_master", text=SHUT)
    d["objects"] += [door, leaf]
    notch(d, X - HALF, X + HALF, Y - DEEP, Y)
    d["markers"] += [{"kind": "exit", "x": X - HALF + 2, "y": Y - DEEP, "w": 2 * HALF - 4, "h": DEEP - 4, "id": "vell_in", "text": here, "need": "vell_master"},
                     {"kind": "doorway", "x": X - HALF, "y": Y - HIGH, "w": 2 * HALF, "h": HIGH, "who": "up", "text": "fig"},
                     {"kind": "spawn", "x": X, "y": Y + 8, "who": "vell_door", "text": "down"}]
    json.dump(d, open(p, "w", encoding="utf-8")); return True


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("WF_RES", "/srv/Wakefire/Assets/Wakefire/Resources")
    for name in TOWNS: print(name, "has one now" if into(name, folder) else "had one")
