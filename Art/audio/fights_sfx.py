"""fights_sfx.py [out folder]: what is heard of two of the seven fights, and of three clay people about to run at somebody (3.1.12). Until now they borrowed it: the Bronze Herdsman called like the
guards of the ziggurat and swung his goad with the sound of Azar's own blade, and the Sun Roller rolled like Azar, hit walls like the bull and fell on its back like the bull.
  herd_raise    bronze joints, and the goad going up: it gets to the top when the sweep comes
  herd_sweep    the goad, coming round: a weight of bronze at the end of a long pole
  herd_lean     its butt on the floor, and he on it
  herd_call     a herdsman's call, two notes, out of a throat of bronze: and something in the wall answers
  herd_fall     a bronze man, falling down where he stands, in the order he was put together
  sun_rev       six legs on a ball of gold, faster and faster, on the spot
  sun_go        and off: a hoard of cups and rings, rolling
  sun_bank      the hoard against a wall
  sun_off       a beetle on its back, rowing
  sun_down      the sun come apart: and the last coin of it, that spins on for a while
  clay_call     a spearman of clay: the butt of his spear on the floor, twice, and a jar's worth of breath
  ush_here      the king's little answerer: two notes of glaze, "here I am"
  warden_brace  a tomb's door, taken on the shoulder"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx
from sfx import SR, t_, env, lp, hp, bp, sweep, tone, bronze, room, mix, at
rng = np.random.default_rng(3112)
noise = lambda d: rng.normal(0, 1, int(d * SR))


def shape(d, pts):
    """a line through (time, height) points"""
    return np.interp(t_(d), [p[0] for p in pts], [p[1] for p in pts])


def coins(n, d, when, lo=2100.0, hi=5600.0, loud=1.0):
    """n small things of gold, heard one by one; when(u): where the u-th part of them falls, 0 to 1"""
    out = np.zeros(int((d + .3) * SR))
    for i in range(n):
        f = lo * (hi / lo) ** rng.random(); k = .035 + .09 * rng.random(); x = tone(f, .28, ((1, 1), (2.76, .45), (5.4, .2)), decay=k) * (.35 + .65 * rng.random()) * loud
        p = int(np.clip(when((i + rng.random()) / n), 0, 1) * d * SR); out[p:p + len(x)] += x[:len(out) - p]
    return out


def voice(f, d, formants, rough=.0):
    """a throat: f the pitch through time, formants a list of (frequency, width, height) at the start and at the end"""
    ph = 2 * np.pi * np.cumsum(f) / SR; src = sum(np.sin(k * ph) / k ** .75 for k in range(1, 34)) * (1 + rough * np.sin(ph * .5)); out = np.zeros(len(src)); u = np.linspace(0, 1, len(src))
    for side, w in ((0, 1 - u), (1, u)):
        for c, bw, h in formants[side]: out += bp(src, c - bw, c + bw) * h * w
    return out


def herd_raise():
    d = .64; rate = shape(d, [(0, 17), (.5, 44), (d, 46)]); stick = .5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(rate) / SR)); stick = lp(stick, 900)
    groan = bp(sweep(84, 214, d, 'saw'), 180, 2100) * stick * shape(d, [(0, .1), (.15, .5), (.52, 1), (d, 0)])
    return room(mix(groan, at(bronze(392.0, .6) * .22, .46), at(bronze(587.3, .4) * .12, .5)), .3, .7)


def herd_sweep():
    d = .62; n = noise(d); parts = [bp(n, f * .7, f * 1.45) * shape(d, [(0, 0), (max(.01, c - .11), 0), (c, 1), (c + .13, 0), (d, 0)]) * h for f, c, h in ((300, .07, 1.5), (620, .13, 2.2), (1300, .19, 2.4), (680, .27, 1.6), (320, .37, 1.0))]
    weight = sweep(150, 52, .34) * env(.34, .05, .12, .04)
    return room(mix(*parts, at(weight * .55, .05), at(bronze(392.0, .6) * .26, .12)), .25, .6)


def herd_lean():
    return room(mix(sweep(118, 56, .22) * env(.22, .001, .06) * .65, lp(noise(.05), 1500) * env(.05, .0005, .012) * .9, bronze(293.7, .8) * .5, at(bronze(196.0, 1.0) * .38, .012)), .3, .9)


def herd_call():
    d = 1.2; f = shape(d, [(0, 104), (.06, 110), (.34, 110), (.44, 163), (.9, 165), (d, 150)]) * (1 + .012 * np.sin(2 * np.pi * 5.6 * t_(d)) * shape(d, [(0, 0), (.5, 0), (.8, 1), (d, 1)]))
    oo, oh = [(330, 90, 1.0), (760, 120, .55), (2300, 300, .12)], [(480, 120, 1.0), (900, 150, .8), (2500, 350, .2)]
    v = voice(f, d, (oo, oh), .18) * shape(d, [(0, 0), (.05, .8), (.32, .75), (.38, .45), (.47, 1), (.95, .85), (d, 0)])
    v = v / np.abs(v).max(); tube = sum(bp(v, c * .985, c * 1.015) * h for c, h in ((220, 1.6), (440, 1.4), (607, 1.2), (1188, 1.0)))          # (bronze all round it: some notes of the call ring on)
    return room(mix(v, tube / np.abs(tube).max() * .55), .45, 1.5)


def herd_fall():
    d = 1.5; hit = [(0, 196.0, 1.0, .9), (.15, 261.6, .7, .7), (.33, 146.8, .95, 1.1), (.50, 329.6, .5, .6), (.78, 130.8, .85, 1.2), (.97, 440.0, .3, .5)]
    parts = [at(mix(bronze(f, k), bronze(f * 2.02, k * .6) * .6) * v * 1.1, t) for t, f, v, k in hit] + [at(sweep(104, 44, .3) * env(.3, .001, .08) * v * .55, t) for t, _, v, _ in hit if v > .9] + [at(lp(noise(.06), 1600) * env(.06, .0005, .02) * .7 * v, t) for t, _, v, _ in hit]
    roll = bp(noise(.9), 500, 2400) * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(shape(.9, [(0, 9), (.9, 3)])) / SR)) ** 3 * shape(.9, [(0, .0), (.1, .22), (.9, 0)])          # (the goad, rolling off)
    return room(mix(*parts, at(roll, .9)), .38, 1.5)


def legs(d, rate, loud):
    """a beetle's feet: rate a second through time, loud through time"""
    out = np.zeros(int((d + .05) * SR)); ph = np.cumsum(rate) / SR
    for i in range(1, int(ph[-1]) + 1):
        p = int(np.searchsorted(ph, i + .12 * rng.normal())); k = min(p, len(loud) - 1); x = mix(bp(noise(.012), 1900, 6800) * env(.012, .0004, .003), tone(1500 + 900 * rng.random(), .03, ((1, 1), (2.3, .4)), decay=.006) * .6) * loud[k] * (.7 + .3 * rng.random())
        if p + len(x) < len(out): out[p:p + len(x)] += x
    return out


