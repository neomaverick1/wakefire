"""Leaves, drawn the way a hand draws them: a head of a tree is lobes, a lobe is clumps, a clump is one round thing with a lit shoulder and a dark hem where it
hangs over the next one down; a strong dark line round the whole, thicker underneath. Few tones, no speckle.
canopy(lobes, ramp, ...) -> (rgba, normal, ax, ay): lobes = [(x, y, rx, ry)] in pixels, y down, (0, 0) = the foot of the trunk."""
import math
import numpy as np
from scipy import ndimage
from forge import RAMPS, hash2

L = np.array([-0.50, -0.62, 0.60]); L = L / np.linalg.norm(L)


def canopy(lobes, ramp='green', base=3.1, clump=7.4, seed=0, contrast=2.5, line=(10, 14, 28), under=1.2, spark=0.0, lift=0.0, also=None):
    # (also: a mask with its anchor, (mask, ax, ay), that has to be covered whatever the lobes say)
    rng = np.random.default_rng(seed + 101)
    pad = 6
    x0 = int(min(x - rx for x, y, rx, ry in lobes)) - pad; x1 = int(max(x + rx for x, y, rx, ry in lobes)) + pad
    y0 = int(min(y - ry for x, y, rx, ry in lobes)) - pad; y1 = int(max(y + ry for x, y, rx, ry in lobes)) + pad
    W, H = x1 - x0, y1 - y0
    Y, X = np.mgrid[0:H, 0:W]; X = X + x0 + 0.5; Y = Y + y0 + 0.5
    # the big shape: which lobe is in front, and which way it faces there
    big = np.zeros((H, W, 3)); depth = np.full((H, W), -1e9); mask = np.zeros((H, W), bool)
    for (cx, cy, rx, ry) in lobes:
        u, v = (X - cx) / rx, (Y - cy) / ry; q = u * u + v * v
        on = q < 1; z = np.sqrt(np.clip(1 - q, 0, 1)); d = z * (rx + ry) / 2 + cy * 0.5
        front = on & (d > depth); depth[front] = d[front]; mask |= on
        big[front] = np.stack([u, v, z], -1)[front]
    if also is not None:
        am, aax, aay = also; ys, xs = np.nonzero(am); ys, xs = ys - aay - y0, xs - aax - x0
        k = (ys >= 0) & (ys < H) & (xs >= 0) & (xs < W); more = np.zeros_like(mask); more[ys[k], xs[k]] = True
        more &= ~mask; mask |= more; big[more] = (0, 0.2, 0.98)
    # the clumps, on a loose net over the shape, the lower ones in front of the upper ones
    pts = []; s = clump * 1.05; row = 0; yy = y0 + pad - clump
    while yy < y1:
        xx = x0 + (row % 2) * s * 0.62
        while xx < x1:
            px, py = xx + rng.uniform(-0.22, 0.22) * s, yy + rng.uniform(-0.2, 0.2) * s
            i, j = int(px - x0), int(py - y0)
            if 0 <= i < W and 0 <= j < H and mask[j, i]: pts.append((py, px, clump * rng.uniform(0.88, 1.16)))
            xx += s * 1.30
        yy += s * 0.74; row += 1
    pts.sort()
    tone = np.zeros((H, W)); on = np.zeros((H, W), bool); nrm = np.zeros((H, W, 3)); nrm[..., 2] = 1
    lo, hi = min(p[0] for p in pts), max(p[0] for p in pts)
    for k, (py, px, r) in enumerate(pts):
        dx, dy = X - px, Y - py; a = np.arctan2(dy, dx)
        rr = r * (1 + 0.13 * np.abs(np.sin(a * 3.5 + k * 1.7)) - 0.04)
        d = np.hypot(dx, dy * 1.12); m = d < rr
        if not m.any(): continue
        gap = on & (d >= rr) & (d < rr + 1.5) & (dy < r * 0.35)           # (the dark it stands in front of)
        tone[gap] = np.minimum(tone[gap] - 1.0, base - 1.4)
        u, v = dx / rr, dy * 1.12 / rr; z = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
        i, j = min(W - 1, max(0, int(px - x0))), min(H - 1, max(0, int(py - y0)))
        g = big[j, i]
        n = np.stack([1.0 * u + 0.62 * g[0], 1.0 * v + 0.62 * g[1], 0.8 * z + 0.62 * g[2]], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
        lum = n @ L
        t = base + contrast * (lum - 0.42) + lift - under * max(0.0, (py - lo) / (hi - lo + 1e-6) - 0.55) * 2.2
        hem = (d > rr - 1.35) & (dx * 0.35 + dy > r * 0.05)
        t = np.where(hem, np.minimum(t - 1.2, base - 1.7), t)
        soft = (d > rr - 3.0) & (dx * 0.35 + dy > r * 0.45) & ~hem
        t = np.where(soft, t - 0.6, t)
        shoulder = (d > rr - 3.0) & (d < rr - 0.8) & (dx * 0.6 + dy < -r * 0.50)
        t = np.where(shoulder, t + 0.7, t)
        tone[m] = t[m]; on |= m; nrm[m] = n[m]
    if also is not None:
        gone = mask & ~on; tone[gone] = base - 1.6; on |= gone                      # (what no clump reached: the dark between them)
    rp = np.array([c[:3] for c in (RAMPS[ramp] if isinstance(ramp, str) else ramp)], float)
    tick = on & (hash2(np.floor_divide(X.astype(int), 2), Y.astype(int), seed + 5) < spark) & (tone > base + 0.2)
    tone = np.where(tick, tone + 0.8, tone)
    lev = np.clip(np.round(tone), 0, len(rp) - 1).astype(int)
    rgba = np.zeros((H, W, 4), np.uint8); rgba[on, :3] = rp[lev[on]]; rgba[on, 3] = 255
    # the line: all the way round, and twice as thick underneath
    from scipy import ndimage
    ring = ndimage.binary_dilation(on, structure=np.ones((3, 3), bool) & np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)) & ~on
    below = np.zeros_like(on); below[1:] = (on | ring)[:-1]; below &= ~(on | ring) & (Y > (lo + hi) / 2)
    for r_, k_ in ((ring, 1.0), (below, 0.8)):
        rgba[r_, :3] = np.array(line) * k_; rgba[r_, 3] = 255
    nm = np.zeros((H, W, 4), np.uint8); nm[..., 0] = np.clip(128 + nrm[..., 0] * 127, 0, 255); nm[..., 1] = np.clip(128 - nrm[..., 1] * 127, 0, 255); nm[..., 2] = np.clip(128 + nrm[..., 2] * 127, 0, 255)
    nm[..., 3] = np.clip(1 + np.clip(-Y / 16.0, 0, 9) * 24, 1, 255)              # (how high up it is, for the lamps: forge.draw does the same)
    nm[~on] = (128, 128, 255, 1)
    return rgba, nm, -x0, -y0


