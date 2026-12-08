"""What is seen over the south parapet of the summit when chapter three opens: the coast of Ashkel a long way down, in
the night, and the gold light under the harbour, going slowly round.

It is made out of the picture of the land that the map page shows (menu_art.py makes that: run it first), so it is the
same land, at the same tenth of its size, which from the top of the ziggurat is about right.

  Resources/Far/zig_3.png      the night and the coast, still (480 x 224: it hangs under the summit's own map)
  Resources/Far/zig_3_sun.png  the light, going round: FRAMES pictures of the piece of the coast it shines on, in a sheet
  Resources/Far/zig_3_cut.json where that piece is, and how the sheet is cut

  python3 far_view.py [preview.png]
"""
import json
import os
import sys

import numpy as np
from PIL import Image

import region_art as G
from px import Canvas

RES = '/srv/Wakefire/Assets/Wakefire/Resources'
W, H = 480, 224                      # the summit's map is 480 wide; this is as deep as the tallest screen, and a little over
OX, OY = 125, -154                   # the land's picture is set down here: sheet (x, y) -> (x + OX, y + OY)
SUN = (66, 265)                      # what the light goes round, on the land's picture: just inside the harbour mouth
ORBIT = (21, 17)                     # ...and how wide a round (it passes under the ships, and under the breakwater)
FRAMES, COLS = 48, 8
SEA = np.array([(16, 31, 66), (36, 63, 102), (48, 84, 136)])

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 + 1 / 32.0
# the light, by how much of it there is: the night sea, the first warmth in it, old gold, gold, the middle of it
RAMP = np.array([(21, 28, 58), (34, 44, 66), (64, 66, 62), (116, 96, 58), (176, 136, 62), (232, 184, 84), (255, 226, 140), (255, 244, 196)], float)


def night(day):
    """The land under the night: the same colours, darker and bluer (as the map page shows a place not yet walked),
    and a little fainter again for being a long way down."""
    g = day.mean(axis=2, keepdims=True)
    a = (g * 0.4 + day * 0.6) * 0.6 + np.array([6, 8, 26])
    return np.clip(a * 1.02 + np.array([0, 1, 5]), 0, 255)


