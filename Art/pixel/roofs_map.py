"""The roofs, where the Rook live: the tops of the old wall's towers and of what was built against them, with the town going on a long way down between.
Nobody goes up there. They were statues when the wall was built, and they are statues now, until a storm bell is struck (Story/StoryRook.cs, World/Roofs.cs).
Up the ladder from the Vell's Bell Loft to the landing; over a wet bridge to the roof with the great bell on it. From there a gap to the west and a gap to the east, that only
somebody lying across them would close; and up a stair full of fog the spire, with the oldest of them under it.
West: the watchman's hut, with its door bricked up. East: a bridge, and a gate somebody holds.
What is far below is the real town: its own two maps, with everything that stands in them, smaller and in the dark."""
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import dkit
import forge
import gates
import kit
import mapkit
import puzzle
import rook_kit as rk
import town
from forge import M, Model, fbm, hash2, m_ashlar, m_mottle
from mapkit import MapBuilder

NAME, TW, TH = "roofs", 50, 40
W, H = TW * 16, TH * 16
READ = os.environ.get("WF_READ", "/srv/Wakefire/Assets/Wakefire/Resources")
# the tops a man can stand on: (x0, y0, x1, y1), and how far down their faces are seen
LAND = (304, 496, 496, 592)
SPAN = (380, 448, 420, 496)                          # the wet bridge from the landing to the bell
BELL = (272, 304, 528, 448)
WEST = (56, 304, 248, 440)
ROAD = (552, 352, 680, 400)                          # the bridge east
GATE = (680, 304, 776, 448)
RISE = (376, 256, 424, 304)                          # the stair up to the spire, full of fog
TOP = (320, 176, 480, 256)
ROOFS = (TOP, WEST, BELL, GATE, LAND)
GAP_W = (248, 368, 272, 400)                         # where one of them lies across
GAP_E = (528, 368, 552, 400)
STORM = (0.62, 0.74, 1.0)