def sun_rev():
    d = .80; run = legs(d, shape(d, [(0, 17), (d, 44)]), shape(d, [(0, .45), (d, 1)])); deep = sweep(44, 92, d) * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(shape(d, [(0, 7), (d, 19)])) / SR)) * shape(d, [(0, .05), (.7, .8), (d, .9)])
    return room(mix(run * 1.1, deep * .38, coins(34, d, lambda u: u ** .62, loud=.24), at(hp(noise(.25), 3800) * shape(.25, [(0, 0), (.25, .10)]), .55)), .15, .3)


def sun_go():
    d = .95; turn = .5 + .5 * np.sin(2 * np.pi * np.cumsum(shape(d, [(0, 8), (d, 12)])) / SR); rumble = mix(lp(noise(d), 170) * 2.0, bp(noise(d), 200, 620) * .9) * (.35 + .65 * turn) * shape(d, [(0, .9), (.1, 1), (d, 0)])
    return room(mix(rumble, bp(noise(.4), 380, 1500) * shape(.4, [(0, .7), (.4, 0)]) * .5, coins(40, d, lambda u: u ** 1.25, loud=.28), sweep(120, 58, .3) * env(.3, .004, .10) * .8), .18, .4)


def sun_bank():
    return room(mix(sweep(108, 42, .28) * env(.28, .0008, .085) * 1.25, lp(noise(.07), 1100) * env(.07, .0005, .02) * .9, coins(30, .5, lambda u: u ** 2.4, loud=.36), bronze(523.3, .6) * .22, at(bronze(349.2, .7) * .16, .02)), .26, .6)


