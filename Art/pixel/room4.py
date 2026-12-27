"""The other three walls of a room.

A room is a box we look down into. Its north wall stands up in front of us, as tall as it is; the other three lean away
from the floor, so that we see the inside of them as well, squeezed: a foot of stone, the courses over it, the line under
the coping, and on top a rim of pale stone that goes all the way round and is the edge of the picture. Where two walls
meet there is a post in the corner.

A doorway in one of them is cut through it: two jambs, a sill that goes off into the dark, a lintel, and the wall's own rim
running on over it, because a wall is taller than its doors. Whoever goes through goes under that (dkit._overlay).

Everything is counted in t, how far out from the floor's edge a pixel is (1 .. 16), and s, how far along the wall:

    t  1        the dark at its foot
       2  3     the foot                          12        the lip of the rim, lit
       4        a joint, or a line of gold        13 - 15   the rim
       5  6     a course                          16        its outer edge
       7        a joint
       8  9     a course
       10       the line under the coping
       11       its shadow

dkit.Floor calls band() while a floor is laid, corners() when the north walls stand, and ways() before anything is hung in
a doorway. What a room's walls are made of is a look (LOOKS, or a floor's own wall_look())."""
import numpy as np
from scipy import ndimage
import ground
import forge
from ground import Terrain
from forge import hash2, fbm

for _k, _v in forge.RAMPS.items():
    ground.RAMPS.setdefault(_k, _v)

FACE, RIM = 11, 5
W4 = FACE + RIM
OPEN = 8                        # an opening goes up to here; over it is the lintel, and the wall
JAMB = 6                        # a jamb and the line round it

# foot, a, b: (ramp, tone, length of a stone or 0 for plaster); joint, line: the thin lines at 4/7 and at 10; rim: (ramp, tone, length)
# post: what stands in the corners; trim: a doorway's jambs; sill: what its floor is; hang: what is on the walls ('piers', 'figures', 'niches',
# 'shields', 'beams') and how far apart
LOOKS = {
    'temple': dict(foot=('sandstone', 3.2, 16), joint4=('gold', 2.7), a=('lapis', 3.0, 8), joint7=('lapis', 1.2), b=('lapis', 3.5, 8), line=('gold', 3.3),
                   rim=('sandstone', 4.7, 22), post=('sandstone', 4.0), trim=('sandstone', 3.9), edge=('gold', 3.6), sill=('pale', 3.8), hang=('piers', 64)),
    'tomb': dict(foot=('stone', 2.8, 16), joint4=('stone', 1.0), a=('ochre', 2.9, 0), joint7=None, b=('ochre', 3.2, 0), line=('red', 2.6),
                 rim=('tomb', 5.2, 24), post=('stone', 3.6), trim=('stone', 3.6), edge=('gold', 3.2), sill=('flag', 3.3), hang=('figures', 13)),
    'crypt': dict(foot=('sandstone', 2.3, 16), joint4=('sandstone', 0.9), a=('sandstone', 2.7, 14), joint7=('sandstone', 1.0), b=('sandstone', 3.1, 14), line=('sandstone', 3.7),
                  rim=('sandstone', 4.1, 20), post=('sandstone', 3.5), trim=('sandstone', 3.3), edge=('bronze', 3.4), sill=('flag', 3.5), hang=('niches', 46)),
    'barrow': dict(foot=('mud', 2.2, 12), joint4=('mud', 0.9), a=('limewash', 2.5, 0), joint7=None, b=('limewash', 2.8, 0), line=('red', 2.7),
                   rim=('mud', 4.0, 16), post=('wood', 3.7), trim=('mud', 3.4), edge=('bronze', 3.4), sill=('pale', 3.0), hang=('shields', 38)),
}
# the light: a wall that rises to the west is on the dark side of the lamp, the other two are not (Terrain.render puts that in; this takes most of it out)
EVEN = {'w': 0.95, 'e': -0.55, 's': -0.75}


