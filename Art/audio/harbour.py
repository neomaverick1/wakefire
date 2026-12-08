"""The harbour: its sounds (the pilot's sounding lead coming down on the dry bottom, the Harbour Fire catching).

  python3 harbour.py [resources dir]     (default: the game's Resources; Audio/ under it)"""
import os
import sys
import numpy as np

sys.path.insert(0, '/srv/Wakefire/Art/audio')
import sfx as S

SR = S.SR


def thump(f, d=0.5, amp=1.0, drop=0.9):
    """Something heavy landing in sand: a low note that falls as it dies, and the sand it throws."""
    t = S.t_(d)
    body = np.sin(2 * np.pi * (f * (1 + drop * np.exp(-t * 30))) * t) * np.exp(-t * 9)
    sand = S.lp(S.noise(d), 420) * S.env(d, 0.002, 0.12) * 1.4 + S.bp(S.noise(d), 900, 4200) * S.env(d, 0.004, 0.2) * 0.35
    return (body + sand) * amp


def twang(f0, f1, d=0.5, amp=1.0):
    """A line, taut: plucked, and shivering down."""
    t = S.t_(d)
    return S.bp(S.sweep(f0, f1, d, 'saw'), f1 * 0.6, f0 * 3.0) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t)) * np.exp(-t * 6) * amp


def creak(d=0.6, f=180, rate=17):
    """Rope coming in over a rail: it sticks, and gives, and sticks."""
    t = S.t_(d)
    stick = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rate * t + 2.4 * np.sin(2 * np.pi * 2.3 * t)))
    return S.bp(S.sweep(f, f * 1.6, d, 'saw'), f * 0.8, f * 6) * stick * S.env(d, 0.05, d * 0.7)


def build_sfx():
    s = S.save
    # ---- the Lead
    # it is coming: nothing but the air it pushes ahead of it, falling in pitch
    t = S.t_(0.8)
    air = S.bp(S.noise(0.8), 500, 2400) * (t / 0.8) ** 2 * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t))
    s('lead_coming', S.mix(air * 0.8, S.sweep(1500, 420, 0.8) * (t / 0.8) ** 2 * 0.22), 0.5)
    s('lead_land', S.room(S.mix(thump(52, 0.7, 1.2), S.at(twang(330, 150, 0.6, 0.5), 0.03), S.at(S.bp(S.noise(0.5), 1500, 6000) * S.env(0.5, 0.05, 0.3) * 0.25, 0.08)), 0.22, 1.0), 0.95)
    s('lead_haul', S.room(S.mix(creak(0.7, 170, 15) * 0.8, S.at(S.lp(S.noise(0.18), 300) * S.env(0.18, 0.004, 0.08) * 1.2, 0.02), S.at(creak(0.4, 230, 21) * 0.5, 0.45)), 0.2, 0.8), 0.7)
    # a stroke that bites: the line parts a strand at a time
    s('lead_cut', S.mix(S.bp(S.noise(0.07), 1200, 6000) * S.env(0.07, 0.001, 0.03), S.at(twang(520, 240, 0.35, 0.8), 0.01)), 0.75)
    # ...and goes: the whole length of it whips away upwards
    t = S.t_(0.7)
    whip = S.bp(S.noise(0.7), 800, 5200) * np.exp(-t * 5) * (0.6 + 0.4 * np.sin(2 * np.pi * (12 + 40 * t) * t))
    s('lead_part', S.room(S.mix(S.bp(S.noise(0.05), 1500, 7000) * S.env(0.05, 0.001, 0.02) * 1.5, S.at(twang(700, 180, 0.6, 0.9), 0.01), S.at(whip * 0.8, 0.04), S.at(thump(70, 0.3, 0.5, 0.4), 0.02)), 0.25, 1.1), 0.9)
    # ---- the Harbour Fire: forty nights of dry cedar taking at once
    d = 2.6
    t = S.t_(d)
    whoomp = np.sin(2 * np.pi * (46 + 70 * np.exp(-t * 3.5)) * t) * S.env(d, 0.05, 0.9)
    roar = S.bp(S.noise(d), 150, 1800) * (1 - np.exp(-t * 7)) * np.exp(-t * 0.9) * (0.75 + 0.25 * np.sin(2 * np.pi * 7 * t + 3 * np.sin(2 * np.pi * 1.3 * t)))
    rng = np.random.default_rng(7)
    crack = np.zeros_like(t)
    for k in range(26):
        at = float(rng.uniform(0.15, d - 0.2)); n = int(0.012 * SR); i = int(at * SR)
        crack[i:i + n] += S.hp(S.noise(0.012), 2500)[:n] * np.linspace(1, 0, n) * float(rng.uniform(0.3, 1.0))
    s('fire_catch', S.room(S.mix(whoomp * 1.0, roar * 0.9, crack * 0.6, S.hp(S.noise(d), 4000) * S.env(d, 0.3, 1.2) * 0.12), 0.3, 1.6), 0.95)


if __name__ == '__main__':
    res = sys.argv[1] if len(sys.argv) > 1 else '/srv/Wakefire/Assets/Wakefire/Resources'
    os.makedirs(f'{res}/Audio', exist_ok=True)
    S.OUT = f'{res}/Audio'
    build_sfx()
    print('harbour sfx written')
