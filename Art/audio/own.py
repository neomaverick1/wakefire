"""own.py: a sound of its own for everything that used to borrow one (3.1.9). Ten things in the game made the same noise as something else: a yawn that is caught
sounded like the one that flies past, the bull breathed like a vulture falling. What each of them really is, and what is heard of it, is written over each."""
import os, sys, numpy as np
sys.path.insert(0, '/srv/Wakefire/Art/audio')
import sfx
from sfx import SR, t_, lp, hp, bp, sweep, tone, bronze, room
rng = np.random.default_rng(319)
OUT = sys.argv[1] if len(sys.argv) > 1 else sfx.OUT
noise = lambda d: rng.normal(0, 1, int(d * SR))
def shape(d, pts):
    """a line through (time, height) points"""
    return np.interp(t_(d), [p[0] for p in pts], [p[1] for p in pts])
def lay(d, *parts):
    """sounds laid over one another, each from its own moment"""
    o = np.zeros(int(d * SR))
    for at, x in parts:
        i = int(at * SR); n = min(len(x), len(o) - i)
        if n > 0: o[i:i + n] += x[:n]
    return o
def voice(f, d, vowels, breath=0.08, rough=0.0):
    """somebody's throat: a buzz at a pitch that moves (f: line), and a mouth that changes shape (vowels: time, three resonances)"""
    ph = 2 * np.pi * np.cumsum(f * (1 + rough * lp(noise(d), 30) * 6)) / SR; src = sum(np.sin(k * ph) / k ** 1.05 for k in range(1, 34)) + breath * noise(d) * 2
    o = np.zeros(int(d * SR)); step = int(0.012 * SR); win = np.hanning(step * 2)
    for i in range(0, len(o) - step * 2, step):
        tt = (i + step) / SR; F = [np.interp(tt, [v[0] for v in vowels], [v[1][k] for v in vowels]) for k in range(3)]
        seg = src[i:i + step * 2] * win; S = np.fft.rfft(seg, 4096); fr = np.fft.rfftfreq(4096, 1 / SR)
        H = sum(g / (1 + ((fr - c) / w) ** 2) for c, w, g in zip(F, (70, 110, 180), (1.0, 0.55, 0.22))) + 0.01; y = np.fft.irfft(S * H, 4096)[:step * 4]
        n = min(len(y), len(o) - i); o[i:i + n] += y[:n]
    return o
