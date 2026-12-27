"""seam.py <name> ...   does it go round without a click, and is there one anywhere in it: the biggest step from one sample to the next against what is usual just there"""
import sys, wave
import numpy as np
for n in sys.argv[1:]:
    w = wave.open(f'/tmp/bossmusic/{n}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).astype(np.float32) / 32768
    m = np.concatenate([x[-4096:], x[:4096]]); d2 = np.abs(np.diff(m, 2, axis=0)).max(1); at = d2[4092:4098].max(); near = np.percentile(np.r_[d2[3000:4080], d2[4110:5200]], 99.5)
    D = np.abs(np.diff(x, 2, axis=0)).max(1); k = len(D) // 512; B = D[:k * 512].reshape(k, 512); r = B.max(1) / (np.median(B, 1) + 2e-3); worst = np.argsort(r)[-3:][::-1]
    print(f'{n:11s} at the seam {at:.4f} against {near:.4f} round it: {"no click" if at < near * 2.5 + .004 else "A CLICK"}; sharpest places ' + ', '.join(f'{i * 512 / 44100:.2f} s ({r[i]:.0f} times the usual)' for i in worst))
