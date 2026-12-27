"""The pack itself: what the pages of the pause screen are painted on. A slab of dark stone in a bronze frame, a course of the temple's
blue brick across the top of it, a niche with a lamp in it for whatever he is looking at, and a bronze tray for each thing.
Everything here is a height and a material for every pixel, lit from over the left shoulder, painted with the game's ramps (paint.py).
  python3 menu.py            writes them into Resources/Menu and Resources/UI
  python3 menu.py look <png> puts a mock of the whole page together, to be looked at"""
import sys
import numpy as np
from PIL import Image, ImageDraw
import paint
from paint import BAYER, NAMES, RES, TONES, hexes, save

L = np.array([-0.55, -0.62, 0.56]); L = L / np.linalg.norm(L)       # (y runs down here)
ID = {n: i for i, n in enumerate(NAMES)}
RAMP = {k: TONES[i] for k, i in ID.items() if k}
def fine(r):
    r = np.asarray(r, float); out = [r[0]]
    for a, b in zip(r, r[1:]): out += [(a + b) / 2, b]
    return np.array(out)
RAMP['slab'] = fine(hexes('#08060f', '#0e0b1a', '#151126', '#1d1833', '#272142', '#342c55', '#453b6c'))
RAMP['brick'] = fine(hexes('#081040', '#0f1c62', '#18308c', '#2a4cb4', '#4470d4', '#7ca2ee', '#c4dcff'))
RAMP['warm'] = fine(hexes('#0c0712', '#1c0f1a', '#331a20', '#542a24', '#7c4128', '#a8602f', '#d28c44', '#f0bc6c'))


class Face:
    """a piece of it: how high every pixel stands and what it is made of"""
    def __init__(s, w, h, mat='slab', tone=0.34):
        s.w, s.h = w, h
        s.z = np.zeros((h, w)); s.t = np.full((h, w), float(tone)); s.m = np.full((h, w), mat, dtype=object); s.k = np.full((h, w), 0.16); s.a = np.ones((h, w), bool)
        s.y, s.x = np.mgrid[0:h, 0:w]

    def set(s, w, mat=None, tone=None, z=None, k=None):
        if mat is not None: s.m[w] = mat
        if tone is not None: s.t[w] = tone[w] if isinstance(tone, np.ndarray) else tone
        if z is not None: s.z[w] = z[w] if isinstance(z, np.ndarray) else z
        if k is not None: s.k[w] = k

    def rect(s, x, y, w, h): return (s.x >= x) & (s.x < x + w) & (s.y >= y) & (s.y < y + h)

    def moulding(s, x, y, w, h, prof, mat='bronze', tone=0.52, k=0.17):
        """a frame round a rectangle: prof = how high it stands, pixel by pixel from the outside in"""
        d = np.minimum(np.minimum(s.x - x, x + w - 1 - s.x), np.minimum(s.y - y, y + h - 1 - s.y))
        for i, p in enumerate(prof): s.set(d == i, mat, tone, p, k)
        return d

    def draw(s, wrap=False, dither=0.5):
        z = np.pad(s.z, 1, mode='wrap' if wrap else 'edge')
        gx = (z[1:-1, 2:] - z[1:-1, :-2]) / 2; gy = (z[2:, 1:-1] - z[:-2, 1:-1]) / 2
        n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        t = s.t + (n @ L - L[2]) * s.k / 0.16 * 0.62
        out = np.zeros((s.h, s.w, 4), np.uint8); d = BAYER[s.y % 4, s.x % 4] * dither
        for m in np.unique(s.m[s.a].astype(str)):
            r = RAMP[m]; w = s.a & (s.m == m)
            out[w, :3] = r[np.floor(t[w] * (len(r) - 1) + 0.5 + d[w]).astype(int).clip(0, len(r) - 1)]; out[w, 3] = 255
        return out


