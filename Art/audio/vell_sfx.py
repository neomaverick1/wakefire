"""vell_sfx.py [out folder]: the Vell's own sounds, made the way every other sound of the game is (Art/audio/sfx.py's own oscillators, filters and room).
  vell_bell     the oldest ringer's bell: one note of bronze, not a loud one, that goes on a good while
  vell_chime    the hour, marked in the lane: two small soft notes, the second lower
  vell_giggle   a runner, looked at under its hood
  vell_glass    the big glass of the Hour Room, turned: sand, and the click of its frame
Run from Art/audio (it needs sfx.py beside it). Writes sfx_<name>.wav."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx
from sfx import SR, tone, bronze, room, mix, at, env, noise, bp, lp, sweep


def bell():
    d = 2.6
    x = mix(bronze(784.0, d) * 0.9, tone(392.0, d, ((1, 1), (2.0, 0.25)), decay=1.1) * 0.35, at(bronze(1568.0, 0.5) * 0.18, 0.004))
    return room(x, 0.35, 1.4)


def chime():
    a = tone(1318.5, 1.1, ((1, 1), (2.0, 0.22), (3.01, 0.08)), decay=0.5)
    b = tone(987.8, 1.4, ((1, 1), (2.0, 0.22), (3.01, 0.08)), decay=0.65)
    return room(mix(a * 0.8, at(b * 0.8, 0.42)), 0.4, 1.2)


def giggle():
    parts = []
    for i, (f0, f1) in enumerate(((760, 980), (860, 1120), (820, 1060), (940, 1240))):
        d = 0.075
        x = sweep(f0, f1, d) * env(d, 0.006, 0.05) * (0.9 - 0.1 * i)
        n = int(SR * 0.014); x[-n:] = x[-n:] * np.linspace(1, 0, n) ** 2          # (each of them dies away: cut off, it ends on a click)
        parts.append(at(x, 0.095 * i))
    return lp(mix(*parts), 5200)


def glass():
    d = 0.9
    hiss = bp(noise(d), 3200, 7600) * env(d, 0.12, 0.45, 0.15) * 0.5
    click = at(tone(1900.0, 0.06, ((1, 1), (2.7, 0.4)), decay=0.03) * 0.5, 0.02)
    clack = at(tone(1500.0, 0.07, ((1, 1), (2.7, 0.4)), decay=0.035) * 0.45, 0.78)
    return room(mix(hiss, click, clack), 0.2, 0.5)


if __name__ == "__main__":
    if len(sys.argv) > 1: sfx.OUT = sys.argv[1]
    os.makedirs(sfx.OUT, exist_ok=True)
    for name, make, vol in (("vell_bell", bell, 0.8), ("vell_chime", chime, 0.55), ("vell_giggle", giggle, 0.6), ("vell_glass", glass, 0.6)):
        x = make(); sfx.save(name, x, vol)
        print("%-12s %.2f s" % (name, len(np.asarray(x)) / float(SR)))
