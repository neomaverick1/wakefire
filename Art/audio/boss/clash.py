"""clash.py [track ...]   reads the notes themselves: where two that are held together stand a semitone apart (and so grind), bar by bar; and how
much of each bar's melody belongs to what is played under it"""
import sys, collections
import numpy as np
import tracks
from score import INST, CHAN
NAMES = {i: n for n, i in INST.items()}; PC = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
QUIET = {'taiko', 'doum', 'tek', 'side', 'timp', 'feet', 'clap', 'knock', 'clay', 'pot', 'crash', 'coin', 'anvil', 'gong', 'creak', 'riser', 'boom', 'kick', 'gourd', 'chain', 'wind', 'sea', 'gulls', 'stomp', 'hiss', 'bellows', 'snare', 'heart', 'tick', 'clock'}
for name in (sys.argv[1:] or tracks.ALL + tracks.INS) if __name__ == "__main__" else []:
    s = getattr(tracks, name)(); bar = s.beats if isinstance(s.beats, (int, float)) else 4; ev = []
    for t, d, f, v, pan, a, b, c, i, ch in s.ev:
        n = NAMES[i]
        if f < 25 or n in QUIET or v < .12: continue
        ev.append((t / s.spb, (t + d) / s.spb, 69 + 12 * np.log2(f / 440), n, v))
    ev.sort(); bad = collections.OrderedDict()
    for i, (t0, t1, k, n, v) in enumerate(ev):
        for u0, u1, k2, n2, v2 in ev[i + 1:]:
            if u0 >= t1: break
            o = min(t1, u1) - max(t0, u0); iv = abs(round(k) - round(k2))
            if o >= .70 and iv % 12 in (1, 11): b = int(max(t0, u0) // bar); bad.setdefault(b, collections.Counter())[f'{n} {PC[round(k) % 12]}{round(k) // 12 - 1} / {n2} {PC[round(k2) % 12]}{round(k2) // 12 - 1}'] += o
    off = [abs(k - round(k)) for _, _, k, _, _ in ev]
    print(f'== {name}: {len(ev)} notes, {len(bad)} of {int(s.length // bar)} bars grind; furthest from a note of the scale {max(off) * 100:.0f} cents')
    for b, c in bad.items(): print(f'   bar {b + 1:2d}:', '; '.join(f'{k} ({o:.1f})' for k, o in c.most_common(4)))