def head(out, model, mid, seed=0):
    """The picture of a model whose leaves were left to be painted: every kind of leaf on it is painted as clumps over where its solid was; fruit and flowers
    stay in front. out: what forge drew; mid: which material is seen in each pixel of it."""
    kinds = {}
    for (x, y, rx, ry, mat, sd) in model.leafy: kinds.setdefault(id(mat), (mat, []))[1].append((x, y, max(rx, 3.0), max(ry, 3.0)))
    leaf = [k for k, m in enumerate(model.mats) if getattr(m.marks, 'leaf', False)]
    was = np.isin(mid, leaf)
    H, W = was.shape; keep = np.zeros((H, W), bool)
    for k, m in enumerate(model.mats):
        if m.soft and k not in leaf: keep |= mid == k                              # fruit, flowers
    old, oldn, oax, oay = out.rgba.copy(), out.normal.copy(), out.ax, out.ay
    a = out.rgba; a[was] = 0; out.normal[was] = (128, 128, 255, 1)
    # the ink that went round the old leaves goes with them
    ring = (a[..., 3] > 0) & (mid < 0) & ndimage.binary_dilation(was, iterations=1) & ~ndimage.binary_dilation((mid >= 0) & ~was, iterations=1); a[ring] = 0
    for mat, lobes in kinds.values():
        size = (max(q[0] + q[2] for q in lobes) - min(q[0] - q[2] for q in lobes)) * (max(q[1] + q[3] for q in lobes) - min(q[1] - q[3] for q in lobes))
        clump = 7.4 if size > 1500 else 6.2 if size > 600 else 5.2
        idx = [k for k, m in enumerate(model.mats) if m is mat]
        rgba, nm, ax, ay = canopy(lobes, mat.ramp, min(3.4, mat.base - 0.3) if len(mat.ramp) > 6 else min(2.9, mat.base - 0.6), clump=clump, seed=seed, also=(np.isin(mid, idx), oax, oay))
        lay_over(out, rgba, nm, ax, ay)
    if keep.any():
        t = np.zeros_like(old); t[keep] = old[keep]; lay_over(out, t, oldn, oax, oay)


