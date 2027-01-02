"""rook_sfx.py [out folder]: the Rook's own sounds, made the way every other sound of the game is (Art/audio/sfx.py's own oscillators, filters and room).
  rook_bell     a storm bell, as big as a boy, struck: a note low enough to be felt         rook_hum     what is left of it, dying
  rook_wake     stone that decides not to be: a crack, and a breath through a large nose    rook_stone   ...and decides to be again
  rook_leap, rook_land   from one ledge to the next                                         rook_wings   a herald, going over
  rook_beads    prayer beads, clicked in the rain                                           rook_thud    the foot of a halberd on a slab
  rook_punch    one punch
Run from Art/audio (it needs sfx.py beside it). Writes sfx_<name>.wav."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx
from sfx import SR, tone, bronze, room, mix, at, env, noise, bp, lp, sweep


def bell():
    d = 4.6
    return room(mix(bronze(92.0, d) * 1.0, tone(46.0, d, ((1, 1), (2.0, 0.5)), decay=1.9) * 0.8, tone(219.0, d, ((1, 1), (1.19, 0.5), (1.5, 0.35)), decay=1.3) * 0.35, lp(noise(0.06), 1800) * env(0.06, 0.001, 0.04) * 0.5), 0.45, 2.2)


def hum():
    d = 2.6; t = np.arange(int(d * SR)) / SR
    return room(mix(np.sin(2 * np.pi * 92.0 * t) * np.exp(-t * 1.5) * (0.75 + 0.25 * np.sin(2 * np.pi * 3.1 * t)) * 0.7, np.sin(2 * np.pi * 138.2 * t) * np.exp(-t * 2.1) * 0.3), 0.35, 1.4)


def crackle(n, d, seed=3):
    r = np.random.default_rng(seed)
    return mix(*[at(bp(noise(0.03), 700 + 300 * r.random(), 4200) * env(0.03, 0.001, 0.02) * (0.5 + 0.5 * r.random()), float(r.random()) * d) for _ in range(n)])


def wake():
    d = 0.7
    breath = bp(noise(d), 180, 900) * env(d, 0.16, 0.45, 0.25) * 0.55
    return room(mix(crackle(9, 0.34, 5), lp(noise(0.22), 300) * env(0.22, 0.004, 0.16) * 1.0, at(breath, 0.18), at(tone(64.0, 0.5, ((1, 1), (1.5, 0.4)), decay=0.2) * 0.35, 0.16)), 0.25, 0.7)


def stone(): return room(mix(lp(noise(0.40), 380) * env(0.40, 0.02, 0.30) * 0.9, crackle(5, 0.24, 9) * 0.6, at(tone(70.0, 0.22, ((1, 1), (1.9, 0.3)), decay=0.07) * 0.8, 0.24)), 0.25, 0.6)
def leap(): return room(mix(lp(noise(0.16), 700) * env(0.16, 0.01, 0.12) * 0.6, at(bp(noise(0.26), 260, 1500) * env(0.26, 0.10, 0.14) * 0.4, 0.05)), 0.15, 0.3)
def land(): return room(mix(tone(66.0, 0.2, ((1, 1), (2.2, 0.35)), decay=0.07), lp(noise(0.10), 1100) * env(0.10, 0.001, 0.07) * 0.6, crackle(3, 0.08, 13) * 0.4), 0.2, 0.4)
def wings(): return room(mix(*[at(bp(noise(0.24), 120, 760) * env(0.24, 0.07, 0.14) * (0.9 - 0.14 * i), 0.24 * i) for i in range(3)]), 0.2, 0.5)
def beads(): return room(mix(*[at(tone(1180.0 + 140 * i, 0.05, ((1, 1), (2.9, 0.3)), decay=0.014) * (0.8 - 0.2 * i), 0.055 * i) for i in range(3)]), 0.2, 0.4)
def thud(): return room(mix(tone(74.0, 0.28, ((1, 1), (1.6, 0.4)), decay=0.09), tone(820.0, 0.12, ((1, 1), (1.5, 0.4)), decay=0.03) * 0.3, lp(noise(0.07), 1600) * env(0.07, 0.001, 0.05) * 0.6), 0.25, 0.6)


def punch():
    d = 1.5
    fall = lp(noise(d), 900) * env(d, 0.06, 1.0, 0.22) * 0.55
    return room(mix(tone(44.0, 0.7, ((1, 1), (2.0, 0.5), (3.1, 0.25)), decay=0.20) * 1.3, lp(noise(0.16), 2600) * env(0.16, 0.001, 0.11) * 1.0, at(fall, 0.05), at(crackle(26, 0.95, 21) * 0.7, 0.06)), 0.3, 1.1)


if __name__ == "__main__":
    if len(sys.argv) > 1: sfx.OUT = sys.argv[1]
    os.makedirs(sfx.OUT, exist_ok=True)
    for name, make, vol in (("rook_bell", bell, 0.9), ("rook_hum", hum, 0.55), ("rook_wake", wake, 0.7), ("rook_stone", stone, 0.65), ("rook_leap", leap, 0.5), ("rook_land", land, 0.65),
                            ("rook_wings", wings, 0.6), ("rook_beads", beads, 0.55), ("rook_thud", thud, 0.75), ("rook_punch", punch, 0.95)):
        x = make(); sfx.save(name, x, vol)
        print("%-13s %.2f s" % (name, len(np.asarray(x)) / float(SR)))
