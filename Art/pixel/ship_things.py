"""What moves aboard the Prompt, and what comes off her: the Sleeper's Anchor (its picture for the pack, the anchor lying
where it was set down, the anchor in the air), the brow as the mate dreams it, a Holdfast, a great jar adrift in the
hold, and the Best Bower. Each is a model, drawn the way the props are, turned a little further for each frame.

    python3 ship_things.py [preview.png]        (WF_RES points it at a staging folder instead of the game's Resources)"""
import json, math, os, sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from PIL import Image
import forge
from forge import Model, M, Mat, hash2, m_mottle, m_planks
import town
import bprops
import ship as sp
from dungeon_items import cut

RES = os.environ.get("WF_RES", "/srv/Wakefire/Assets/Wakefire/Resources")
STONE = M('stone', 3.5, m_mottle(6, 0.5, specks=0.05, speck_t=1.4))
STONE_TOP = M('stone', 4.1, m_mottle(6, 0.4))
HOLE = M('dark', 1.0)
SHOE = M('bronze', 3.6, m_mottle(4, 0.4), gloss=0.03)
SHOE_TOP = M('bronze', 4.4, gloss=0.03)
STAKE = M('wood', 3.0, town.m_rings(3))
ROPE = sp.ROPE


def moon(base=4.0, marks=None):
    return Mat(bprops.MOON, base, marks, glow=True)


