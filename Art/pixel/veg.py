"""Kitchen gardens. A bed is earth thrown up in ridges, and on every ridge a row of something you could name from across the street:
cabbages, lettuces, leeks, the beekeeper's thyme; and in the orchard, what a goat has left of it."""
import numpy as np

# o the line round a plant, d dark, m middle, l light, h the heart of it; w a white foot, v a small pale flower
PLANT = {
    'cabbage': [["...ooooo...",
                 ".oollllloo.",
                 "ollmlhlmllo",
                 "olmlhhhlmmo",
                 "omlhhlhhldo",
                 "ommlhhhlmdo",
                 "odmmlhlmmdo",
                 ".odmmmmmdo.",
                 "..oodddoo..",
                 "....ooo...."],
                ["...ooooo...",
                 ".ollllmloo.",
                 "olhlmlhlmlo",
                 "olllhhhhlmo",
                 "omlhhhlhmdo",
                 "olmhlhhlmdo",
                 "ommllhlmddo",
                 ".oddmmlmdo.",
                 "..ooddooo..",
                 "....oo....."]],
    'lettuce': [["...o.o.o..",
                 "..olololo.",
                 ".olhlhlhlo",
                 "ollhhmhhlo",
                 "olhmhhhmlo",
                 "omlhmhmlmo",
                 ".omlmlmlo.",
                 "..odmdmo..",
                 "...oooo..."],
                ["..o.o.o...",
                 ".olololo..",
                 "olhlhlhlo.",
                 "olhhmhhllo",
                 "olmhhhmhlo",
                 "omlmhmhlmo",
                 ".olmlmlmo.",
                 "..omdmdo..",
                 "...oooo..."]],
    'leek':    [[".l.....l.",
                 "ol..l..lo",
                 "oll.l.llo",
                 ".oml.lmo.",
                 ".odmlmdo.",
                 "..odmdo..",
                 "..owwdo..",
                 "..owwdo..",
                 "...ooo..."],
                ["..l...l..",
                 "l.l.l.l.l",
                 "olll.lllo",
                 ".oml.lmo.",
                 "..omlmo..",
                 "..odmdo..",
                 "..owwdo..",
                 "..owwdo..",
                 "...ooo..."]],
    'thyme':   [["...ooooo...",
                 "..omlvlmo..",
                 ".omvmlmlmo.",
                 "omlmmvmmvmo",
                 "odmvmlmmmdo",
                 ".oddmmdddo.",
                 "..ooooooo.."],
                ["...oooo....",
                 "..olvlmoo..",
                 ".omlmmvlmo.",
                 "omvmlmmmlmo",
                 "ommmmvmlmdo",
                 ".odmdmmddo.",
                 "..ooooooo.."]],
    'eaten':   [[".....", ".owo.", "owwdo", ".ooo."],
                ["..l..", ".owlo", "owwdo", ".ooo."],
                [".....", ".....", ".....", "....."]],
}
#            row to row, plant to plant, how far the foot of a plant sits below the top of its ridge
LIE = {'cabbage': (12, 12, 10), 'lettuce': (11, 11, 9), 'leek': (12, 8, 10), 'thyme': (10, 12, 8), 'eaten': (11, 11, 6)}
GREEN = {'cabbage': ('lawn', dict(o=0.2, d=2.2, m=3.6, l=4.8, h=5.9)), 'lettuce': ('lawn', dict(o=0.4, d=2.6, m=4.0, l=5.0, h=6.0)),
         'leek': ('moss', dict(o=0.3, d=2.8, m=4.0, l=5.2, h=5.6)), 'thyme': ('moss', dict(o=0.2, d=1.8, m=2.8, l=3.8, h=4.4)), 'eaten': ('lawn', dict(o=0.3, d=2.2, m=3.6, l=4.8, h=5.4))}
KIND = ('cabbage', 'lettuce', 'leek')