def sun_off():
    d = 1.3; clack = mix(bp(noise(.05), 250, 1300) * env(.05, .0005, .012), tone(236, .18, ((1, 1), (2.1, .6), (3.4, .3)), decay=.045)) * .75
    rock = tone(236, 1.1, ((1, 1), (2.1, .5), (3.4, .25)), decay=1.0) * np.maximum(0, np.sin(2 * np.pi * np.cumsum(shape(1.1, [(0, 5.2), (1.1, 8.5)])) / SR)) ** 4 * shape(1.1, [(0, .75), (1.1, 0)])          # (the shell, rocking, smaller and quicker)
    return room(mix(clack, at(clack * .45, .13), at(rock, .18), at(legs(1.05, shape(1.05, [(0, 23), (.5, 19), (1.05, 10)]), shape(1.05, [(0, 1.3), (.7, 1.1), (1.05, .5)])), .22)), .2, .4)


def sun_down():
    d = 1.5; spin = np.cumsum(shape(1.15, [(0, 7), (.6, 13), (1.0, 30), (1.15, 46)])) / SR          # (a coin on its edge: round, and round, and flat)
    last = tone(2093.0, 1.15, ((1, 1), (2.76, .5)), decay=3.0) * (.15 + .85 * np.maximum(0, np.sin(2 * np.pi * spin)) ** 2) * shape(1.15, [(0, .0), (.08, .5), (.9, .42), (1.1, .2), (1.15, 0)])
    return room(mix(sweep(96, 33, .6) * env(.6, .001, .2) * 1.2, lp(noise(.12), 1400) * env(.12, .001, .035) * .8, coins(70, d, lambda u: u ** 1.9, loud=.34), coins(9, .5, lambda u: u, 1100, 2000, .5), bronze(261.6, 1.2) * .3, at(last * .5, 1.15)), .3, 1.1)


def clay_call():
    knock = mix(tone(236, .13, ((1, 1), (2.3, .8), (3.9, .5)), decay=.035), lp(noise(.02), 2600) * env(.02, .0004, .005) * .8)
    return room(mix(knock * .8, at(knock, .13), at(bp(noise(.17), 380, 640) * shape(.17, [(0, 0), (.03, 1), (.17, 0)]) * 1.1, .17)), .28, .35)


def ush_here():
    g = lambda f: tone(f, .22, ((1, 1), (2.42, .5), (4.1, .25)), decay=.06)
    return room(mix(g(932.3) * .8, at(g(1244.5), .10), at(bp(noise(.05), 1400, 4200) * env(.05, .001, .012) * .35, .20), at(bp(noise(.05), 1400, 4200) * env(.05, .001, .012) * .45, .29)), .25, .3)


def warden_brace():
    d = .34; scrape = 2.0 * bp(noise(d), 240, 1500) * (.55 + .45 * lp(np.sign(np.sin(2 * np.pi * 26 * t_(d))), 300)) * shape(d, [(0, .1), (.28, .8), (d, .2)])
    return room(mix(scrape, at(mix(sweep(112, 60, .2) * env(.2, .0008, .05) * .7, tone(208, .2, ((1, 1), (1.62, .8), (2.9, .5)), decay=.05) * .9, lp(noise(.03), 2200) * env(.03, .0005, .008) * .9), .31)), .26, .5)


ALL = [(herd_raise, .80), (herd_sweep, .92), (herd_lean, .85), (herd_call, .92), (herd_fall, .95), (sun_rev, .80), (sun_go, .85), (sun_bank, .92), (sun_off, .85), (sun_down, .92), (clay_call, .70), (ush_here, .60), (warden_brace, .80)]

if __name__ == '__main__':
    if len(sys.argv) > 1: sfx.OUT = sys.argv[1]
    os.makedirs(sfx.OUT, exist_ok=True)
    for make, vol in ALL: x = make(); sfx.save(make.__name__, x, vol); print('%-13s %.2f s' % (make.__name__, len(x) / SR))