# ------------------------------------------------------------------ the stones
def slab(m, w, l, t, mat=STONE, top=STONE_TOP, hole=0.06, y_hole=None):
    """An anchor stone lying flat, its foot to the south and its head (with the one hole) to the north, the middle of its
    foot at the origin: w wide at the foot, l long, t thick."""
    h = w / 2.0
    pts = [(-h, 0.0), (h, 0.0), (h * 0.86, l * 0.52), (h * 0.42, l), (-h * 0.42, l), (-h * 0.86, l * 0.52)]
    m.part(); m.prism(pts, 0, t, mat, top=top)
    # its underside too: the stone is seen from every side (face down after a slam, on its back made fast)
    c = (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        m.tri([(c[0], c[1], 0.0), (b[0], b[1], 0.0), (a[0], a[1], 0.0)], mat)
    yh = l * 0.78 if y_hole is None else y_hole
    m.part(); m.turned(0.0, yh, [(hole, t), (hole, t + 0.012)], HOLE, n=7, cap=HOLE)
    m.part(); m.turned(0.0, yh, [(hole, -0.012), (hole, 0.0)], HOLE, n=7, cap=HOLE)


def shoe(m, w, t, d=0.16):
    """Bronze round the foot of it: a band, and a short fluke at each corner."""
    h = w / 2.0
    m.part(); m.box(-h - 0.03, -0.03, -0.02, h + 0.03, d, t + 0.02, SHOE, top=SHOE_TOP)
    for e in (-1, 1):
        m.part(); m.prism([(e * (h - 0.02), -0.03), (e * (h + 0.17), -0.1), (e * (h + 0.03), d * 0.9)], 0.01, t - 0.01, SHOE, top=SHOE_TOP)


def stakes(m, w, t, reach=0.3, r=0.045):
    """A lost anchor's two teeth: stakes of olive wood through its foot, worn sharp."""
    h = w / 2.0
    for e in (-1, 1):
        m.part(); m.limb([(e * h * 0.52, 0.12, -reach), (e * h * 0.55, 0.12, t * 0.5), (e * h * 0.6, 0.1, t + reach)], [r * 0.5, r, r * 0.5], STAKE, n=6)


def standing(m, lean=0.0, at=(0, 0, 0), roll=0.0, turn=0.0):
    """Stand a lying stone up on its foot, facing south: lean is how far it is over on its back (degrees), roll how far
    over on one corner."""
    m.push(at=at, rot=turn)
    m.push(ry=roll)
    m.push(rx=90.0 - lean)


def unstand(m):
    m.pop(); m.pop(); m.pop()


# ------------------------------------------------------------------ the Sleeper's Anchor
def sleepers_anchor(lean=6.0, coil=True, s=1.0):
    """For the pack: the stone stood up, its bronze shoe under it, the rope from its eye going down into a coil."""
    m = Model()
    m.push(scale=s)
    if coil:
        for k in range(3):
            rr = 0.36 - k * 0.05
            m.part(); m.turned(0.0, 0.16, [(rr - 0.045, 0.02 + k * 0.05), (rr, 0.06 + k * 0.05), (rr - 0.045, 0.1 + k * 0.05)], ROPE, n=10)
    standing(m, lean, at=(0, 0.16, 0.12 if coil else 0.0))
    slab(m, 0.5, 0.62, 0.15)
    shoe(m, 0.5, 0.15)
    unstand(m)
    m.pop()
    return m


def anchor_down(seed=0):
    """Lying where it was set down: flat, a little askew, three turns of its rope beside it and the end going off."""
    m = Model()
    m.push(at=(-0.06, 0.1, 0), rot=24.0)
    slab(m, 0.44, 0.56, 0.14)
    shoe(m, 0.44, 0.14, d=0.13)
    m.pop()
    for k in range(2):
        rr = 0.17 - k * 0.05
        m.part(); m.turned(0.3, 0.36, [(rr - 0.035, 0.0 + k * 0.04), (rr, 0.035 + k * 0.04), (rr - 0.035, 0.07 + k * 0.04)], ROPE, n=8)
    m.part(); m.limb([(0.04, 0.5, 0.1), (0.14, 0.52, 0.06), (0.22, 0.46, 0.04)], 0.028, ROPE, n=4)
    return m


def anchor_fly(i):
    """In the air, end over end."""
    m = Model()
    m.push(at=(0, 0, 0.4), rx=38.0)
    m.push(rot=20.0 + 90.0 * i)
    m.push(at=(0, -0.28, -0.07))
    slab(m, 0.44, 0.56, 0.14)
    shoe(m, 0.44, 0.14, d=0.13)
    m.pop(); m.pop(); m.pop()
    return m


def anchor_out():
    """For the pack, when the anchor is down somewhere: the coil at his belt, and the eye of the rope with nothing in it."""
    m = Model()
    m.push(scale=0.8)
    for k in range(3):
        rr = 0.4 - k * 0.05
        m.part(); m.turned(0.0, 0.2, [(rr - 0.05, 0.02 + k * 0.06), (rr, 0.07 + k * 0.06), (rr - 0.05, 0.12 + k * 0.06)], ROPE, n=10)
    m.part(); m.limb([(0.0, 0.1, 0.2), (0.06, 0.02, 0.5), (0.0, 0.0, 0.74)], 0.03, ROPE, n=5)
    m.part(); m.turned(0.0, 0.0, [(0.09, 0.74), (0.12, 0.8), (0.09, 0.86)], ROPE, n=7)
    m.pop()
    return m


def brow_item():
    """The brow, out of the mate's dream: a plank as broad as a door, with its two cleats, the colour the moon is."""
    m = Model()
    pl = moon(3.6, m_planks(3, 'h'))
    m.push(at=(0, 0.1, 0.05), rot=-30.0, rx=20.0, scale=0.74)
    m.part(); m.box(-0.5, -0.17, 0, 0.5, 0.17, 0.06, pl, top=moon(4.4, m_planks(3, 'h')))
    for x in (-0.36, 0.36):
        m.part(); m.box(x - 0.04, -0.2, 0.06, x + 0.04, 0.2, 0.1, moon(3.0), top=moon(3.8))
    m.pop()
    return m


# ------------------------------------------------------------------ a Holdfast
def holdfast(pose='idle', k=0):
    """A lost anchor: a stone the size of a loaf with one hole, two stakes of olive wood through its foot for teeth, and
    a fathom of its own parted cable still through the eye. (The cable from it to what it has hold of is the game's.)"""
    m = Model()
    W, L, T = 0.62, 0.7, 0.17
    weed = M('stone', 3.2, m_mottle(5, 0.6, specks=0.1, speck_t=-1.2), ramp2='weed')

    def stone():
        slab(m, W, L, T, mat=weed, top=M('stone', 3.9, m_mottle(5, 0.5, specks=0.12, speck_t=-1.3)))
        stakes(m, W, T)

    if pose == 'idle':
        m.push(at=(0.02, 0.06, 0.02), rot=-22.0)
        stone()
        m.pop()
        m.part(); m.limb([(-0.12, 0.5, 0.12), (-0.3, 0.52, 0.03), (-0.42, 0.36, 0.03), (-0.36, 0.2, 0.03)], 0.03, ROPE, n=4)
    elif pose == 'wake':
        # up on its two teeth, a little further each frame
        lean = (62.0, 34.0, 10.0)[k]
        standing(m, lean, at=(0, 0.18, 0.02 + 0.06 * k))
        stone()
        unstand(m)
        m.part(); m.limb([(0.0, 0.3, 0.3 + 0.1 * k), (-0.22, 0.42, 0.08), (-0.4, 0.3, 0.03)], 0.03, ROPE, n=4)
    elif pose == 'fly':
        m.push(at=(0, 0.1, 0.5), rx=40.0)
        m.push(rot=30.0 + 90.0 * k)
        m.push(at=(0, -L / 2, -T / 2))
        stone()
        m.pop(); m.pop(); m.pop()
    elif pose == 'bite':
        # dug in, both teeth down, straining over on one corner and then the other
        standing(m, -14.0, at=(0, 0.2, 0.0), roll=(-9.0, 9.0)[k])
        stone()
        unstand(m)
    else:                       # knocked over on its back, teeth in the air
        m.push(at=(0, 0.1, 0.16), rot=30.0, rx=180.0)
        m.push(at=(0, -L / 2, 0))
        stone()
        m.pop(); m.pop()
    return m


# ------------------------------------------------------------------ a great jar adrift
def loose_jar(turn=0.0, rock=0.0):
    """One of the Prompt's great jars, out of its rack and over on its side, with its mouth to the south: as tall as a
    boy and as heavy as his father. turn: how far round it has rolled (degrees); the seal of the house that filled it,
    and the knot of its lid cord, go round with it."""
    m = Model()
    clay = M('clay', 3.6, m_mottle(5, 0.5, specks=0.05, speck_t=1.3), gloss=0.01)
    band = M('clay', 2.7)
    prof = [(0.16, 0.0), (0.3, 0.14), (0.44, 0.5), (0.46, 0.8), (0.36, 1.08), (0.24, 1.2), (0.25, 1.3)]
    m.push(at=(0, 0.72, 0.47), rot=rock)
    m.push(rx=90.0)                      # over on its side: what was up is now south
    m.push(at=(0, 0, -0.65), rot=turn)
    m.part(); m.turned(0, 0, prof, clay, n=12, cap=HOLE)
    m.part(); m.turned(0, 0, [(0.455, 0.6), (0.487, 0.63), (0.455, 0.66)], band, n=12)
    m.part(); m.turned(0, 0, [(0.37, 1.02), (0.4, 1.05), (0.36, 1.08)], band, n=12)
    m.part(); m.turned(0, 0, [(0.27, 1.3), (0.28, 1.34), (0.05, 1.38)], M('wood', 3.9), n=9, cap=M('wood', 4.5))
    # the lid cord, knotted to one side; the seal on the shoulder; a mend of pitch on the belly
    m.part(); m.limb([(-0.27, 0, 1.33), (0.0, 0, 1.41), (0.27, 0, 1.33)], 0.022, ROPE, n=4)
    m.part(); m.blob(0.2, 0.0, 1.4, 0.05, 0.05, 0.04, ROPE, n=5, rings=3)
    m.part(); m.box(0.37, -0.09, 0.86, 0.43, 0.09, 1.02, M('red', 3.0), top=M('red', 3.6))
    m.part(); m.box(-0.5, -0.12, 0.5, -0.44, 0.1, 0.78, M('dark', 1.6), top=M('dark', 2.0))
    m.part(); m.box(-0.07, 0.44, 0.3, 0.07, 0.5, 0.74, M('dark', 1.6), top=M('dark', 2.0))
    m.pop(); m.pop(); m.pop()
    return m


# ------------------------------------------------------------------ the Best Bower
def bower(pose='idle', k=0):
    """Her best bower anchor: a slab of Dilmun limestone as tall as a man, one hole at the head for a cable as thick as
    a wrist, bronze round its foot, and two stakes of oak through the foot that it stands on, and walks on, and holds
    with. Forty nights on the bottom have put weed on its shoulders. (The cable is the game's.)"""
    m = Model()
    W, L, T = 1.62, 2.5, 0.46
    body = M('alabaster', 3.2, m_mottle(8, 0.6, specks=0.06, speck_t=-1.4), ramp2='weed')
    face = M('alabaster', 3.9, m_mottle(8, 0.5, specks=0.07, speck_t=-1.5))

    def stone(stubs=False):
        slab(m, W, L, T, mat=body, top=face, hole=0.2, y_hole=L * 0.8)
        # bronze round the foot of it, deep, with a row of rivets; weed on its shoulders; the two stakes
        m.part(); m.box(-W / 2 - 0.05, -0.05, -0.03, W / 2 + 0.05, 0.4, T + 0.03, SHOE, top=SHOE_TOP)
        for j in range(6):
            m.part(); m.box(-0.62 + j * 0.25 - 0.03, 0.14, T + 0.03, -0.62 + j * 0.25 + 0.03, 0.2, T + 0.05, M('bronze', 5.0))
        for e in (-1, 1):
            # (face down, what shows of them is the stub on its back: the rest is through the deck)
            m.part(); m.limb([(e * 0.46, 0.2, -0.16 if stubs else -0.7), (e * 0.5, 0.18, T * 0.5), (e * 0.64, 0.14, T + 0.8)], [0.07 if stubs else 0.05, 0.13, 0.05], STAKE, n=7)
        wd = M('weed', 3.0, m_mottle(4, 0.7))
        m.part(); m.blob(-0.5, L * 0.6, T, 0.3, 0.42, 0.07, wd, seed=7, bump=0.3, n=8, rings=4)
        m.part(); m.blob(-0.66, L * 0.36, T, 0.16, 0.36, 0.06, wd, seed=9, bump=0.3, n=7, rings=4)
        m.part(); m.blob(0.3, L * 0.93, T, 0.2, 0.12, 0.05, wd, seed=11, bump=0.3, n=6, rings=3)
        # cut in its face by whoever shipped it: three strokes and a bar, the tally mark of a house in Dilmun
        mk = M('alabaster', 1.8)
        for j in range(3):
            m.part(); m.box(0.14 + j * 0.14, L * 0.36, T, 0.19 + j * 0.14, L * 0.56, T + 0.012, mk)
        m.part(); m.box(0.1, L * 0.3, T, 0.56, L * 0.33, T + 0.012, mk)
        # the bronze ring the cable is bent to
        m.part(); m.turned(0.0, L * 0.8, [(0.22, T + 0.0), (0.28, T + 0.05), (0.22, T + 0.1)], SHOE, n=9)

    if pose == 'idle':
        standing(m, (7.0, 9.0)[k], at=(0, 0.3, 0.0))
        stone(); unstand(m)
    elif pose == 'haul':
        # over on one stake, then the other: it walks the way a wardrobe is walked across a room
        roll = (-13.0, -4.0, 13.0, 4.0)[k]
        standing(m, 10.0, at=(roll / 60.0, 0.3, 0.07 * (k % 2 == 0)), roll=roll)
        stone(); unstand(m)
    elif pose == 'rise':
        standing(m, (16.0, 26.0, 34.0)[k], at=(0, 0.3, (0.3, 0.8, 1.2)[k]))
        stone(); unstand(m)
    elif pose == 'slam':
        # down on its face, flukes first
        standing(m, (-30.0, -80.0, -88.0)[k], at=(0, (0.6, 1.9, 2.0)[k], (0.5, 0.08, 0.0)[k]))
        stone(stubs=k > 0); unstand(m)
    elif pose == 'strain':
        standing(m, (30.0, 34.0)[k], at=((-0.03, 0.03)[k], 0.3, 0.0))
        stone(); unstand(m)
    elif pose == 'swing':
        standing(m, 24.0, at=(0, 0.3, 0.5), roll=(-28.0, 28.0)[k])
        stone(); unstand(m)
    else:                           # made fast: on its back on the deck, and going nowhere
        m.push(at=(0, 0.1, 0.0), rot=(8.0))
        stone()
        m.pop()
    return m


def raft_bob(open_, k):
    """The hatch board and its chest, riding: a pixel up, a pixel down."""
    m = Model()
    m.push(at=(0, 0, 0.0 if k == 0 else -0.06), ry=(-2.0, 2.0)[k])
    sp._merge(m, sp.hatch_raft(open_), (0, 0, 0), 0.0)
    m.pop()
    return m


# ------------------------------------------------------------------ pictures and sheets
def icon(name, model, size=16, subs=('Items', 'Menu')):
    a = cut(model)
    h, w = a.shape[:2]
    if h > size or w > size:
        raise SystemExit(f'{name}: {w}x{h} does not fit {size}')
    cv = np.zeros((size, size, 4), np.uint8)
    x0 = (size - w) // 2; y0 = (size - h) // 2 if 'fly' in name else size - h - (size - h) // 4
    cv[y0:y0 + h, x0:x0 + w] = a
    for sub in subs:
        Image.fromarray(cv).save(f'{RES}/{sub}/{name}.png')
    print(name, f'{w}x{h}')
    return cv


def placed(name, model, size, pivot, sub='Items'):
    """A picture with the model's own origin at a known pixel of it."""
    d = forge.draw(model, seed=1, shadow=False)
    cv = np.zeros((size, size, 4), np.uint8)
    paste(cv, d, pivot)
    Image.fromarray(cv).save(f'{RES}/{sub}/{name}.png')
    return cv


def paste(cv, d, pivot, x_off=0, y_off=0):
    a = d.rgba
    h, w = a.shape[:2]
    x0 = x_off + pivot[0] - int(round(d.ax)); y0 = y_off + pivot[1] - int(round(d.ay))
    H, W = cv.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    ex, ey = min(w, W - x0), min(h, H - y0)
    if ex <= sx0 or ey <= sy0:
        return
    sub = a[sy0:ey, sx0:ex]
    dst = cv[y0 + sy0:y0 + ey, x0 + sx0:x0 + ex]
    on = sub[..., 3] > 0
    dst[on] = sub[on]


def sheet(name, size, pivot, anims):
    """anims: (name, dir, [models]). One row each, one square a frame; the model's origin at the pivot of every square."""
    cols = max(len(fr) for _, _, fr in anims)
    cv = np.zeros((size * len(anims), size * cols, 4), np.uint8)
    meta = {"size": size, "pivot": list(pivot), "anims": []}
    for row, (an, dr, frames) in enumerate(anims):
        for i, md in enumerate(frames):
            d = forge.draw(md, seed=1, shadow=False)
            a = d.rgba
            x0 = pivot[0] - int(round(d.ax)); y0 = pivot[1] - int(round(d.ay))
            if x0 < 0 or y0 < 0 or x0 + a.shape[1] > size or y0 + a.shape[0] > size:
                raise SystemExit(f'{name} {an} {i}: {a.shape[1]}x{a.shape[0]} at {x0},{y0} does not fit {size}')
            cell = cv[row * size:(row + 1) * size, i * size:(i + 1) * size]
            paste(cell, d, pivot)
        meta["anims"].append({"name": an, "dir": dr, "row": row, "frames": len(frames)})
    Image.fromarray(cv).save(f'{RES}/Sprites/{name}.png')
    json.dump(meta, open(f'{RES}/Sprites/{name}.json', 'w'))
    print('sheet', name, cv.shape[1], 'x', cv.shape[0])
    return cv


def build():
    out = {}
    out['sleepers_anchor'] = icon('sleepers_anchor', sleepers_anchor(s=0.78))
    out['anchor_out'] = icon('anchor_out', anchor_out())
    out['pocket_brow'] = icon('pocket_brow', brow_item())
    out['anchor_down'] = placed('anchor_down', anchor_down(), 16, (8, 13))
    for i in range(4):
        out[f'anchor_fly_{i}'] = placed(f'anchor_fly_{i}', anchor_fly(i), 16, (8, 14))
    out['holdfast'] = sheet('holdfast', 32, (16, 24), [
        ('idle', 'down', [holdfast('idle')]),
        ('wake', 'down', [holdfast('wake', k) for k in range(3)]),
        ('fly', 'down', [holdfast('fly', k) for k in range(4)]),
        ('bite', 'down', [holdfast('bite', k) for k in range(2)]),
        ('hurt', 'down', [holdfast('hurt')]),
    ])
    out['loosejar'] = sheet('loosejar', 48, (24, 40), [
        ('roll', 'left', [loose_jar(turn=-45.0 * k) for k in range(8)]),
        ('still', 'down', [loose_jar(turn=0.0, rock=r) for r in (-3.0, 3.0)]),
    ])
    out['raft'] = sheet('raft', 64, (32, 46), [
        ('idle', 'down', [raft_bob(False, k) for k in range(2)]),
        ('open', 'down', [raft_bob(True, k) for k in range(2)]),
    ])
    out['bower'] = sheet('bower', 112, (56, 92), [
        ('idle', 'down', [bower('idle', k) for k in range(2)]),
        ('haul', 'down', [bower('haul', k) for k in range(4)]),
        ('rise', 'down', [bower('rise', k) for k in range(3)]),
        ('slam', 'down', [bower('slam', k) for k in range(3)]),
        ('strain', 'down', [bower('strain', k) for k in range(2)]),
        ('swing', 'down', [bower('swing', k) for k in range(2)]),
        ('fast', 'down', [bower('fast')]),
    ])
    return out


if __name__ == '__main__':
    made = build()
    if len(sys.argv) > 1:
        from PIL import ImageDraw
        S = 3
        ims = [Image.fromarray(v) for v in made.values()]
        small = [im for im in ims if im.width <= 16]
        big = [im for im in ims if im.width > 16]
        W = max([sum(i.width + 4 for i in small)] + [i.width for i in big]) + 8
        H = 14 + 20 + sum(i.height + 4 for i in big) + 8
        sh = Image.new('RGBA', (W, H), (58, 52, 70, 255))
        x = 4
        for im in small:
            sh.alpha_composite(im, (x, 14)); x += im.width + 4
        y = 14 + 20
        for im in big:
            sh.alpha_composite(im, (4, y)); y += im.height + 4
        sh = sh.resize((W * S, H * S), Image.NEAREST)
        d = ImageDraw.Draw(sh)
        d.rectangle((0, 0, 330, 20), fill=(0, 0, 0))
        d.text((6, 4), 'INTERNAL TEST  -  the anchor, a Holdfast, a jar, the Bower', fill=(255, 200, 60))
        sh.convert('RGB').save(sys.argv[1]); print(sys.argv[1], sh.size)