def lay_over(out, rgba, nm, ax, ay):
    """A picture over a drawn one, both by their anchors; the canvas grows as it must."""
    H, W = out.rgba.shape[:2]; h, w = rgba.shape[:2]
    x0, y0 = min(-out.ax, -ax), min(-out.ay, -ay); x1, y1 = max(W - out.ax, w - ax), max(H - out.ay, h - ay)
    A = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); N = np.zeros_like(A); N[:] = (128, 128, 255, 1); B = np.zeros(A.shape[:2], bool)
    ox, oy = -out.ax - x0, -out.ay - y0
    A[oy:oy + H, ox:ox + W] = out.rgba; N[oy:oy + H, ox:ox + W] = out.normal; B[oy:oy + H, ox:ox + W] = out.burning
    on = rgba[..., 3] > 0; ox, oy = -ax - x0, -ay - y0
    A[oy:oy + h, ox:ox + w][on] = rgba[on]; N[oy:oy + h, ox:ox + w][on] = nm[on]; B[oy:oy + h, ox:ox + w][on] = False
    out.rgba, out.normal, out.burning, out.ax, out.ay = A, N, B, -x0, -y0


def round_head(w=46, h=40, top=-58, seed=0):
    r = np.random.default_rng(seed); cy = top + h / 2.0
    lobes = [(0, cy, w * 0.40, h * 0.44)]
    for i in range(8):
        a = 2 * math.pi * i / 8 + r.uniform(-0.15, 0.15)
        lobes.append((math.cos(a) * w * 0.30, cy + math.sin(a) * h * 0.27, w * r.uniform(0.19, 0.24), h * r.uniform(0.20, 0.25)))
    return lobes


if __name__ == '__main__':
    import sys
    from PIL import Image, ImageDraw
    S = Image.new('RGB', (400, 130), (34, 84, 48)); x = 34
    for (ramp, base, seed, w, h) in (('green', 3.2, 1, 50, 44), ('green', 3.2, 4, 58, 50), ('olive', 3.3, 2, 56, 40), ('cypress', 2.9, 3, 50, 44), ('green', 3.4, 7, 30, 24)):
        a, n, ax, ay = canopy(round_head(w, h, -h - 14, seed), ramp, base, seed=seed)
        im = Image.fromarray(a); S.paste(im, (x - ax + 10, 110 - ay), im); x += w + 22
    k = 3; S = S.resize((S.width * k, S.height * k), 0); ImageDraw.Draw(S).text((4, 2), 'INTERNAL TEST', fill=(255, 255, 0)); S.save(sys.argv[1]); print(S.size)
