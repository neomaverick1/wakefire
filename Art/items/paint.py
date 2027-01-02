"""Paints what turn.c makes with the game's own colours (the ramps of Art/pixel/forge.py), a dark line round the outside as every other
sprite has, and a cold light from the door behind on the far edge.
  python3 paint.py sheet <out.png> [names...]    all of them on one sheet, large, to be looked at
  python3 paint.py make                          the pictures the game uses"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
from forge import RAMPS, hexes
HERE = os.path.dirname(os.path.abspath(__file__)); BIN = '/tmp/turn'
RES = '/srv/Wakefire/Assets/Wakefire/Resources'
NAMES = ['', 'gold', 'bronze', 'iron', 'clay', 'red', 'linen', 'bone', 'wood', 'cedar', 'lapis', 'ghost', 'glow', 'stone', 'fig', 'straw', 'blue', 'dark', 'olive', 'silver', 'night', 'cold', 'verdigris']
OWN = {'silver': hexes('#20222f', '#3f445c', '#6a7290', '#9aa6c4', '#cbd8ee', '#f2f8ff', '#ffffff'), 'night': hexes('#07060f', '#0f0e1e', '#1a1a32', '#28294a', '#3b3e64', '#565a86'),
       'cold': hexes('#1c2c74', '#2c50b4', '#4c86e0', '#86bcf8', '#c4e2ff', '#f4fbff'), 'glow': hexes('#8c2410', '#c8501a', '#f08a2a', '#ffc04e', '#ffe08c', '#fffbe8'),
       'gold': np.vstack([RAMPS['gold'], hexes('#fffbe0')]), 'bronze': RAMPS['bronze']}
INK = np.array([16, 10, 26.0])
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16 - 0.5


def ramp(name):
    """a ramp with a step put in between each two: more of them than the world's own sprites need, as these are looked at closely"""
    r = np.asarray(OWN.get(name, RAMPS.get(name)), float)[:, :3]
    out = [r[0]]
    for a, b in zip(r, r[1:]): out += [(a + b) / 2, b]
    return np.array(out)


TONES = [None] + [ramp(n) for n in NAMES[1:]]


def build():
    src = f'{HERE}/turn.c'
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(src):
        subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-o', BIN, src, '-lm'])


def frames(name, size, n=1, yaw0=-28.0, yaw1=332.0, ink=True, halo=False, tilt=0.0, roll0=0.0, roll1=0.0):
    build()
    raw = subprocess.check_output([BIN, name, str(size), str(n), str(yaw0), str(yaw1), str(tilt), str(roll0), str(roll1)])
    a = np.frombuffer(raw, np.uint8).reshape(n, size, size, 6)
    return [paint(f, ink, halo) for f in a]


def paint(f, ink=True, halo=False):
    S = f.shape[0]
    mat, tone, cover, near, rim, glow = (f[..., i].astype(int) for i in range(6))
    on = cover >= 118
    img = np.zeros((S, S, 4), np.uint8); t = tone / 255.0
    yy, xx = np.mgrid[0:S, 0:S]; dither = BAYER[yy % 4, xx % 4]
    for m in np.unique(mat[on]):
        r = TONES[m]; w = on & (mat == m)
        step = t[w] * (len(r) - 1)
        ix = np.floor(step + 0.5 + dither[w] * (0.42 if S > 30 else 0.0)).astype(int).clip(0, len(r) - 1)
        c = r[ix]
        # the cold light on the far edge, in three steps
        k = np.floor(rim[w] / 255.0 * 3.2) / 3.0
        if NAMES[m] not in ('glow', 'cold', 'ghost'): c = c + np.array([26, 46, 84.0]) * k[:, None]
        img[w, :3] = np.clip(c, 0, 255); img[w, 3] = 255
    if ink:
        # where something passes in front of something else: a darker line on what is behind
        z = np.where(on, near, 0)
        behind = np.zeros((S, S), bool)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nz = np.roll(z, (dy, dx), (0, 1)); non = np.roll(on, (dy, dx), (0, 1)); behind |= on & non & (nz - z > (20 if S > 30 else 26))
        behind &= ~np.isin(mat, [NAMES.index('glow'), NAMES.index('cold')])
        img[behind, :3] = (img[behind, :3] * 0.55 + INK * 0.25).astype(np.uint8)
        # and the line round the outside
        g = np.zeros((S, S), bool); fire = np.isin(mat, [NAMES.index('glow'), NAMES.index('cold')]) & on
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            s = np.roll(on, (dy, dx), (0, 1))
            if dy == 1: s[0] = False
            if dy == -1: s[-1] = False
            if dx == 1: s[:, 0] = False
            if dx == -1: s[:, -1] = False
            g |= s
        line = g & ~on
        img[line] = (*INK.astype(int), 255)
    return img


