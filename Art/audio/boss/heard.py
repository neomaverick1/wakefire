"""heard.py [track ...]  is what comes out what was written? Bar by bar, the notes that can be found in the sound against the notes in the score (1.00: the same)"""
import sys, wave, numpy as np
import tracks
from score import SR
from clash import NAMES, QUIET
for name in sys.argv[1:] or tracks.ALL:
    s = getattr(tracks, name)(); bar = s.beats if isinstance(s.beats, (int, float)) else 4; w = wave.open(f'/tmp/bossmusic/{name}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).mean(1) / 32768
    n = int(s.length // bar); L = int(bar * s.spb * SR); want = np.zeros((n, 12)); got = np.zeros((n, 12))
    for t, d, f, v, pan, a, b, c, i, ch in s.ev:
        if f < 60 or NAMES[i] in QUIET: continue
        q = int(t / s.spb // bar); k = int(round(69 + 12 * np.log2(f / 440))) % 12
        if 0 <= q < n: want[q, k] += v * min(d, 1.0) ** .5
    for q in range(n):
        y = x[q * L:(q + 1) * L]; y = y * np.hanning(len(y)); S = np.abs(np.fft.rfft(y, 1 << 18)); fr = np.fft.rfftfreq(1 << 18, 1 / SR); m = (fr > 90) & (fr < 1400); p = 69 + 12 * np.log2(fr[m] / 440); near = np.abs(p - np.round(p)) < .22
        np.add.at(got[q], (np.round(p[near]).astype(int)) % 12, S[m][near] ** 1.2)
    r = [np.corrcoef(want[q], got[q])[0, 1] for q in range(n) if want[q].sum() > 0]
    print(f'{name:11s} {np.mean(r):.2f} on the whole; the five bars that are least like it: ' + ', '.join(f'{int(q) + 1} ({r[q]:.2f})' for q in np.argsort(r)[:5]))
