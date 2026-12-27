"""Grass and ways the way the good ones are drawn: flat colour, few tones, edges made of blades, nothing speckled.
meadow(T, mask, ...) and way(T, mask, ...) paint on a Terrain."""
import numpy as np
from scipy import ndimage
from forge import hash2, fbm
import ground
# grass in finer steps than a lawn needs: its patches are only just another green, and its blades and their tips are two and three steps up
ground.RAMPS.setdefault('mead', ground.hexes('#123624', '#22662e', '#358434', '#479c38', '#57ae3e', '#74c04a', '#9cd45e', '#c4ea8a'))

ground.RAMPS.setdefault('sern', ground.hexes('#1a1a30', '#34344e', '#42435e', '#50526c', '#5d6079', '#777b8f', '#989ca6', '#c4c6c8'))
ground.SURF.update(mead='g', sern='g')
FINE = {'lawn': 'mead', 'grass': 'mead', 'sere': 'sern'}


def _d(mask):
    return ndimage.distance_transform_edt(mask) - ndimage.distance_transform_edt(~mask)


def blades(T, mask, seed=1, tall=4, side=2):
    """The same area with an edge of grass blades: they stand up from below into it, hang into it from above, and nibble at its sides."""
    X, Y = T.xx, T.yy
    d = _d(mask); gy, gx = np.gradient(ndimage.gaussian_filter(d, 2.0))
    up = np.abs(gy) >= np.abs(gx) * 0.8
    h = np.floor(hash2(X // 2, np.zeros_like(X) + (gy > 0), T.seed + seed) * (tall + 1)) * (hash2(X // 2, 7, T.seed + seed) > 0.18)
    s = np.floor(hash2(Y // 2, np.zeros_like(X) + (gx > 0) + 3, T.seed + seed) * (side + 1))
    return d > np.where(up, h, s)


GLY = {'big': ('...#....#..', '#..#.#..#..', '.#.##.#.#.#', '.##+##+##+.', '..+##+##+..', '...-----...'), 'tuft': ('..#...#..', '#.#..#..#', '.#.#.#.#.', '.+#+#+#+.', '..+++++..'), 'v': ('#..#.', '.#.#.', '.+#+.'), 'blade': ('#', '#', '+'), 'w': ('#.#.#', '#.#.#', '.+++.')}


def stamp(T, m, x, y, rows, ramp, hi, lo):
    r = T.ramp(ramp)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            xx, yy = x + i, y + j
            if ch != '.' and 0 <= xx < T.W and 0 <= yy < T.H and m[yy, xx]:
                T.rid[yy, xx] = r; T.tone[yy, xx] = hi if ch == '#' else lo if ch == '+' else lo - 1.0; T.hgt[yy, xx] = 0.6 if ch == '#' else 0.2


def meadow(T, mask, seed=1, ramp='mead', base=3, thick=1.0, flowers='wy', keep=None, bloom=0.6):
    """Flat grass, darker where it is deeper, and the edge between the two made of blades; tufts in families; flowers in small companies."""
    X, Y = T.xx, T.yy
    ramp = FINE.get(ramp, ramp); base = 3; thick = min(1.0, thick * 1.8)
    n = fbm(X / 58.0, Y / 24.0, T.seed + seed, 2)
    T.put(mask, ramp, float(base), 0.0)
    deep = blades(T, n < 0.33, seed + 3, 3, 1) & mask
    T.put(deep, ramp, base - 1.0, 0.0)
    light = blades(T, n > 0.62, seed + 5, 3, 1) & mask
    T.put(light, ramp, base + 1.0, 0.0)
    rng = np.random.default_rng(T.seed + seed)
    ok = ndimage.binary_erosion(mask, iterations=4)
    if keep is not None: ok &= ~ndimage.binary_dilation(keep, iterations=5)
    area = mask.sum() / 256.0
    for _ in range(int(area * 0.26 * thick)):
        cx, cy = rng.integers(0, T.W), rng.integers(0, T.H)
        if not ok[cy, cx]: continue
        t = T.tone[cy, cx]
        for k in range(int(rng.integers(2, 5))):
            x, y = int(cx + rng.normal(0, 13)), int(cy + rng.normal(0, 8))
            if 0 <= x < T.W - 11 and 0 <= y < T.H - 6 and ok[y, x] and ok[y + 5, x + 9]:
                g = GLY['big' if k == 0 else ('tuft', 'v', 'tuft', 'w', 'v')[int(rng.integers(0, 5))]]
                stamp(T, ok, x, y, g, ramp, 6.0 if k % 3 == 0 else 5.0, t - 1.4)
    if flowers:
        for _ in range(int(area * 0.045 * thick)):
            cx, cy = rng.integers(0, T.W), rng.integers(0, T.H)
            if not ok[cy, cx]: continue
            f = 'flower_' + flowers[int(rng.integers(0, len(flowers)))]
            for k in range(int(rng.integers(3, 7))):
                x, y = int(cx + rng.normal(0, 9)), int(cy + rng.normal(0, 6))
                if 1 <= x < T.W - 2 and 1 <= y < T.H - 2 and ok[y, x]:
                    for (i, j, c) in ((0, -1, 2), (-1, 0, 2), (1, 0, 1), (0, 1, 1), (0, 0, 0)):
                        T.rid[y + j, x + i] = T.ramp(f); T.tone[y + j, x + i] = c; T.hgt[y + j, x + i] = 0.8


def way(T, mask, seed=3, ramp='path', base=4.0, grass='mead', gbase=3, spots=0.8):
    """A trodden way: one flat colour, a few darker ovals in it, the grass standing up over its near edge and throwing a shadow on it from the far one."""
    m = blades(T, mask, seed, 4, 2)
    T.put(m, ramp, float(base), 0.0)
    # its own second tone, along both sides and in flat ovals
    d = _d(m)
    T.put(m & (d <= 2.2), ramp, base - 0.9, 0.0)
    rng = np.random.default_rng(T.seed + seed)
    ys, xs = np.nonzero(m & (d > 4))
    for _ in range(int(len(ys) / 240.0 * spots)):
        i = int(rng.integers(0, len(ys))); rx, ry = rng.uniform(2.5, 5.0), rng.uniform(1.4, 2.4)
        o = ((T.xx - xs[i]) / rx) ** 2 + ((T.yy - ys[i]) / ry) ** 2 <= 1
        T.put(o & m & (d > 2.2), ramp, base - 0.9, -0.2)
        T.put(o & m & (d > 2.2) & ~np.roll(o, 1, 0), ramp, base - 1.8, -0.3)
    # the shade under the grass that hangs over its far edge, and the lit tips of what stands up over its near one
    above = np.roll(~m, 1, 0) & m; above2 = np.roll(above, 1, 0) & m
    T.put(above, ramp, base - 2.4, -0.4); T.put(above2, ramp, base - 1.5, -0.2)
    tips = ~m & np.roll(m, 1, 0) & (T.rid == T.ramp(grass))
    T.tone[tips] = gbase + 3.4
    under = ~m & np.roll(tips, 1, 0) & (T.rid == T.ramp(grass)); T.tone[under] = gbase + 2.0
    edge = ~m & np.roll(m, -1, 0) & (T.rid == T.ramp(grass)); T.tone[edge] = gbase - 1.6
    return m


def track(T, mask, seed=3, ramp='dust', base=3.55, edge='earth', eat=6.0, stones=0.5):
    """What wild.track was called for, the new way: the same path a little wider, its edge made of blades. Returns where it is."""
    m = ndimage.binary_dilation(mask, iterations=2)
    d = _d(m); X, Y = T.xx, T.yy
    m = d + (fbm(X / 24.0, Y / 16.0, T.seed + seed, 2) - 0.5) * min(eat, 5.0) > 0          # (no path is as wide everywhere)
    grass = next((g for g in ('mead', 'sern') if g in T.names), 'mead')
    return way(T, m, seed, 'path' if grass == 'mead' else 'dust', 4.0 if grass == 'mead' else 4.0, grass, 3)


if __name__ == '__main__':
    import sys
    from PIL import Image, ImageDraw
    from ground import Terrain
    import wild
    out = Image.new('RGB', (210 * 3 * 2 + 6, 140 * 3), (0, 0, 0))
    for k in (0, 1):
        T = Terrain(210, 140, 11)
        road = T.stroke([(0, 112), (60, 84), (120, 60), (210, 20)], 17) | T.stroke([(120, 60), (124, 140)], 15)
        if k == 0:
            wild.meadow(T, T.all(), seed=1); wild.track(T, road, seed=3)
        else:
            meadow(T, T.all(), seed=1, keep=road); way(T, road, seed=3)
        rgb, nm = T.render()
        out.paste(Image.fromarray(rgb).resize((630, 420), 0), (k * 636, 0))
    ImageDraw.Draw(out).text((4, 2), 'INTERNAL TEST: left as it is, right tried', fill=(255, 255, 0)); out.save(sys.argv[1])