def put(name, x, loud=-15.0):
    """written so that its loudest twentieth of a second is at `loud`, as an ear weighs it"""
    x = x - x.mean(); w = lp(hp(x, 200, 1), 8000, 1); k = int(0.05 * SR); e = np.sqrt(np.convolve(w ** 2, np.ones(k) / k, 'same').max()); x = x * 10 ** (loud / 20) / (e + 1e-9)
    y = np.abs(x); x = np.where(y > 0.62, np.sign(x) * (0.62 + 0.27 * np.tanh((y - 0.62) / 0.27)), x); n = int(0.02 * SR); x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2; n = int(0.0015 * SR); x[:n] *= np.linspace(0, 1, n)
    import wave; w = wave.open(f'{OUT}/sfx_{name}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).round().astype(np.int16).tobytes()); w.close(); print(f'{name:14s} {len(x) / SR:.2f} s, top {np.abs(x).max():.2f}')
def yawn_catch():
    # he has caught it: a breath drawn in, his jaw goes, a long 'aah' that sinks and closes to an 'oh', and what is left of the breath
    d = 1.5; b = bp(noise(d), 700, 2600) * shape(d, [(0, 0), (0.30, 0.16), (0.40, 0), (1.12, 0), (1.24, 0.10), (1.5, 0)])
    v = voice(shape(d, [(0, 150), (0.40, 172), (0.62, 186), (1.2, 104), (1.5, 92)]), d, [(0.38, (480, 1000, 2400)), (0.60, (760, 1180, 2500)), (0.95, (640, 1020, 2400)), (1.25, (380, 760, 2300))], 0.10) * shape(d, [(0, 0), (0.38, 0), (0.52, 0.8), (0.80, 1), (1.24, 0.25), (1.34, 0), (1.5, 0)])
    put('yawn_catch', lay(d + 0.3, (0, b + v * 0.35 / (np.abs(v).max() + 1e-9))), -14)
def king_wave():
    # a great gong struck once, and the wide-awake going out from it over the floor
    d = 1.9; g = sum(a * np.sin(2 * np.pi * f * t_(d)) * np.exp(-t_(d) / k) for f, a, k in ((74, 1, 0.9), (75.3, 0.8, 0.9), (148, 0.6, 0.6), (211, 0.5, 0.5), (318, 0.35, 0.34), (467, 0.25, 0.22), (702, 0.2, 0.14))) * np.minimum(1, t_(d) / 0.004)
    n = noise(d); c = np.geomspace(260, 3000, 14); T = t_(d); w = sum(bp(n, f * 0.8, f * 1.25) * np.exp(-((T - 0.10 - 0.075 * i) / 0.10) ** 2) for i, f in enumerate(c))
    put('king_wave', room(g * 0.5 + w * 0.24, 0.3, 0.9), -13)
def debt_stack():
    # tablets finding each other: clay on clay, quicker and quicker, and the last one, the heaviest, on top
    parts = []; at = 0.0
    for i in range(11):
        f = 820 * 1.055 ** i * rng.uniform(0.96, 1.04); k = 0.11
        clack = (tone(f, k, ((1, 1), (2.31, 0.7), (3.87, 0.35)), 0.022) * 0.7 + hp(noise(k), 1800) * np.exp(-t_(k) / 0.006) * 0.5 + tone(210, k, ((1, 1),), 0.02) * 0.6) * (0.5 + 0.05 * i); parts.append((at, clack)); at += 0.150 * 0.86 ** i
    k = 0.4; parts.append((at + 0.05, tone(118, k, ((1, 1), (2.2, 0.5)), 0.09) * 1.6 + bp(noise(k), 300, 2400) * np.exp(-t_(k) / 0.03) * 0.8)); put('debt_stack', room(lay(at + 0.55, *parts), 0.18, 0.4), -13)
def bull_snort():
    # breath through a nose as wide as a bucket, twice, and the chest it comes out of
    d = 0.95; out = np.zeros(int(d * SR))
    for at, k, a in ((0.0, 0.34, 0.8), (0.40, 0.50, 1.0)):
        e = shape(k, [(0, 0), (0.035, 1), (k * 0.45, 0.62), (k, 0)]); flap = 0.62 + 0.38 * np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(34, 21, int(k * SR))) / SR)); flap = lp(flap, 160)
        x = (bp(noise(k), 260, 900) * 1.0 + bp(noise(k), 1100, 2600) * 0.55) * e * flap + np.sin(2 * np.pi * np.cumsum(np.linspace(82, 58, int(k * SR))) / SR) * e * 0.22; out += lay(d, (at, x * a))
    put('bull_snort', out, -14)
def net_cast():
    # a net going round over a head and out: the air in the meshes, the leads along its edge, and it lies down on the ground
    d = 1.05; T = t_(d); f = 420 + 700 * np.exp(-((T - 0.34) / 0.16) ** 2); air = sum(bp(noise(d), c * 0.7, c * 1.4) * np.exp(-((f - c) / 240) ** 2) for c in (420, 620, 860, 1100)) * shape(d, [(0, 0), (0.12, 0.35), (0.34, 1), (0.62, 0.15), (d, 0)])
    parts = [(0, air * 0.8)]
    for i in range(22): at = 0.62 + abs(rng.normal(0, 0.055)); k = 0.05; parts.append((at, tone(rng.uniform(1500, 2900), k, ((1, 1), (1.9, 0.4)), 0.010) * rng.uniform(0.10, 0.26)))
    k = 0.3; parts.append((0.63, lp(noise(k), 700) * np.exp(-t_(k) / 0.06) * 0.9)); put('net_cast', lay(d, *parts), -14)
def censer_cough():
    # a bronze pot on a chain with something in it that has breathed its own smoke: two coughs, dry, and the lid
    parts = []
    for at, a, f0 in ((0.0, 1.0, 210), (0.24, 0.8, 188)):
        k = 0.20; e = shape(k, [(0, 0), (0.008, 1), (0.05, 0.45), (k, 0)]); v = voice(np.linspace(f0, f0 * 0.7, int(k * SR)), k, [(0, (620, 1500, 2700)), (k, (420, 1100, 2500))], 0.6, 0.05); parts.append((at, (v / (np.abs(v).max() + 1e-9) * 0.7 + bp(noise(k), 900, 3600) * 0.30) * e * a))
    parts.append((0.30, bronze(640, 0.5) * 0.10)); parts.append((0.42, bronze(655, 0.4) * 0.06)); put('censer_cough', room(lay(1.0, *parts), 0.22, 0.5), -14)