def house_look(look):
    """The three walls of a room in a house, from what its north wall is made of (hin.house_wall)."""
    pl, dado, band = look.get('plaster', ('limewash', 4.4)), look.get('dado', ('red', 3.4)), look.get('band')
    stone = look.get('foot', 'brick') == 'stone'
    a = (dado[0], dado[1] - 0.5, 0) if dado else (pl[0], pl[1] - 1.1, 0)
    return dict(foot=('stone', 2.9, 12) if stone else ('brick', 2.6, 8), joint4=('stone', 1.2) if stone else ('brick', 0.8), a=a,
                joint7=(dado[0], max(0.6, dado[1] - 2.0)) if dado else None, b=(pl[0], pl[1] - 0.9, 0),
                line=(band[1], band[2] - 0.6) if band else (pl[0], pl[1] - 0.8), rim=(pl[0], min(5.4, pl[1] + 0.6), 0), post=('wood', 3.6), trim=('wood', 3.5), edge=('wood', 4.6),
                sill=('plank', 3.2) if look.get('floor') == 'plank' else ('flag', 3.4), hang=('beams', 14) if look.get('beams', True) else None)


# ------------------------------------------------------------------ a wall, by t and s
def paint(put, t, s, m, look, seed, keep=None, piers=True):
    """The wall in every pixel of m. put(mask, ramp, tone, hgt): how to paint; t, s: arrays; keep(c): is there room on the wall at s = c?"""
    up = t.astype(float)
    hgt = np.where(t <= FACE, up * 1.15, FACE * 1.15 + 1.2)
    grime = np.round((fbm(s / 11.0, up / 5.0, seed + 5, 2) - 0.5) * 2.0) * 0.4

    def course(t0, t1, what, off, k):
        ramp, tone, L = what
        on = m & (t >= t0) & (t <= t1)
        if L:
            q = np.floor_divide(s + off, L)
            tn = tone + (hash2(q, np.full(q.shape, k), seed) - 0.5) * 1.0 + 0.3 * (t == t1) + grime * 0.6
            put(on, ramp, tn, hgt)
            put(on & (np.mod(s + off, L) == L - 1), ramp, np.full(t.shape, max(0.0, tone - 1.7)), hgt - 0.8)
        else:
            put(on, ramp, tone + 0.25 * (t == t1) + grime * 0.8, hgt)
    course(2, 4, look['foot'], 0, 1)
    put(m & (t == 4), look['joint4'][0], np.full(t.shape, look['joint4'][1]), hgt)
    course(5, 7, look['a'], 4, 2)
    if look['joint7']:
        put(m & (t == 7), look['joint7'][0], np.full(t.shape, look['joint7'][1]), hgt)
    course(8, 10, look['b'], 0, 3)
    put(m & (t == 10), look['line'][0], np.full(t.shape, look['line'][1]), hgt)
    put(m & (t == 1), 'basalt', np.full(t.shape, 0.0), hgt)
    put(m & (t == 11), 'basalt', np.full(t.shape, 0.7), hgt)
    # the rim: long pale stones, a lit lip on the room's side
    rr, rt, L = look['rim']
    on = m & (t > FACE) & (t <= W4)
    q = np.floor_divide(s + 9, L) if L else np.zeros(s.shape, int)
    put(on, rr, rt - 0.35 + (hash2(q, np.full(q.shape, 4), seed) - 0.5) * 0.5 + grime * 0.5, hgt)
    put(m & (t == FACE + 1), rr, np.full(t.shape, rt + 0.8), hgt)
    put(m & (t == W4), rr, np.full(t.shape, rt - 1.5), hgt - 0.6)
    if L:
        put(on & (t > FACE + 1) & (np.mod(s + 9, L) == L - 1), rr, np.full(t.shape, rt - 1.7), hgt - 0.5)
    if look.get('hang') and piers:
        hang(put, t, s, m, look, seed, hgt, keep)


