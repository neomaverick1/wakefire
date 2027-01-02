"""flues_sfx.py [out folder]: what the Tock's flues say, made the way every other sound of the game is (Art/audio/sfx.py's own oscillators, filters and room).
  tock_vent           all of them at once, on the fourth beat: a knock from a long way down, and then the breath
  tock_flue0 to 6     the one he is standing on, which sings: G A B D E G B, from the door to the far end, in the order of the way across. (None of the seven quarrels with any chord of the Tock's own tune.)
Run from Art/audio (it needs sfx.py beside it). Writes sfx_<name>.wav."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx
from sfx import SR, tone, room, mix, at, env, noise, bp, lp

NOTES = (392.0, 440.0, 493.88, 587.33, 659.26, 783.99, 987.77)


def vent():
    d = 0.62
    return room(mix(tone(64.0, 0.20, ((1, 1), (2.0, 0.35)), decay=0.07) * 0.9, at(bp(noise(d), 900, 5200) * env(d, 0.018, 0.16, 0.05) * 0.75, 0.015), at(bp(noise(d), 260, 900) * env(d, 0.012, 0.10, 0.03) * 0.8, 0.01)), 0.22, 0.5)


def flue(f):
    """A steam whistle: it comes up to its note from a little under it, with a good deal of breath in it, and lets go."""
    d = 0.95; t = np.arange(int(d * SR)) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 - 0.075 * np.exp(-t * 34.0) + 0.004 * np.sin(2 * np.pi * 6.0 * t) * np.minimum(1, t * 4))) / SR
    x = (np.sin(ph) + 0.30 * np.sin(2 * ph) + 0.11 * np.sin(3 * ph)) * env(d, 0.030, 0.20, 0.26)
    breath = bp(noise(d), f * 0.9, min(f * 3.2, SR / 2 - 200)) * env(d, 0.012, 0.16, 0.20)
    return room(mix(x * 0.62, breath * 0.34), 0.28, 0.8)


if __name__ == "__main__":
    if len(sys.argv) > 1: sfx.OUT = sys.argv[1]
    os.makedirs(sfx.OUT, exist_ok=True)
    for name, make, vol in [("tock_vent", vent, 0.62)] + [("tock_flue%d" % i, (lambda f=f: flue(f)), 0.60) for i, f in enumerate(NOTES)]:
        x = make(); sfx.save(name, x, vol)
        print("%-12s %.2f s" % (name, len(np.asarray(x)) / float(SR)))
