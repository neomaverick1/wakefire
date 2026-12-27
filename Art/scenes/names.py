"""The names, cast in gold: Resources/Cinema/name_<x>.bytes, eight pictures one under another (as it is, and a light going across it)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter, binary_dilation
FONT = '/srv/Wakefire/Art/fonts/cinzel_Cinzel[wght].ttf'; K = 6; SHINES = 8
NAMES = {'bed': ('THE', 'UNDERBED'), 'piece': ('THE', 'LAST PIECE'), 'herd': ('THE', 'BRONZE HERDSMAN'), 'roll': ('THE', 'SUN ROLLER'), 'bower': ('THE', 'BEST BOWER'), 'bull': ('THE', 'BRAZEN BULL'), 'king': ('KING', 'KURASHTAR'),
         'ch1': ('THE', 'SLEEPING GOD'), 'ch2': ('THE', 'SLEEPLESS DEAD'), 'ch3': ('THE', 'SUNKEN SUN')}
RAMP = np.array([(38, 16, 12), (92, 42, 18), (150, 78, 24), (204, 128, 38), (240, 180, 70), (255, 220, 128), (255, 246, 206)], float)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16 - .5


# the little word over it is too small to be cast: it is put together from squares
TINY = {'T': '11111 00100 00100 00100 00100 00100 00100', 'H': '10001 10001 10001 11111 10001 10001 10001', 'E': '11111 10000 10000 11110 10000 10000 11111', 'K': '10001 10010 10100 11000 10100 10010 10001', 'I': '111 010 010 010 010 010 111', 'N': '10001 11001 10101 10101 10011 10001 10001', 'G': '01110 10001 10000 10111 10001 10001 01110'}


def tiny(word):
    out = [np.array([[int(c) for c in row] for row in TINY[ch].split()], bool) for ch in word]; gap = np.zeros((7, 4), bool); return np.kron(np.hstack([x for o in out for x in (o, gap)][:-1]), np.ones((K, K), bool)).astype(bool)


def mask(text, size, wide=0.0):
    f = ImageFont.truetype(FONT, size * K); f.set_variation_by_axes([900]); x = 0; im = Image.new('L', (int(len(text) * size * K * 1.3) + 80, size * K * 2), 0); d = ImageDraw.Draw(im)
    for c in text: d.text((x + 20, size * K * .2), c, font=f, fill=255); x += f.getlength(c) + wide * K
    a = np.asarray(im) > 127; ys, xs = np.where(a); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def plate(small, big, limit=236):
    size = 34
    while True:
        m = mask(big, size, .6)
        if m.shape[1] / K <= limit - 8: break
        size -= 1
    s = tiny(small); gap = 5 * K; pad = 4 * K; W = max(m.shape[1], s.shape[1]) + 2 * pad; W += -W % K; W += K * ((W // K - s.shape[1] // K) % 2); H = s.shape[0] + gap + m.shape[0] + 2 * pad; H += -H % K; a = np.zeros((H, W), bool)
    x = (W - s.shape[1]) // 2; a[pad:pad + s.shape[0], x:x + s.shape[1]] = s; x = (W - m.shape[1]) // 2; y0 = pad + s.shape[0] + gap; a[y0:y0 + m.shape[0], x:x + m.shape[1]] = m
    # two rules, either side of the small word
    ry = pad + s.shape[0] // 2; half = s.shape[1] // 2 + 6 * K; run = min(W // 2 - pad, half + 46 * K)
    for sg in (-1, 1): xs = sorted((W // 2 + sg * half, W // 2 + sg * run)); a[ry - K // 2:ry + K // 2 + 1, xs[0]:xs[1]] = True; c = W // 2 + sg * half; yy, xx = np.mgrid[0:H, 0:W]; a |= (np.abs(yy - ry) + np.abs(xx - c)) < 2.0 * K
    # cut like a jeweller cuts: every stroke comes up to a ridge
    e = distance_transform_edt(a); h = np.minimum(e, 2.6 * K); h = gaussian_filter(h, .55 * K); gy, gx = np.gradient(h); nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); nx, ny = -gx * nz, -gy * nz; lit = np.clip(.62 * (-nx * .45 - ny * .78 + nz * .42), -1, 1); t = np.linspace(0, 1, H)[:, None]; base = .50 + .62 * lit + .10 * (1 - t) + .05 * np.sin(e / K * 2.2)
    out = []; hh, ww = H // K, W // K; cov = a.reshape(hh, K, ww, K).mean((1, 3)); on = cov > .46; tone = np.where(a, base, 0).reshape(hh, K, ww, K).sum((1, 3)) / np.maximum(a.reshape(hh, K, ww, K).sum((1, 3)), 1); y, x = np.mgrid[0:hh, 0:ww]
    ring = binary_dilation(on, np.ones((3, 3))) & ~on; drop = np.zeros_like(on); drop[2:, 1:] = binary_dilation(on, np.ones((3, 3)))[:-2, :-1]; drop &= ~on & ~ring
    for k in range(SHINES):
        v = tone.copy()
        if k: c = (k - .5) / (SHINES - 1) * (ww + hh + 30) - 15; v = v + .55 * np.exp(-((x + y * .8 - c) / 9.0) ** 2) + .25 * np.exp(-((x + y * .8 - c) / 3.0) ** 2)
        i = np.clip(np.floor(np.clip(v, 0, .999) * len(RAMP) + BAYER[y % 4, x % 4] * .55), 0, len(RAMP) - 1).astype(int); im = np.zeros((hh, ww, 4), np.uint8); im[drop] = (4, 2, 8, 170); im[ring] = (10, 5, 14, 255); im[on, :3] = RAMP[i[on]]; im[on, 3] = 255; out.append(im)
    return np.vstack(out)


def main(out):
    os.makedirs(out, exist_ok=True)
    for n, (a, b) in NAMES.items():
        p = plate(a, b); Image.fromarray(p, 'RGBA').save(f'/tmp/name_{n}.png'); os.replace(f'/tmp/name_{n}.png', f'{out}/name_{n}.bytes'); print(n, p.shape[1], 'x', p.shape[0] // SHINES, os.path.getsize(f'{out}/name_{n}.bytes'), 'B')


if __name__ == '__main__': main(sys.argv[1])
