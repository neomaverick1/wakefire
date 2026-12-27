"""Draws every picture of every cut scene and puts them where the game looks for them.   python3 make.py [-f] [<name> ...]
A picture is one entry of JOBS: what it is called, the scene (scenes_shots.h), when in it, which of its layers, how big. Resources/Cinema/<name>.bytes
is a PNG with a small table of colours; <name>_g.bytes, a quarter the size, is the light that comes off whatever burns in it.
Drawn again only when what it is made from has changed (-f: all the same)."""
import hashlib, io, json, os, sys, time
import numpy as np
import cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paint, names
OUT = os.environ.get('CINEMA_OUT', '/srv/Wakefire/Assets/Wakefire/Resources/Cinema'); WIDE = (480, 176); TALL = (480, 304)
JOBS = {}


def job(name, scene, when=0.0, layers=None, size=WIDE, colours=80, glow=True, wag=-1.0, mode=0): JOBS[name] = dict(scene=scene, when=round(float(when), 4), layers=layers, size=size, colours=colours, glow=glow, wag=round(float(wag), 4), mode=mode)
def run(name, scene, whens, layers=None, **kw): [job(f'{name}_{i}', scene, w, layers, **kw) for i, w in enumerate(whens)]
def idle(name, scene, n, layers=None, when=1.0, **kw): [job(f'{name}_{i}', scene, when, layers, wag=i / n, **kw) for i in range(n)]      # (n pictures that go round)
def fire(name, scene, layer=0, when=0.0, n=4, **kw): [job(f'{name}_{i}', scene, when, [layer], wag=i / n, mode=2, colours=24, **kw) for i in range(n)]      # (nothing but what burns, four times)


def steps(n, a=0.0, b=1.0): return [a + (b - a) * k / (n - 1) for k in range(n)]