def noise(w, h, cell, seed, wrap=True):
    r = np.random.default_rng(seed); a = r.random((max(1, h // cell), max(1, w // cell)))
    im = Image.fromarray((np.pad(a, 2, mode='wrap') * 255).astype(np.uint8)).resize(((a.shape[1] + 4) * cell, (a.shape[0] + 4) * cell), Image.BICUBIC)
    return np.asarray(im)[2 * cell:2 * cell + h, 2 * cell:2 * cell + w] / 255.0


# ---------------------------------------------------------------- the slab, in nine pieces
C, TOP, BOT, TILE = 24, 28, 24, 32
def panel(w=C * 2 + TILE, h=TOP + BOT + TILE):
    f = Face(w, h, 'slab', 0.36)
    grain = noise(TILE, TILE, 8, 3) * 0.5 + noise(TILE, TILE, 4, 4) * 0.3 + noise(TILE, TILE, 2, 5) * 0.2
    g = np.tile(grain, (h // TILE + 2, w // TILE + 2)); g = np.roll(g, (TOP % TILE, C % TILE), (0, 1))[:h, :w]
    f.t = 0.30 + (g - 0.5) * 0.16; f.z = g * 1.2
    # darker towards the edges of it
    edge = np.minimum(np.minimum(f.x, w - 1 - f.x), np.minimum(f.y - 18, h - 1 - f.y))
    f.t -= 0.15 * np.clip(1 - (edge - 6) / 14.0, 0, 1)
    # the course of blue brick at the top: two rows, a gold line under them
    by = f.y - 6; bx = (f.x - C) % 16; row = by // 6; off = np.where(row % 2 == 0, 0, 8); joint = ((f.x - C + off) % 16 == 0) | (by % 6 == 5)
    br = (f.y >= 6) & (f.y < 18)
    f.set(br, 'brick', 0.40 + (noise(w, h, 4, 9) - 0.5) * 0.16, np.where(joint, 0.0, 1.3), 0.13)
    f.set(br & joint, 'brick', 0.12, 0.0)
    f.set((f.y == 18), 'gold', 0.66, 1.2, 0.16); f.set((f.y == 19), 'gold', 0.40, 0.6, 0.16); f.set((f.y == 20), 'slab', 0.02, 0.0)
    # the frame
    f.moulding(0, 0, w, h, [0, 1.6, 2.6, 2.4, 1.0, 0.0], 'bronze', 0.50, 0.17)
    d = np.minimum(np.minimum(f.x, w - 1 - f.x), np.minimum(f.y, h - 1 - f.y))
    f.set(d == 0, 'dark', 0.1, 0); f.set(d == 5, 'dark', 0.0, 0); f.set(d == 2, 'gold', 0.62)
    # nails along it, one to a tile
    for (cx, cy) in [((C + 16), 2.5), ((C + 16), h - 3.5)] + [(2.5, TOP + 16), (w - 3.5, TOP + 16)]:
        r = np.hypot(f.x - cx, f.y - cy); f.set(r < 2.1, 'gold', 0.66, np.sqrt(np.clip(4.6 - r * r, 0, 9)) * 1.6 + 2.0, 0.16)
    # a plate at every corner, with a flower of the temple's on it
    for (cx, cy) in ((8, 8), (w - 9, 8), (8, h - 9), (w - 9, h - 9)):
        q = np.maximum(np.abs(f.x - cx), np.abs(f.y - cy)); f.set(q <= 8, 'dark', 0.05, 0); f.set(q <= 7, 'gold', 0.56, np.clip(8 - q, 0, 2.0) * 1.3, 0.17); f.set(q <= 5, 'brick', 0.34, 1.2, 0.12); f.set(q == 5, 'brick', 0.10, 0.6)
        r = np.hypot(f.x - cx, f.y - cy); a = np.arctan2(f.y - cy, f.x - cx); pet = r < 4.4 * (0.62 + 0.38 * np.abs(np.cos(a * 2)))
        f.set(pet & (q < 5), 'gold', 0.70, 2.4 - 0.3 * r, 0.14); f.set(r < 1.2, 'red', 0.62, 3.0)
    return f.draw()


def tray(state):
    """a box for one thing, 26 across. 0 nothing in it, 1 something, 2 the cursor on it, 3 it is what the item button does"""
    n = 26; f = Face(n, n, 'slab', 0.2)
    d = f.moulding(0, 0, n, n, [0, 1.8, 1.2, 0.0], 'gold' if state >= 2 else 'bronze', {0: 0.24, 1: 0.46, 2: 0.74, 3: 0.58}[state], 0.18)
    f.set(d == 0, 'dark', 0.0, 0); f.set(d == 3, 'dark', 0.0, 0)
    inn = d >= 4
    cx = cy = (n - 1) / 2; r = np.hypot(f.x - cx, f.y - cy) / 13.0
    lit = {0: 0.10, 1: 0.24, 2: 0.52, 3: 0.40}[state]
    # sunk: the shadow of its own rim along the top and the left of it, and a little light in the middle
    sh = np.clip(1 - np.minimum(f.x - 4, f.y - 4) / 5.0, 0, 1)
    f.set(inn, 'warm' if state >= 2 else 'slab', np.clip(lit * (1.05 - 0.75 * r) - 0.12 * sh, 0.0, 1), 0.0, 0.0)
    if state == 0:      # nothing yet: the mark where something has lain
        q = np.abs(f.x - cx) + np.abs(f.y - cy); f.set((q < 4.2) & (q > 2.0), 'slab', 0.34)
    for (x, y) in ((1, 1), (n - 2, 1), (1, n - 2), (n - 2, n - 2)): f.set((f.x == x) & (f.y == y), 'gold', 0.9 if state >= 2 else 0.6)
    return f.draw(dither=0.7)


def niche(w=78, h=78, flick=0):
    """where a thing is looked at: a niche in the slab with an arch over it, a round of bronze to stand it on, and a lamp somewhere below"""
    f = Face(w, h, 'slab', 0.36); cx = (w - 1) / 2
    d = f.moulding(0, 0, w, h, [0, 1.6, 2.4, 1.2, 0], 'bronze', 0.50, 0.17); f.set(d == 0, 'dark', 0.0, 0); f.set(d == 4, 'dark', 0.0, 0); f.set(d == 2, 'gold', 0.60)
    inn = d >= 5
    # the masonry round the arch
    R = w / 2 - 11; ay = 8 + R; r = np.hypot(f.x - cx, f.y - ay); hole = inn & (np.abs(f.x - cx) <= R) & (f.y >= ay) | (inn & (r <= R) & (f.y < ay))
    row = (f.y - 5) // 7; jx = ((f.x + (row % 2) * 6) % 13 == 0) | ((f.y - 5) % 7 == 6); g = noise(w, h, 3, 11)
    f.set(inn, 'slab', 0.52 + (g - 0.5) * 0.2, np.where(jx, 0, 1.4) + g, 0.14); f.set(inn & jx, 'slab', 0.16, 0)
    ring = (r > R) & (r <= R + 5) & (f.y < ay) | ((np.abs(f.x - cx) > R) & (np.abs(f.x - cx) <= R + 5) & (f.y >= ay)); ring &= inn
    a = np.degrees(np.arctan2(ay - f.y, f.x - cx)); vj = np.where(f.y < ay, (a % 18) < 2.4, (f.y - int(ay)) % 9 == 0)
    f.set(ring, 'brick', 0.42, np.where(vj, 0, 1.6), 0.14); f.set(ring & vj, 'brick', 0.08, 0)
    e = (r > R) & (r <= R + 1.2) & (f.y < ay) | ((np.abs(f.x - cx) > R) & (np.abs(f.x - cx) <= R + 1.2) & (f.y >= ay)); f.set(e & inn, 'gold', 0.62, 2.0, 0.10)
    # inside: dark at the top of it, and the light coming up from the foot
    ly = h - 15.0; k = 1.0 + (0.0, 0.05, -0.04)[flick]
    dist = np.hypot((f.x - cx) * 1.05, (f.y - ly) * 0.92) / (h * 0.86) / k
    rays = 0.05 * np.cos(np.arctan2(ly + 6 - f.y, f.x - cx) * 14 + flick) * np.clip((ly - f.y) / 30.0, 0, 1)
    f.set(hole, 'warm', np.clip(0.64 * np.clip(1 - dist, 0, 1) ** 1.25 + rays * (1 - dist).clip(0, 1) + 0.03, 0.02, 0.9), 0, 0)
    side = hole & (np.abs(f.x - cx) > R - 3); f.t[side] *= 0.55
    # the round it stands on
    ey = h - 13.5; q = ((f.x - cx) / 26.0) ** 2 + ((f.y - ey) / 5.6) ** 2; q2 = ((f.x - cx) / 26.0) ** 2 + ((f.y - ey - 3.6) / 5.6) ** 2
    f.set((q2 <= 1) & (f.y >= ey), 'bronze', 0.34 + 0.24 * np.cos((f.x - cx) / 26.0 * 1.4 + 0.5), 0, 0); f.set((q2 <= 1) & (f.y >= ey) & (((f.x - int(cx)) % 6) == 0), 'gold', 0.60)
    f.set(q <= 1, 'gold', 0.74 - 0.16 * (f.x - cx) / 26.0, 0, 0); f.set(q <= 0.86, 'bronze', 0.62 - 0.20 * (f.x - cx) / 26.0, 0, 0); f.set((q <= 0.60) & (q > 0.50), 'gold', 0.70); f.set(q <= 0.44, 'bronze', 0.50)
    f.set(inn & (f.y > h - 7), 'slab', 0.18, 0, 0)
    return f.draw(dither=0.8)


def tablet(w=TILE + 16, h=TILE + 16):
    """where the words go: a tray sunk in the slab"""
    f = Face(w, h, 'slab', 0.15); d = f.moulding(0, 0, w, h, [0, -1.2, 0.0], 'bronze', 0.26, 0.16); f.set(d == 0, 'dark', 0.3, 0); f.set(d == 2, 'dark', 0.0, 0)
    inn = d >= 3; sh = np.clip(1 - np.minimum(f.x - 3, f.y - 3) / 6.0, 0, 1); f.set(inn, 'slab', 0.17 - 0.10 * sh, 0, 0)
    return f.draw(dither=0.6)


def itembox():
    """the box on the game's own screen for what the item button does: 26 across, and solid"""
    return tray(3)


def make():
    n = 0
    n += save(panel(), f'{RES}/Menu/slab.png'); n += save(tablet(), f'{RES}/Menu/tablet.png')
    for i in range(4): n += save(tray(i), f'{RES}/Menu/tray_{i}.png')
    for i in range(3): n += save(niche(flick=i), f'{RES}/Menu/niche_{i}.png')
    n += save(itembox(), f'{RES}/UI/itembox.png')
    print('menu:', n // 1024, 'KB')


def nine(src, w, h, l, t, r, b):
    H, W = src.shape[:2]; xs = np.concatenate([np.arange(l), l + (np.arange(w - l - r) % (W - l - r)), np.arange(W - r, W)]); ys = np.concatenate([np.arange(t), t + (np.arange(h - t - b) % (H - t - b)), np.arange(H - b, H)])
    return src[np.ix_(ys, xs)]


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'look':
        W, H = 400, 180; out = Image.new('RGB', (W, H), (30, 34, 40))
        pw, ph = 388, 174; bg = Image.fromarray(nine(panel(), pw, ph, C, TOP, C, BOT)); out.paste(bg, ((W - pw) // 2, (H - ph) // 2), bg)
        x0, y0 = (W - pw) // 2 + 12, 28
        for i in range(17):
            st = 2 if i == 7 else 3 if i == 0 else 0 if i in (5, 14) else 1; x = x0 + (i if i < 6 else i - 6) * 29; y = y0 + (0 if i < 6 else 28)
            im = Image.fromarray(tray(st)); out.paste(im, (x, y), im)
            if st:
                n = ['wakefire', 'fork_zig', 'pocket', 'sun_wheel', 'dawn_horn', 'sleepers_anchor', 'khopesh', 'mirror_shield', 'night_oil', 'bronze_lamp', 'flame_vessel', 'big_key', 'ghost_key', 'hill_key', 'figs', 'drumstick', 'scroll'][i]
                a = paint.STILL.get(n, -28); k = Image.fromarray(paint.frames(n, 24, 1, a, a)[0]); out.paste(k, (x + 1, y + 1), k)
        nb = Image.fromarray(niche()); out.paste(nb, (x0, 87), nb); it = Image.fromarray(paint.frames('mirror_shield', 64, 1, -26, -26)[0]); out.paste(it, (x0 + 9, 87 + 6), it)
        tb = Image.fromarray(nine(tablet(), pw - 24 - 86, 82, 8, 8, 8, 8)); out.paste(tb, (x0 + 86, 87), tb)
        out = out.resize((W * 3, H * 3), 0); ImageDraw.Draw(out).text((4, 4), 'INTERNAL TEST', fill=(230, 200, 120)); out.save(sys.argv[2])
    else: make()