def snuffer_rear():
    # a bell as tall as a door leaning back on three legs: its hinges complain, and it draws the air in under it
    d = 1.0; T = t_(d); rate = shape(d, [(0, 38), (0.6, 74), (d, 52)]); ph = np.cumsum(rate) / SR; clicks = np.diff(np.floor(ph), prepend=0) * (1 + 0.3 * rng.normal(0, 1, len(T)))
    ring = np.zeros_like(T); n = int(0.09 * SR); q = np.arange(n) / SR
    for fr, a in ((310, 1), (655, 0.8), (1130, 0.55), (1870, 0.3)): ring += np.convolve(clicks, a * np.sin(2 * np.pi * fr * q) * np.exp(-q / 0.018))[:len(T)]
    suck = bp(noise(d), 300, 1500) * shape(d, [(0, 0), (0.75, 1), (0.92, 0.1), (d, 0)]); put('snuffer_rear', room(ring * shape(d, [(0, 0), (0.08, 1), (0.7, 0.7), (d, 0)]) * 0.5 + suck * 0.28, 0.2, 0.5), -14)
def bolt():
    # a splinter of being awake, thrown: a hard bright start and a tone that falls away from you
    d = 0.55; T = t_(d); f = 520 + 1900 * np.exp(-T / 0.085); ph = 2 * np.pi * np.cumsum(f) / SR; x = (np.sin(ph) + 0.5 * np.sin(2.01 * ph) + 0.35 * np.sin(3.02 * ph)) * np.exp(-T / 0.12) * np.minimum(1, T / 0.002)
    trem = 1 + 0.35 * np.sin(2 * np.pi * 46 * T); put('bolt', room(x * trem * 0.6 + hp(noise(d), 3000) * np.exp(-T / 0.012) * 0.5 + bp(noise(d), 900, 3200) * np.exp(-T / 0.10) * 0.16, 0.25, 0.5), -14)
def lead_coming():
    # a pilot's lead falling out of the dark on to your head: a whistle that sinks while the air it pushes gets louder; the end of it is the blow, which is another sound
    d = 1.05; T = t_(d); f = 1500 * (0.36) ** (T / d); ph = 2 * np.pi * np.cumsum(f * (1 + 0.006 * np.sin(2 * np.pi * 7 * T))) / SR; e = shape(d, [(0, 0), (0.10, 0.25), (0.95, 1), (d, 0)])
    put('lead_coming', (np.sin(ph) + 0.18 * np.sin(2 * ph)) * e * 0.34 + bp(noise(d), 250, 1200) * e ** 2 * 0.30, -15)
def debt_bill():
    # it holds a tablet out to you and stamps it: the slap of wet clay on a palm, and the seal, twice, because the first copy is for the temple
    k = 0.22; slap = bp(noise(k), 400, 2600) * np.exp(-t_(k) / 0.022) + tone(150, k, ((1, 1),), 0.05) * 0.9; tock = lambda f: tone(f, 0.16, ((1, 1), (2.7, 0.5), (4.1, 0.2)), 0.026) + bp(noise(0.16), 200, 1400) * np.exp(-t_(0.16) / 0.012) * 0.8
    put('debt_bill', room(lay(0.95, (0, slap * 0.9), (0.34, tock(430)), (0.56, tock(395) * 0.85)), 0.15, 0.3), -13)
def holdfast_land():
    # a thing that is all grip coming down on a rock under the water: a thump, the smack of every sucker, and mud
    d = 0.7; T = t_(d); th = np.sin(2 * np.pi * np.cumsum(np.linspace(96, 44, int(d * SR))) / SR) * np.exp(-T / 0.10); parts = [(0, th * 1.0 + lp(noise(d), 520) * np.exp(-T / 0.09) * 0.9)]
    for i in range(9): k = 0.06; f = rng.uniform(300, 760); parts.append((0.03 + 0.021 * i + rng.uniform(0, 0.012), np.sin(2 * np.pi * np.cumsum(np.linspace(f, f * 1.9, int(k * SR))) / SR) * np.exp(-t_(k) / 0.014) * 0.45))
    put('holdfast_land', lay(d, *parts), -14)
if __name__ == '__main__':
    for f in (yawn_catch, king_wave, debt_stack, bull_snort, net_cast, censer_cough, snuffer_rear, bolt, lead_coming, debt_bill, holdfast_land): f()