# ---- how it begins, and the chapters. _b: what keeps still; _l: only what burns; the rest: what moves, by itself
job('city', 'city', 0, size=TALL, colours=96); job('cityd', 'city', 1, size=TALL, colours=96)
job('god_b', 'god', 0, [0], colours=96); idle('god', 'god', 6, [1], 0)
run('stair', 'stair', (0, .25, .5, .75, 1), mode=1); [fire(f'stair{k}', 'stair', 0, w) for k, w in enumerate((0, .25, .5, .75))]
job('post_b', 'post', 0, [0], mode=1); idle('post', 'post', 6, [1], 0); fire('post_l', 'post')
job('carry_b', 'carry', mode=1, colours=224); fire('carry_l', 'carry')
job('walk_far', 'walk0', colours=64); job('walk_mid', 'walk', 0, [0], size=(680, 176), colours=64); job('walk_near', 'walk', 0, [1], size=(1000, 176), colours=16); run('walk', 'walk', [k / 8 for k in range(8)], [2], size=(200, 176), colours=48)
job('watch_b', 'watch', 0, [0], mode=1); idle('watch', 'watch', 6, [1], 0); fire('watch_l', 'watch'); job('watchc_b', 'watchc', 0, [0], mode=1); idle('watchc', 'watchc', 6, [1], 0); fire('watchc_l', 'watchc')
job('hill_b', 'hill', 0, [0]); idle('hill', 'hill', 6, [1], 0, mode=4, colours=32); job('hilld', 'hill', 1, [0]); job('godh_b', 'godh', 0, [0], colours=64); idle('godh', 'godh', 6, [1], 0); job('gode_b', 'gode', 1, [0], colours=64); idle('gode', 'gode', 6, [1], 1)
run('grave', 'grave', (0, .10, .20, .30, .40, .50, .60, .72, .86, 1)); job('sea_b', 'sea', 0, [0]); idle('sea', 'sea', 6, [1], 0, mode=4, colours=64); idle('sun', 'sun', 6, None, 0, size=(480, 200))
# ---- the seven fights: where it is, what it is, him in front of it (f), and its name. _i: what it does once it has done what it does
job('bed0_b', 'bed0', 0, [0], mode=1); job('bed0', 'bed0', 0, [1]); fire('bed0_l', 'bed0'); job('bed1_b', 'bed1', 1, [0]); job('bed1_f', 'bed1', 1, [1]); run('bed1', 'bed1', (.08, .2, .32, .44, .56, .7, .85, 1), [2], colours=32); idle('bed1_i', 'bed1', 6, [2], colours=32); job('bed2_b', 'bed2', 1, [0]); run('bed2', 'bed2', steps(6), [1], colours=48); idle('bed2_i', 'bed2', 6, [1], colours=48)
job('piece0_b', 'piece0', 0, [0], size=(480, 208)); run('piece0', 'piece0', (0, .3, .65, 1), [1], size=(480, 208), colours=48); job('piece1_b', 'piece1', 1, [0], mode=1); fire('piece1_l', 'piece1', 0, 1); run('piece1', 'piece1', steps(7, .05), [1], colours=32); idle('piece1_i', 'piece1', 6, [1], colours=32); run('piece1_f', 'piece1', (0, .25, .5, .75, 1), [2], colours=64); idle('piece1_g', 'piece1', 6, [2], colours=64)
job('piece2_b', 'piece2', 1, [0], mode=1); fire('piece2_l', 'piece2', 0, 1); idle('piece2_h', 'piece2', 6, [1], colours=32); run('piece2', 'piece2', (0, .35, .7, 1), [2], colours=64); idle('piece2_i', 'piece2', 6, [2], colours=64)
job('herd0_b', 'herd0', .15, [0], size=TALL); run('herd0', 'herd0', (.09, .3, .45, .6), [1], size=TALL); run('herd1_b', 'herd1b', (.02, .28, .55, .78, 1), [0]); run('herd1', 'herd1b', (.09, .33, .55, .78, 1), [1], colours=64); job('herd2_b', 'herd2', 1, [0]); run('herd2', 'herd2', (.15, .43, .7, 1), [1], colours=64); idle('herd2_i', 'herd2', 6, [1], colours=64)
job('roll0_b', 'roll0', 1, [0]); run('roll0', 'roll0', steps(11), [1, 2]); job('roll1_b', 'roll1', 0, [0]); run('roll1', 'roll1', steps(10, 0, .36), [1, 2]); job('roll2_b', 'roll2', 0, [0]); idle('roll2', 'roll2', 6, [1, 2], .1)
run('bower0', 'bower0', (0, .33, .67, 1)); job('bower1_b', 'bower1b', 0, [0]); run('bower1', 'bower1b', [k / 12 for k in range(12)], [1], colours=48); job('bower2_b', 'bower2', 0, [0], size=(480, 200)); idle('bower2', 'bower2', 8, [1], 0, size=(480, 200), colours=64)
job('bull0_b', 'bull0', .2, [0]); run('bull0', 'bull0', (.03, .09, .15, .21, .27, .34), [1], colours=64); job('bull1_b', 'bull1b', 1, [0]); run('bull1', 'bull1b', (.34, .45, .56, .68, .8, .9, 1), [1], colours=64); idle('bull1_i', 'bull1b', 6, [1], colours=64); job('bull2_b', 'bull2', 1, [0]); run('bull2', 'bull2', (.55, .78, 1), [1], colours=64); idle('bull2_i', 'bull2', 6, [1], colours=64)
job('king0_b', 'king0', 0, [0]); run('king0', 'king0', (0, .08, .17, .25, .33, .42), [1], colours=112); job('king1_b', 'king1b', 1, [0]); run('king1', 'king1b', (.05, .3, .55, .8, 1, 1.08), [1], colours=128); job('king2_b', 'king2', 1, [0], size=(480, 196)); idle('king2', 'king2', 6, [1], size=(480, 196), colours=112)
for who, n in (('bed', 4), ('piece', 4), ('herd', 3), ('roll', 4), ('bower', 3), ('bull', 3), ('king', 3)): lit = who in ('bed', 'piece', 'king'); job(f'{who}f_b', f'{who}f', 0, [0], mode=1 if lit else 0); lit and fire(f'{who}f_l', f'{who}f'); run(f'{who}f', f'{who}f', (0, .33, .67), [n - 1], glow=False, colours=48)
job('bedf_m', 'bedf', 0, [1]); idle('bedf_a', 'bedf', 6, [2], 0, colours=32); idle('piecef_a', 'piecef', 6, [1], 0, colours=32); idle('piecef_m', 'piecef', 6, [2], 0, colours=48); idle('herdf_m', 'herdf', 6, [1], 0, colours=48); idle('rollf_m', 'rollf', 6, [1, 2], 0, colours=64); idle('bowerf_m', 'bowerf', 8, [1], 0, colours=48); idle('bullf_m', 'bullf', 6, [1], 0, colours=48); job('kingf_m', 'kingf', 0, [1], colours=112)


