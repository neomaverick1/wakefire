"""The tufts and the flowers of a drawn ground, lifted off it, so that the wind can go through them.

ground3 stamps them into the ground, and there they stood as if they were painted on the floor. This finds each of them again by its own
shape (it is always the same dozen), puts the plain green back where their tips were, and writes the tips to a picture of their own,
Maps/<map>_blades.png. The game lays that over the ground a pixel to one side when a gust goes by, or when somebody walks through
(WFSprite, _BladeTex). Its alpha says what a pixel is: 0 nothing; over 127 a part of a plant, 128 + 64 if it is high up on it (it goes first
and farthest), and the low five bits are the plant's own number, so that no two neighbours nod together.

  python3 grass.py [map ...]"""
import hashlib, os, sys
import numpy as np
from PIL import Image
from PIL.PngImagePlugin import PngInfo
from scipy import ndimage
import ground, ground3
from ground import Terrain

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RES = f'{ROOT}/Assets/Wakefire/Resources'
OPEN = ['ashkel', 'lowtown', 'harbour', 'terraces', 'cliffs', 'temple_yard', 'necropolis', 'necro_road']
PAD = 6


def shapes():
    """Every plant there is, on every green it can stand on: (name, [(dx, dy, colour)], [(dx, dy, how far up)])."""
    out = []
    for ramp in ('mead', 'sern'):
        for base in (3.0, 2.0, 4.0):
            for name, rows in ground3.GLY.items():
                if name == 'blade': continue
                for hi in (6.0, 5.0):
                    T = Terrain(28, 20, 1); T.put(T.all(), ramp, base, 0.0)
                    ground3.stamp(T, T.all(), PAD, PAD, rows, ramp, hi, base - 1.4)
                    rgb, _ = T.render(); n = len(rows)
                    px = [(i, j, tuple(int(v) for v in rgb[PAD + j, PAD + i]), ch) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != '.']
                    out.append((f'{ramp} {name} {base:.0f} {hi:.0f}', [p for p in px], n))
            for f in ('w', 'y', 'r'):
                T = Terrain(28, 20, 1); T.put(T.all(), ramp, base, 0.0)
                px = []
                for (i, j, c) in ((0, -1, 2), (-1, 0, 2), (1, 0, 1), (0, 1, 1), (0, 0, 0)):
                    T.rid[PAD + 1 + j, PAD + 1 + i] = T.ramp('flower_' + f); T.tone[PAD + 1 + j, PAD + 1 + i] = c; T.hgt[PAD + 1 + j, PAD + 1 + i] = 0.8
                rgb, _ = T.render()
                for (i, j) in ((0, -1), (-1, 0), (1, 0), (0, 1), (0, 0)): px.append((1 + i, 1 + j, tuple(int(v) for v in rgb[PAD + 1 + j, PAD + 1 + i]), 'f'))
                out.append((f'{ramp} flower_{f} {base:.0f}', px, 3))
    # (the big ones first: a small one is found inside a big one otherwise)
    return sorted(out, key=lambda s: -len(s[1]))


def find(g, S):
    """[(x, y, shape)] of every plant in the picture g, none of them twice."""
    H, W, _ = g.shape; code = g[..., 0].astype(np.int32) << 16 | g[..., 1].astype(np.int32) << 8 | g[..., 2]
    taken = np.zeros((H, W), bool); L = []
    for name, px, n in S:
        ok = np.ones((H, W), bool)
        for (i, j, c, ch) in px:
            want = c[0] << 16 | c[1] << 8 | c[2]
            m = np.zeros((H, W), bool); m[:H - j or None, :W - i or None] = code[j:, i:] == want; ok &= m
            if not ok.any(): break
        for y, x in zip(*np.nonzero(ok)):
            if any(taken[y + j, x + i] for (i, j, c, ch) in px): continue
            for (i, j, c, ch) in px: taken[y + j, x + i] = True
            L.append((x, y, px, n))
    return L


def lift(name, out=None):
    G = Image.open(f'{RES}/Maps/{name}_ground.png'); mode = G.mode; g = np.array(G.convert('RGB')); nm = np.array(Image.open(f'{RES}/Maps/{name}_ground_lin.png').convert('RGBA'))
    H, W, _ = g.shape; o = out or f'{RES}/Maps'; was = f'{o}/{name}_blades.png'
    # (a ground they have been lifted off already is left alone: only the few it did not know would be found on it)
    if os.path.exists(was) and Image.open(was).info.get('ground') == hashlib.sha1(g.tobytes()).hexdigest(): print(name, 'done already'); return
    L = find(g, shapes())
    if not L: print(name, 'no plants found: left as it is'); return
    b = np.zeros((H, W, 4), np.uint8); all_ = np.zeros((H, W), bool); rng = np.random.default_rng(len(name) * 1000 + W)
    for (x, y, px, n) in L:
        own = int(rng.integers(0, 32))
        for (i, j, c, ch) in px:
            # the roots stay where they are, in the ground; what stands up goes with the wind, the upper half of it first
            if ch != 'f' and j >= n - 1: continue
            up = ch != 'f' and j < n / 2.0                 # (a flower only nods: one pixel, in the strongest of it)
            b[y + j, x + i, :3] = c; b[y + j, x + i, 3] = 128 + (64 if up else 0) + own; all_[y + j, x + i] = True
    # the plain green back where they were: the nearest ground that is no part of any of them
    any_ = all_.copy()
    for (x, y, px, n) in L:
        for (i, j, c, ch) in px: any_[y + j, x + i] = True
    iy, ix = ndimage.distance_transform_edt(any_, return_distances=False, return_indices=True)
    g2, n2 = g.copy(), nm.copy(); g2[all_] = g[iy, ix][all_]; n2[all_] = nm[iy, ix][all_]
    os.makedirs(o, exist_ok=True); note = PngInfo(); note.add_text('ground', hashlib.sha1(g2.tobytes()).hexdigest())
    Image.fromarray(g2).convert(mode).save(f'{o}/{name}_ground.png'); Image.fromarray(n2).save(f'{o}/{name}_ground_lin.png'); Image.fromarray(b).save(was, pnginfo=note)
    print(name, f'{W}x{H}', len(L), 'plants', int(all_.sum()), 'pixels of them stand up')


if __name__ == '__main__':
    for m in sys.argv[1:] or OPEN: lift(m, os.environ.get('GRASS_OUT'))