def town_below():
    """Temple Gate north of the wall, the Lower Town south of it, the terraces beyond: their own pictures with what stands in them, small, and under the night."""
    def whole(name):
        d = json.load(open(f"{READ}/Maps/{name}.json")); g = Image.open(f"{READ}/{d['ground']}.png").convert("RGBA")
        for o in sorted(d["objects"], key=lambda o: o["y"]):
            f = f"{READ}/Objects/{o['s']}.png"
            if o.get("layer", 0) == 2 or not os.path.exists(f): continue
            im = Image.open(f).convert("RGBA"); x, y = o["x"] - o["px"], o["y"] - o["py"]
            full = Image.new("RGBA", g.size); full.paste(im, (x, y)); g.alpha_composite(full)
        return g.convert("RGB"), [(l["x"], l["y"], l["r"]) for l in d["lights"]]
    K = 0.72; out = np.zeros((H, W, 3), float); glow = np.zeros((H, W), float)
    yy, xx = np.mgrid[0:H, 0:W]
    for name, ox, oy in (("temple_yard", 688, -235), ("terraces", 688, 176), ("ashkel", 0, 0), ("lowtown", 0, int(480 * K))):
        pic, lights = whole(name); w, h = int(pic.width * K), int(pic.height * K)
        a = np.asarray(pic.resize((w, h), Image.BOX), float)
        y0, y1, x0, x1 = max(0, oy), min(H, oy + h), max(0, ox), min(W, ox + w)
        if y1 > y0 and x1 > x0: out[y0:y1, x0:x1] = a[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        for (lx, ly, r) in lights:
            X, Y = ox + lx * K, oy + ly * K; d = np.hypot(xx - X, (yy - Y) * 1.2) / (r * 16 * K * 0.8)
            glow = np.maximum(glow, np.clip(1 - d, 0, 1) ** 1.6)
    g = out.mean(axis=2, keepdims=True); night = (g * 0.55 + out * 0.45) * np.array([0.27, 0.31, 0.47]) + np.array([7, 9, 24])
    night += glow[..., None] * (out * np.array([0.62, 0.42, 0.20]) + np.array([30, 16, 4]))
    # mist lying in the streets, in bands, the way it does from above
    mist = np.clip((fbm(xx / 90.0, yy / 26.0, 5, 4) - 0.44) * 2.6, 0, 1) * 0.5
    night = night * (1 - mist[..., None]) + np.array([38, 46, 78]) * mist[..., None]
    # five steps of each colour, with the steps broken up, so that it is the same kind of picture as everything else
    b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.47
    q = 9.0; night = np.round(night / q + b[yy % 4, xx % 4][..., None] * 0.8) * q
    return np.clip(night, 0, 255).astype(np.uint8)


def face(w, h, seed=0, x0=0.0):
    """The side of a tower, going down: dressed stone, a course that stands out, buttresses, and slits with somebody's lamp behind one in five of them."""
    m = Model(); g = rk.granite(3.5, 0.22)
    m.part(); m.box(0, 0, 0, w, 0.25, h, g, top=rk.slab(4.6))
    m.part(); m.box(-0.06, -0.10, h - 0.26, w + 0.06, 0.25, h, rk.plain(4.5), top=rk.slab(5.0))
    m.part(); m.box(-0.03, -0.05, h - 1.7, w + 0.03, 0.2, h - 1.55, rk.plain(4.1), top=rk.slab(4.6))
    n = max(2, int(round(w / 2.6)))
    for i in range(n + 1):
        x = w * i / n
        m.part(); m.box(max(0, x - 0.22), -0.20, 0, min(w, x + 0.22), 0, h - 0.5, rk.granite(3.9, 0.2), top=rk.slab(4.9))
    for i in range(n):
        x = w * (i + 0.5) / n; lit = hash2(i + int(x0), seed, 3) < 0.34
        rk.pointed(m, x, -0.01, 0.40, h - 1.35 - 0.1, h - 0.42, rk.plain(4.6)); rk.pointed(m, x, -0.02, 0.24, h - 1.30, h - 0.52, forge.Mat(forge.RAMPS['glow'], 1.1, glow=True) if lit else M('dark', 1.2))
    return m


def spout(k=1):
    """What the rain leaves the roof by: a stone throat with its mouth open."""
    m = Model(); m.part(); m.box(-0.13, -0.62, 0.02, 0.13, 0.1, 0.24, rk.plain(4.4), top=rk.slab(5.0)); m.part(); m.blob(0, -0.66, 0.16, 0.17, 0.14, 0.15, rk.plain(4.6), n=7, rings=5)
    return m


def flags(T, mask, seed, tone=3.6):
    """A roof of old slabs, each a little off the next, with moss in the joints, a crack here and there, and a shine where the wet lies."""
    X, Y = T.xx, T.yy; row = np.floor_divide(Y, 14); off = np.where(np.mod(row, 2) == 0, 0, 11); wd = 22
    col = np.floor_divide(X + off, wd); a, b = np.mod(X + off, wd), np.mod(Y, 14); h = hash2(col, row, seed)
    t = tone + (h - 0.5) * 1.1 + (fbm(X / 31.0, Y / 23.0, seed + 3, 3) - 0.5) * 1.0
    hg = np.full(t.shape, 0.45)
    top, left = (b == 0), (a == 0)
    t = np.where(top | left, t + 0.7, t); seam = (b == 13) | (a == wd - 1)
    t = np.where(seam, 1.0, t); hg = np.where(seam, 0.0, hg)
    k = hash2(col, row, seed + 31); crack = (k > 0.86) & (np.abs(a - (4 + np.mod(np.floor(k * 997), 12)) - np.floor((b - 6) * np.where(k > 0.93, 0.6, -0.5))) < 0.6) & (b > 1) & (b < 13)
    t = np.where(crack, 1.3, t); hg = np.where(crack, 0.2, hg)
    T.put(mask, 'rock', t, hg)
    moss = mask & (fbm(X / 13.0, Y / 9.0, seed + 11, 3) > 0.60) & (seam | (hash2(X, Y, seed + 5) > 0.55) & (fbm(X / 13.0, Y / 9.0, seed + 11, 3) > 0.66))
    T.put(moss, 'moss', 1.9 + 1.6 * hash2(X, Y, seed + 7), 0.6)
    wet = mask & ~moss & (fbm(X / 37.0, Y / 13.0, seed + 21, 3) > 0.62) & ~seam
    T.put(wet, 'rock', t - 0.9, 0.15)
    T.put(wet & (np.mod(X + 3 * Y, 29) < 3) & (np.mod(Y, 5) == 2), 'rock', 5.0, 0.15)


def rim(m, x0, y0, x1, y1, gaps):
    """A low edge of cut stone round a roof, drawn into the ground: gaps = {'n': [(a, b)], ...} leaves it open where a way goes over."""
    def runs(a, b, holes):
        out, at = [], a
        for (p, q) in sorted(holes):
            if p > at: out.append((at, p))
            at = max(at, q)
        if b > at: out.append((at, b))
        return out
    st, lid, hi = rk.plain(4.0), rk.slab(5.1), 0.34
    for side in 'nwes':
        for (a, b) in runs(*((x0, x1) if side in 'ns' else (y0, y1)), gaps.get(side, ())):
            mo = Model(); mo.part()
            if side in 'ns':
                mo.box(0, 0, 0, (b - a) / 16.0, 0.30, hi, st, top=lid); m.set_into_ground(mo, a, (y0 + 4) if side == 'n' else y1, seed=a)
            else:
                mo.box(0, 0, 0, 0.30, (b - a) / 16.0, hi, st, top=lid); m.set_into_ground(mo, x0 if side == 'w' else x1 - 5, b, seed=b)


def build():
    m = MapBuilder(NAME, TW, TH, (0, 0, 0, 255), music="rook")
    T = m.lay(seed=61); T.put(T.all(), 'basalt', np.full((H, W), 0.0), 0.0)
    on = np.zeros((H, W), bool)
    for (x0, y0, x1, y1) in ROOFS + (SPAN, ROAD): on[y0:y1, x0:x1] = True
    for k, r in enumerate(ROOFS): flags(T, T.rect(r[0], r[1], r[2] - r[0], r[3] - r[1]), 5 + 7 * k, 3.05 + 0.12 * (k % 3))
    for k, r in enumerate((SPAN, ROAD)): flags(T, T.rect(r[0], r[1], r[2] - r[0], r[3] - r[1]), 71 + k, 3.6)
    g = m.bake(); below = town_below()
    a, nm = m.ground.a, m.ground_n
    a[~on] = np.dstack([below, np.full((H, W), 255, np.uint8)])[~on]; nm[~on] = (128, 128, 255, 3)
    # ---- the sides of the towers, going down into the dark
    def side(x0, x1, y, deep, seed):
        keep = a[:, :, :3].copy(); kn = nm.copy(); d = m.set_into_ground(face((x1 - x0) / 16.0, deep / 16.0, seed, x0), x0, y + deep, seed=seed)
        for yy in range(y, min(H, y + deep + 4)):                                       # (less and less of it, the further down it is)
            k = np.clip((yy - y) / float(deep), 0, 1) ** 1.25; xs = slice(max(0, x0 - 4), min(W, x1 + 4)); br = (np.arange(xs.start, xs.stop) + 2 * yy) % 4 / 4.0
            drop = br < (k - 0.55) * 2.6; row = a[yy, xs, :3].astype(float) * (1 - 0.72 * k) + np.array([10, 12, 30]) * 0.6 * k
            a[yy, xs, :3] = np.where((drop | on[yy, xs])[:, None], keep[yy, xs], row.astype(np.uint8)); nm[yy, xs] = np.where((drop | on[yy, xs])[:, None], kn[yy, xs], nm[yy, xs])
            if k > 0.35: nm[yy, xs] = np.where(on[yy, xs][:, None], nm[yy, xs], (128, 128, 255, 3))
    side(TOP[0], TOP[2], TOP[3], 50, 3); side(WEST[0], WEST[2], WEST[3], 104, 5); side(GATE[0], GATE[2], GATE[3], 104, 7); side(BELL[0], BELL[2], BELL[3], 52, 9); side(LAND[0], LAND[2], LAND[3], 48, 11)
    # (the bridges: an arch of stone each, and what is seen under it)
    for (x0, y0, x1, y1), deep in ((ROAD, 20),):
        mo = Model(); L = (x1 - x0) / 16.0; mo.part(); mo.box(0, 0, 0, L, 0.2, deep / 16.0, rk.granite(3.6, 0.3), top=rk.slab(4.6))
        mo.part(); mo.box(-0.02, -0.06, deep / 16.0 - 0.24, L + 0.02, 0.2, deep / 16.0, rk.plain(4.5), top=rk.slab(5.0)); m.set_into_ground(mo, x0, y1 + deep, seed=3)
    # ---- the stair up to the spire
    st = rk.stair((RISE[2] - RISE[0]) / 16.0, 7, 1.0); m.set_into_ground(st, (RISE[0] + RISE[2]) // 2, RISE[3] + 2, seed=4)
    # ---- their edges
    rim(m, *TOP, {'s': [(RISE[0] - 2, RISE[2] + 2)]}); rim(m, *WEST, {'e': [(GAP_W[1] - 2, GAP_W[3] + 2)]}); rim(m, *GATE, {'w': [(ROAD[1], ROAD[3])]})
    rim(m, *BELL, {'n': [(RISE[0] - 2, RISE[2] + 2)], 's': [(SPAN[0], SPAN[2])], 'w': [(GAP_W[1] - 2, GAP_W[3] + 2)], 'e': [(GAP_E[1] - 2, GAP_E[3] + 2)]})
    rim(m, *LAND, {'n': [(SPAN[0], SPAN[2])]})
    rim(m, *ROAD, {'w': [(ROAD[1], ROAD[3])], 'e': [(ROAD[1], ROAD[3])]}); rim(m, *SPAN, {'n': [(SPAN[0], SPAN[2])], 's': [(SPAN[0], SPAN[2])]})
    return m, on


def furnish(m, on):
    # ---- what nobody walks off: everything that is not a roof is a drop, boxed by the tile; the two gaps on their own, so that somebody lying in one can close it
    C = 8; cells = np.zeros((H // C, W // C), bool)
    for r in range(H // C):
        for c in range(W // C):
            x, y = c * C + 4, r * C + 4
            cells[r, c] = not on[y, x] and not any(g[0] <= x < g[2] and g[1] <= y < g[3] for g in (GAP_W, GAP_E, RISE))
    for r in range(H // C):
        c = 0
        while c < W // C:
            if not cells[r, c]: c += 1; continue
            c0 = c
            while c < W // C and cells[r, c]: c += 1
            m.solid(c0 * C, r * C, c * C, (r + 1) * C, kind='pit')
    for (x0, y0, x1, y1) in (GAP_W, GAP_E): m.solid(x0, y0, x1, y1, kind='pit')
    for x in (RISE[0], RISE[2]): m.solid(x - (6 if x == RISE[0] else 0), RISE[1] - 4, x + (0 if x == RISE[0] else 6), RISE[3])
    # ---- the spire, and the points along the edges
    m.model("rk_spire", rk.spire(), 400, TOP[1] + 30, box=(-37, -34, 37, 0))
    for (x, y) in ((TOP[0] + 12, TOP[3] - 4), (TOP[2] - 12, TOP[3] - 4), (WEST[0] + 10, WEST[3] - 4), (GATE[2] - 10, GATE[3] - 4), (LAND[0] + 10, LAND[3] - 4), (LAND[2] - 10, LAND[1] + 16)):
        m.model("rk_pinnacle", rk.pinnacle(), x, y, box=(-6, -9, 6, 0))
    # ---- the bells: the great one, and one on either side so that nobody is ever left over there
    for uid, x, y in (("rk_bell_m", 400, 388), ("rk_bell_w", 96, 388), ("rk_bell_e", 600, 376)):
        m.model("rk_bell", lambda f: rk.storm_bell(f), x, y, box=(-15, -7, 15, 0), kind="gong", data={"id": uid, "who": "hand"}, frames=3, names=["rk_bell", "rk_bell_a", "rk_bell_b"], still=True)
    # ---- the herald's poles: two he has always had, and a socket by the stair that wants a rod
    for uid, x, y, key, rod in (("rk_pole_0", 296, 436, "rk_pole", True), ("rk_pole_1", 504, 436, "rk_pole", True), ("rk_socket", 448, 324, "rk_socket", False)):
        m.model(key, rk.pole(rod), x, y, box=(-5, -7, 5, 0), kind="look" if rod else "rksocket", data={"id": "say" if rod else uid,
                "text": "A rod of bronze, as tall as two of you, gone green in the joints. There is a bar across it, and the bar is worn in the shape of toes."} if rod else {"id": uid})
    m.model("rk_rod", rk.pole(True), 448, 324, box=None, kind="rkrod", data={"id": "rk_rod"})
    # ---- the fog on the stair: three banks of it, and nobody gets through
    for k, (x, y) in enumerate(((386, 311), (414, 303), (400, 289))):
        w, h = fog_bank(k); m.objects.append({"s": f"rk_fog_{k}", "x": x, "y": y, "px": w // 2, "py": h - 15, "w": w, "h": h, "layer": 0, "n": 1, "kind": "rkfog", "id": "", "need": "!rk_fog_gone"})
        if k == 0: m.objects[-1].update({"solid": True, "bx0": RISE[0] - 2 - x, "by0": RISE[1] + 6 - y, "bx1": RISE[2] + 2 - x, "by1": RISE[3] + 2 - y})          # (the first of them is the wall, so that it goes when they go)
    # ---- the hut, its bricked door, and what the one in front of it stands on
    m.model("rk_hut", rk.hut(), 152, 342, box=(-46, -30, 46, 0)); m.model("rk_bricks", rk.bricked(), 152, 344, box=None, kind="rkwall", data={"id": "rk_wall"}, shadow=False)
    kit.chest(m, 152, 343, "rk_rod_chest", "rook_rod"); kit.chest(m, 728, 352, "rk_gate_chest", "rook_clapper")
    stone_sprite("rook_brute", "stone_brute"); m.objects.append({"s": "stone_brute", "x": 200, "y": 408, "px": 20, "py": 34, "w": 40, "h": 40, "layer": 0, "n": 1, "kind": "block", "id": "rk_brute", "box": [-8, -12, 8, 0], "need": "!rk_wall_down"})
    m.model("plate_watch", lambda fi: puzzle.plate('watch', fi), 152, 360, box=None, frames=4, names=[f"plate_watch_{i}" for i in range(4)], still=True, kind="plate", data={"id": "rk_dent"}, shadow=False, lights=False)
    m.model("rk_feet", rk.feet(), 636, 396, box=None, shadow=False, lights=False, kind="rkfeet", data={"id": "rk_feet"})
    # ---- the gate at the end of the bridge, and the way down: the head of the Vell's ladder
    m.model("rk_gate", dkit.bars_ns(3.0, 1.6), GATE[0] + 5, ROAD[3], box=(-3, -50, 3, 0), kind="bars", data={"id": "rk_gate", "text": "flag:rk_gate_open"})
    X, Y, w, d = 344, 568, 24, 18
    m.prop("stairwell_house_24_18", lambda cv, ax, ay, fi: gates.well(cv, w, d, 'house'), X - w // 2, Y - d, size=(w, d), anchor=(0, 0), pad=0, kind="hatch", data={"id": "rk_hatch", "text": "", "who": "rk_head"})
    m.exit(X - w // 2 + 5, Y - d + 3, X + w // 2 - 5, Y - 6, "vell_in", "vl_loft_up"); m.spawn("rk_head", X, Y + 9, "down")
    m.markers.append({"kind": "doorway", "x": X - w // 2 + 2, "y": Y - d + 2, "w": w - 4, "h": d - 2, "who": "into", "id": "stair"})
    # ---- what is behind the gate, and who is where
    for who, x, y in (("rook_nib", 472, 528), ("rook_corbel", 328, 348), ("rook_finial", 504, 436), ("rook_gable", 88, 424), ("rook_lintel", 200, 408), ("rook_eave", 656, 368), ("rook_buttress", 744, 424),
                      ("rook_gutter", 712, 344), ("rook_keystone", 400, 226)):
        m.marker("npc", x, y, who=who)
    # ---- what little light there is: the moon does the rest
    m.light(400, 196, 2.4, (1.0, 0.66, 0.30), 0.45, flicker=True, h=1.0)


def fog_bank(k):
    """A bank of fog, as round and as thick as a sheep: three thicknesses of it, with a ragged grain where one gives way to the next."""
    w, h = 100, 64; yy, xx = np.mgrid[0:h, 0:w].astype(float); v = np.zeros((h, w))
    r = np.random.default_rng(700 + k)
    for i in range(9):
        a = i / 8.0; cx = 24 + 52 * a; cy = h * 0.55 + 4 * math.sin(a * 6 + k * 2) - 9 * math.sin(a * math.pi) * r.uniform(0.5, 1.1); rr = 9 + 7 * math.sin(a * math.pi) + r.uniform(0, 4)
        v = np.maximum(v, 1.25 - np.hypot((xx - cx), (yy - cy) * 1.18) / rr)
    v += (fbm(xx / 7.0, yy / 4.0, 90 + k, 3) - 0.5) * 0.55 * np.clip(v * 3, 0, 1)
    lev = np.clip(np.floor(v * 3.2 + (BAYER[yy.astype(int) % 4, xx.astype(int) % 4] - 0.5) * 0.9), 0, 3).astype(int)
    a = np.array([0, 120, 200, 246])[lev]
    assert not (a[:2].any() or a[-2:].any() or a[:, :2].any() or a[:, -2:].any()), ("a bank of fog with a straight edge", k)
    lit = np.clip((h * 0.62 - yy) / h + (fbm(xx / 11.0, yy / 6.0, 60 + k, 2) - 0.5) * 0.7 + 0.5, 0, 1)
    step = np.floor(lit * 3.999)[..., None]; pal = np.array([(104, 116, 156), (140, 152, 190), (176, 188, 218), (212, 220, 238)], float)
    out = np.zeros((h, w, 4), np.uint8); out[..., :3] = pal[step[..., 0].astype(int)]; out[..., 3] = a
    Image.fromarray(out).save(f"{mapkit.RES}/Objects/rk_fog_{k}.png"); nm = np.zeros((h, w, 4), np.uint8); nm[:] = (128, 128, 255, 1); Image.fromarray(nm).save(f"{mapkit.RES}/Objects/rk_fog_{k}_lin.png")
    return w, h


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 + 1 / 32.0


def stone_sprite(sheet, name):
    """One of them as a thing that can be pushed: its picture as stone, and with its eyes open, cut from the sheet it is played from."""
    j = json.load(open(f"{READ}/Sprites/{sheet}.json")); im = Image.open(f"{READ}/Sprites/{sheet}.png").convert("RGBA"); S = j["size"]; rows = {a["name"]: a["row"] for a in j["anims"]}
    for (row, out) in (("stone", name), ("idle", name + "_lit")):
        im.crop((0, rows[row] * S, S, rows[row] * S + S)).save(f"{mapkit.RES}/Objects/{out}.png")
        nm = np.zeros((S, S, 4), np.uint8); nm[:] = (128, 128, 255, 1); Image.fromarray(nm).save(f"{mapkit.RES}/Objects/{out}_lin.png")


if __name__ == "__main__":
    m, on = build(); furnish(m, on)
    m.save()