FIG = ('..#..', '.###.', '#.#.#', '..#..', '.#.#.')           # somebody carrying something, seen by a mason in a hurry (its first row is its head)


def hang(put, t, s, m, look, seed, hgt, keep):
    kind, every = look['hang']
    lo, hi = int(s[m].min()) if m.any() else 0, int(s[m].max()) if m.any() else 0
    for k, c in enumerate(range(lo - lo % every + every // 2, hi + 1, every)):
        if keep is not None and not keep(c):
            continue
        q = s - c
        if kind == 'piers':
            on = m & (np.abs(q) <= 5) & (t >= 2) & (t <= 10)
            put(on, look['a'][0], np.where(np.abs(q) == 5, 1.0, 4.0 - 0.5 * (q > 1) + 0.4 * (t > 6)), hgt + 1.6)
            put(on & (np.abs(q) < 5) & ((t == 3) | (t == 9)), 'gold', np.full(t.shape, 3.4), hgt + 1.8)
        elif kind == 'figures':
            for r, row in enumerate(FIG):
                for i, ch in enumerate(row):
                    if ch == '#':
                        put(m & (t == 9 - r) & (q == i - 2), 'red', np.full(t.shape, 2.6 if k % 4 else 1.7), hgt)
        elif kind == 'niches':
            on = m & (np.abs(q) <= 4) & (t >= 5) & (t <= 9)
            put(on, 'dark', np.full(t.shape, 1.0), hgt - 1.5)
            put(m & (np.abs(q) <= 1) & ((t == 6) | (t == 7)), 'bronze' if k % 3 != 2 else 'clay', np.where(q < 0, 4.4, 3.2), hgt)
            put(m & (q == 0) & (t == 8), 'red', np.full(t.shape, 2.6), hgt)
            put(m & (np.abs(q) <= 5) & (t == 10), look['rim'][0], np.full(t.shape, 4.0), hgt + 0.6)
        elif kind == 'shields':
            col = look.get('sides', ('red', 'blue')); side = col[k % len(col)]
            r2 = (q / 5.2) ** 2 + ((t - 6.0) / 3.6) ** 2
            put(m & (r2 <= 1.0), 'bronze', np.where((q < 0) | (t > 7), 3.6, 2.2), hgt + 1.0)
            put(m & (r2 <= 0.55), side, np.where(q < 1, 3.4, 2.5), hgt + 1.4)
            put(m & (np.abs(q) <= 1) & (np.abs(t - 6) <= 0), 'gold', np.full(t.shape, 4.0), hgt + 2.0)
        elif kind == 'beams':
            put(m & (np.abs(q) <= 1) & (t >= 9) & (t <= 11), 'wood', np.where(q < 1, 3.8, 2.4), hgt + 0.8)


def posts(put, dx, dy, m, look):
    """The post in the corner where two walls lean apart, from the floor's corner out to the rim, and the block on the rim over it."""
    ax, ay = np.abs(dx), np.abs(dy)
    t = np.maximum(ax, ay)
    d = ax - ay
    cr = m & (ax > 0) & (ay > 0)
    r, tn = look['post']
    hgt = t * 1.15 + 0.6
    # (round, and as thick as a man's leg: lit along one side)
    put(cr & (np.abs(d) <= 3) & (t <= FACE) & (t >= 1), r, np.choose(np.clip(d + 3, 0, 6), [0.6, tn - 1.2, tn - 0.3, tn + 0.7, tn + 0.9, tn, 0.6]), hgt)
    rr, rt, _ = look['rim']
    cap = cr & (ax >= FACE - 1) & (ay >= FACE - 1) & (t <= W4)
    put(cap, rr, np.where((ax == FACE - 1) | (ay == FACE - 1), rt - 2.6, np.where((ax == FACE) | (ay == FACE), rt + 0.9, np.where(t == W4, rt - 1.2, rt + 0.2))), np.full(t.shape, FACE * 1.15 + 2.0))


# ------------------------------------------------------------------ the three walls of a room, while its floor is laid
def around(F, rm, H, W, runs, EW=16, NW=48, SW=16):
    """The room's floor with the ground its north walls stand on: what the other three walls go round."""
    fm = np.zeros((H, W), bool)
    if rm.floor:
        for (x0, y0, x1, y1) in rm.floor:
            fm[max(0, y0):y1, max(0, x0):x1] = True
        for y0, (xa, xb) in runs:
            # (where the rock comes out into the room, the side wall of the floor beyond goes on behind the end of this one)
            if F._covered(rm, xa - 1, y0 - 1): xa += 2 * W4 + 2
            if F._covered(rm, xb, y0 - 1): xb -= 2 * W4 + 2
            if xb > xa: fm[max(0, y0 - NW):y0, max(EW, xa):min(xb, W - EW)] = True
    else:
        fm[0:H - SW, EW:W - EW] = True
    return fm


def band(F, T, rm, seed, look):
    """Everything in a room that is neither floor nor under a north wall. Returns how far out the walls reach (a mask of the room)."""
    import dlook
    P = dlook.room_patch(T, rm)
    runs = F.face_runs(rm) if rm.floor else []
    fm = around(F, rm, P.H, P.W, runs, NW=getattr(F, 'NW', 48))
    _, (iy, ix) = ndimage.distance_transform_edt(~fm, return_indices=True)
    Y, X = np.mgrid[0:P.H, 0:P.W]
    dx, dy = ix - X, iy - Y                                       # towards the floor
    ax, ay = np.abs(dx), np.abs(dy)
    t = np.maximum(ax, ay)
    out = ~fm
    side = np.where(ax >= ay, np.where(dx > 0, 1, 2), np.where(dy < 0, 3, 4))          # 1 west, 2 east, 3 south, 4 north (behind a wall that stands)
    # a north wall's own coping is its rim: over it there is nothing to see but what the room is cut out of
    wall = out & (t <= W4) & (side != 4) & ~((dy > 0) & (ax > 0))
    s = np.where(ax >= ay, Y + rm.oy, X + rm.ox)
    doors = F.gaps_of(rm)

    def put(m_, ramp, tone, hgt):
        P.put(m_, ramp, tone, hgt)
    for k, name in ((1, 'w'), (2, 'e'), (3, 's')):
        m = wall & (side == k)
        if not m.any():
            continue
        near = [c for (sd, c, half) in doors if sd == name]
        half = 16 if name in 'we' else 20
        paint(put, t, s, m, look, seed + k * 13, keep=lambda c: all(abs(c - q) > half + 12 for q in near))
        P.add(m, EVEN[name])
    posts(put, dx, dy, wall, look)
    # the floor is darker right at the foot of a wall
    e = ndimage.distance_transform_cdt(np.pad(fm, 1, constant_values=True), 'chessboard')[1:-1, 1:-1]
    sh = T.shade[P.s]; k = np.where(fm & (e > 0) & (e <= 3), (4 - e) * 0.30, 0.0)
    T.shade[P.s] = np.maximum(sh, k)
    # the arris where two walls turn away from each other (rock that comes out into the room)
    turn = np.zeros((P.H, P.W), bool)
    turn[:, 1:] |= side[:, 1:] != side[:, :-1]; turn[1:] |= side[1:] != side[:-1]
    P.put(wall & turn & (np.minimum(ax, ay) == 0) & (t <= FACE) & (t > 1), look['post'][0], np.full(t.shape, look['post'][1] + 0.6), t * 1.15 + 0.6)
    return wall


# ------------------------------------------------------------------ where a north wall meets the side walls
def lean(y, foot, NW=48):
    """How far out the edge of a north wall is, y a row of it: nothing at its foot, FACE under its coping."""
    k = np.clip((foot - y) / float(NW - 4), 0, 1)
    return np.round(FACE * k).astype(int)


def corner(F, x, foot, side, out, before, look, mirror, NW=48):
    """One end of a north wall whose foot ends at the map's column x (side -1: its west end, x its first column; +1: its east end, x its last).
    out: the wall widens as it goes up (a corner of the room); else it narrows (rock that comes out into the room).
    before: the ground as it was, with the inside of the side wall painted up behind it. mirror: the wall's own picture stops at x, and is carried on by turning it round."""
    a, n = F.m.ground.a, F.m.ground_n
    A, N, X0 = before[:3]; above = before[3] if len(before) > 3 else None
    ramp = ground.RAMPS[look['post'][0]]; tn = look['post'][1]
    H, W = a.shape[:2]
    for y in range(foot - NW, foot):
        if not 0 <= y < H:
            continue
        e = int(lean(y, foot, NW))
        if out:
            # the wall's own picture carried on, mirrored at its end, as far as the edge; past it the inside of the side wall
            edge = x + side * e
            for q in range(1, W4 + 1):
                xx = x + side * q
                if not 0 <= xx < W: continue
                if q <= e:
                    if mirror:
                        src = x - side * (q - 1)
                        a[y, xx] = a[y, src]; n[y, xx] = n[y, src]
                else:
                    a[y, xx] = A[y - (foot - NW), xx - X0]; n[y, xx] = N[y - (foot - NW), xx - X0]
        else:
            edge = x - side * e
            for q in range(-1, e):                                # (-1: the line that was drawn round the end of it)
                xx = x - side * q
                if not 0 <= xx - X0 < A.shape[1]: continue
                a[y, xx] = A[y - (foot - NW), xx - X0]; n[y, xx] = N[y - (foot - NW), xx - X0]
        if y < foot - NW + 5:
            continue
        for q, tone in ((-2, 0.7), (-1, tn - 1.1), (0, tn - 0.2), (1, tn + 0.8), (2, tn + 0.3), (3, 0.7)):
            xx = edge + side * (q if out else -q) - (side if out else 0)
            if 0 <= xx < W:
                c = ramp[int(np.clip(round(tone), 0, len(ramp) - 1))]
                a[y, xx, :3] = c[:3]; a[y, xx, 3] = 255
                n[y, xx] = (128 - side * 50, 128, 218, 1)
    if not out:
        if above is not None:                                 # (the line over the rim ends where the rim ends)
            for q in range(-1, FACE):
                xx = x - side * q
                if 0 <= xx - X0 < above[0].shape[0]: a[foot - NW - 1, xx] = above[0][xx - X0]; n[foot - NW - 1, xx] = above[1][xx - X0]
        for y in range(foot, min(H, foot + A.shape[0] - NW)):
            xx = x + side
            if 0 <= xx - X0 < A.shape[1]: a[y, xx] = A[y - (foot - NW), xx - X0]; n[y, xx] = N[y - (foot - NW), xx - X0]
    if out:
        # (the line under the wall ends where the floor ends: the inside of the side wall runs on down past it)
        for y in range(foot, min(H, foot + A.shape[0] - NW)):
            for q in range(1, W4 + 1):
                xx = x + side * q
                if 0 <= xx < W: a[y, xx] = A[y - (foot - NW), xx - X0]; n[y, xx] = N[y - (foot - NW), xx - X0]
        # the block on the rim over the corner
        rr, rt, _ = look['rim']; ramp = ground.RAMPS[rr]
        for q in range(FACE - 1, W4 + 1):
            for y in range(foot - NW, foot - NW + 7):
                xx = x + side * q
                if not (0 <= xx < W and 0 <= y < H): continue
                line = q == FACE - 1 or y == foot - NW + 6
                tone = rt - 2.6 if line else rt + 0.9 if q == FACE or y == foot - NW + 5 else rt - 1.2 if q == W4 or y == foot - NW else rt + 0.2
                a[y, xx, :3] = ramp[int(np.clip(round(tone), 0, len(ramp) - 1))][:3]; a[y, xx, 3] = 255; n[y, xx] = (128, 128, 255, 1)


# ------------------------------------------------------------------ a doorway through one of the three
def _turned(q, side):
    """A picture drawn as if in a south wall (its rows are t, its columns s), as it is in this wall."""
    if side == 's': return q
    q = np.swapaxes(q, 0, 1)                                      # rows s, columns t: an east wall
    return q[:, ::-1] if side == 'w' else q


class _Way:
    """A small wall to cut a doorway in: arrays by (t, s), painted, turned, and rendered with the light falling the right way."""
    def __init__(self, L, side, seed):
        self.L, self.side, self.seed = L, side, seed
        self.t, self.s = np.mgrid[1:W4 + 1, -JAMB:L + JAMB]
        self.log = []

    def put(self, m, ramp, tone, hgt):
        self.log.append((m, ramp, tone if isinstance(tone, np.ndarray) else np.full(self.t.shape, float(tone)), hgt if isinstance(hgt, np.ndarray) else np.full(self.t.shape, float(hgt))))

    def render(self):
        q = _turned(self.t, self.side)
        T = Terrain(q.shape[1], q.shape[0], self.seed)
        for m, ramp, tone, hgt in self.log:
            T.put(_turned(m, self.side), ramp, _turned(tone, self.side).copy(), _turned(hgt, self.side).copy())
        T.add(T.all(), EVEN[self.side])
        rgb, nm = T.render()
        rgba = np.zeros(rgb.shape[:2] + (4,), np.uint8); rgba[..., :3] = rgb; rgba[..., 3] = 255
        return rgba, nm


def doorway(look, L, side, seed=0, out=False):
    """(rgba, normal) of a doorway L pixels wide, its jambs, and the wall over it; alpha 0 where the wall is left as it is.
    out: it goes down out of doors: only the two jambs, all the way up through the rim, a block on each."""
    w = _Way(L, side, seed); t, s = w.t, w.s
    tr, tt = look['trim']; er, et = look['edge']; sr, st = look['sill']; rr, rt, _ = look['rim']
    up = t * 1.15
    inside = (s >= 0) & (s < L)
    jamb = ((s >= -JAMB + 1) & (s < 0)) | ((s >= L) & (s < L + JAMB - 1))
    line = (s == -JAMB) | (s == L + JAMB - 1)
    top = W4 if out else FACE
    lit = np.zeros(t.shape, bool)
    # the jambs: dressed stone, an edge of something better round the opening
    m = jamb & (t <= top); lit |= m
    w.put(m, tr, tt - 0.5 + 0.07 * t + (hash2(np.floor_divide(t, 4), (s > 0).astype(int), seed) - 0.5) * 0.8, up + 2.2)
    w.put(m & (np.mod(t, 4) == 0), tr, tt - 1.9, up + 1.6)
    w.put(m & ((s == -1) | (s == L)), er, et - 0.4 + 0.06 * t, up + 2.4)
    m = line & (t <= top); lit |= m
    w.put(m, 'basalt', 0.6, up)
    m = jamb & (t == 1); w.put(m, 'basalt', 0.3, up)
    if out:
        # each jamb ends in a block that stands on the rim
        cap = ((s >= -JAMB) & (s < 1)) | ((s >= L - 1) & (s < L + JAMB))
        m = cap & (t >= FACE - 1); lit |= m
        w.put(m, rr, rt + 0.3, 17.0)
        w.put(m & ((t == FACE - 1) | (t == W4) | line | (s == 0) | (s == L - 1)), rr, rt - 2.4, 15.0)
        w.put(m & (t == FACE) & ~line & (s != 0) & (s != L - 1), rr, rt + 1.0, 17.0)
    else:
        # the sill, hollowed, going off into the dark under the lintel
        e = np.minimum(s, L - 1 - s)
        m = inside & (t <= OPEN); lit |= m
        fall = st + 0.35 - 0.46 * (t - 1) - np.clip(2 - e, 0, 2) * 0.8 + 0.3 * np.exp(-((s - L / 2.0 + 0.5) / (L * 0.24)) ** 2)
        w.put(m, sr, fall, 0.4)
        w.put(m & (t == 1), sr, fall + 0.5, 0.8)
        w.put(m & (np.mod(s, 10) == 9) & (t > 1), sr, fall - 1.4, 0.0)
        w.put(m & (t >= OPEN), 'basalt', 0.4, 0.0)
        if side != 's':
            # the inside of the north jamb, which faces us
            r = m & (s < 5)
            w.put(r, tr, tt - 1.0 - 0.32 * t - 0.25 * s, 3.0)
            w.put(r & (s == 4), 'basalt', 0.4, 0.4)
        m = inside & (t == OPEN + 1); lit |= m
        w.put(m, 'basalt', 0.0, up)
        m = inside & (t > OPEN + 1) & (t <= FACE); lit |= m
        w.put(m, tr, tt - 0.2 + 0.5 * (t == FACE), up + 2.0)
        w.put(m & (t == OPEN + 2), er, et, up + 2.4)
        # what the lintel has in the middle of it
        q = np.abs(s - (L - 1) / 2.0)
        m = (q <= 3.5) & (t >= FACE - 1) & (t <= W4 - 2)
        w.put(m, er, np.where((q >= 3) | (t == W4 - 2), et - 1.8, et + 0.6 * (t == FACE)), up + 3.0)
    a, n = w.render()
    lt = _turned(lit, side)
    if not out:
        mm = _turned((np.abs(s - (L - 1) / 2.0) <= 3.5) & (t >= FACE - 1) & (t <= W4 - 2), side); lt = lt | mm
    a = a.copy(); a[~lt] = 0
    return a, n


def grille(L, side, lock=None):
    """What bars a doorway in one of the three walls, seen as they are: its foot at the floor, its top under the lintel. OPEN deep and L wide.
    lock: 'lock' (a small key's) or 'big' (the bull's)."""
    brz, gold = forge.RAMPS['bronze'], forge.RAMPS['gold']
    a = np.zeros((OPEN, L, 4), np.uint8); n = np.zeros((OPEN, L, 4), np.uint8); n[:] = (128, 128, 255, 1)

    def dot(t, s, ramp, tone):
        a[t - 1, s, :3] = ramp[int(np.clip(round(tone), 0, len(ramp) - 1))][:3]; a[t - 1, s, 3] = 255
    if lock is None:
        for s in range(1, L - 1, 4):
            for t in range(1, OPEN + 1):
                f = 0.28 * (t - 1)
                dot(t, s, brz, 5.0 - f); dot(t, s + 1, brz, 2.6 - f)
                n[t - 1, s] = (96, 128, 246, 1); n[t - 1, s + 1] = (164, 128, 246, 1)
        for t in (3, 7):
            for s in range(L):
                dot(t, s, brz, 4.4 - 0.2 * t); dot(min(OPEN, t + 1), s, brz, 1.0) if s % 4 not in (1, 2) else None
    else:
        for s in range(L):
            for t in range(1, OPEN + 1):
                tone = 4.0 - 0.30 * (t - 1) - (1.3 if s % 7 == 6 else 0) - (0.7 if abs(s - L // 2) < 1 else 0)
                if t == 1: tone += 0.9
                if s in (0, L - 1): tone -= 1.6
                dot(t, s, brz, tone)
        for s in range(3, L - 2, 7):
            for t in (2, 7): dot(t, s, gold, 4.2 - 0.2 * t)
        c = L // 2
        if lock == 'big':
            for s, t in ((-7, 6), (-7, 5), (-6, 4), (-5, 4), (-4, 4), (-3, 4), (6, 6), (6, 5), (5, 4), (4, 4), (3, 4), (2, 4)): dot(t, c + s, gold, 4.6)
        for s in range(-3, 3):
            for t in range(2, 7): dot(t, c + s, gold, 4.4 if t in (2, 3) else 3.4 if t < 6 else 2.2)
        for (t, s) in ((3, -1), (3, 0), (4, -1), (4, 0), (5, -1)): dot(t, c + s, forge.RAMPS['dark'], 0.4)
    a, n = _turned(a, side).copy(), _turned(n, side).copy()
    if side != 's':
        n[..., :2] = n[..., 1::-1]
    return a, n


def cracks(L, side, seed=0):
    """What a doorway somebody walled up cannot help showing: two cracks from its foot to the rim, and the line of a lintel that is not there."""
    rng = np.random.default_rng(seed + 31)
    a = np.zeros((W4, L, 4), np.uint8)
    for s0, t1 in ((int(L * 0.22), W4 - 1), (int(L * 0.74), FACE)):
        s = s0
        for t in range(1, t1 + 1):
            a[t - 1, s] = (12, 9, 20, 255)
            if t % 3 == 0: a[t - 1, min(L - 1, s + 1)] = (12, 9, 20, 200)
            s = int(np.clip(s + rng.integers(-1, 2), 1, L - 2))
    for s in range(int(L * 0.22), int(L * 0.74)):
        if rng.random() < 0.6: a[OPEN, s] = (16, 12, 24, 170)
    return _turned(a, side).copy()


def leaves(L, side, lock):
    """The four pictures of that door on its way open (its two leaves going back to the jambs), for World.Prop.Open: [(rgba, normal)]."""
    a, n = grille(L, 's', lock)
    got = []
    for k, f in enumerate((0.80, 0.52, 0.28, 0.12)):
        b = np.zeros_like(a); m = np.zeros_like(n); m[:] = (128, 128, 255, 1)
        w = max(2, int(round(L / 2.0 * f)))
        for i in range(w):
            q = int((i + 0.5) * (L / 2.0) / w)
            lum = 1.0 - 0.13 * (k + 1) - (0.35 if i == w - 1 else 0)
            for x, src in ((i, q), (L - 1 - i, L - 1 - q)):
                b[:, x] = a[:, src]; b[:, x, :3] = (a[:, src, :3] * lum).astype(np.uint8); m[:, x] = n[:, src]
        b, m = _turned(b, side).copy(), _turned(m, side).copy()
        if side != 's': m[..., :2] = m[..., 1::-1]
        got.append((b, m))
    return got


class One:
    """A hall that is a whole map by itself, for band() and corner(): m, its MapBuilder; rm, what dlook goes by (one box of floor); door, the middle of
    the gap in its south wall."""
    def __init__(self, m, rm, door=None, NW=48):
        self.m, self.rm, self.door, self.NW = m, rm, door, NW

    def _covered(self, rm, x, y):
        return any(a <= x < c and b <= y < d for (a, b, c, d) in rm.floor)

    def face_runs(self, rm):
        return [(y0, [x0, x1]) for (x0, y0, x1, y1) in rm.floor]

    def gaps_of(self, rm):
        return [('s', self.door, 20)] if self.door is not None else []

    def before(self):
        x0, y0, x1, y1 = self.rm.floor[0]
        return self.m.ground.a[y0 - self.NW:y0 + 3].copy(), self.m.ground_n[y0 - self.NW:y0 + 3].copy(), 0

    def stand(self, look, before, seed=0):
        """When its north wall is up: the two corners of it, and the jambs of the way out."""
        x0, y0, x1, yb = self.rm.floor[0]
        corner(self, x0, y0, -1, True, before, look, False, self.NW); corner(self, x1 - 1, y0, 1, True, before, look, False, self.NW)
        if self.door is not None:
            a, n = doorway(look, 40, 's', seed, out=True)
            on = a[..., 3] > 0; ys, xs = slice(yb, yb + W4), slice(self.door - 20 - JAMB, self.door + 20 + JAMB)
            self.m.ground.a[ys, xs][on] = a[on]; self.m.ground_n[ys, xs][on] = n[on]
