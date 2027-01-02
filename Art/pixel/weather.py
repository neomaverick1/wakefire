"""What the weather lays on the ground of every map with sky over it: the cold spell's snow, and the wet of the rain.

The twelfth step comes down and the sky empties itself on a city that went to bed in summer. What it leaves is painted here, map by
map, over the ground as it is: a blanket on the grass, thinner on the paving, where the wind has had it off the crowns of the
stones and left it in the joints; banks against whatever stands in the wind's way, ice where there was
water. The game lays this ground over the other one as the snow comes down (the
picture's own alpha says which pixel goes white when), and takes it off again on the thirteenth.

The rain is told to the game in numbers instead: where the puddles gather and when each pixel of one fills, how well each stone holds
the light when it is wet, how hard the ground is for a drop to burst on. And for the game's own rules (his prints, his splashes) both
come once more at a quarter of the size.

  python3 weather.py [map ...]   writes Maps/<map>_snow.png, _snow_lin.png, _wet_lin.png and _deep_lin.png"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
from forge import hash2, fbm, hexes
from ground import RAMPS
import ground3, coast, sand as _sand            # (their colours are in RAMPS once they are here)
from mapkit import RES

OPEN = ('ashkel', 'lowtown', 'cliffs', 'terraces', 'temple_yard', 'necro_road', 'necropolis', 'zig_3', 'harbour', 'roofs')
GAPS = {'roofs': ((248, 368, 272, 400), (528, 368, 552, 400))}          # (a drop that is none while somebody lies across it)
SNOW = hexes('#2f3c62', '#475a86', '#677ca6', '#8b9ec2', '#b0c0dc', '#d4e0f1', '#f5f9ff')
ICE = hexes('#0f1f40', '#1b3560', '#2b5080', '#41719f', '#6697bd', '#98c1da', '#d3ebf6')
SOFT = {'lawn', 'grass', 'dry', 'moss', 'sere', 'ash', 'straw', 'earth', 'dust', 'soil', 'sand', 'flower_w', 'flower_y', 'flower_r', 'basalt', 'mead', 'sern', 'beach'}
GREEN = {'lawn', 'grass', 'dry', 'moss', 'sere', 'straw', 'mead', 'sern'}
WAYS = {'earth', 'dust'}
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0

LUT = {}
for _n, _r in RAMPS.items():
    for _t, _c in enumerate(_r):
        LUT.setdefault(int(_c[0]) << 16 | int(_c[1]) << 8 | int(_c[2]), (_n, _t))


def materials(rgb):
    """What each pixel of a painted ground is made of: the names, an index for every pixel (-1: something set into it), and its tone."""
    k = (rgb[..., 0].astype(int) << 16) | (rgb[..., 1].astype(int) << 8) | rgb[..., 2].astype(int)
    u, inv = np.unique(k.ravel(), return_inverse=True)
    names = sorted({LUT[int(c)][0] for c in u if int(c) in LUT})
    ids = np.array([names.index(LUT[int(c)][0]) if int(c) in LUT else -1 for c in u])
    tn = np.array([LUT[int(c)][1] if int(c) in LUT else 3 for c in u])
    return names, ids[inv].reshape(k.shape), tn[inv].reshape(k.shape)


def shift(a, dx, dy):
    """The field as seen from (dx, dy) further on, held at the edges."""
    H, W = a.shape
    return a[np.clip(np.arange(H) + dy, 0, H - 1)][:, np.clip(np.arange(W) + dx, 0, W - 1)]


def solids(m, H, W):
    """Where walls stand, where things stand (their feet), and where there is no ground at all."""
    wall = np.zeros((H, W), bool); feet = np.zeros((H, W), bool); pit = np.zeros((H, W), bool)
    def fill(a, x0, y0, x1, y1): a[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))] = True
    for b in m['boxes']:
        if b.get('kind') == 'pit': fill(pit, b['x0'], b['y0'], b['x1'], b['y1'])
        elif not b.get('kind') and b.get('layer', 0) != 2: fill(wall, b['x0'], b['y0'], b['x1'], b['y1'])
    for g in GAPS.get(m['name'], ()): fill(pit, *g)
    for o in m['objects']:
        if o['x'] < 0 or not o.get('solid') or o.get('layer', 0) == 2: continue
        big = (o['bx1'] - o['bx0']) > 26
        fill(wall if big else feet, o['x'] + o['bx0'], o['y'] + o['by0'], o['x'] + o['bx1'], o['y'] + o['by1'])
    return wall, feet, pit


def ice(H, W, water, seed):
    """The sea and the ponds: plates a few paces across, a tone apart, with the cracks between them gone white, snow blown over them in
    long tongues, and clear black windows where the wind keeps it swept."""
    Y, X = np.mgrid[0:H, 0:W].astype(float)
    wx = X + (fbm(X / 30, Y / 30, seed + 1, 2) - 0.5) * 26; wy = (Y + (fbm(X / 30, Y / 30, seed + 2, 2) - 0.5) * 26) * 1.5
    C = 46.0
    gx, gy = np.floor(wx / C), np.floor(wy / C)
    d1 = np.full((H, W), 1e9); d2 = np.full((H, W), 1e9); who = np.zeros((H, W))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            cx, cy = gx + i, gy + j
            px = (cx + 0.15 + 0.7 * hash2(cx.astype(int), cy.astype(int), seed + 5)) * C; py = (cy + 0.15 + 0.7 * hash2(cx.astype(int), cy.astype(int), seed + 6)) * C
            d = np.hypot(wx - px, wy - py); w = hash2(cx.astype(int), cy.astype(int), seed + 7)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d)); who = np.where(near, w, who); d1 = np.where(near, d, d1)
    edge = d2 - d1
    deep = np.clip(ndimage.distance_transform_edt(water) / 46.0, 0, 1)
    tone = 3.5 - deep * 1.25 + (who - 0.5) * 1.1 + (fbm(X / 15, Y / 9, seed + 9, 2) - 0.5) * 0.9
    tone = np.where(edge < 1.5, 5.1 + (hash2(X.astype(int), Y.astype(int), seed + 8) > 0.72) * 0.9, tone)
    tone = np.where((edge >= 1.5) & (edge < 3.0), tone - 0.9, tone)
    # hair cracks that did not go all the way through
    hair = np.abs(fbm(X / 23 + Y / 60, Y / 17 - X / 70, seed + 11, 2) - 0.5) < 0.0065
    tone = np.where(hair & (who > 0.3), tone + 1.5, tone)
    # the light of the sky in it, a long low streak at a time
    sheen = np.sin((Y + X * 0.18) * 0.30 + fbm(X / 40, Y / 14, seed + 12, 2) * 8) > 0.93
    tone = tone + 0.8 * sheen * (edge > 3)
    blown = fbm(X / 74 + Y / 90, Y / 17 - X / 60, seed + 13, 3) + 0.10 * (1 - deep)
    return tone, blown > 0.585


def paint(name, seed=None):
    m = json.load(open(f'{RES}/Maps/{name}.json')); W, H = m['w'], m['h']
    seed = seed if seed is not None else sum(map(ord, name))
    g = np.asarray(Image.open(f'{RES}/Maps/{name}_ground.png').convert('RGB')).copy()
    gn = np.asarray(Image.open(f'{RES}/Maps/{name}_ground_lin.png').convert('RGBA'))
    names, mid, mt = materials(g)
    Y, X = np.mgrid[0:H, 0:W].astype(float); xi, yi = X.astype(int), Y.astype(int)
    water = gn[..., 3] == 0
    is_ = lambda S: np.isin(mid, [names.index(n) for n in S if n in names])
    soft, green = is_(SOFT), is_(GREEN)
    wall, feet, pit = solids(m, H, W)
    pit &= ~water; way = ndimage.gaussian_filter(is_(WAYS).astype(float), 2.2)
    dW = ndimage.distance_transform_edt(~wall); dF = ndimage.distance_transform_edt(~feet)
    lum = (g @ np.array([0.30, 0.59, 0.11])) / 255.0
    low = lum - ndimage.uniform_filter(lum, 7)                       # joints and hollows sit under what is round them
    joint = (low < -0.045) & ~soft & ~water

    # ---- how the wind left it: broad swells, smaller ones on them, ridges combed across the wind, banks against what stands in it
    a = np.deg2rad(24); u, v = X * np.cos(a) + Y * np.sin(a), -X * np.sin(a) + Y * np.cos(a)
    broad = fbm(X / 72, Y / 44, seed, 2); mid_ = fbm(X / 25, Y / 16, seed + 1, 2); fine = fbm(X / 9, Y / 6.5, seed + 2, 2)
    comb = np.sin(v * 0.50 + fbm(u / 46, v / 15, seed + 3, 2) * 8.5); combed = np.clip((fbm(X / 60, Y / 38, seed + 4, 2) - 0.47) * 6, 0, 1)
    bank = 3.0 * np.exp(-dW / 7.5) * (0.6 + 0.8 * fbm(X / 21, Y / 21, seed + 5, 2)) + 1.5 * np.exp(-dF / 3.6)
    h = ndimage.gaussian_filter(broad * 27.0 + mid_ * 3.0 + np.clip(comb, -0.2, 1) * combed * 0.2 + bank - way * 2.2, 2.4)      # (big soft shapes: nothing in it smaller than a stride)

    # ---- where it lies: all over; but for a patch here and there that the wind keeps swept, with a clean edge to it
    lie = 0.64 * broad + 0.36 * mid_
    lie = lie + 0.20 * np.exp(-dW / 9.0) + 0.14 * np.exp(-dF / 4.0) - 0.05 * way
    need = ndimage.gaussian_filter(np.where(soft, 0.17, 0.315), 5.0)      # (no ruled line where one kind of ground gives way to another)
    # (it lies everywhere, but not on what stands upright: the ground's own shape says which stones do. What melts it is the game's business, round a fire and under his feet)
    face = ndimage.binary_closing(gn[..., 1] < 36, iterations=2) & ~water
    lab, many = ndimage.label(face); size = np.bincount(lab.ravel()); face &= size[lab] >= 50
    deck = is_({'plank'}); deck = ndimage.binary_closing(deck, iterations=2) & ~water
    on = ~water & ~pit & ~face & ~(deck & ~ndimage.binary_erosion(deck, iterations=3))      # (and a jetty keeps its edges)
    ice_t, blown = ice(H, W, water, seed + 40) if water.any() else (None, None)
    if water.any():
        wide = ndimage.uniform_filter(water.astype(float), 41) > 0.28           # (the sea, or a pond: a garden's channel keeps its lines)
        on |= water & wide & blown
        # off a soft shore it has blown out over the rim of the ice, a little here and a good way there (a quay keeps its line too)
        far, (ny, nx) = ndimage.distance_transform_edt(water, return_indices=True)
        reach = 1.0 + 17.0 * np.clip((0.7 * mid_ + 0.3 * fine - 0.33) * 2.6, 0, 1)
        beach = ndimage.uniform_filter((soft & ~water).astype(float), 17) > 0.55 * ndimage.uniform_filter((~water).astype(float), 17)
        shore = ~water & beach & wide & (ndimage.distance_transform_edt(~water) < 6); pit &= ~shore      # (the drop into the sea begins a step up the sand)
        on |= (water & beach[ny, nx] & wide & (far < reach)) | shore

    # ---- its light: the moon is in the north-west, so what rises to the south-east is lit
    lit = shift(h, 1, 1) - shift(h, -1, -1)
    # (four flat tones of it, laid side by side like cut paper: the lie of the land, not a grain of anything)
    tone = ndimage.gaussian_filter(4.75 + np.clip(lit * 1.15, -1.8, 1.7), 2.6)
    tone = np.where(tone > 5.42, 6.0, np.where(tone > 3.95, 5.0, 4.0))
    # (over the paving it is trodden: one flat tone, a little bluer, so that a street is still a street. Its edge is where feet have been and not where the
    # mason stopped: it wanders, there is a low step down into it on the moon's side and a bright one up out of it on the other)
    stray = (fbm(X / 13, Y / 10, seed + 21, 2) - 0.5) * 1.15 + (fbm(X / 34, Y / 27, seed + 22, 2) - 0.5) * 0.9
    road = ndimage.gaussian_filter((~soft & ~water).astype(float), 6.0) > np.clip(0.5 + stray, 0.06, 0.94)
    road = ndimage.binary_closing(ndimage.binary_opening(ndimage.gaussian_filter(road.astype(float), 2.0) > 0.5, iterations=4), iterations=4)
    tone = np.where(road, np.where(tone > 5.5, 5.0, 4.5), tone)
    broken = fbm(X / 9, Y / 9, seed + 23, 2) > 0.40
    tone = np.where(road & (~shift(road, 0, -1) | ~shift(road, -1, 0)) & broken, 3.5, tone)
    tone = np.where(~road & (shift(road, 0, -1) | shift(road, -1, 0)) & broken, 6.0, tone)
    # what is under it shows a little where it is thin: the crown of a stone, a tuft
    thin = np.zeros((H, W))
    # its own thickness: a bright lip where it faces the moon, a blue foot where it ends to the south
    n_, w_, s_, e_ = shift(on, 0, -1), shift(on, -1, 0), shift(on, 0, 1), shift(on, 1, 0)
    lip = on & (~n_ | ~w_); foot = on & ~s_; foot2 = on & s_ & ~shift(on, 0, 2)
    tone = np.where(lip, 6.0, tone); tone = np.where(foot, 1.7, tone); tone = np.where(foot2 & ~lip, np.minimum(tone, 3.0), tone)

    # ---- what the snow does not cover: the same ground, cold and a little wet, with the shadow of the snow's edge on it
    bare = g.astype(float) * np.array([0.66, 0.74, 0.92])
    under = ~on & (shift(on, 0, -1) | shift(on, -1, -1))
    bare[under & ~pit] *= 0.62
    bare[pit] = g[pit]
    out = np.clip(bare, 0, 255).astype(np.uint8)
    if water.any():
        w = water & ~on
        out[w] = ICE[np.clip(np.round(ice_t[w] + (BAYER[yi % 4, xi % 4][w] - 0.5) * 0.3), 0, 6).astype(int)]
        out[w & under] = (out[w & under] * 0.72).astype(np.uint8)
    half = np.stack([SNOW[0]] + [c for k in range(1, 7) for c in ((SNOW[k - 1].astype(float) + SNOW[k]) / 2, SNOW[k])]).astype(np.uint8)      # (and a tone between each two of them)
    out[on] = half[np.clip(np.round(tone[on] * 2), 0, 12).astype(int)]
    # blades that stand up out of it
    blade = on & green & (mt >= 4) & (low > 0.05) & (thin > 0.05) & (hash2(xi, yi, seed + 12) < 0.75)
    out[blade] = (g[blade] * np.array([0.55, 0.66, 0.70])).astype(np.uint8)

    # ---- its shape, for the fires to light; and when each pixel goes white (deep places first, the bare crowns never)
    hh = h * 0.42 + on * 1.4
    dx, dy = (shift(hh, 1, 0) - shift(hh, -1, 0)) * 0.5, (shift(hh, 0, 1) - shift(hh, 0, -1)) * 0.5
    n = np.dstack([-dx * 0.8, dy * 0.8, np.ones_like(hh)]); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    nm = np.zeros((H, W, 4), np.uint8); nm[..., :3] = np.clip((n * 0.5 + 0.5) * 255, 0, 255).astype(np.uint8); nm[..., 3] = 1
    keep = (~on & ~water) | pit; nm[keep] = gn[keep]
    order = np.clip((lie - need) * 1.9 + 0.22 + 0.25 * joint, 0.04, 1.0)      # 1 = first to go white
    if water.any(): order[water] = np.clip(0.62 + 0.30 * (1 - np.clip(ndimage.distance_transform_edt(water)[water] / 90.0, 0, 1)), 0, 1)
    order[~on & ~water] = 0.10 + 0.25 * hash2(xi, yi, seed + 13)[~on & ~water]
    rgba = np.dstack([out, np.clip(order * 255, 1, 255).astype(np.uint8)])
    return rgba, nm


def wet(name, seed=None):
    """The rain on the same ground: R = when a puddle takes the pixel (255 at once, 1 last, 0 never), G = how much light it throws back
    wet, B = how hard it is to land on."""
    m = json.load(open(f'{RES}/Maps/{name}.json')); W, H = m['w'], m['h']
    seed = (seed if seed is not None else sum(map(ord, name))) + 500
    g = np.asarray(Image.open(f'{RES}/Maps/{name}_ground.png').convert('RGB'))
    gn = np.asarray(Image.open(f'{RES}/Maps/{name}_ground_lin.png').convert('RGBA'))
    names, mid, mt = materials(g)
    Y, X = np.mgrid[0:H, 0:W].astype(float); xi, yi = X.astype(int), Y.astype(int)
    water = gn[..., 3] == 0; face = (gn[..., 2] < 200) & ~water
    is_ = lambda S: np.isin(mid, [names.index(n) for n in S if n in names])
    soft, green, way = is_(SOFT), is_(GREEN), is_(WAYS)
    wall, feet, pit = solids(m, H, W)
    lum = (g @ np.array([0.30, 0.59, 0.11])) / 255.0; low = lum - ndimage.uniform_filter(lum, 7)
    dW = ndimage.distance_transform_edt(~(wall | feet))
    # hollows: long shallow ones on the paving, rounder ones trodden into the paths, a few in the grass
    sand = is_({'sand', 'ash', 'sere', 'straw', 'beach', 'sern'})
    ok = ~water & ~face & ~pit & (dW > 2.2) & (ndimage.distance_transform_edt(~face) > 3.5)      # (nor on the treads of a stair)
    holds = np.where(green & ~sand, 0.16, np.where(sand, 0.42, np.where(soft, 0.62, 0.80)))       # (how ready each kind of ground is to hold water)
    rng = np.random.default_rng(seed); on = np.zeros((H, W), bool)
    for gy in range(0, H, 54):
        for gx in range(0, W, 84):
            cx, cy, luck = gx + rng.uniform(14, 70), gy + rng.uniform(12, 42), rng.random(); r = rng.uniform(12, 23); s = rng.uniform(0.44, 0.56); side = 1 if rng.random() < 0.5 else -1
            lobes = [(cx, cy, r, r * s), (cx + side * r * rng.uniform(0.75, 1.0), cy + r * s * rng.uniform(-0.55, 0.55), r * rng.uniform(0.45, 0.68), r * s * rng.uniform(0.50, 0.72))]
            if rng.random() < 0.5: lobes.append((cx - side * r * rng.uniform(0.7, 0.95), cy + r * s * rng.uniform(0.1, 0.6), r * rng.uniform(0.35, 0.5), r * s * rng.uniform(0.40, 0.6)))
            if not (0 <= cx < W and 0 <= cy < H) or luck > holds[int(cy), int(cx)]: continue
            y0, y1, x0, x1 = max(0, int(cy - 26)), min(H, int(cy + 27)), max(0, int(cx - 52)), min(W, int(cx + 53)); yy, xx = Y[y0:y1, x0:x1], X[y0:y1, x0:x1]
            one = np.zeros(yy.shape, bool)
            for (px, py, rx, ry) in lobes: one |= ((xx - px) / rx) ** 2 + ((yy - py) / ry) ** 2 <= 1
            if (one & ok[y0:y1, x0:x1]).sum() < 0.95 * one.sum(): continue                       # (never cut off by a wall)
            on[y0:y1, x0:x1] |= one
    on = (ndimage.gaussian_filter(on.astype(float), 1.8) > 0.5) & ok                              # (water has no corners)
    deep = np.clip(ndimage.distance_transform_edt(on) / 7.0, 0, 1)                                # (it stands in the middle first, and grows)
    fill = np.where(on, np.clip(70 + deep * 185, 70, 255), 0)
    # the light a wet stone throws back: each its own, none from the joints, next to none from grass
    joint = (low < -0.04) & ~soft
    grain = fbm(X / 7, Y / 5, seed + 5, 2)
    shine = np.where(green, 14, np.where(soft, 60, 165)) + (grain - 0.5) * 60 + np.clip(low, -0.1, 0.12) * 300
    shine = np.where(joint, 0, shine); shine[face | water | pit] = 0
    hard = np.where(green, 20, np.where(soft, 70, 255)); hard[water | pit] = 0
    out = np.dstack([fill, np.clip(shine, 0, 255) // 12 * 12, hard, np.full((H, W), 255)]).astype(np.uint8)
    return out, water


def deep(snow, wets, water, k=4):
    """Both at a quarter of the size, for the game to ask: R = how much of the square is white, G = when it is a puddle, B = water."""
    H, W = snow.shape[0] // k * k, snow.shape[1] // k * k
    sq = lambda a: a[:H, :W].reshape(H // k, k, W // k, k).mean((1, 3))
    white = (snow[..., 3] > 56) & ~water
    return np.dstack([sq(white * 255.0), sq((wets[..., 0] > 0) * 255.0), sq(water * 255.0), sq(wets[..., 2].astype(float))]).astype(np.uint8)


if __name__ == '__main__':
    out = os.environ.get('WX_OUT', RES)
    for name in sys.argv[1:] or OPEN:
        a, n = paint(name); w, sea = wet(name)
        # (few steps in what is not a colour: it packs down to half the size)
        a[..., 3] = np.maximum(a[..., 3] // 10 * 10, 1); f = n[..., 3] == 1; n[f, :3] = n[f, :3] // 8 * 8 + 4
        for what, pic in (('snow', a), ('snow_lin', n), ('wet_lin', w), ('deep_lin', deep(a, w, sea))): Image.fromarray(pic).save(f'{out}/Maps/{name}_{what}.png')
        print(name, a.shape, 'white', round(float((a[..., 2] > 120).mean()), 2), 'puddle', round(float((w[..., 0] > 0).mean()), 3), 'bytes', sum(os.path.getsize(f'{out}/Maps/{name}_{x}.png') for x in ('snow', 'snow_lin', 'wet_lin', 'deep_lin')))
