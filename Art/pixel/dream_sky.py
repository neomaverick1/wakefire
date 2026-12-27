"""dream_sky.py -> Resources/Textures/dream_sky.png: the sky that is under and round everything in the dream, 512 x 512, and it joins at all its edges.
Few colours, laid on in flat pieces with a dither where two meet; stars of three sizes; and the figures the watchers of Ashkel drew between them, in gold:
the Bull of Heaven, the Lion, the Scorpion, the True Shepherd, the Wagon, the Field, the Goat-Fish (star places as they are in the real sky, near enough)."""
import math, os, sys
import numpy as np
from PIL import Image
N = 512
rng = np.random.default_rng(1207)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
# from the deep to the clouds: night violet, wine, teal (the dream's own colours, WF_DreamPalette)
PAL = np.array([[12, 6, 30], [20, 9, 44], [32, 14, 62], [48, 21, 84], [58, 34, 104], [44, 62, 116], [38, 92, 122], [66, 134, 142]], float)


def noise(per, seed):
    """Smooth noise that repeats: per cells across."""
    g = np.random.default_rng(seed).random((per, per)); t = np.arange(N) * per / N; i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); j = (i + 1) % per
    a = g[np.ix_(i, i)] * (1 - f)[None] + g[np.ix_(i, j)] * f[None]; b = g[np.ix_(j, i)] * (1 - f)[None] + g[np.ix_(j, j)] * f[None]
    return a * (1 - f)[:, None] + b * f[:, None]


def sky():
    a = noise(3, 1) * 0.55 + noise(6, 2) * 0.27 + noise(12, 3) * 0.12 + noise(24, 4) * 0.06
    warp = (noise(4, 9) - 0.5) * 60; Y, X = np.mgrid[0:N, 0:N]; a = a[(Y + warp.astype(int)) % N, (X + (noise(4, 10) - 0.5).astype(float).__mul__(60).astype(int)) % N]
    a = (a - a.min()) / (a.max() - a.min()); band = np.clip((a - 0.30) / 0.66, 0, 1) ** 1.25 * 6.4
    d = np.tile(BAYER, (N // 4, N // 4)); lev = np.clip(np.floor(band + (d - 0.5) * 0.55 + 0.5), 0, 7).astype(int)
    return PAL[lev], band


# name, middle on the tile, size in pixels, stars (x right, y down, how bright 1..3), lines
FIG = [
    ('bull', (118, 120), 150, [(.50, .58, 3), (.42, .50, 1), (.38, .44, 1), (.44, .62, 1), (.52, .50, 1), (.16, .10, 2), (.02, .34, 2), (.70, .74, 1), (.86, .80, 1), (.78, .28, 1), (.80, .25, 1), (.77, .24, 1), (.82, .29, 1), (.79, .31, 1)],
     [(5, 2), (2, 1), (1, 0), (0, 3), (3, 6), (0, 4), (4, 2), (3, 7), (7, 8)]),
    ('lion', (366, 98), 150, [(.70, .68, 3), (.70, .50, 1), (.64, .38, 2), (.68, .24, 1), (.80, .16, 1), (.88, .24, 1), (.24, .36, 2), (.22, .56, 1), (.02, .60, 3), (.44, .42, 1)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 9), (9, 6), (6, 8), (8, 7), (7, 0), (6, 7)]),
    ('scorpion', (404, 352), 164, [(.62, .24, 3), (.70, .18, 1), (.56, .32, 1), (.86, .02, 2), (.88, .14, 2), (.88, .28, 1), (.50, .48, 1), (.48, .62, 1), (.46, .76, 1), (.34, .86, 1), (.20, .84, 1), (.12, .72, 1), (.17, .62, 3), (.12, .60, 1)],
     [(3, 4), (4, 5), (4, 1), (1, 0), (0, 2), (2, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 13)]),
    ('shepherd', (150, 352), 176, [(.34, .28, 3), (.66, .30, 2), (.44, .52, 2), (.50, .50, 2), (.56, .48, 2), (.40, .80, 2), (.68, .78, 3), (.50, .16, 1), (.26, .08, 1), (.22, .00, 1), (.84, .30, 1), (.88, .40, 1), (.86, .20, 1), (.82, .52, 1)],
     [(0, 7), (7, 1), (0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6), (5, 6), (0, 8), (8, 9), (1, 10), (12, 10), (10, 11), (11, 13)]),
    ('wagon', (270, 226), 118, [(.02, .30, 2), (.20, .24, 2), (.36, .36, 2), (.52, .46, 1), (.58, .74, 2), (.92, .74, 2), (.96, .38, 3)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]),
    ('goatfish', (268, 470), 104, [(.98, .06, 2), (.94, .20, 2), (.74, .66, 1), (.60, .84, 1), (.30, .60, 1), (.04, .34, 2), (.16, .34, 1), (.46, .34, 1)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 1)]),
    ('field', (20, 236), 96, [(.10, .16, 2), (.84, .10, 2), (.90, .84, 2), (.14, .88, 2), (.50, -.12, 1)], [(0, 1), (1, 2), (2, 3), (3, 0), (1, 4)]),
]


def star(a, x, y, big, col):
    """1: a point. 2: a point with four faint ones. 3: a cross with a white heart."""
    x, y = int(round(x)) % N, int(round(y)) % N
    def put(dx, dy, k): p = a[(y + dy) % N, (x + dx) % N]; p[:] = p * (1 - k) + np.array(col) * k
    put(0, 0, 1.0 if big > 1 else 0.86)
    if big >= 2:
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(*d, 0.62 if big > 2 else 0.34)
    if big >= 3:
        a[y, x] = (255, 252, 236)
        for d in ((2, 0), (-2, 0), (0, 2), (0, -2)): put(*d, 0.30)
        for d in ((1, 1), (-1, 1), (1, -1), (-1, -1)): put(*d, 0.26)


def line(a, x0, y0, x1, y1, col, k=0.42):
    """A thin gold line, a pixel on and a pixel off where it nears a star, so the stars stay what is seen."""
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        t = i / n; d = min(i, n - i)
        if d < 4 or (i % 4 == 3): continue
        x, y = int(round(x0 + (x1 - x0) * t)) % N, int(round(y0 + (y1 - y0) * t)) % N
        a[y, x] = a[y, x] * (1 - k) + np.array(col) * k


def main(out):
    a, band = sky()
    for i in range(620):                                                                # the small ones, thicker where the clouds are thin
        x, y = rng.integers(0, N, 2)
        if band[y, x] > 3.6 and rng.random() < 0.7: continue
        k = rng.random(); star(a, x, y, 1 if k < 0.90 else 2, [(150, 160, 220), (120, 190, 200), (220, 200, 230)][rng.integers(3)] if k < 0.90 else (226, 230, 255))
    GOLD = (236, 184, 86)
    for name, (cx, cy), size, stars, lines in FIG:
        P = [(cx + (x - 0.5) * size, cy + (y - 0.5) * size, b) for x, y, b in stars]
        for i, j in lines: line(a, P[i][0], P[i][1], P[j][0], P[j][1], GOLD)
        for x, y, b in P: star(a, x, y, min(3, b + 0) if b > 1 else 2 if b == 1 and size > 0 else 1, (255, 222, 140))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im.save(out); print(out, im.size)
    return im


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'Wakefire', 'Resources', 'Textures', 'dream_sky.png')
    main(out)