def sheet(fs, cols=6):
    """frames laid in rows, in as few colours as they have"""
    S = fs[0].shape[0]; rows = (len(fs) + cols - 1) // cols
    W = np.zeros((rows * S, cols * S, 4), np.uint8)
    for i, f in enumerate(fs): W[(i // cols) * S:(i // cols + 1) * S, (i % cols) * S:(i % cols + 1) * S] = f
    return W


def save(a, path):
    """a picture with its colours in a table when there are few enough of them (a third of the size)"""
    flat = a.reshape(-1, 4).copy(); flat[flat[:, 3] == 0] = 0
    cols, inv = np.unique(flat, axis=0, return_inverse=True); inv = inv.reshape(-1)
    if len(cols) <= 256:
        im = Image.fromarray(inv.reshape(a.shape[:2]).astype(np.uint8), 'P')
        im.putpalette(cols[:, :3].astype(np.uint8).tobytes() + b'\0' * (768 - 3 * len(cols)))
        im.save(path, transparency=bytes(cols[:, 3].astype(np.uint8)))
    else: Image.fromarray(a, 'RGBA').save(path)
    return os.path.getsize(path)


# how each looks best standing still, in a box of the pack (degrees round from facing us)
STILL = {'khopesh': 0, 'sun_wheel': -24, 'mirror_shield': -26, 'dawn_horn': 0, 'big_key': -14, 'hill_key': -10, 'ghost_key': -10, 'gate_key': -10, 'small_key': -10, 'fork_zig': -20, 'fork_tomb': -20, 'scroll': -12, 'drumstick': 0,
         'vell_wick': -12, 'vell_sand': -12, 'vell_promise': -14, 'vell_bentkey': -10, 'vell_masterkey': -10, 'tock_oil': -6, 'tock_plan': -12, 'rook_rod': 8, 'rook_clapper': 0, 'rook_feather': -8}


def make(names=None):
    total = 0
    for n in names or every():
        a = STILL.get(n, -28)
        total += save(sheet(frames(n, 64, 24, a, a + 360)), f'{RES}/Menu/turn_{n}.png')
        total += save(sheet(frames(n, 48, 24, a, a + 360)), f'{RES}/Items/turn_{n}.png')
        total += save(frames(n, 24, 1, a, a)[0], f'{RES}/Menu/kit_{n}.png')
        total += save(frames(n, 20, 1, a, a)[0], f'{RES}/UI/hold_{n}.png')
    if not names: total += world()
    print('items:', total // 1024, 'KB in all')


def world():
    """...and what is seen of them out in the world: thrown, set down, or lying where something dropped it"""
    n = 0; I = f'{RES}/Items/'
    for i, f in enumerate(frames('sun_wheel', 20, 8, 0, 0, tilt=52, roll0=0, roll1=90)): n += save(f, f'{I}wheel_{i}.png')
    for i, f in enumerate(frames('sleepers_anchor', 24, 8, -20, -20, tilt=8, roll0=0, roll1=-360)): n += save(f, f'{I}anchor_fly_{i}.png')
    n += save(frames('sleepers_anchor', 24, 1, -24, -24)[0], f'{I}anchor_down.png')
    for i, f in enumerate(frames('shekel', 10, 6, -10, 170)): n += save(f, f'{I}shekel_{i}.png')
    for i, f in enumerate(frames('life', 14, 6, 0, 0)): n += save(f, f'{I}flame_{i}.png')
    n += save(frames('gold_bar', 16, 1, -20, -20)[0], f'{I}gold_bar.png')
    return n


def every(): build(); return [n for n in subprocess.check_output([BIN]).decode().split() if n not in ('shekel', 'life')]


if __name__ == '__main__':
    if sys.argv[1] == 'sheet':
        names = sys.argv[3:] or every(); K = 3; cols = 6; cell = 64 * K + 12
        W = Image.new('RGB', (cols * cell, ((len(names) + cols - 1) // cols) * (cell + 14)), (30, 25, 46)); d = ImageDraw.Draw(W)
        for i, n in enumerate(names):
            im = Image.fromarray(frames(n, 64)[0], 'RGBA').resize((64 * K, 64 * K), 0); x, y = (i % cols) * cell + 6, (i // cols) * (cell + 14) + 4
            W.paste(im, (x, y), im); d.text((x, y + 64 * K), 'TEST ' + n, fill=(230, 200, 120))
            s = Image.fromarray(frames(n, 24)[0], 'RGBA').resize((48, 48), 0); W.paste(s, (x + 64 * K - 50, y + 64 * K - 50), s)
        W.save(sys.argv[2]); print(W.size)
    if sys.argv[1] == 'make': make(sys.argv[2:])
    if sys.argv[1] == 'world': world()
    if sys.argv[1] == 'turn':                       # one thing, eight steps of the way round
        K = 3; names = sys.argv[3:]; W = Image.new('RGB', (8 * 64 * K, len(names) * 64 * K), (30, 25, 46))
        for j, n in enumerate(names):
            for i, f in enumerate(frames(n, 64, 8, 0, 360)): im = Image.fromarray(f, 'RGBA').resize((64 * K, 64 * K), 0); W.paste(im, (i * 64 * K, j * 64 * K), im)
        ImageDraw.Draw(W).text((4, 4), 'INTERNAL TEST', fill=(230, 200, 120)); W.save(sys.argv[2])
