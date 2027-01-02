"""tock_sfx.py [out folder]: the Tock's own sounds, made the way every other sound of the game is (Art/audio/sfx.py's own oscillators, filters and room).
  tock_tick, tock_chuff      what any of them does all day: a tick, and every so often a small breath of steam
  tock_ratchet               a turn of a key          tock_unwind   a key running back          tock_wound   the last turn, and it goes
  tock_spring, tock_land     a pad, and what comes down off it        tock_steam   the great boiler waking up
  tock_strike                the works' clock         tock_clang    a helm and a wall           tock_step    a boot of plate
  tock_oil                   two coats of the good oil
Run from Art/audio (it needs sfx.py beside it). Writes sfx_<name>.wav."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx
from sfx import SR, tone, bronze, room, mix, at, env, noise, bp, lp, sweep


def click(f=1900.0, d=0.05, k=1.0): return tone(f, d, ((1, 1), (2.7, 0.4)), decay=d * 0.45) * k
def tick(): return room(mix(click(1650.0, 0.05, 0.9), at(click(2300.0, 0.03, 0.35), 0.008)), 0.12, 0.2)
def chuff(): d = 0.20; return room(bp(noise(d), 500, 2600) * env(d, 0.012, 0.12, 0.1) * 0.8, 0.12, 0.25)
def ratchet(): return room(mix(*[at(mix(click(1250.0 + 90 * i, 0.045, 0.85), bp(noise(0.03), 1500, 5200) * env(0.03, 0.002, 0.02) * 0.5), 0.055 * i) for i in range(5)]), 0.15, 0.3)
def unwind(): return room(mix(*[at(click(1500.0 - 70 * i, 0.04, 0.7 - 0.04 * i), 0.030 * i + 0.0016 * i * i) for i in range(13)]), 0.15, 0.3)


def wound():
    a = mix(click(1800.0, 0.06, 0.8), at(tone(880.0, 0.5, ((1, 1), (2.01, 0.35), (3.0, 0.12)), decay=0.22) * 0.55, 0.06), at(tone(1318.5, 0.6, ((1, 1), (2.01, 0.3)), decay=0.28) * 0.5, 0.16))
    return room(a, 0.25, 0.6)


def spring():
    d = 0.55; t = np.arange(int(d * SR)) / SR
    wob = np.sin(2 * np.pi * (190.0 * t + 210.0 * t * t) + 2.4 * np.sin(2 * np.pi * 21.0 * t)) * np.exp(-t * 6.0)
    return room(mix(wob * 0.75, tone(95.0, 0.12, ((1, 1),), decay=0.05) * 0.6, at(tone(1420.0, 0.35, ((1, 1), (1.5, 0.3)), decay=0.11) * 0.22, 0.01)), 0.18, 0.35)


def land(): return room(mix(tone(82.0, 0.16, ((1, 1), (2.1, 0.3)), decay=0.06) * 0.9, lp(noise(0.10), 900) * env(0.10, 0.002, 0.07) * 0.6, at(click(900.0, 0.05, 0.3), 0.01)), 0.15, 0.3)


def steam():
    d = 2.4
    hiss = bp(noise(d), 1400, 7200) * env(d, 0.9, 1.1, 0.35) * 0.55; low = lp(noise(d), 170) * env(d, 0.5, 1.3, 0.5) * 1.1
    return room(mix(hiss, low, *[at(tone(58.0 + 4 * i, 0.22, ((1, 1), (2.0, 0.4)), decay=0.09) * (0.5 + 0.1 * i), 0.5 + 0.34 * i - 0.018 * i * i) for i in range(5)]), 0.3, 0.9)


def strike(): d = 1.5; return room(mix(bronze(196.0, d) * 0.85, tone(98.0, d, ((1, 1), (2.0, 0.4)), decay=0.8) * 0.5, click(700.0, 0.05, 0.4)), 0.35, 1.2)
def clang(): return room(mix(bronze(430.0, 0.5) * 0.6, tone(210.0, 0.25, ((1, 1), (1.48, 0.6), (2.3, 0.3)), decay=0.1) * 0.6, bp(noise(0.05), 900, 4200) * env(0.05, 0.001, 0.03) * 0.7), 0.2, 0.4)
def step(): return room(mix(tone(150.0, 0.09, ((1, 1), (1.7, 0.5)), decay=0.03) * 0.7, bp(noise(0.05), 700, 3000) * env(0.05, 0.001, 0.03) * 0.4), 0.12, 0.2)
def oil(): return room(mix(*[at(sweep(260.0 + 60 * (i % 3), 420.0 + 70 * (i % 2), 0.08) * env(0.08, 0.01, 0.05) * 0.6, 0.11 * i) for i in range(6)]), 0.15, 0.3)

def plate(f): return room(mix(tone(f, 0.20, ((1, 1), (2.76, 0.55), (5.4, 0.3)), decay=0.045) * 0.55, bp(noise(0.03), 500, 3200) * env(0.03, 0.0006, 0.009) * 0.9, sweep(150.0, 88.0, 0.05) * env(0.05, 0.0006, 0.016) * 0.35), 0.10, 0.22)          # (sandals on riveted plate)


if __name__ == "__main__":
    if len(sys.argv) > 1: sfx.OUT = sys.argv[1]
    os.makedirs(sfx.OUT, exist_ok=True)
    for name, make, vol in (("tock_tick", tick, 0.5), ("tock_chuff", chuff, 0.5), ("tock_ratchet", ratchet, 0.65), ("tock_unwind", unwind, 0.5), ("tock_wound", wound, 0.65), ("tock_spring", spring, 0.75),
                            ("tock_land", land, 0.7), ("tock_steam", steam, 0.8), ("tock_strike", strike, 0.85), ("tock_clang", clang, 0.7), ("tock_step", step, 0.5), ("tock_oil", oil, 0.55),
                            ("step_iron0", lambda: plate(342.0), 0.42), ("step_iron1", lambda: plate(386.0), 0.40)):
        x = make(); sfx.save(name, x, vol)
        print("%-13s %.2f s" % (name, len(np.asarray(x)) / float(SR)))