def build():
    day = np.array(Image.open(f'{RES}/Menu/world.png').convert('RGB')).astype(float)
    sh, sw = day.shape[:2]
    # which of the land's picture is open water
    dist = np.min(np.abs(day[:, :, None, :] - SEA[None, None, :, :]).sum(axis=3), axis=2)
    water = dist <= 9
    wave = np.abs(day - SEA[0]).sum(axis=2) > 9            # (the dashes of the swell, which catch a light first)
    land = night(day)

    # ---- the night it lies in
    cv = Canvas(W, H)
    G.night_drop(cv, 0, 0, W, H, seed=112)
    base = np.array(cv.a[..., :3]).astype(float)
    # (no lamps down there where the land is going to be: they are in the picture of it, and they are out)
    grad = np.array([12, 16, 40])[None, :] * (1 - np.linspace(0, 1, H)[:, None]) + np.array([5, 6, 16])[None, :] * np.linspace(0, 1, H)[:, None]

    # ---- the coast, set into it: the land's picture, and below it the same sea going on
    coast = np.zeros((H, W, 3)); cover = np.zeros((H, W)); wet = np.zeros((H, W), bool); swell = np.zeros((H, W), bool)
    # (a piece of the picture that is nothing but open sea, to go on with where the picture stops: south of it, and west)
    SX0, SY0, SW, SH = 140, 244, 128, 16
    assert water[SY0:SY0 + SH, SX0:SX0 + SW].all(), 'the piece of open sea is not all sea'
    EDGE = 8                                                 # (west of the picture: its own first columns, over again, land and shore and sea)
    for by in range(H):
        sy = by - OY
        for bx in range(0, min(W, OX + sw)):
            sx = bx - OX
            if sy < sh:
                tx = sx if sx >= 0 else ((-sx - 1) % (2 * EDGE) if (-sx - 1) % (2 * EDGE) < EDGE else 2 * EDGE - 1 - (-sx - 1) % (2 * EDGE))
                coast[by, bx] = land[sy, tx]; wet[by, bx] = water[sy, tx]; swell[by, bx] = wave[sy, tx] & water[sy, tx]
            else:
                ty, tx = SY0 + sy % SH, SX0 + (sx % SW)
                coast[by, bx] = land[ty, tx]; wet[by, bx] = True; swell[by, bx] = wave[ty, tx]
            cover[by, bx] = 1
    # it comes up out of the dark: nearest the foot of the ziggurat it is under the ziggurat's own shadow, and to
    # either side and a long way south it goes off into the night
    yy, xx = np.mgrid[0:H, 0:W]
    edge = np.minimum((xx - 8) / 90.0, (OX + sw - 1 - xx) / 26.0)
    edge = np.minimum(edge, (yy - 2) / 34.0)
    edge = np.minimum(edge, (H - 1 - yy) / 40.0 + 0.3)
    k = np.clip(edge, 0, 1) * cover
    k = k * k * (3 - 2 * k)
    # (in steps, with a dither between them, like the mist of the night it is set in)
    kq = np.floor(k * 5 + BAYER[yy % 4, xx % 4]) / 5.0
    kq = np.clip(kq, 0, 1)
    still = grad[:, None, :] * (1 - kq[..., None]) + coast * kq[..., None]
    # the night's own lamps and mist only where the land is not
    keep = kq < 0.2
    still[keep] = base[keep]
    still = np.clip(still, 0, 255)

    # ---- the light, going round
    cx, cy = SUN[0] + OX, SUN[1] + OY
    x0, x1 = max(0, cx - ORBIT[0] - 44), min(W, cx + ORBIT[0] + 44)
    y0, y1 = max(0, cy - ORBIT[1] - 40), min(H, cy + ORBIT[1] + 40)
    fw, fh = x1 - x0, y1 - y0
    rows = (FRAMES + COLS - 1) // COLS
    sheet = np.zeros((rows * fh, COLS * fw, 4), np.uint8)
    gy, gx = np.mgrid[y0:y1, x0:x1]
    wet_r, swell_r, kq_r = wet[y0:y1, x0:x1], swell[y0:y1, x0:x1], kq[y0:y1, x0:x1]
    # what stands in or on the water there, and which of its pixels have water beside them (they take the light on the edge)
    dry = ~wet_r & (kq_r > 0.5)
    pad = np.pad(wet_r, 1, constant_values=False)
    beside = dry & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
    frames = []
    for f in range(FRAMES):
        an = 2 * np.pi * f / FRAMES
        px, py = cx + ORBIT[0] * np.cos(an), cy + ORBIT[1] * np.sin(an)
        d2 = (gx - px) ** 2 + ((gy - py) * 1.15) ** 2
        core = np.exp(-d2 / (2 * 4.6 ** 2))
        body = np.exp(-d2 / (2 * 11.0 ** 2))
        far = np.exp(-d2 / (2 * 26.0 ** 2))
        light = 0.62 * core + 0.42 * body + 0.16 * far
        # (the swell catches it first; and it is steadier in the middle than at its edge)
        light = light + swell_r * 0.10 * body
        out = still[y0:y1, x0:x1].copy()
        # the water: lit from underneath, in the steps of the ramp
        lv = np.clip(light, 0, 1) * (len(RAMP) - 1)
        lo = np.floor(lv + BAYER[gy % 4, gx % 4] - 0.5).astype(int)
        lo = np.clip(lo, 0, len(RAMP) - 1)
        lit = RAMP[lo]
        # (the bottom step of the ramp is the night sea itself: there the picture is left as it was, swell and all)
        m = wet_r & (lo > 0)
        out[m] = lit[m] * kq_r[m, None] + out[m] * (1 - kq_r[m, None])
        # hulls, the quay's face, the breakwater: dark against it, with the light along the edge that is over the water
        glow = np.clip(0.9 * body + 0.5 * far, 0, 1)
        warm = np.array([232, 176, 84.0])
        e = beside & (glow > 0.12)
        out[e] = out[e] + (warm - out[e]) * np.clip(glow[e, None] * 0.75, 0, 0.7)
        inner = dry & ~beside
        out[inner] = out[inner] * (1 + 0.5 * far[inner, None]) + np.array([10, 6, 0]) * far[inner, None]
        fr = np.clip(out, 0, 255).astype(np.uint8)
        frames.append(fr)
        r, c = divmod(f, COLS)
        sheet[r * fh:(r + 1) * fh, c * fw:(c + 1) * fw, :3] = fr
        sheet[r * fh:(r + 1) * fh, c * fw:(c + 1) * fw, 3] = 255
    os.makedirs(f'{RES}/Far', exist_ok=True)
    Image.fromarray(np.dstack([still.astype(np.uint8), np.full((H, W), 255, np.uint8)]), 'RGBA').save(f'{RES}/Far/zig_3.png')
    Image.fromarray(sheet, 'RGBA').save(f'{RES}/Far/zig_3_sun.png')
    json.dump({'w': W, 'h': H, 'x': int(x0), 'y': int(y0), 'fw': int(fw), 'fh': int(fh), 'frames': FRAMES, 'cols': COLS, 'sunx': int(cx), 'suny': int(cy), 'rx': ORBIT[0], 'ry': ORBIT[1]},
              open(f'{RES}/Far/zig_3_cut.json', 'w'))
    print(f'far view: {W}x{H}; the light {FRAMES} frames of {fw}x{fh} at ({x0},{y0}); it goes round ({cx},{cy})')
    return still.astype(np.uint8), frames, (x0, y0)


if __name__ == '__main__':
    still, frames, (x0, y0) = build()
    if len(sys.argv) > 1:
        # four moments of it, as the screen will frame them (320 x 180, the light's round in the middle), 3x
        tiles = []
        for f in (0, 12, 24, 36):
            a = still.copy()
            fr = frames[f]
            a[y0:y0 + fr.shape[0], x0:x0 + fr.shape[1]] = fr
            sx = SUN[0] + OX + 12 - 160                        # (the eye stops with the light's round in the middle)
            im = Image.fromarray(a[6:186, sx:sx + 320]).resize((960, 540), Image.NEAREST)
            tiles.append(im)
        out = Image.new('RGB', (960 * 2 + 8, 540 * 2 + 8), (16, 16, 24))
        for i, t in enumerate(tiles):
            out.paste(t, ((i % 2) * 968, (i // 2) * 548))
        out.save(sys.argv[1])
        print(sys.argv[1], out.size)
