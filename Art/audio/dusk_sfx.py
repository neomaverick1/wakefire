"""dusk_sfx.py [out folder]: what goes with the two things of the Vell's that are not always there, made the way every other sound of the game is (Art/audio/sfx.py).
  vell_shade       shadow fog letting go of a place: one long breath, going away
  vell_step_down   a step of a stair, coming to lie
  vell_step_up     ...and the same, the other way round, as it gets up again: what the glass does to it, it does to the sound of it
Run from Art/audio (it needs sfx.py beside it). Writes sfx_<name>.wav."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx
from sfx import SR, tone, room, mix, at, env, noise, bp, lp, sweep


def shade():
    d = 2.2; t = np.arange(int(d * SR)) / SR
    swell = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6 * (1 - 0.35 * t / d)
    low = bp(noise(d), 90, 420) * swell * 1.5; air = bp(noise(d), 700, 2400) * swell ** 2 * 0.30
    return room(mix(low, air, sweep(74.0, 46.0, d) * swell * 0.35), 0.35, 1.0)


def knock():
    return mix(tone(128.0, 0.22, ((1, 1), (1.62, 0.5), (2.9, 0.22)), decay=0.07) * 0.9, lp(noise(0.16), 1500) * env(0.16, 0.001, 0.05) * 0.8, *[at(tone(430.0 + 130 * i, 0.06, ((1, 1), (2.3, 0.4)), decay=0.016) * (0.30 - 0.05 * i), 0.05 + 0.045 * i + 0.006 * i * i) for i in range(4)])


def down(): return room(knock(), 0.18, 0.4)


def up():
    x = np.concatenate([knock(), np.zeros(int(0.02 * SR))])[::-1]                       # (it begins with the pebbles and ends with the knock)
    return room(x * np.minimum(1, np.arange(len(x)) / (0.01 * SR)), 0.12, 0.3)


if __name__ == "__main__":
    if len(sys.argv) > 1: sfx.OUT = sys.argv[1]
    os.makedirs(sfx.OUT, exist_ok=True)
    for name, make, vol in (("vell_shade", shade, 0.55), ("vell_step_down", down, 0.62), ("vell_step_up", up, 0.55)):
        x = make(); sfx.save(name, x, vol)
        print("%-15s %.2f s" % (name, len(np.asarray(x)) / float(SR)))