def png(rgba, colours):
    im = Image.fromarray(rgba, 'RGBA'); a = rgba[..., 3] > 127; q = Image.fromarray(rgba[..., :3], 'RGB').quantize(colours, Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); f = io.BytesIO()
    if a.all(): q.save(f, 'PNG', optimize=True)
    else:
        ix = np.asarray(q).astype(np.uint8) + 1; ix[~a] = 0; pal = [0, 0, 0] + q.getpalette()[:colours * 3]; o = Image.fromarray(ix, 'P'); o.putpalette(pal + [0] * (768 - len(pal))); o.save(f, 'PNG', optimize=True, transparency=0)
    return f.getvalue()


def shot(j):
    w, h = j['size']; n = paint.scenes()[j['scene']]; W = np.zeros((h, w, 3), np.float32); A = np.zeros((h, w), np.float32); L = np.zeros((h, w), np.float32)
    for i in (range(n) if j['layers'] is None else j['layers']):
        a = paint.draw(j['scene'], i, w, h, j['when'], 2, j['wag'], j['mode']); al = a[..., 3:4].astype(np.float32) / 255.0; W = W * (1 - al) + a[..., :3] * al; A = np.maximum(A * (1 - al[..., 0]) + al[..., 0], 0); L = L * (1 - al[..., 0]) + a[..., 5] * al[..., 0]
    solid = A > .5; W = np.where(A[..., None] > .02, W / np.maximum(A[..., None], .02), 0)
    # the light that comes off it, a quarter the size: added to the picture by the game, so there is less of it where the fire itself is
    small = cv2.resize(W * (L[..., None] / 255.0), (w // 4, h // 4), interpolation=cv2.INTER_AREA); g = sum(cv2.GaussianBlur(small, (0, 0), s) * k for s, k in ((1.2, .50), (3.2, .46), (8.0, .50))); ls = cv2.resize(L / 255.0, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    light = np.clip(g * (1 - .72 * np.clip(ls * 1.3, 0, 1))[..., None], 0, 255).astype(np.uint8) if j['glow'] and g.max() > 14 else None
    y, x = np.mgrid[0:h, 0:w]; b = paint.BAYER[y % 8, x % 8][..., None]; q = np.clip(np.floor(W / 255.0 * 31 + .5 + b), 0, 31) * 255 / 31; return np.dstack([q, np.where(solid, 255, 0)]).astype(np.uint8), light


def main(argv):
    force = '-f' in argv; want = [a for a in argv if a != '-f']; os.makedirs(OUT, exist_ok=True); mark = f'{paint.HERE}/made.json'; made = json.load(open(mark)) if os.path.exists(mark) else {}
    src = hashlib.sha1(b''.join(open(f'{paint.HERE}/{f}', 'rb').read() for f in ('stage.c', 'stage.h', 'scenes.c', 'scenes_people.h', 'scenes_more.h', 'scenes_shots.h', 'paint.py'))).hexdigest()[:12]; total = 0; t0 = time.time(); k = 0
    if not want or 'names' in want: names.main(OUT); mist(); shade(); pool()
    for n, j in JOBS.items():
        if want and not any(n == w or n.rstrip('0123456789').rstrip('_') == w or n.startswith(w + '_') for w in want): continue
        key = src + json.dumps(j, sort_keys=True); p = f'{OUT}/{n}.bytes'
        if not force and made.get(n) == key and os.path.exists(p): total += os.path.getsize(p); continue
        rgba, light = shot(j); open(p, 'wb').write(png(rgba, j['colours'])); total += os.path.getsize(p); k += 1; gp = f'{OUT}/{n}_g.bytes'
        if light is not None: b = cv2.imencode('.jpg', light[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 86])[1].tobytes(); open(gp, 'wb').write(b); total += len(b)
        elif os.path.exists(gp): os.remove(gp)
        made[n] = key; json.dump(made, open(mark, 'w'), indent=0); print(f'{n} {os.path.getsize(p) // 1024} KB', flush=True)
    print(f'{k} drawn in {time.time() - t0:.0f} s; {total // 1024} KB in all')


def clouds(W, H, seed, wide, slope):
    """soft clouds that go round on themselves both ways, wider than they are high"""
    rng = np.random.default_rng(seed); fy, fx = np.meshgrid(np.fft.fftfreq(H) * H * (512 / H) ** .5, np.fft.fftfreq(W) * W, indexing='ij'); r = np.hypot(fx * wide, fy * 2.1); r[0, 0] = 1
    n = np.fft.ifft2(np.fft.fft2(rng.normal(size=(H, W))) * r ** -slope * (fx ** 2 + fy ** 2 > 2.5) * np.exp(-(np.hypot(fx * 1.2, fy * 1.6) / 120) ** 2)).real; return (n - n.mean()) / n.std()


def soft(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def veil(name, a, top):
    """a sheet of mist out of how thick it is: lit from above, a dozen strengths of it and six greys"""
    H, W = a.shape; y, x = np.mgrid[0:H, 0:W]; b = paint.BAYER[y % 8, x % 8] + .5; up = np.roll(a, 5, 0); up[:5] = 0; lit = np.clip(.74 + 1.15 * cv2.GaussianBlur(a - up, (0, 0), 2.2), .52, 1)
    q = np.clip(np.floor(a * 12 + b), 0, 12) / 12 * top * 255; g = np.clip(np.floor(lit * 6 + b), 0, 6) / 6 * 255; Image.fromarray(np.dstack([g, g, g, q]).astype(np.uint8), 'RGBA').save('/tmp/mist.png', optimize=True); os.replace('/tmp/mist.png', f'{OUT}/{name}.bytes')


def mist():
    """what fills a place (it comes down a stair, or it is the water itself), and what lies along the ground of one"""
    veil('mist', np.clip((clouds(512, 128, 5, 1.0, 1.9) + .25) * .42, 0, 1) ** 1.15, .85)
    H = 88; h = np.arange(H)[:, None] / (H - 1); n = clouds(512, 176, 11, .8, 1.8)[:H]; veil('bank', np.clip(n * .30 + 2.0 * h - .62, 0, 1) * np.clip(h * 6, 0, 1) * soft((1 - h) * 2.6) * (.72 + .28 * np.clip(.6 + .4 * clouds(512, 176, 23, .7, 1.8)[:H], 0, 1)), .92)


def shade():
    """the dark along the foot of a picture that words are read against"""
    H = 60; y = np.arange(H)[:, None] / (H - 1); x = np.arange(16)[None]; a = np.clip(y * 1.35, 0, 1) ** 1.3 * .80; q = np.clip(np.floor(a * 12 + (paint.BAYER[(np.arange(H)[:, None]) % 8, x % 8] + .5)), 0, 12) / 12; q = np.tile(q, (1, 32)); Image.fromarray(np.dstack([np.zeros((H, 512, 2)), np.full((H, 512), 6), q * 255]).astype(np.uint8), 'RGBA').save('/tmp/shade.png', optimize=True); os.replace('/tmp/shade.png', f'{OUT}/shade.bytes')


def pool():
    """what a lamp that is carried does to whatever it goes past (its middle a little before him and a little over his hand); and a picture of nothing"""
    im = Image.new('P', (WIDE[0], WIDE[1]), 0); im.putpalette([0, 0, 0] * 256)
    for n in ('none', 'walk_l'): im.save('/tmp/none.png', transparency=0, optimize=True); open(f'{OUT}/{n}.bytes', 'wb').write(open('/tmp/none.png', 'rb').read())
    y, x = np.mgrid[0:WIDE[1] // 4, 0:WIDE[0] // 4].astype(np.float32); g = lambda cx, cy, sx, sy, k: k * np.exp(-((x - cx) / sx) ** 2 / 2 - ((y - cy) / sy) ** 2 / 2); m = g(67.5, 16.5, 5, 5, 78) + g(67.5, 18, 15, 11, 62) + g(66, 40, 17, 3.2, 74)
    b = np.clip(np.dstack([m * .24, m * .60, m]), 0, 255).astype(np.uint8); open(f'{OUT}/walk_l_g.bytes', 'wb').write(cv2.imencode('.jpg', b, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tobytes())


if __name__ == '__main__': main(sys.argv[1:])
