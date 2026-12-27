"""The doors of the houses: a latch, a dry wooden hinge that sticks and slips, and the weight of the thing coming home."""
import numpy as np
import sfx as S

r = np.random.default_rng(317)


def creak(d, f0, f1, res=((430, 1.0, 0.030), (790, 0.7, 0.020), (1290, 0.45, 0.012), (2300, 0.18, 0.006))):
    """Stick and slip: a run of little jerks, slower and faster as the door goes round, each of them ringing in the planks."""
    n = int(d * S.SR); x = np.zeros(n); t = 0.0
    while t < d - 0.01:
        k = t / d
        f = f0 + (f1 - f0) * np.sin(np.pi * min(1.0, k * 1.15)) + r.normal(0, 3.0)
        x[int(t * S.SR)] += (0.55 + 0.45 * r.random()) * np.sin(np.pi * min(1, k * 1.02)) ** 0.7
        t += 1.0 / max(16.0, f)
    out = np.zeros(n)
    for hz, a, dec in res:
        tt = S.t_(min(0.16, d)); ring = np.sin(2 * np.pi * hz * (1 + 0.012 * r.normal()) * tt) * np.exp(-tt / dec)
        out += a * np.convolve(x, ring)[:n]
    return out


def knock(f, d, a=1.0):
    t = S.t_(d)
    return a * np.sin(2 * np.pi * f * t * (1 - 0.10 * t / d)) * np.exp(-t / (d * 0.26)) * np.minimum(1, t / 0.0015)


def build():
    latch = S.mix(S.hp(S.noise(0.018), 2400) * S.env(0.018, 0.0005, 0.004) * 0.6, S.bronze(1460, 0.10) * 0.16, S.at(knock(310, 0.06, 0.35), 0.006))
    opened = S.mix(latch, S.at(S.lp(creak(0.42, 34, 74), 3800) * 0.34, 0.03), S.at(S.lp(S.noise(0.40), 420) * S.env(0.40, 0.10, 0.13) * 0.22, 0.03), S.at(knock(124, 0.13, 0.30), 0.40))
    S.save('door_open', S.room(opened, 0.12, 0.35), 0.5)
    thud = S.mix(knock(84, 0.26, 1.0), knock(168, 0.16, 0.55), knock(296, 0.09, 0.30), S.lp(S.noise(0.05), 1300) * S.env(0.05, 0.0008, 0.012) * 0.8)
    shut = S.mix(S.lp(creak(0.16, 60, 38), 3000) * 0.12, S.at(thud, 0.10), S.at(latch * 0.7, 0.145))
    S.save('door_shut', S.room(shut, 0.14, 0.4), 0.6)


if __name__ == '__main__':
    build(); print('doors done')
