"""What the weather lays on the ground of every map with sky over it: the cold spell's snow, and the wet of the rain.

The twelfth step comes down and the sky empties itself on a city that went to bed in summer. What it leaves is painted here, map by
map, over the ground as it is: a blanket on the grass, thinner on the paving, where the wind has had it off the crowns of the
stones and left it in the joints; banks against whatever stands in the wind's way, ridges the wind combed into it, ice where there was
water, and the tracks of the few things that are still awake. The game lays this ground over the other one as the snow comes down (the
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

OPEN = ('ashkel', 'lowtown', 'cliffs', 'terraces', 'temple_yard', 'necro_road', 'necropolis', 'zig_3', 'harbour')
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
    for o in m['objects']:
        if o['x'] < 0 or not o.get('solid') or o.get('layer', 0) == 2: continue
        big = (o['bx1'] - o['bx0']) > 26
        fill(wall if big else feet, o['x'] + o['bx0'], o['y'] + o['by0'], o['x'] + o['bx1'], o['y'] + o['by1'])
    return wall, feet, pit


def tracks(m, H, W, on, seed):
    """Something has been out in it: a few lines of prints, two and two, wandering from one side to another."""
    out = np.zeros((H, W)); rng = np.random.RandomState(seed)
    for k in range(max(2, W * H // 90000)):
        x, y = rng.uniform(20, W - 20), rng.uniform(20, H - 20); a = rng.uniform(0, 2 * np.pi); n = rng.randint(14, 34)
        kind = k % 3
        for i in range(n):
            a += rng.normal(0, 0.16)
            step = (7.5, 5.0, 4.0)[kind]
            x += np.cos(a) * step; y += np.sin(a) * step * 0.8
            s = (1 if i % 2 else -1) * (1.6, 1.2, 0.8)[kind]
            px, py = int(round(x - np.sin(a) * s)), int(round(y + np.cos(a) * s))
            if not (2 <= px < W - 3 and 2 <= py < H - 3) or not on[py, px]: continue
            out[py, px] = -1.9
            if kind == 0: out[py - 1, px] = -1.6
            if kind == 2: out[py, px + 1] = -1.2; out[py - 1, px + 2] = -1.0
            out[py + 1, px] = max(out[py + 1, px], 0.8)
    return out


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
    h = broad * 21.0 + mid_ * 6.2 + fine * 1.5 + np.clip(comb, -0.4, 1) * combed * 0.9 + bank - way * 2.6

    # ---- where it lies: nearly everywhere on the soft ground, two thirds of the paving, and in the joints of the rest
    lie = 0.55 * broad + 0.33 * mid_ + 0.12 * fine + 0.05 * (hash2(xi, yi, seed + 6) - 0.5)
    lie = lie + 0.20 * np.exp(-dW / 9.0) + 0.14 * np.exp(-dF / 4.0) - 0.05 * way
    need = ndimage.gaussian_filter(np.where(soft, 0.315, 0.452), 5.0)      # (no ruled line where one kind of ground gives way to another)
    on = (lie > need) & ~water
    on = ndimage.binary_opening(on, iterations=1) | (on & soft)
    on |= joint & (hash2(xi // 2, yi // 2, seed + 7) < 0.78)
    on = on & ~water & ~pit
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
    tone = 3.55 + np.clip(lit * 0.90, -1.9, 2.1) + (fbm(X / 120, Y / 80, seed + 8, 2) - 0.5) * 1.3
    tone += (np.roll(BAYER, 0) [yi % 4, xi % 4] - 0.5) * 0.34
    # what is under it shows a little where it is thin: the crown of a stone, a tuft
    thin = np.clip((need + 0.10 - lie) / 0.10, 0, 1) * on
    tone += thin * np.clip(low * 9, -0.9, 0.7)
    tone += np.where(on, tracks(m, H, W, on & ~wall & ~feet & (dW > 3), seed + 9), 0)
    # its own thickness: a bright lip where it faces the moon, a blue foot where it ends to the south
    n_, w_, s_, e_ = shift(on, 0, -1), shift(on, -1, 0), shift(on, 0, 1), shift(on, 1, 0)
    lip = on & (~n_ | ~w_); foot = on & ~s_; foot2 = on & s_ & ~shift(on, 0, 2)
    tone = np.where(lip, np.maximum(tone, 4.4), tone); tone = np.where(foot, 1.7, tone); tone = np.where(foot2 & ~lip, np.minimum(tone, 3.0), tone)
    # a few grains that catch the light
    tone += (hash2(xi, yi, seed + 10) > 0.9965) * 1.6

    # ---- what the snow does not cover: the same ground, cold and a little wet, with the shadow of the snow's edge on it
    bare = g.astype(float) * np.array([0.66, 0.74, 0.92])
    under = ~on & (shift(on, 0, -1) | shift(on, -1, -1))
    bare[under & ~pit] *= 0.62
    bare[pit] = g[pit]
    frost = ~on & ~water & ~pit & (hash2(xi, yi, seed + 11) < 0.045)
    out = np.clip(bare, 0, 255).astype(np.uint8)
    out[frost] = SNOW[3]
    if water.any():
        w = water & ~on
        out[w] = ICE[np.clip(np.round(ice_t[w] + (BAYER[yi % 4, xi % 4][w] - 0.5) * 0.3), 0, 6).astype(int)]
        out[w & under] = (out[w & under] * 0.72).astype(np.uint8)
    out[on] = SNOW[np.clip(np.round(tone[on]), 0, 6).astype(int)]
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
    f = 0.70 * fbm(X / 44, Y / 20, seed, 1) + 0.30 * fbm(X / 17, Y / 8, seed + 1, 1)
    ok = ~water & ~face & ~pit & (dW > 2.2) & (ndimage.distance_transform_edt(~face) > 3.5)      # (nor on the treads of a stair)
    need = np.full((H, W), 9.0)
    for S, share in ((green & ~sand, 0.012), (sand, 0.07), (soft & ~green & ~sand, 0.19), (~soft, 0.17)):
        if (ok & S).sum() > 400: need[S] = np.quantile(f[ok & S], 1 - share)
    sm = ndimage.gaussian_filter(np.maximum(f - need, -0.2), 1.6)      # (water has no ragged edges)
    on = ndimage.binary_opening(ok & (sm > 0), iterations=1)
    lab, n = ndimage.label(on)
    if n:
        size = ndimage.sum(on, lab, np.arange(1, n + 1)); on &= np.isin(lab, 1 + np.nonzero(size >= 60)[0])
    deep = np.clip(sm / 0.13, 0, 1)
    fill = np.where(on, np.clip(70 + deep * 185, 70, 255), 0)
    # the light a wet stone throws back: each its own, none from the joints, next to none from grass
    joint = (low < -0.04) & ~soft
    grain = fbm(X / 7, Y / 5, seed + 5, 2)
    shine = np.where(green, 14, np.where(soft, 70, 175)) + (grain - 0.5) * 150 + np.clip(low, -0.1, 0.12) * 500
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
