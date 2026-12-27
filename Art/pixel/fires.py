"""Fire, drawn the way a hand draws it: tongues with one clear edge, nested in one another, in four flat colours, white at the root; a lick that has come
away from the top and is going up on its own. tongues(H, W, ...) paints one frame; put(out, model, on) lays every fire of a model over its drawn picture."""
import math
import numpy as np
from forge import hash2

WARM = ((150, 32, 16), (226, 84, 20), (255, 172, 44), (255, 244, 196))
SMALL = ((206, 66, 18), (246, 128, 28), (255, 196, 66), (255, 246, 206))          # (a torch: there is no room in it for a dark edge)
COLD = ((26, 50, 154), (44, 92, 216), (120, 176, 255), (236, 245, 255))


def frame_of(size, t, seed=0, tongues=3, bits=True):
    """tone 0 (nothing), 1..4 on a grid with the middle of the fire's foot at (ax, ay). size: how tall it is, in pixels. t: 0..1 round the loop."""
    H = int(size * 1.5) + 4; half = int(size * 0.66) + 4; W = half * 2 + 1
    Y, X = np.mgrid[0:H, 0:W].astype(float); x = X - half; y = (H - 1 - Y) + 0.5
    rng = np.random.default_rng(seed + 31)
    spec = [(0.02, 1.0, 0.33)]
    if tongues >= 3: spec += [(-0.21, 0.62, 0.20), (0.22, 0.74, 0.19)]
    if tongues >= 5: spec += [(-0.38, 0.40, 0.15), (0.38, 0.48, 0.15)]
    phase = rng.uniform(0, 1, len(spec)); out = np.zeros((H, W), int)
    def shape(k_h, k_w, only=99):
        on = np.zeros((H, W), bool)
        for i, (dx, hh, ww) in enumerate(spec[:only]):
            p = 2 * math.pi * (t + phase[i])
            h = size * hh * (0.88 + 0.14 * math.sin(p) + 0.06 * math.sin(2 * p + i)) * k_h
            s = np.clip(y / max(1e-6, h), 0, 1.0)
            # it leans one way low down and the other way at the tip, and the bend goes up through it
            sway = size * 0.15 * np.sin(2 * math.pi * (y / (size * 1.15) - t - phase[i])) * np.power(np.clip(y / size, 0, 1.2), 1.1)
            c = size * dx * (1 - 0.35 * s) + sway
            f = (0.62 + 1.55 * s) * np.power(np.clip(1 - s, 0, 1), 1.05) * 1.18
            on |= (np.abs(x - c) <= size * ww * k_w * f) & (y < h)
        return on
    a = shape(1.0, 1.0)
    # the foot of it is round, not cut off
    foot = (np.abs(x) / (size * (0.42 if tongues >= 5 else 0.36 if tongues >= 3 else 0.28))) ** 2 + ((y - size * 0.22) / (size * 0.24)) ** 2 <= 1
    a = (a & (y > size * 0.10)) | (foot & (y <= size * 0.30)); out[a] = 1
    b = (shape(0.80, 0.72) & (y > max(0.6, size * 0.05))) | (foot & (y <= 1.0) & (np.abs(x) < size * 0.26)); out[b & a] = 2
    c = shape(0.55, 0.52, 3) & (y > max(0.6, size * 0.07)); out[c & a] = 3
    d = shape(0.33, 0.36, 3) & (y > max(1.0, size * 0.09)); out[d & a] = 4
    if bits:
        for k in range(2):
            q = (t + k * 0.5 + phase[0]) % 1.0
            if q < 0.10 or q > 0.84: continue
            by = size * (0.94 + 0.46 * q); bx = size * (0.12 * math.sin(6.28 * (q + k * 0.4)) + (0.14 if k else -0.12)); r = size * 0.075 * (1.05 - q) + 0.40
            m = np.abs(x - bx) + np.abs(y - by) * 0.7 <= r; out[m & (out == 0)] = 2 if q < 0.5 else 1
    return out, half, H - 1


PPU = 16.0
TALL = 13.8                 # (how tall a fire of size 1 is, in pixels)


def reach(fires):
    """What they need of the picture plane: left, top, right, foot (y down, the foot of the thing at 0)."""
    b = [1e9, 1e9, -1e9, -1e9]
    for (p, s, frame, seed, tongues, cold) in fires:
        x, y, r = p[0] * PPU, -(p[1] + p[2]) * PPU, TALL * s
        b = [min(b[0], x - r * 0.66 - 4), min(b[1], y - r * 1.5 - 4), max(b[2], x + r * 0.66 + 4), max(b[3], y + 1)]
    return b


def lay(rgba, normal, burning, zbuf, on, fires, x_lo, y_lo):
    """Every fire of a model over its drawn picture; what stands nearer to us than the fire hides it."""
    H, W = on.shape
    for (p, s, frame, seed, tongues, cold) in fires:
        g, ax, ay = frame_of(TALL * s, (frame % 4) / 4.0 + 0.137 * (seed % 7), seed, tongues); C = COLD if cold else SMALL if TALL * s < 12 else WARM
        X0, Y0 = int(round(p[0] * PPU)) - x_lo - ax, int(round(-(p[1] + p[2]) * PPU)) - y_lo - ay
        ys, xs = np.nonzero(g)
        for y, x in zip(ys, xs):
            yy, xx = Y0 + y, X0 + x
            if not (0 <= yy < H and 0 <= xx < W): continue
            if on[yy, xx] and zbuf[yy, xx] > p[2] + (ay - y) / PPU - p[1] + 0.22: continue
            if g[y, x] <= 2 and ay - y <= 2 and burning[yy, xx]: continue                      # (it stands in its own embers: no edge between the two)
            rgba[yy, xx] = C[g[y, x] - 1] + (255,); normal[yy, xx] = (128, 128, 128, 255 if normal[yy, xx, 3] > 250 else max(1, normal[yy, xx, 3])); burning[yy, xx] = True


if __name__ == '__main__':
    import sys
    from PIL import Image, ImageDraw
    S = Image.new('RGB', (900, 330), (44, 40, 58)); D = ImageDraw.Draw(S)
    y0 = 20
    for size, tongues in ((9, 3), (13, 3), (18, 5), (26, 5)):
        for f in range(8):
            g, ax, ay = frame_of(size, f / 8.0, 3, tongues)
            im = np.zeros(g.shape + (3,), np.uint8); im[:] = (44, 40, 58)
            for k in range(4): im[g == k + 1] = WARM[k]
            q = Image.fromarray(im).resize((g.shape[1] * 3, g.shape[0] * 3), 0); S.paste(q, (10 + f * 110, y0))
        y0 += int(size * 1.45 * 3) + 14 if size < 26 else 0
    D.text((4, 2), 'INTERNAL TEST: fires', fill=(255, 255, 0)); S.save(sys.argv[1])
