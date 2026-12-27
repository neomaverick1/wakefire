"""Turns what stage.c draws into pictures of the kind a 32-bit machine could show: fifteen bits of colour, a small table of them to a
picture, and the steps between two colours broken up by a pattern.
  python3 paint.py look <out.png> <scene> [when] [width] [scale]     one frame of it, all its layers, to be judged"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
from forge import RAMPS, hexes
HERE = os.path.dirname(os.path.abspath(__file__)); BIN = '/tmp/wf_stage_bin'
ORDER = ['', 'gold', 'bronze', 'iron', 'clay', 'red', 'linen', 'bone', 'wood', 'cedar', 'lapis', 'ghost', 'glow', 'stone', 'fig', 'straw', 'blue', 'dark', 'olive', 'silver', 'night', 'cold', 'verdigris', 'brickb', 'skin', 'tomb', 'mud', 'water']
OWN = {'silver': hexes('#20222f', '#3f445c', '#6a7290', '#9aa6c4', '#cbd8ee', '#f2f8ff', '#ffffff'), 'night': hexes('#07060f', '#0f0e1e', '#1a1a32', '#28294a', '#3b3e64', '#565a86'),
       'cold': hexes('#1c2c74', '#2c50b4', '#4c86e0', '#86bcf8', '#c4e2ff', '#f4fbff'), 'glow': hexes('#5c160c', '#a83412', '#e8681e', '#ffac3c', '#ffdc7c', '#fffbe8'),
       'brickb': hexes('#081040', '#0f1c62', '#18308c', '#2a4cb4', '#4470d4', '#7ca2ee', '#c4dcff'), 'skin': hexes('#2c1820', '#54302c', '#84503c', '#b07650', '#d69c6c', '#f4c896')}
BAYER = (np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]) + 0.5) / 64 - 0.5


def header():
    out = ['typedef struct { int n; float c[9][3]; } Ramp;', 'static const Ramp RAMP[NMAT] = {']
    for n in ORDER:
        r = np.asarray(OWN.get(n, RAMPS.get(n, [[255, 0, 255]])), float)[:, :3] / 255.0
        out.append('  {%d, {%s}},  // %s' % (len(r), ', '.join('{%.4ff, %.4ff, %.4ff}' % tuple(c) for c in r), n))
    open(f'{HERE}/ramps.h', 'w').write('// written by paint.py: the ramps of colour the game is painted with\n' + '\n'.join(out) + '\n};\n')


def build():
    src = [f'{HERE}/{n}' for n in ('stage.c', 'stage.h', 'scenes.c', 'scenes_people.h', 'scenes_more.h', 'scenes_shots.h')] + [f'{HERE}/../items/solids.h']
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < max(os.path.getmtime(s) for s in src + [__file__]):
        header(); subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-Wno-unused', '-o', BIN, f'{HERE}/stage.c', '-lm'])


# how much more light than it was lit with, scene by scene: a picture that is good on a desk is a black one on a telephone in the street
EXPO = {'carry': 1.5, 'hill': 1.5, 'bed0': 1.35, 'bed1': 1.7, 'bedf': 1.7, 'bed2': 2.1, 'piece1': 1.5, 'piecef': 1.5, 'piece2': 1.35, 'herd0': 1.7, 'herd1b': 1.4, 'herdf': 1.4, 'herd2': 1.4, 'roll0': 1.8, 'roll1': 1.4, 'rollf': 1.4, 'roll2': 1.7, 'bower1b': 1.7, 'bowerf': 1.8, 'bower2': 1.5, 'bull0': 2.0, 'bull1b': 1.7, 'bullf': 2.2, 'bull2': 1.1, 'king0': 1.15, 'king1b': 1.7, 'kingf': 1.15, 'king2': 2.0}


def draw(scene, layer, w=400, h=180, when=0.0, rays=2, wag=-1.0, mode=0):
    build()
    a = np.frombuffer(subprocess.check_output([BIN, scene, str(layer), str(w), str(h), str(when), str(rays), str(EXPO.get(scene, 1.0)), str(wag), str(mode)]), np.uint8).reshape(h, w, 8)
    return a


def bloom(rgb, lit, k=0.55):
    """the light that comes off what is burning, into the air round it"""
    import cv2
    src = (rgb.astype(np.float32) * (lit[..., None] / 255.0)); h, w = lit.shape; out = np.zeros_like(src)
    for s, a in ((3, 0.55), (9, 0.40), (24, 0.32)): out += cv2.GaussianBlur(src, (0, 0), s) * a
    return np.clip(rgb + out * k, 0, 255)


def table(rgb, alpha=None, colours=96, dither=1.0):
    """fifteen bits, dithered, and a table of so many colours"""
    h, w = rgb.shape[:2]; y, x = np.mgrid[0:h, 0:w]; b = BAYER[y % 8, x % 8][..., None]
    q = np.clip(np.floor((rgb / 255.0 * 31) + 0.5 + b * dither), 0, 31) * 255 / 31
    im = Image.fromarray(q.astype(np.uint8), 'RGB').quantize(colours, Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    out = np.dstack([np.asarray(im.convert('RGB')), np.full((h, w), 255, np.uint8)])
    if alpha is not None: out[alpha < 128] = 0
    return out


def scenes(): build(); return dict((l.split()[0], int(l.split()[1])) for l in subprocess.check_output([BIN]).decode().split('\n') if l)


def look(name, when=0.0, w=480, k=2, expo=None, wag=-1.0):
    """one frame as the game shows it: all its layers, the light round what burns, and what the two black bars leave of it"""
    n = scenes()[name]; h = round(w * 176 / 480); W = np.zeros((h, w, 3), np.float32); L = np.zeros((h, w), np.float32)
    if expo: EXPO[name] = expo
    for i in range(n):
        a = draw(name, i, w, h, when, 2, wag); al = a[..., 3:4] / 255.0; W = W * (1 - al) + a[..., :3] * al; L = np.maximum(L * (1 - al[..., 0]), a[..., 5])
    t = table(bloom(W, L), None, 160)[..., :3].copy(); e = round(h * 14 / 176); y = t[e:h - e] @ np.array([.299, .587, .114]); t[:e] = t[:e] // 4; t[h - e:] = t[h - e:] // 4
    im = Image.fromarray(t).resize((w * k, h * k), 0); ImageDraw.Draw(im).text((4, 4), f'INTERNAL TEST {name} {when:g}  x{EXPO.get(name, 1.0):g}  mean {y.mean():.0f} top {np.percentile(y, 90):.0f}', fill=(230, 200, 120)); return im


if __name__ == '__main__':
    if sys.argv[1] == 'look':
        out, name = sys.argv[2], sys.argv[3]; when = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0; w = int(sys.argv[5]) if len(sys.argv) > 5 else 480; k = int(sys.argv[6]) if len(sys.argv) > 6 else 2
        im = look(name, when, w, k); im.save(out); print(im.size)
    if sys.argv[1] == 'sheet':      # sheet <out.png> <columns> <scene>[:when[:expo[:wag]]] ...
        out, cols = sys.argv[2], int(sys.argv[3]); ims = []
        for a in sys.argv[4:]: b = a.split(':'); ims.append(look(b[0], float(b[1]) if len(b) > 1 and b[1] else 0.0, 480 if cols < 3 else 400, 2 if cols < 3 else 1, float(b[2]) if len(b) > 2 and b[2] else None, float(b[3]) if len(b) > 3 else -1.0))
        w, h = ims[0].size; S = Image.new('RGB', (w * cols, h * ((len(ims) + cols - 1) // cols)))
        for i, im in enumerate(ims): S.paste(im, (w * (i % cols), h * (i // cols)))
        S.save(out); print(S.size)
