"""clock_sfx.py [out folder]: the sounds of the clock on the square, made the way every other sound of the game is (Art/audio/sfx.py's own oscillators, filters and room).
  ck_bong        its bell, struck: a warm note with a long tail, that carries over a whole town        ck_tick   the weight, going by: wood and a little bronze
  ck_click       its hand, one hour on                                                                 ck_hour_0 to _11   the twelve small bells behind the small door, low to high
Run from Art/audio (it needs sfx.py beside it). Writes sfx_<name>.wav."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx
from sfx import SR, tone, bronze, room, mix, at, env, noise, bp, lp

NOTES = (0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26)          # five notes to the octave, so that no two of them quarrel


def bong():
    d = 5.2; f = 146.8
    strike = bp(noise(0.06), 900, 5200) * env(0.06, 0.001, 0.045) * 0.35
    body = tone(f, d, ((1, 1), (2.0, 0.62), (2.4, 0.34), (3.0, 0.24), (4.2, 0.12)), decay=1.7)
    hum = tone(f / 2, d, ((1, 1),), decay=2.6) * 0.75
    beat = tone(f * 1.006, d, ((1, 1), (2.0, 0.4)), decay=1.9) * 0.45          # (two notes a hair apart: it sings)
    return room(mix(body, hum, beat, strike), 0.34, 1.3)


def tick():
    return room(mix(tone(880.0, 0.09, ((1, 1), (2.7, 0.3)), decay=0.016) * 0.7, bp(noise(0.03), 1400, 5200) * env(0.03, 0.001, 0.02) * 0.6, at(tone(210.0, 0.10, ((1, 1),), decay=0.03) * 0.5, 0.004)), 0.14, 0.25)


def click():
    return room(mix(bp(noise(0.02), 2200, 7000) * env(0.02, 0.0008, 0.013) * 0.8, tone(1320.0, 0.05, ((1, 1),), decay=0.010) * 0.4), 0.10, 0.2)


def hour(k):
    f = 523.25 * 2 ** (NOTES[k] / 12.0)
    return room(mix(tone(f, 0.7, ((1, 1), (2.76, 0.35), (5.4, 0.12)), decay=0.22), tone(f * 1.004, 0.7, ((1, 1),), decay=0.20) * 0.3, bp(noise(0.012), 3000, 9000) * env(0.012, 0.0005, 0.008) * 0.25), 0.18, 0.28)


if __name__ == "__main__":
    if len(sys.argv) > 1: sfx.OUT = sys.argv[1]
    os.makedirs(sfx.OUT, exist_ok=True)
    for name, make, vol in [("ck_bong", bong, 0.92), ("ck_tick", tick, 0.6), ("ck_click", click, 0.5)] + [(f"ck_hour_{k}", lambda k=k: hour(k), 0.6) for k in range(12)]:
        x = make(); sfx.save(name, x, vol)
        print("%-13s %.2f s" % (name, len(np.asarray(x)) / float(SR)))
