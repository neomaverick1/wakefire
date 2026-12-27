"""lead.py <track> [from bar] [to bar]   the track as a sheet to be read: bar by bar the bass, what is held or struck above it, and every tune with its instruments"""
import sys, collections
import numpy as np
import tracks
from score import INST
from clash import NAMES, PC, QUIET
name = sys.argv[1]; s = getattr(tracks, name)(); bar = s.beats if isinstance(s.beats, (int, float)) else 4; a, z = (int(sys.argv[2]) if len(sys.argv) > 2 else 1), (int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 6)
LOW = {'bass', 'dbass', 'gut', 'drone'}; N = lambda k: f'{PC[round(k) % 12]}{round(k) // 12 - 1}'
bars = collections.defaultdict(lambda: collections.defaultdict(list))
for t, d, f, v, pan, x, y, c, i, ch in s.ev:
    n = NAMES[i]
    if f < 25 or n in QUIET: continue
    t /= s.spb; d /= s.spb; bars[int((t + .03) // bar)][n].append((round((t - ((t + .03) // bar) * bar) * 4) / 4, d, 69 + 12 * np.log2(f / 440)))
for b in sorted(bars):
    if not a <= b + 1 <= z: continue
    out = []
    for n, e in sorted(bars[b].items(), key=lambda q: np.mean([k for _, _, k in q[1]])):
        by = collections.OrderedDict()
        for t, d, k in sorted(e): by.setdefault(t, []).append(N(k))
        out.append(f'{n}: ' + ' '.join(f'{t:g}={"+".join(dict.fromkeys(ks))}' for t, ks in by.items()))
    print(f'[{b + 1}] ' + ' | '.join(out))
