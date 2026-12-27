"""The sounds of the working parts of the puzzles: a stone shoved over a floor, coming to rest, going down on its button; a button
that dips under a man and comes up again; the light that runs along the bronze let into a floor, and gets where it is going."""
import os
import sys
import numpy as np
import sfx as S
SR = S.SR


def thump(f, d, amp=1.0):
    t = S.t_(d)
    return np.sin(2 * np.pi * (f + f * 1.1 * np.exp(-t * 22)) * t) * S.env(d, 0.002, d * 0.28) * amp


def grit(d, lo, hi, rate, seed):
    """Stone over stone: a rumble with a tooth to it, never twice the same."""
    rng = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR
    x = rng.normal(0, 1, n)
    wob = np.interp(t, np.linspace(0, d, int(d * rate) + 2), rng.uniform(0.35, 1.0, int(d * rate) + 2))
    return S.bp(x, lo, hi) * wob


def build():
    s = S.save
    # one tile of floor: three of them, so a long push does not tick like a clock
    for k in range(3):
        d = 0.46
        e = np.minimum(1, S.t_(d) / 0.04) * np.minimum(1, (d - S.t_(d)) / 0.09)
        s(f'stone_grind{k}', S.mix(grit(d, 70, 420, 38, 5 + k) * e * 1.3, grit(d, 500, 1900, 60, 15 + k) * e * 0.34, thump(44, 0.3, 0.35)), 0.72)
    s('stone_rest', S.mix(thump(58, 0.32, 1.0), grit(0.12, 120, 900, 30, 3) * S.env(0.12, 0.002, 0.05) * 0.7), 0.6)
    s('stone_stuck', S.mix(thump(74, 0.2, 0.8), S.lp(S.noise(0.08), 500) * S.env(0.08, 0.001, 0.03) * 0.8), 0.5)
    # a man on a button: a click, and the click it makes when he gets off again
    s('plate_dip', S.mix(S.bp(S.noise(0.05), 900, 3800) * S.env(0.05, 0.001, 0.014), S.at(S.bronze(420, 0.18) * 0.32, 0.008), thump(120, 0.09, 0.5)), 0.42)
    s('plate_up', S.mix(S.bp(S.noise(0.04), 1300, 5200) * S.env(0.04, 0.001, 0.01), S.at(S.bronze(560, 0.14) * 0.22, 0.004)), 0.3)
    # a stone on it: down it goes, all the way, and something a long way under the floor takes the weight
    s('plate_down', S.room(S.mix(thump(48, 0.7, 1.4), S.lp(S.noise(0.14), 700) * S.env(0.14, 0.001, 0.05) * 1.2, S.at(S.bronze(196, 1.1) * 0.6, 0.03),
                                 S.at(S.bronze(98, 0.9) * 0.4, 0.05), S.at(grit(0.35, 90, 700, 40, 9) * S.env(0.35, 0.02, 0.16) * 0.7, 0.10), S.at(thump(38, 0.6, 0.8), 0.34)), 0.3, 1.2), 0.85)
    # light along the floor: it climbs as it goes
    d = 1.15; t = S.t_(d)
    air = S.bp(S.noise(d), 700, 5200) * (0.35 + 0.65 * t / d) * np.minimum(1, (d - t) / 0.12) * 0.32
    climb = sum(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.9 * t / d)) / SR) * a for f0, a in ((220, 0.30), (330, 0.20), (440, 0.16), (663, 0.08)))
    climb = climb * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.15) * (0.82 + 0.18 * np.sin(2 * np.pi * 19 * t))
    s('inlay_run', S.room(S.mix(air, climb * 0.62), 0.22, 0.9), 0.5)
    s('inlay_home', S.room(S.mix(S.bronze(523, 1.4) * 0.5, S.at(S.bronze(784, 1.3) * 0.42, 0.05), S.at(S.bronze(1046, 1.1) * 0.26, 0.1), thump(66, 0.4, 0.6)), 0.35, 1.6), 0.62)
    # a star set going over a polished floor: glass, going down as it gets away, and air
    d = 1.0; t = S.t_(d)
    down = np.cumsum(2300 * np.exp(-t * 1.25)) / SR
    glass = sum(np.sin(2 * np.pi * down * m) * a for m, a in ((1, 0.34), (1.498, 0.20), (2.004, 0.13), (0.5, 0.22)))
    glass = glass * np.minimum(1, t / 0.03) * np.exp(-t * 2.6) * (0.86 + 0.14 * np.sin(2 * np.pi * 27 * t))
    air = S.bp(S.noise(d), 1600, 7800) * np.minimum(1, t / 0.12) * np.exp(-t * 3.0) * 0.30
    s('star_fall', S.room(S.mix(glass, air, grit(0.6, 60, 260, 30, 21) * S.env(0.6, 0.02, 0.22) * 0.6), 0.3, 1.4), 0.6)
    s('star_stop', S.room(S.mix(S.bronze(1568, 0.7) * 0.28, S.at(S.bronze(2349, 0.5) * 0.16, 0.012), thump(72, 0.26, 1.0), S.bp(S.noise(0.05), 1200, 6000) * S.env(0.05, 0.001, 0.012) * 0.5), 0.25, 1.0), 0.6)
    # a star back in its place, and the whole of a sky
    s('star_set', S.room(S.mix(S.bronze(1318, 1.6) * 0.4, S.at(S.bronze(1976, 1.4) * 0.26, 0.04), S.at(S.bronze(659, 1.6) * 0.3, 0.02), thump(60, 0.4, 0.5)), 0.45, 2.2), 0.6)
    d = 3.4; t = S.t_(d)
    pad = sum(np.sin(2 * np.pi * f * (1 + 0.0015 * np.sin(2 * np.pi * 4.6 * t + i)) * t) * a for i, (f, a) in enumerate(((110, .5), (164.8, .4), (220, .34), (277.2, .26), (329.6, .24), (440, .16), (659, .08))))
    pad = pad * np.minimum(1, t / 0.7) * np.minimum(1, (d - t) / 1.4)
    bells = np.zeros(len(t))
    for k, f in enumerate((880, 1108.7, 1318.5, 1760, 2217, 2637)):
        b = S.bronze(f, 1.5) * 0.2; i = int((0.12 + 0.17 * k) * SR); n = min(len(b), len(bells) - i); bells[i:i + n] += b[:n]
    s('sky_lit', S.room(S.mix(pad * 0.55, bells), 0.4, 2.6), 0.75)


if __name__ == '__main__':
    res = sys.argv[1] if len(sys.argv) > 1 else '/srv/Wakefire/Assets/Wakefire/Resources'
    os.makedirs(f'{res}/Audio', exist_ok=True)
    S.OUT = f'{res}/Audio'
    build()
    print('puzzle sounds written')