def bed(T, x, y, w, h, seed=0, crop='grass'):
    """One bed: its corners round, the grass standing a little over its edge, ridges, and what grows on them."""
    crop = KIND[seed % 3] if crop == 'grass' else 'eaten' if crop == 'dry' else crop
    X, Y = T.xx, T.yy
    r = 5
    dx = np.maximum(np.maximum(x + r - X, X - (x + w - 1 - r)), 0); dy = np.maximum(np.maximum(y + r - Y, Y - (y + h - 1 - r)), 0)
    area = T.rect(x, y, w, h) & (dx * dx + dy * dy <= r * r + 1)
    T.put(area, 'soil', np.full((T.H, T.W), 0.6), 0.0)                          # the lip of the grass, dark
    deep, step, foot = LIE[crop]
    lines = max(1, int(round((h - 4) / deep)))
    top = y + max(1, (h - lines * deep) // 2)
    inner = area & T.rect(x + 1, y + 1, w - 2, h - 2)
    # the ridges: light where the moon has them, dark in the furrow, a step between and no gradient; a crumb of earth here and there on the edge of the step
    k = (Y - top) % deep
    f = k / float(deep)
    wob = (((X * 5 + Y * 3 + seed * 7) % 11) < 3).astype(float) * 0.09
    tone = np.where(f + wob < 0.16, 3.9, np.where(f + wob < 0.62, 3.1, np.where(f + wob < 0.84, 2.3, 1.4)))
    T.put(inner, 'soil', tone, np.where(f < 0.62, 1.6 - f, 0.2))
    ramp, tones = GREEN[crop]
    pale, lilac = T.ramp('pale'), T.ramp('flower_w')
    green = T.ramp(ramp)
    rng = np.random.default_rng(4000 + seed * 31 + x)
    for n in range(lines):
        base = top + n * deep + foot
        count = max(1, (w - 4) // step)
        gap = (w - 4) / count                                                    # (they fill the bed from end to end)
        for i in range(count):
            g = PLANT[crop][int(rng.integers(0, len(PLANT[crop])))]
            gw, gh = max(len(q) for q in g), len(g)
            px, py = int(round(x + 2 + (i + 0.5) * gap - gw / 2.0)) + int(rng.integers(0, 2)) * (gap - gw >= 1), base - gh + int(rng.integers(0, 2))
            # its shadow on the ridge, a pixel to the right of its foot
            for sx in range(2, gw):
                yy, xx = py + gh - 1, px + sx
                if 0 <= yy < T.H and 0 <= xx < T.W and inner[yy, xx]: T.tone[yy, xx] = min(T.tone[yy, xx], 1.2)
            for j, row in enumerate(g):
                for q, c in enumerate(row):
                    yy, xx = py + j, px + q
                    if c == '.' or not (0 <= yy < T.H and 0 <= xx < T.W) or not area[min(T.H - 1, max(yy, y + 2)), xx]: continue
                    if c == 'w': T.rid[yy, xx] = pale; T.tone[yy, xx] = 4.6
                    elif c == 'v': T.rid[yy, xx] = lilac; T.tone[yy, xx] = 1.6
                    else: T.rid[yy, xx] = green; T.tone[yy, xx] = tones[c]
                    T.hgt[yy, xx] = 2.4 if c in 'lhwv' else 1.6
    return area


# ------------------------------------------------------------------ on still water: the leaves of water lilies, and here and there a flower
PADS = [["..ooooo...", ".olllllmo.", "ollllllmmo", "olllllommo", "olllmoommo", ".ommmmddo.", "..ooooo..."],
        ["..oooo..", ".ollllo.", "olllmmmo", "ollmoomo", ".ommddo.", "..oooo.."],
        ["..oooo.", ".olllmo", "ollolmo", "ommodmo", ".odddo.", "..ooo.."]]
BLOOM = ["...w...", ".w.w.w.", ".wwpww.", "wwpypww", ".wpppw.", "..www.."]


def lily(T, x, y, kind=0, bloom=False):
    """A leaf on the water (its left upper corner), lying flat; bloom: with a flower on it."""
    green, pale, rose, gold = T.ramp('lawn'), T.ramp('pale'), T.ramp('flower_r'), T.ramp('flower_y')
    tones = dict(o=0.9, d=2.6, m=3.6, l=4.6)
    for j, row in enumerate(PADS[kind]):
        for i, c in enumerate(row):
            if c != '.': T.rid[y + j, x + i] = green; T.tone[y + j, x + i] = tones[c]; T.hgt[y + j, x + i] = 0.4
    if bloom:
        for j, row in enumerate(BLOOM):
            for i, c in enumerate(row):
                if c == '.': continue
                yy, xx = y - 2 + j, x + 1 + i
                T.rid[yy, xx], T.tone[yy, xx] = (pale, 5.0) if c == 'w' else (rose, 2.0) if c == 'p' else (gold, 2.0)
                T.hgt[yy, xx] = 1.0


def lilies(T, places):
    for (x, y, k, b) in places: lily(T, x, y, k, b)
